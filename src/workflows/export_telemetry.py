import logging
import os
from typing import Dict, Any, List, Optional, Tuple

from src.client.tb_auth import ThingsBoardAuth
from src.client.tb_api import ThingsBoardAPI
from src.utils.time_utils import parse_iso8601_to_ts_ms, parse_duration_to_seconds, ms_to_iso8601
from src.utils.progress import make_progress
from src.io.csv_writer import CSVLongWriter, write_csv_wide_from_long
from src.io.json_writer import JSONLWriter
from src.io.xlsx_writer import write_xlsx_from_long

log = logging.getLogger("tb_exporter.export")

def _load_device_names(cfg: Dict[str, Any]) -> List[str]:
    dev = cfg.get("devices", {})
    names = list(dev.get("names") or [])
    names_file = dev.get("names_file")
    if names_file:
        with open(names_file, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith("#"):
                    names.append(s)
    # unique preserve order
    seen = set()
    out = []
    for n in names:
        if n not in seen:
            out.append(n)
            seen.add(n)
    return out

def _calc_segment_seconds(cfg: Dict[str, Any]) -> int:
    tel = cfg.get("telemetry", {})
    strat = tel.get("segment_strategy", "auto")
    if strat == "fixed":
        return parse_duration_to_seconds(tel.get("segment_fixed", "1d"))
    # auto
    expected = int(tel.get("expected_sampling_seconds", 60))
    max_points = int(tel.get("max_points_per_request", 5000))
    safety = float(tel.get("safety_factor", 0.9))
    seg = int(max_points * expected * safety)
    # mínimo 5 minutos para no hacer demasiadas llamadas
    return max(seg, 300)

def _make_paths(cfg: Dict[str, Any], device_name: str) -> Dict[str, str]:
    out_dir = cfg.get("export", {}).get("output_dir", "outputs")
    prefix = cfg.get("export", {}).get("filename_prefix", "export")
    safe_dev = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in device_name)
    base = os.path.join(out_dir, f"{prefix}_{safe_dev}")
    return {
        "csv_long": base + "_long.csv",
        "csv_wide": base + "_wide.csv",
        "json": base + ".jsonl",
        "xlsx": base + ".xlsx",
    }

def run_export_telemetry(cfg: Dict[str, Any], start_iso: str, end_iso: str) -> None:
    tb = cfg.get("thingsboard", {})
    export = cfg.get("export", {})
    tel = cfg.get("telemetry", {})
    out_format = str(export.get("format", "csv_long")).lower()

    start_ms = parse_iso8601_to_ts_ms(start_iso)
    end_ms = parse_iso8601_to_ts_ms(end_iso)
    if end_ms <= start_ms:
        raise ValueError("El parámetro --end debe ser mayor que --start")

    os.makedirs(export.get("output_dir", "outputs"), exist_ok=True)

    auth = ThingsBoardAuth(
        base_url=tb["base_url"],
        username=tb["username"],
        password=tb["password"],
        timeout=int(tb.get("timeout_seconds", 60)),
        verify_tls=bool(tb.get("verify_tls", True)),
    )
    api = ThingsBoardAPI(auth)

    device_names = _load_device_names(cfg)
    if not device_names:
        raise RuntimeError("No se han definido dispositivos (devices.names o devices.names_file).")

    segment_s = _calc_segment_seconds(cfg)
    max_points = int(tel.get("max_points_per_request", 5000))
    aggregation = tel.get("aggregation", {})
    # interval ms si se usa agg
    if aggregation and aggregation.get("enabled"):
        # reuse duration parser
        from src.utils.time_utils import parse_duration_to_seconds
        aggregation = dict(aggregation)
        aggregation["interval_ms"] = parse_duration_to_seconds(str(aggregation.get("interval", "5m"))) * 1000

    progress = make_progress()
    with progress:
        task_devices = progress.add_task(f"Dispositivos (0/{len(device_names)})", total=len(device_names))

        for idx, dev_name in enumerate(device_names, start=1):
            progress.update(task_devices, description=f"Dispositivos ({idx-1}/{len(device_names)}): resolviendo {dev_name}")
            dev = api.get_device_by_name(dev_name)
            if not dev:
                log.error("Device no encontrado: %s", dev_name)
                progress.advance(task_devices, 1)
                continue

            paths = _make_paths(cfg, dev.name)
            # Writer principal (streaming)
            long_writer = CSVLongWriter(paths["csv_long"])
            json_writer = JSONLWriter(paths["json"]) if out_format == "json" else None

            # Keys
            if tel.get("keys_mode", "auto") == "fixed":
                keys = list(tel.get("keys_fixed") or [])
            else:
                keys = api.get_timeseries_keys(dev.id)

            if not keys:
                log.warning("Sin keys de telemetría para %s", dev.name)
                long_writer.close()
                if json_writer: json_writer.close()
                progress.advance(task_devices, 1)
                continue

            task_keys = progress.add_task(f"{dev.name}: keys (0/{len(keys)})", total=len(keys))

            for k_i, key in enumerate(keys, start=1):
                progress.update(task_keys, description=f"{dev.name}: key {k_i}/{len(keys)} [{key}]")
                # segment loop
                total_segments = max(1, int(((end_ms - start_ms) / 1000) // segment_s) + 1)
                task_seg = progress.add_task(f"{dev.name}:{key} segmentos", total=total_segments)

                seg_start = start_ms
                seg_count = 0
                while seg_start < end_ms:
                    seg_end = min(end_ms, seg_start + segment_s * 1000)
                    seg_count += 1
                    progress.update(task_seg, description=f"{dev.name}:{key} seg {seg_count}/{total_segments} ({ms_to_iso8601(seg_start)}..{ms_to_iso8601(seg_end)})")

                    # page inside segment in case limit hits
                    page_start = seg_start
                    while page_start < seg_end:
                        series = api.get_timeseries(dev.id, key, page_start, seg_end, limit=max_points, aggregation=aggregation)
                        if not series:
                            break
                        long_writer.write_rows(dev.name, key, series)
                        if json_writer:
                            json_writer.write_rows(dev.name, key, series)

                        # Si devolvió máximo, puede haber más. Continuar desde último ts+1
                        if len(series) >= max_points:
                            last_ts = int(series[-1]["ts"])
                            page_start = last_ts + 1
                        else:
                            break

                    seg_start = seg_end
                    progress.advance(task_seg, 1)

                progress.remove_task(task_seg)
                progress.advance(task_keys, 1)

            progress.remove_task(task_keys)
            long_writer.close()
            if json_writer:
                json_writer.close()

            # Post-procesado formatos
            if out_format == "csv_wide":
                write_csv_wide_from_long(paths["csv_long"], paths["csv_wide"])
            elif out_format == "xlsx":
                write_xlsx_from_long(paths["csv_long"], paths["xlsx"])
            elif out_format == "json":
                # ya escrito jsonl; opcional mantener csv_long como audit trail
                pass
            else:
                # csv_long ya generado
                pass

            progress.update(task_devices, description=f"Dispositivos ({idx}/{len(device_names)}): completado {dev.name}")
            progress.advance(task_devices, 1)

    log.info("Exportación finalizada. Directorio: %s", export.get("output_dir", "outputs"))
