from dataclasses import dataclass

@dataclass
class RoadEdge:
    from_id: int
    to: int
    mean_travel_time: float
    standard_deviation: float
