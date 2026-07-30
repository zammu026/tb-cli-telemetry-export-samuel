import json
import pandas as pd
from src.io.csv_writer import CSVLongWriter, write_csv_wide_from_long
from src.io.json_writer import JSONLWriter
from src.io.xlsx_writer import write_xlsx_from_long

def test_csv_long_writer(tmp_path):
    p = tmp_path / "a.csv"
    w = CSVLongWriter(str(p))
    w.write_rows("D1", "k1", [{"ts": 1, "value": 10}, {"ts": 2, "value": "x"}])
    w.close()
    lines = p.read_text(encoding="utf-8").strip().splitlines()
    assert lines[0] == "device,timestamp_ms,key,value"
    assert len(lines) == 3

def test_jsonl_writer(tmp_path):
    p = tmp_path / "a.jsonl"
    w = JSONLWriter(str(p))
    w.write_rows("D1", "k1", [{"ts": 1, "value": 10}])
    w.close()
    obj = json.loads(p.read_text(encoding="utf-8").strip())
    assert obj["device"] == "D1"
    assert obj["key"] == "k1"

def test_csv_wide_from_long(tmp_path):
    longp = tmp_path / "l.csv"
    w = CSVLongWriter(str(longp))
    w.write_rows("D1", "k1", [{"ts": 1, "value": 10}])
    w.write_rows("D1", "k2", [{"ts": 1, "value": 20}])
    w.close()
    widep = tmp_path / "w.csv"
    write_csv_wide_from_long(str(longp), str(widep))
    df = pd.read_csv(widep)
    assert "k1" in df.columns and "k2" in df.columns
    assert int(df.loc[0, "k1"]) == 10

def test_xlsx_from_long(tmp_path):
    longp = tmp_path / "l.csv"
    w = CSVLongWriter(str(longp))
    w.write_rows("D1", "k1", [{"ts": 1, "value": 10}])
    w.close()
    xlsx = tmp_path / "out.xlsx"
    write_xlsx_from_long(str(longp), str(xlsx))
    assert xlsx.exists()
