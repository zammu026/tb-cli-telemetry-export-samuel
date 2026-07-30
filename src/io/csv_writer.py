import csv
import os
from typing import Iterable, Dict, Any, Optional

class CSVLongWriter:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self._fh = open(path, "w", newline="", encoding="utf-8")
        self._w = csv.writer(self._fh)
        self._w.writerow(["device", "timestamp_ms", "key", "value"])

    def write_rows(self, device: str, key: str, points: Iterable[Dict[str, Any]]):
        for p in points:
            self._w.writerow([device, p["ts"], key, p.get("value")])

    def close(self):
        self._fh.close()

def write_csv_wide_from_long(long_csv_path: str, wide_csv_path: str):
    # Conversión simple usando pandas (puede requerir memoria)
    import pandas as pd
    df = pd.read_csv(long_csv_path)
    wide = df.pivot_table(index=["device", "timestamp_ms"], columns="key", values="value", aggfunc="last").reset_index()
    wide.to_csv(wide_csv_path, index=False)
