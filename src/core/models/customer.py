from math import isfinite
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

    def __post_init__(self):
        if self.id <= 0:
            raise ValueError("Customer ID must be positive.")

        if not isfinite(self.x) or not isfinite(self.y):
            raise ValueError("Coordinates must be finite.")

        if not self.address.strip():
            raise ValueError("Address cannot be empty.")

        if not isinstance(self.time_window, TimeWindow):
            raise TypeError("Invalid time window.")

        if not isfinite(self.weight) or self.weight < 0:
            raise ValueError("Weight must be non-negative.")

        if self.value < 0:
            raise ValueError("Priority cannot be negative.")
