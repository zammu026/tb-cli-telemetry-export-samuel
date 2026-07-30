# TESTING

## Instalar dependencias de desarrollo

```bash
pip install -r requirements.txt -r requirements-dev.txt
```

## Ejecutar tests unit/integración (sin ThingsBoard real)

```bash
pytest -q
```

## Ejecutar E2E (requiere ThingsBoard real)

Variables:
- `TB_BASE_URL`
- `TB_USERNAME`
- `TB_PASSWORD`
- `TB_DEVICE_NAME`

Ejemplo:

```bash
TB_BASE_URL="https://tb.example.com" \
TB_USERNAME="customer@example.com" \
TB_PASSWORD="secret" \
TB_DEVICE_NAME="SENSOR_001" \
pytest -m e2e -q
```
