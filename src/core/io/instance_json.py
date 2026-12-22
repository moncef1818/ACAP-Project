import json
from math import isfinite
from pathlib import Path
from typing import Any

from ..models.customer import Customer
from ..models.depot import Depot
from ..models.delivery_instance import DeliveryInstance
from ..models.road_edge import RoadEdge
from ..models.time_window import TimeWindow
from ..models.vehicle import Vehicle


def _mapping(value: Any, name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be a JSON object.")
    return value


def _list(value: Any, name: str) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError(f"{name} must be a JSON array.")
    return value


def _integer(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer.")
    return value


def _number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number.")
    result = float(value)
    if not isfinite(result):
        raise ValueError(f"{name} must be finite.")
    return result


def instance_to_dict(
    instance: DeliveryInstance,
    seed: int | None = None,
) -> dict[str, Any]:
    data = {
        "schema_version": 1,
        "depot": {
            "id": instance.depot.id,
            "x": instance.depot.x,
            "y": instance.depot.y,
        },
        "customers": [
            {
                "id": customer.id,
                "x": customer.x,
                "y": customer.y,
                "address": customer.address,
                "time_window": [
                    customer.time_window.open,
                    customer.time_window.close,
                ],
                "weight": customer.weight,
                "value": customer.value,
            }
            for customer in instance.customers
        ],
        "vehicles": [
            {
                "id": vehicle.id,
                "capacity": vehicle.capacity,
                "maximum_working_hours": vehicle.maximum_working_hours,
            }
            for vehicle in instance.vehicles
        ],
        "road_edges": [
            {
                "from": edge.from_id,
                "to": edge.to,
                "mean_travel_time": edge.mean_travel_time,
                "standard_deviation": edge.standard_deviation,
            }
            for edge in instance.road_edges
        ],
    }

    if seed is not None:
        data["seed"] = _integer(seed, "seed")

    return data


def dict_to_instance(data: dict[str, Any]) -> DeliveryInstance:
    data = _mapping(data, "instance")

    depot_data = _mapping(data.get("depot"), "depot")
    depot = Depot(
        id=_integer(depot_data.get("id"), "depot.id"),
        x=_number(depot_data.get("x"), "depot.x"),
        y=_number(depot_data.get("y"), "depot.y"),
    )

    customers = []
    for index, item in enumerate(_list(data.get("customers"), "customers")):
        item = _mapping(item, f"customers[{index}]")
        window = _list(item.get("time_window"), f"customers[{index}].time_window")
        if len(window) != 2:
            raise ValueError(
                f"customers[{index}].time_window must contain [open, close]."
            )

        customers.append(
            Customer(
                id=_integer(item.get("id"), f"customers[{index}].id"),
                x=_number(item.get("x"), f"customers[{index}].x"),
                y=_number(item.get("y"), f"customers[{index}].y"),
                address=item.get("address"),
                time_window=TimeWindow(
                    open=_integer(window[0], f"customers[{index}].time_window[0]"),
                    close=_integer(window[1], f"customers[{index}].time_window[1]"),
                ),
                weight=_number(item.get("weight"), f"customers[{index}].weight"),
                value=_integer(item.get("value"), f"customers[{index}].value"),
            )
        )

    vehicles = []
    for index, item in enumerate(_list(data.get("vehicles"), "vehicles")):
        item = _mapping(item, f"vehicles[{index}]")
        vehicles.append(
            Vehicle(
                id=_integer(item.get("id"), f"vehicles[{index}].id"),
                capacity=_number(item.get("capacity"), f"vehicles[{index}].capacity"),
                maximum_working_hours=_number(
                    item.get("maximum_working_hours"),
                    f"vehicles[{index}].maximum_working_hours",
                ),
            )
        )

    road_edges = []
    for index, item in enumerate(_list(data.get("road_edges"), "road_edges")):
        item = _mapping(item, f"road_edges[{index}]")
        road_edges.append(
            RoadEdge(
                from_id=_integer(item.get("from"), f"road_edges[{index}].from"),
                to=_integer(item.get("to"), f"road_edges[{index}].to"),
                mean_travel_time=_number(
                    item.get("mean_travel_time"),
                    f"road_edges[{index}].mean_travel_time",
                ),
                standard_deviation=_number(
                    item.get("standard_deviation"),
                    f"road_edges[{index}].standard_deviation",
                ),
            )
        )

    return DeliveryInstance(
        customers=customers,
        depot=depot,
        vehicles=vehicles,
        road_edges=road_edges,
    )


def save_instance(
    instance: DeliveryInstance,
    path: str | Path,
    seed: int | None = None,
) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            instance_to_dict(instance, seed),
            file,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        file.write("\n")


def load_instance(path: str | Path) -> DeliveryInstance:
    def reject_constant(value: str) -> None:
        raise ValueError(f"Invalid JSON numeric constant: {value}")

    with Path(path).open("r", encoding="utf-8") as file:
        data = json.load(file, parse_constant=reject_constant)

    return dict_to_instance(data)