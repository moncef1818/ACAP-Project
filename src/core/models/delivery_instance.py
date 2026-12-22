
from dataclasses import dataclass

from .customer import Customer
from .depot import Depot
from .vehicle import Vehicle
from .road_edge import RoadEdge


@dataclass
class DeliveryInstance:
    customers: list[Customer]
    depot: Depot
    vehicles: list[Vehicle]
    road_edges: list[RoadEdge]

    def __post_init__(self):
        if not self.customers:
            raise ValueError("Instance must have at least one customer.")

        if not self.vehicles:
            raise ValueError("Instance must have at least one vehicle.")

        customer_ids = [customer.id for customer in self.customers]
        vehicle_ids = [vehicle.id for vehicle in self.vehicles]

        if len(customer_ids) != len(set(customer_ids)):
            raise ValueError("Duplicate customer IDs.")

        if len(vehicle_ids) != len(set(vehicle_ids)):
            raise ValueError("Duplicate vehicle IDs.")

        if self.depot.id in customer_ids:
            raise ValueError("Depot ID conflicts with a customer ID.")

        location_ids = set(customer_ids)
        location_ids.add(self.depot.id)

        seen_edges = set()

        for edge in self.road_edges:
            if edge.from_id not in location_ids:
                raise ValueError("Road starts from an unknown location.")

            if edge.to not in location_ids:
                raise ValueError("Road ends at an unknown location.")

            edge_pair = (min(edge.from_id, edge.to), max(edge.from_id, edge.to))

            if edge_pair in seen_edges:
                raise ValueError("Duplicate road edge.")

            seen_edges.add(edge_pair)
