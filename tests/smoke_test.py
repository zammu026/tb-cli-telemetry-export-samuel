import os
import pytest

from src.utils.validation import validate_config
from src.workflows.export_telemetry import run_export_telemetry

pytestmark = pytest.mark.e2e

def _env_cfg(tmp_path):
    base_url = os.environ.get("TB_BASE_URL")
    username = os.environ.get("TB_USERNAME")
    password = os.environ.get("TB_PASSWORD")
    device = os.environ.get("TB_DEVICE_NAME")
    if not all([base_url, username, password, device]):
        pytest.skip("E2E requiere TB_BASE_URL, TB_USERNAME, TB_PASSWORD, TB_DEVICE_NAME")

    cfg = {
        "thingsboard": {"base_url": base_url, "username": username, "password": password, "timeout_seconds": 30, "verify_tls": True},
        "devices": {"names": [device], "names_file": None, "allow_ids": False},
        "export": {"output_dir": str(tmp_path), "format": "csv_long", "timezone": "UTC", "filename_prefix": "export"},
        "telemetry": {
            "keys_mode": "auto",
            "keys_fixed": [],
            "segment_strategy": "fixed",
            "segment_fixed": "10m",
            "expected_sampling_seconds": 60,
            "max_points_per_request": 5000,
            "safety_factor": 0.9,
            "aggregation": {"enabled": False},
        },
        "logging": {"level": "INFO", "file": None},
    }
    validate_config(cfg)
    return cfg

def test_e2e_export(tmp_path):
    cfg = _env_cfg(tmp_path)
    run_export_telemetry(cfg, "2026-01-01T00:00:00Z", "2026-01-01T00:10:00Z")
    assert list(tmp_path.glob("*.csv"))
