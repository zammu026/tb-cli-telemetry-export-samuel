# ThingsBoard Telemetry Exporter

CLI corporativa para exportar telemetría histórica desde **ThingsBoard Community Edition**, diseñada para uso bajo demanda desde ordenador personal y con **mínimos privilegios de acceso** (prioriza *customer users*).

---

## Descripción corporativa oficial

**ThingsBoard Telemetry Exporter** es una herramienta de línea de comandos desarrollada por la empresa para facilitar a clientes y equipos internos la **consulta, descarga y reutilización de datos IoT** almacenados en ThingsBoard Community Edition.

La herramienta está orientada a **escenarios reales de cliente**, donde se requiere:
- acceso puntual a históricos,
- ejecución local (Windows o Linux),
- configuración sencilla mediante archivos YAML,
- y cumplimiento del principio de **mínimos privilegios**, evitando el uso de usuarios *tenant* siempre que sea posible.

No es un servicio ni un sistema de ingesta continua. Es una utilidad técnica fiable, portable y mantenible para **exportación bajo demanda de telemetría IoT**.

---

## Características principales

- Exportación de telemetría histórica por **dispositivo (nombre)** y rango temporal.
- Descubrimiento automático de variables (keys) de telemetría.
- Descarga segmentada para evitar límites de la API de ThingsBoard.
- Progreso en consola estable y legible (dispositivos → variables → segmentos).
- Soporte de formatos:
  - CSV (`long` y `wide`)
  - JSON (JSONL)
  - XLSX
- Compatible con **Windows y Linux**.
- Configuración 100 % externalizada en YAML.
- Código modular, documentado y fácil de extender (CLI → futura GUI ligera).

---

## Modelo de seguridad y privilegios

Esta herramienta está diseñada para **no requerir usuario Tenant siempre que no sea necesario**.

### Comportamiento por tipo de usuario

- **CUSTOMER_USER (recomendado)**
  - Resolución de dispositivos mediante:
    ```
    GET /api/customer/{customerId}/devices
    ```
  - Descarga de telemetría solo de dispositivos asignados a su *Customer*.
  - Cumple el principio de mínimos privilegios.

- **TENANT_ADMIN / SYS_ADMIN**
  - Se utiliza únicamente si el usuario autenticado no es customer user.
  - Mantiene compatibilidad con instalaciones existentes.

> ⚠️ Para usar CUSTOMER_USER, los dispositivos deben estar correctamente asignados al customer en ThingsBoard.

---

## Casos de uso típicos

- Entrega de datos históricos a clientes finales.
- Análisis puntual en CSV o Excel.
- Auditorías técnicas.
- Exportación para procesos ETL externos.
- Soporte técnico e ingeniería.

---

## Instalación

### Requisitos
- Python ≥ 3.9
- Acceso a ThingsBoard Community Edition
- Credenciales válidas (preferiblemente CUSTOMER_USER)

### Linux

```bash
bash scripts/setup_venv_linux.sh
bash scripts/run_linux.sh export-telemetry \
  --config config/config.local.yml \
  --start 2026-01-01T00:00:00Z \
  --end 2026-01-02T00:00:00Z
```

### Windows

```bat
scripts\setup_venv_windows.bat
scripts\run_windows.bat export-telemetry ^
  --config config\config.local.yml ^
  --start 2026-01-01T00:00:00Z ^
  --end 2026-01-02T00:00:00Z
```

## Uso (CLI)

```bash
python -m src.main export-telemetry \
  --config config/config.local.yml \
  --start 2026-01-01T00:00:00Z \
  --end 2026-01-07T00:00:00Z \
  --format csv_long \
  --output-dir outputs
```

### Parametros principales

| Parámetro        | Descripción                             |
| ---------------- | --------------------------------------- |
| `--start`        | Inicio del rango (ISO 8601)             |
| `--end`          | Fin del rango (ISO 8601)                |
| `--format`       | `csv_long`, `csv_wide`, `json`, `xlsx`  |
| `--output-dir`   | Directorio de salida                    |
| `--devices-file` | Lista de dispositivos (override YAML)   |
| `--keys`         | Lista fija de variables (override auto) |


### Formatos de salida

#### CSV long (por defecto)

```vbnet
device,timestamp_ms,key,value
```

- Escalable
- Streaming
- Recomendado para grandes volúmenes

#### CSV wide

- Una columna por variable.
- Puede requerir más memoria.

#### JSON

- Formato JSONL (una línea por punto).
- Adecuado para pipelines de datos.

#### XLSX

- Un fichero por dispositivo.
- Orientado a análisis humano (Excel).

### Configuración

Toda la configuración reside en YAML:

- `config/config.example.yml` -> plantilla sin secretos
- `config/config.local.yml` → valores reales (NO versionar)

Aspectos configurables:

- URL y credenciales de ThingsBoard
- Dispositivos por nombre o fichero
- Segmentación temporal
- Límites de la API
- Formato de salida
- Directorio de resultados
- Logging

Ver `docs/CONFIG.md`.

## Limitaciones conocidas

No es un servicio ni una herramienta de ejecución continua.

Grandes volúmenes implican tiempos de ejecución largos.

CSV wide y XLSX pueden consumir más memoria.

No incluye autenticación multiusuario ni control de concurrencia.

Si se requieren estas capacidades, debe diseñarse una **solución compleja** (servicio, jobs, colas, etc.).

## Roadmap (alto nivel)

- GUI ligera (Tk / PySide / web local).
- Exportación incremental.
- Metadatos DCAT / CKAN.
- Plugins de post-procesado.

## Licencia

MIT License.
Ver archivo `LICENSE`.

## Soporte y contribuciones

Uso interno y externo permitido.
Issues y pull requests bienvenidos siguiendo las plantillas del repositorio.
