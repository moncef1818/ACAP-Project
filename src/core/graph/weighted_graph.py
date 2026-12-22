from math import inf
from types import MappingProxyType
from typing import Iterable, Mapping

from ..models.delivery_instance import DeliveryInstance
from ..models.road_edge import RoadEdge


class WeightedGraph:
    """Undirected graph whose edge weights are mean travel times."""

    def __init__(self, node_ids: Iterable[int] = ()):
        self._adjacency: dict[int, dict[int, RoadEdge]] = {}
        for node_id in node_ids:
            self.add_node(node_id)

    def add_node(self, node_id: int) -> None:
        if isinstance(node_id, bool) or not isinstance(node_id, int):
            raise TypeError("Node IDs must be integers.")
        if node_id < 0:
            raise ValueError("Node IDs cannot be negative.")
        self._adjacency.setdefault(node_id, {})

    def add_edge(self, edge: RoadEdge) -> None:
        if not isinstance(edge, RoadEdge):
            raise TypeError("edge must be a RoadEdge.")

        self.add_node(edge.from_id)
        self.add_node(edge.to)

        if edge.to in self._adjacency[edge.from_id]:
            raise ValueError("Duplicate undirected edge.")

        self._adjacency[edge.from_id][edge.to] = RoadEdge(
            edge.from_id,
            edge.to,
            edge.mean_travel_time,
            edge.standard_deviation,
        )
        self._adjacency[edge.to][edge.from_id] = RoadEdge(
            edge.to,
            edge.from_id,
            edge.mean_travel_time,
            edge.standard_deviation,
        )

    @classmethod
    def from_delivery_instance(cls, instance: DeliveryInstance) -> "WeightedGraph":
        graph = cls([instance.depot.id, *(c.id for c in instance.customers)])
        for edge in instance.road_edges:
            graph.add_edge(edge)
        return graph

    @property
    def nodes(self) -> tuple[int, ...]:
        return tuple(sorted(self._adjacency))

    def neighbors(self, node_id: int) -> Mapping[int, RoadEdge]:
        try:
            return MappingProxyType(self._adjacency[node_id])
        except KeyError:
            raise KeyError(f"Unknown graph node: {node_id}") from None

    def edge_weight(self, from_id: int, to_id: int) -> float:
        try:
            return self._adjacency[from_id][to_id].mean_travel_time
        except KeyError:
            raise KeyError(f"No edge between {from_id} and {to_id}.") from None

    def edges(self) -> tuple[RoadEdge, ...]:
        return tuple(
            self._adjacency[node_id][neighbor_id]
            for node_id in sorted(self._adjacency)
            for neighbor_id in sorted(self._adjacency[node_id])
            if node_id < neighbor_id
        )

    def adjacency_matrix(
        self,
        node_order: Iterable[int] | None = None,
    ) -> tuple[tuple[int, ...], list[list[float]]]:
        nodes = tuple(self.nodes if node_order is None else node_order)

        if len(nodes) != len(set(nodes)):
            raise ValueError("node_order cannot contain duplicate IDs.")
        if any(node_id not in self._adjacency for node_id in nodes):
            raise ValueError("node_order contains an unknown node.")

        indexes = {node_id: index for index, node_id in enumerate(nodes)}
        matrix = [[inf for _ in nodes] for _ in nodes]

        for index in range(len(nodes)):
            matrix[index][index] = 0.0

        for from_id in nodes:
            for to_id, edge in self._adjacency[from_id].items():
                if to_id in indexes:
                    matrix[indexes[from_id]][indexes[to_id]] = edge.mean_travel_time

        return nodes, matrix