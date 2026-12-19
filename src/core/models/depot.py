from dataclasses import dataclass
from math import isfinite


@dataclass
class Depot:
    id: int
    x: float
    y: float

    def __post_init__(self):
        if self.id < 0:
            raise ValueError("Depot ID cannot be negative.")

        if not isfinite(self.x) or not isfinite(self.y):
            raise ValueError("Coordinates must be finite.")
