# CONFIGURATION GUIDE

Este documento describe en detalle cómo configurar **ThingsBoard Telemetry Exporter** mediante archivos YAML.

Toda la configuración de la herramienta es **externa al código** y está pensada para ser fácilmente editable por usuarios técnicos y no técnicos.

---

## Archivos de configuración

### `config/config.example.yml`

- Plantilla completa de configuración.
- **No contiene credenciales reales**.
- Debe versionarse en GitHub.

### `config/config.local.yml`

- Configuración real del entorno o cliente.
- Contiene credenciales y parámetros específicos.
- **NO debe versionarse** (`.gitignore`).

---

## Sección `thingsboard`

Configuración de acceso a la instancia de ThingsBoard.

```yaml
thingsboard:
  base_url: "https://tb.example.com"
  username: "customer@example.com"
  password: "SECRET"
  timeout_seconds: 60
  verify_tls: true
```

### Campos

| Campo | Descripción |
|------|-------------|
| `base_url` | URL base de ThingsBoard (sin `/api`) |
| `username` | Usuario de acceso (preferiblemente CUSTOMER_USER) |
| `password` | Contraseña del usuario |
| `timeout_seconds` | Timeout HTTP por petición |
| `verify_tls` | Verificación TLS (usar `false` solo en entornos de prueba) |

---

## Sección `devices`

Define qué dispositivos se van a procesar.

```yaml
devices:
  names:
    - "SENSOR_001"
    - "SENSOR_002"
  names_file: "samples/device_names.txt"
  allow_ids: false
```

### Campos

| Campo | Descripción |
|------|-------------|
| `names` | Lista explícita de nombres de dispositivos |
| `names_file` | Fichero con un nombre de dispositivo por línea |
| `allow_ids` | Permite usar IDs internos (no recomendado) |

> Si se definen `names` y `names_file`, se combinan (sin duplicados).

---

## Sección `export`

Controla el formato y destino de los resultados.

```yaml
export:
  output_dir: "outputs"
  format: "csv_long"
  timezone: "UTC"
  filename_prefix: "export"
  include_device_metadata: true
```

### Campos

| Campo | Descripción |
|------|-------------|
| `output_dir` | Directorio donde se guardan los resultados |
| `format` | `csv_long`, `csv_wide`, `json`, `xlsx` |
| `timezone` | Zona horaria para interpretación |
| `filename_prefix` | Prefijo de los ficheros generados |
| `include_device_metadata` | Incluye metadatos del dispositivo (cuando aplica) |

---

## Sección `telemetry`

Configura cómo se descargan las series temporales.

```yaml
telemetry:
  keys_mode: "auto"
  keys_fixed: []
  one_request_per_key: true

  segment_strategy: "auto"
  segment_fixed: "1d"

  expected_sampling_seconds: 60
  max_points_per_request: 5000
  safety_factor: 0.9
```

### Descubrimiento de variables

| Campo | Descripción |
|------|-------------|
| `keys_mode` | `auto` (descubre keys) o `fixed` |
| `keys_fixed` | Lista de keys si `fixed` |
| `one_request_per_key` | Descarga una key por petición |

### Segmentación temporal

| Campo | Descripción |
|------|-------------|
| `segment_strategy` | `auto` o `fixed` |
| `segment_fixed` | Duración fija (`1d`, `12h`, `5m`) |
| `expected_sampling_seconds` | Frecuencia esperada (segundos) |
| `max_points_per_request` | Límite seguro de puntos por petición |
| `safety_factor` | Margen de seguridad (0–1) |

> La segmentación automática evita superar límites de la API de ThingsBoard.

---

## Agregación (opcional)

```yaml
telemetry:
  aggregation:
    enabled: false
    interval: "5m"
    method: "AVG"
```

### Notas

- Solo se usa si la API de ThingsBoard soporta agregación.
- En caso contrario, la herramienta puede re-muestrear localmente.
- Métodos típicos: `AVG`, `MIN`, `MAX`, `SUM`, `COUNT`.

---

## Sección `logging`

Control del sistema de logs.

```yaml
logging:
  level: "INFO"
  file: "outputs/export.log"
```

### Campos

| Campo | Descripción |
|------|-------------|
| `level` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `file` | Ruta del fichero de log |

---

## Buenas prácticas

- Usar **CUSTOMER_USER** siempre que sea posible.
- Asignar correctamente dispositivos al customer en ThingsBoard.
- Mantener `max_points_per_request` conservador.
- Preferir `csv_long` para grandes volúmenes.
- No versionar nunca `config.local.yml`.

---

## Validación mínima

Antes de entregar o usar la herramienta:

- Autenticación correcta.
- Resolución de al menos un dispositivo.
- Descarga de un rango corto (10–15 min).
- Verificación de logs y outputs.

---

Fin del documento.
