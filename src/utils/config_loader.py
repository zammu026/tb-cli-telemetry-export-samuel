import yaml
from typing import Any, Dict
from copy import deepcopy

def load_config(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    return cfg

def apply_overrides(cfg: Dict[str, Any], args) -> Dict[str, Any]:
    c = deepcopy(cfg)
    if getattr(args, "format", None):
        c.setdefault("export", {})["format"] = args.format
    if getattr(args, "output_dir", None):
        c.setdefault("export", {})["output_dir"] = args.output_dir
    if getattr(args, "devices_file", None):
        c.setdefault("devices", {})["names_file"] = args.devices_file
    if getattr(args, "keys", None):
        keys = [k.strip() for k in args.keys.split(",") if k.strip()]
        c.setdefault("telemetry", {})["keys_mode"] = "fixed"
        c["telemetry"]["keys_fixed"] = keys
    return c
