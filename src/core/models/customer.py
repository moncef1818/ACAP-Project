from dataclasses import dataclass
from .time_window import TimeWindow


@dataclass
class Customer:
    id: int
    x: float
    y: float
    address: str
    time_window: TimeWindow
    weight: float
    value: int
