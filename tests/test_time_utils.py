import pytest
from src.utils.time_utils import parse_duration_to_seconds, parse_iso8601_to_ts_ms

def test_parse_duration():
    assert parse_duration_to_seconds("5m") == 300
    assert parse_duration_to_seconds("12h") == 43200
    assert parse_duration_to_seconds("1d") == 86400

def test_parse_duration_invalid():
    with pytest.raises(ValueError):
        parse_duration_to_seconds("7w")

def test_parse_iso8601_z():
    ts = parse_iso8601_to_ts_ms("2026-01-01T00:00:00Z")
    assert isinstance(ts, int)

def test_parse_iso8601_offset():
    ts = parse_iso8601_to_ts_ms("2026-01-01T01:00:00+01:00")
    assert isinstance(ts, int)
