import pytest

@pytest.fixture
def base_cfg(tmp_path):
    return {
        "thingsboard": {
            "base_url": "https://tb.example.com",
            "username": "u",
            "password": "p",
            "timeout_seconds": 10,
            "verify_tls": True,
        },
        "devices": {"names": ["SENSOR_001"], "names_file": None, "allow_ids": False},
        "export": {"output_dir": str(tmp_path), "format": "csv_long", "timezone": "UTC", "filename_prefix": "export"},
        "telemetry": {
            "keys_mode": "fixed",
            "keys_fixed": ["k1"],
            "segment_strategy": "fixed",
            "segment_fixed": "5m",
            "expected_sampling_seconds": 60,
            "max_points_per_request": 3,
            "safety_factor": 0.9,
            "aggregation": {"enabled": False},
        },
        "logging": {"level": "INFO", "file": None},
    }
