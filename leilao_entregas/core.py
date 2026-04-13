from __future__ import annotations

from dataclasses import dataclass, field
import heapq
import math
from typing import Iterable


INF = math.inf


@dataclass(frozen=True)
class Delivery:
    index: int
    start: int
    destination: str
    bonus: int


@dataclass(frozen=True)
class ScheduledDelivery:
    delivery: Delivery
    depart_at: int
    arrive_at: int
    return_at: int
    outbound_time: int
    inbound_time: int
    outbound_path: tuple[str, ...] = field(default_factory=tuple)
    inbound_path: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class Solution:
    algorithm: str
    scheduled: tuple[ScheduledDelivery, ...]
    profit: int
    return_time: int
    explored_states: int
    runtime_ms: float
    details: dict[str, float | int | str] = field(default_factory=dict)

    @property
    def delivery_sequence(self) -> tuple[Delivery, ...]:
        return tuple(item.delivery for item in self.scheduled)


class DeliveryGraph:
    def __init__(self, labels: Iterable[str], adjacency: dict[str, list[tuple[str, int]]]):
        self.labels = tuple(labels)
        self.adjacency = {node: tuple(edges) for node, edges in adjacency.items()}

    @classmethod
    def from_matrix(cls, labels: list[str], matrix: list[list[int]]) -> "DeliveryGraph":
        if len(labels) != len(matrix):
            raise ValueError("A quantidade de linhas da matriz nao bate com os rotulos.")

        adjacency: dict[str, list[tuple[str, int]]] = {label: [] for label in labels}
        for i, row in enumerate(matrix):
            if len(row) != len(labels):
                raise ValueError(f"Linha {i + 1} da matriz tem tamanho incorreto.")
            for j, weight in enumerate(row):
                if i == j:
                    continue
                if weight > 0:
                    adjacency[labels[i]].append((labels[j], weight))
        return cls(labels, adjacency)

    def shortest_paths(self, start: str) -> tuple[dict[str, float], dict[str, str | None]]:
        if start not in self.adjacency:
            raise ValueError(f"Destino desconhecido: {start}")

        dist = {node: INF for node in self.labels}
        prev: dict[str, str | None] = {node: None for node in self.labels}
        dist[start] = 0
        heap: list[tuple[float, str]] = [(0, start)]

        while heap:
            current_dist, node = heapq.heappop(heap)
            if current_dist != dist[node]:
                continue
            for neighbor, weight in self.adjacency[node]:
                new_dist = current_dist + weight
                if new_dist < dist[neighbor]:
                    dist[neighbor] = new_dist
                    prev[neighbor] = node
                    heapq.heappush(heap, (new_dist, neighbor))

        return dist, prev

    def shortest_path(self, start: str, end: str) -> tuple[str, ...]:
        dist, prev = self.shortest_paths(start)
        if dist[end] == INF:
            return tuple()

        path = [end]
        cursor = end
        while cursor != start:
            parent = prev[cursor]
            if parent is None:
                return tuple()
            path.append(parent)
            cursor = parent
        path.reverse()
        return tuple(path)


def ordered_deliveries(deliveries: Iterable[Delivery]) -> tuple[Delivery, ...]:
    return tuple(sorted(deliveries, key=lambda item: (item.start, item.index)))


def compute_trip_table(
    graph: DeliveryGraph,
    deliveries: Iterable[Delivery],
    origin: str = "A",
) -> dict[str, tuple[float, float, float]]:
    from_origin, _ = graph.shortest_paths(origin)
    destinations = {delivery.destination for delivery in deliveries}
    table: dict[str, tuple[float, float, float]] = {}

    for destination in destinations:
        if destination not in graph.labels:
            table[destination] = (INF, INF, INF)
            continue
        back_to_origin, _ = graph.shortest_paths(destination)
        outbound = from_origin.get(destination, INF)
        inbound = back_to_origin.get(origin, INF)
        total = outbound + inbound
        table[destination] = (outbound, inbound, total)

    return table


def build_schedule(
    graph: DeliveryGraph,
    deliveries: Iterable[Delivery],
    origin: str = "A",
) -> tuple[ScheduledDelivery, ...]:
    scheduled: list[ScheduledDelivery] = []
    current_time = 0
    trip_table = compute_trip_table(graph, deliveries, origin)

    for delivery in ordered_deliveries(deliveries):
        outbound, inbound, total = trip_table[delivery.destination]
        if current_time > delivery.start or total == INF:
            continue

        depart_at = delivery.start
        arrive_at = depart_at + int(outbound)
        return_at = depart_at + int(total)
        scheduled.append(
            ScheduledDelivery(
                delivery=delivery,
                depart_at=depart_at,
                arrive_at=arrive_at,
                return_at=return_at,
                outbound_time=int(outbound),
                inbound_time=int(inbound),
                outbound_path=graph.shortest_path(origin, delivery.destination),
                inbound_path=graph.shortest_path(delivery.destination, origin),
            )
        )
        current_time = return_at

    return tuple(scheduled)


def solution_from_deliveries(
    algorithm: str,
    graph: DeliveryGraph,
    selected: Iterable[Delivery],
    explored_states: int,
    runtime_ms: float,
    origin: str = "A",
    details: dict[str, float | int | str] | None = None,
) -> Solution:
    scheduled = build_schedule(graph, selected, origin)
    profit = sum(item.delivery.bonus for item in scheduled)
    return_time = scheduled[-1].return_at if scheduled else 0
    return Solution(
        algorithm=algorithm,
        scheduled=scheduled,
        profit=profit,
        return_time=return_time,
        explored_states=explored_states,
        runtime_ms=runtime_ms,
        details=details or {},
    )


def format_delivery(delivery: Delivery) -> str:
    return f"({delivery.start}, {delivery.destination}, {delivery.bonus})"


def format_sequence(deliveries: Iterable[Delivery]) -> str:
    items = [format_delivery(delivery) for delivery in deliveries]
    return " -> ".join(items) if items else "nenhuma entrega"


def describe_solution(solution: Solution) -> str:
    lines = [
        f"{solution.algorithm}",
        f"  Sequencia: {format_sequence(solution.delivery_sequence)}",
        f"  Lucro esperado: {solution.profit}",
        f"  Retorno ao deposito: minuto {solution.return_time}",
        f"  Estados/avaliacoes: {solution.explored_states}",
        f"  Tempo de execucao: {solution.runtime_ms:.3f} ms",
    ]
    if solution.scheduled:
        lines.append("  Detalhamento:")
        for item in solution.scheduled:
            lines.append(
                "    "
                f"sai {item.depart_at}, chega {item.delivery.destination} em {item.arrive_at}, "
                f"retorna em {item.return_at}, bonus {item.delivery.bonus}"
            )
    return "\n".join(lines)
