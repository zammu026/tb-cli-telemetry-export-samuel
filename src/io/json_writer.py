import json
import os
from typing import Iterable, Dict, Any

class JSONLWriter:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self._fh = open(path, "w", encoding="utf-8")

    def write_rows(self, device: str, key: str, points: Iterable[Dict[str, Any]]):
        for p in points:
            obj = {"device": device, "timestamp_ms": p["ts"], "key": key, "value": p.get("value")}
            self._fh.write(json.dumps(obj, ensure_ascii=False) + "\n")

    def close(self):
        self._fh.close()
