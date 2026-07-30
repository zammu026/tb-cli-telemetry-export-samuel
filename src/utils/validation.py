from __future__ import annotations
from typing import Any, Dict, List

class ConfigError(ValueError):
    pass

def validate_config(cfg: Dict[str, Any]) -> None:
    errors: List[str] = []

    tb = cfg.get("thingsboard", {})
    if not tb.get("base_url"):
        errors.append("thingsboard.base_url es obligatorio")
    if not tb.get("username"):
        errors.append("thingsboard.username es obligatorio")
    if not tb.get("password"):
        errors.append("thingsboard.password es obligatorio")

    export = cfg.get("export", {})
    if not export.get("output_dir"):
        errors.append("export.output_dir es obligatorio")

    tel = cfg.get("telemetry", {})
    try:
        max_points = int(tel.get("max_points_per_request", 0))
        if max_points <= 0:
            errors.append("telemetry.max_points_per_request debe ser > 0")
    except Exception:
        errors.append("telemetry.max_points_per_request debe ser entero")

    try:
        safety = float(tel.get("safety_factor", 0))
        if safety <= 0 or safety > 1:
            errors.append("telemetry.safety_factor debe estar en (0, 1]")
    except Exception:
        errors.append("telemetry.safety_factor debe ser numérico")

    if tel.get("segment_strategy", "auto") not in ("auto", "fixed"):
        errors.append("telemetry.segment_strategy debe ser 'auto' o 'fixed'")

    if tel.get("keys_mode", "auto") not in ("auto", "fixed"):
        errors.append("telemetry.keys_mode debe ser 'auto' o 'fixed'")

    fmt = str(export.get("format", "csv_long")).lower()
    if fmt not in ("csv_long", "csv_wide", "json", "xlsx"):
        errors.append("export.format debe ser csv_long|csv_wide|json|xlsx")

    if errors:
        raise ConfigError("Configuración inválida:\n- " + "\n- ".join(errors))
