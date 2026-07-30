import pytest
from src.utils.validation import validate_config, ConfigError

def test_validate_ok(base_cfg):
    validate_config(base_cfg)

def test_validate_missing_tb_base_url(base_cfg):
    base_cfg["thingsboard"]["base_url"] = ""
    with pytest.raises(ConfigError):
        validate_config(base_cfg)

def test_validate_bad_safety(base_cfg):
    base_cfg["telemetry"]["safety_factor"] = 1.5
    with pytest.raises(ConfigError):
        validate_config(base_cfg)

def test_validate_bad_format(base_cfg):
    base_cfg["export"]["format"] = "parquet"
    with pytest.raises(ConfigError):
        validate_config(base_cfg)
