from datetime import datetime, timezone
from dateutil import parser

def parse_iso8601_to_ts_ms(s: str) -> int:
    dt = parser.isoparse(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)

def ms_to_iso8601(ts_ms: int) -> str:
    dt = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc)
    return dt.isoformat().replace("+00:00", "Z")

def parse_duration_to_seconds(s: str) -> int:
    # soporta 1m, 5m, 12h, 1d
    s = s.strip().lower()
    if s.endswith("ms"):
        return max(1, int(float(s[:-2]) / 1000.0))
    unit = s[-1]
    val = float(s[:-1])
    if unit == "s":
        return int(val)
    if unit == "m":
        return int(val * 60)
    if unit == "h":
        return int(val * 3600)
    if unit == "d":
        return int(val * 86400)
    raise ValueError(f"Duración no soportada: {s}")
