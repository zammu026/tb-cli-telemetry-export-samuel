from src.utils.segmenter import calc_segment_seconds

def test_segment_fixed(base_cfg):
    base_cfg["telemetry"]["segment_strategy"] = "fixed"
    base_cfg["telemetry"]["segment_fixed"] = "1d"
    assert calc_segment_seconds(base_cfg) == 86400

def test_segment_auto_minimum(base_cfg):
    base_cfg["telemetry"]["segment_strategy"] = "auto"
    base_cfg["telemetry"]["expected_sampling_seconds"] = 60
    base_cfg["telemetry"]["max_points_per_request"] = 1
    base_cfg["telemetry"]["safety_factor"] = 0.1
    assert calc_segment_seconds(base_cfg) == 300

def test_segment_auto_formula(base_cfg):
    base_cfg["telemetry"]["segment_strategy"] = "auto"
    base_cfg["telemetry"]["expected_sampling_seconds"] = 60
    base_cfg["telemetry"]["max_points_per_request"] = 5000
    base_cfg["telemetry"]["safety_factor"] = 0.9
    assert calc_segment_seconds(base_cfg) == 270000
