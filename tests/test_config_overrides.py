from src.utils.config_loader import apply_overrides

class Args:
    def __init__(self, **kw):
        self.__dict__.update(kw)

def test_overrides_output_dir(base_cfg):
    args = Args(format=None, output_dir="X", devices_file=None, keys=None)
    cfg = apply_overrides(base_cfg, args)
    assert cfg["export"]["output_dir"] == "X"

def test_overrides_format(base_cfg):
    args = Args(format="json", output_dir=None, devices_file=None, keys=None)
    cfg = apply_overrides(base_cfg, args)
    assert cfg["export"]["format"] == "json"

def test_overrides_devices_file(base_cfg):
    args = Args(format=None, output_dir=None, devices_file="devices.txt", keys=None)
    cfg = apply_overrides(base_cfg, args)
    assert cfg["devices"]["names_file"] == "devices.txt"

def test_overrides_keys(base_cfg):
    args = Args(format=None, output_dir=None, devices_file=None, keys="a,b, c")
    cfg = apply_overrides(base_cfg, args)
    assert cfg["telemetry"]["keys_mode"] == "fixed"
    assert cfg["telemetry"]["keys_fixed"] == ["a", "b", "c"]
