import argparse
from src.utils.config_loader import load_config, apply_overrides
from src.utils.logging_setup import setup_logging
from src.workflows.export_telemetry import run_export_telemetry

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="tb-telemetry-exporter")
    sub = p.add_subparsers(dest="cmd", required=True)

    exp = sub.add_parser("export-telemetry", help="Exporta telemetría histórica")
    exp.add_argument("--config", required=True, help="Ruta a config YAML (local)")
    exp.add_argument("--start", required=True, help="Inicio (ISO 8601)")
    exp.add_argument("--end", required=True, help="Fin (ISO 8601)")
    exp.add_argument("--format", default=None, help="csv_long|csv_wide|json|xlsx (override)")
    exp.add_argument("--output-dir", default=None, help="Directorio de salida (override)")
    exp.add_argument("--devices-file", default=None, help="Fichero con nombres de dispositivos (override)")
    exp.add_argument("--keys", default=None, help="Lista de keys separadas por coma (override)")
    return p

def main():
    parser = build_parser()
    args = parser.parse_args()

    cfg = load_config(args.config)
    cfg = apply_overrides(cfg, args)

    setup_logging(cfg)
    if args.cmd == "export-telemetry":
        run_export_telemetry(cfg, args.start, args.end)

if __name__ == "__main__":
    main()
