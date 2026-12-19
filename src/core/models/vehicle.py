from dataclasses import dataclass
from math import isfinite


@dataclass
class Vehicle:
    id: int
    capacity: float
    maximum_working_hours: float

    def __post_init__(self):
        if self.id <= 0:
            raise ValueError("Vehicle ID must be positive.")

        if not isfinite(self.capacity) or self.capacity <= 0:
            raise ValueError("Capacity must be positive.")

        if not isfinite(self.maximum_working_hours) or self.maximum_working_hours <= 0:
            raise ValueError("Working hours must be positive.")
