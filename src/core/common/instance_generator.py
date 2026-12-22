import random
import string
from math import ceil, hypot, isfinite
from typing import Iterable

from ..models.customer import Customer
from ..models.depot import Depot
from ..models.delivery_instance import DeliveryInstance
from ..models.road_edge import RoadEdge
from ..models.time_window import TimeWindow
from ..models.vehicle import Vehicle


def generate_instance(
    customer_count: int,
    seed: int,
    *,
    coordinate_limit: float = 512.0,
    vehicle_count: int | None = None,
) -> DeliveryInstance:
    if isinstance(customer_count, bool) or not isinstance(customer_count, int):
        raise TypeError("customer_count must be an integer.")
    if customer_count < 1:
        raise ValueError("customer_count must be positive.")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an integer.")
    if not isfinite(coordinate_limit) or coordinate_limit <= 0:
        raise ValueError("coordinate_limit must be positive and finite.")

    rng = random.Random(seed)
    depot = Depot(
        id=0,
        x=rng.uniform(0.0, coordinate_limit),
        y=rng.uniform(0.0, coordinate_limit),
    )

    customers = []
    for customer_id in range(1, customer_count + 1):
        opening = rng.randint(0, 1080)
        duration = rng.randint(60, 360)
        customers.append(
            Customer(
                id=customer_id,
                x=rng.uniform(0.0, coordinate_limit),
                y=rng.uniform(0.0, coordinate_limit),
                address=f"{customer_id} Example Street",
                time_window=TimeWindow(opening, opening + duration),
                weight=round(rng.uniform(1.0, 20.0), 2),
                value=rng.randint(1, 100),
            )
        )

    if vehicle_count is None:
        vehicle_count = max(1, ceil(customer_count / 10))
    if isinstance(vehicle_count, bool) or not isinstance(vehicle_count, int):
        raise TypeError("vehicle_count must be an integer.")
    if vehicle_count < 1:
        raise ValueError("vehicle_count must be positive.")

    vehicles = [
        Vehicle(
            id=vehicle_id,
            capacity=round(rng.uniform(50.0, 100.0), 2),
            maximum_working_hours=float(rng.randint(6, 10)),
        )
        for vehicle_id in range(1, vehicle_count + 1)
    ]

    locations = [(depot.id, depot.x, depot.y)] + [
        (customer.id, customer.x, customer.y) for customer in customers
    ]
    location_count = len(locations)
    edge_pairs: set[tuple[int, int]] = set()

    # A cycle connects every location; extra random edges keep the graph sparse.
    for index, (from_id, _, _) in enumerate(locations):
        to_id = locations[(index + 1) % location_count][0]
        edge_pairs.add((min(from_id, to_id), max(from_id, to_id)))

    maximum_edges = location_count * (location_count - 1) // 2
    extra_count = min(location_count, maximum_edges - len(edge_pairs))


    while extra_count > 0:
        first, second = rng.sample(locations, 2)
        pair = (min(first[0], second[0]), max(first[0], second[0]))
        if pair not in edge_pairs:
            edge_pairs.add(pair)
            extra_count -= 1

    coordinates = {node_id: (x, y) for node_id, x, y in locations}
    road_edges = []
    for from_id, to_id in sorted(edge_pairs):
        x1, y1 = coordinates[from_id]
        x2, y2 = coordinates[to_id]
        mean_time = hypot(x2 - x1, y2 - y1) * 2.0
        road_edges.append(
            RoadEdge(
                from_id=from_id,
                to=to_id,
                mean_travel_time=mean_time,
                standard_deviation=mean_time * 0.1,
            )
        )

    return DeliveryInstance(
        customers=customers,
        depot=depot,
        vehicles=vehicles,
        road_edges=road_edges,
    )


def generate_noisy_addresses(
    customers: Iterable[Customer],
    seed: int,
) -> list[dict[str, int | str]]:
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an integer.")

    rng = random.Random(seed)
    records = []

    for customer in customers:
        original = customer.address
        position = rng.randrange(len(original))
        operation = rng.randrange(3)

        if operation == 0:
            old_character = original[position]
            replacements = [
                character
                for character in string.ascii_letters + string.digits
                if character != old_character
            ]
            replacement = rng.choice(replacements)
            noisy = original[:position] + replacement + original[position + 1 :]
        elif operation == 1 and len(original) > 1:
            noisy = original[:position] + original[position + 1 :]
        else:
            inserted = rng.choice(string.ascii_letters)
            noisy = original[:position] + inserted + original[position:]

        records.append(
            {
                "customer_id": customer.id,
                "original_address": original,
                "noisy_address": noisy,
            }
        )

    return records