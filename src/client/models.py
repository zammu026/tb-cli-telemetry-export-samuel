from dataclasses import dataclass
from typing import Optional, Dict, Any, List

@dataclass
class Device:
    id: str
    name: str
    label: Optional[str] = None
    type: Optional[str] = None

@dataclass
class TelemetryPoint:
    ts: int
    value: Any
