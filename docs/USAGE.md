# USAGE

## Comando principal

```bash
python -m src.main export-telemetry --config config/config.local.yml --start 2026-01-01T00:00:00Z --end 2026-01-02T00:00:00Z
```

Opciones:
- `--format`: `csv_long | csv_wide | json | xlsx`
- `--output-dir`: ruta de salida (sobrescribe YAML)
- `--devices-file`: fichero con dispositivos (sobrescribe YAML)
- `--keys`: lista de keys separadas por coma (sobrescribe auto/fixed)

## Notas de formato
- `csv_long`: filas `device,timestamp,key,value`
- `csv_wide`: columnas por key (puede requerir más memoria)
- `json`: `jsonl` (una fila por línea)
- `xlsx`: genera un XLSX por dispositivo (a partir del CSV long)
