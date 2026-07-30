import os
import glob
import responses

from src.workflows.export_telemetry import run_export_telemetry

@responses.activate
def test_workflow_happy_path(base_cfg, tmp_path):
    base_cfg["export"]["output_dir"] = str(tmp_path)
    base_cfg["devices"]["names"] = ["SENSOR_001"]
    base_cfg["telemetry"]["keys_mode"] = "auto"
    base_cfg["telemetry"]["segment_strategy"] = "fixed"
    base_cfg["telemetry"]["segment_fixed"] = "5m"
    base_cfg["telemetry"]["max_points_per_request"] = 3

    responses.add(
        responses.POST,
        "https://tb.example.com/api/auth/login",
        json={"token": "T"},
        status=200,
    )
    responses.add(
        responses.GET,
        "https://tb.example.com/api/auth/user",
        json={"authority": "CUSTOMER_USER", "customerId": {"entityType": "CUSTOMER", "id": "C1"}},
        status=200,
    )
    responses.add(
        responses.GET,
        "https://tb.example.com/api/customer/C1/devices",
        json={"data": [{"id": {"id": "D1"}, "name": "SENSOR_001", "type": "default"}], "hasNext": False},
        status=200,
    )
    responses.add(
        responses.GET,
        "https://tb.example.com/api/plugins/telemetry/DEVICE/D1/keys/timeseries",
        json=["k1", "k2"],
        status=200,
    )
    responses.add(
        responses.GET,
        "https://tb.example.com/api/plugins/telemetry/DEVICE/D1/values/timeseries",
        json={"k1": [{"ts": 1, "value": 10}, {"ts": 2, "value": 11}]},
        status=200,
    )
    responses.add(
        responses.GET,
        "https://tb.example.com/api/plugins/telemetry/DEVICE/D1/values/timeseries",
        json={"k2": [{"ts": 1, "value": 20}]},
        status=200,
    )

    run_export_telemetry(base_cfg, "2026-01-01T00:00:00Z", "2026-01-01T00:05:00Z")

    files = glob.glob(os.path.join(str(tmp_path), "*.csv"))
    assert files
    txt = open(files[0], "r", encoding="utf-8").read()
    assert "device,timestamp_ms,key,value" in txt
