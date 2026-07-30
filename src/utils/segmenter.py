from __future__ import annotations
from typing import Any, Dict
from src.utils.time_utils import parse_duration_to_seconds

def calc_segment_seconds(cfg: Dict[str, Any]) -> int:
    tel = cfg.get("telemetry", {})
    strat = tel.get("segment_strategy", "auto")
    if strat == "fixed":
        return parse_duration_to_seconds(str(tel.get("segment_fixed", "1d")))

    expected = int(tel.get("expected_sampling_seconds", 60))
    max_points = int(tel.get("max_points_per_request", 5000))
    safety = float(tel.get("safety_factor", 0.9))
    seg = int(max_points * expected * safety)
    return max(seg, 300)
