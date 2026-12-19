
from dataclasses import dataclass
from math import isfinite


@dataclass
class RoadEdge:
    from_id: int
    to: int
    mean_travel_time: float
    standard_deviation: float

    def __post_init__(self):
        if self.from_id < 0 or self.to < 0:
            raise ValueError("Location IDs cannot be negative.")

        if self.from_id == self.to:
            raise ValueError("A road cannot connect a location to itself.")

        if not isfinite(self.mean_travel_time) or self.mean_travel_time < 0:
            raise ValueError("Travel time must be non-negative.")

        if not isfinite(self.standard_deviation) or self.standard_deviation < 0:
            raise ValueError("Standard deviation must be non-negative.")
