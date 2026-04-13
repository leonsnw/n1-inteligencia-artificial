from __future__ import annotations

from dataclasses import dataclass
import heapq
import math
from time import perf_counter

from .core import (
    INF,
    Delivery,
    DeliveryGraph,
    Solution,
    compute_trip_table,
    ordered_deliveries,
    solution_from_deliveries,
)


@dataclass(frozen=True)
class _AStarNode:
    index: int
    current_time: int
    loss: int
    route_positions: tuple[int, ...]


def solve_astar(
    graph: DeliveryGraph,
    deliveries: tuple[Delivery, ...],
    origin: str = "A",
) -> Solution:
    start_clock = perf_counter()
    ordered = ordered_deliveries(deliveries)
    trip_table = compute_trip_table(graph, ordered, origin)
    n = len(ordered)
    total_bonus = sum(delivery.bonus for delivery in ordered)

    def unavoidable_loss(index: int, current_time: int) -> int:
        loss = 0
        for delivery in ordered[index:]:
            _, _, total_trip = trip_table[delivery.destination]
            if current_time > delivery.start or total_trip == INF:
                loss += delivery.bonus
        return loss

    start = _AStarNode(index=0, current_time=0, loss=0, route_positions=tuple())
    heap: list[tuple[int, int, int, int, _AStarNode]] = []
    counter = 0
    heapq.heappush(
        heap,
        (
            unavoidable_loss(0, 0),
            0,
            0,
            counter,
            start,
        ),
    )
    best_loss: dict[tuple[int, int], int] = {(0, 0): 0}
    explored = 0

    while heap:
        _, _, _, _, node = heapq.heappop(heap)
        state = (node.index, node.current_time)
        if node.loss != best_loss.get(state):
            continue

        explored += 1
        if node.index == n:
            selected = tuple(ordered[position] for position in node.route_positions)
            runtime_ms = (perf_counter() - start_clock) * 1000
            return solution_from_deliveries(
                algorithm="Versao 1 - A* (minimizacao da perda de bonus)",
                graph=graph,
                selected=selected,
                explored_states=explored,
                runtime_ms=runtime_ms,
                origin=origin,
                details={"loss": total_bonus - sum(item.bonus for item in selected)},
            )

        delivery = ordered[node.index]

        skip = _AStarNode(
            index=node.index + 1,
            current_time=node.current_time,
            loss=node.loss + delivery.bonus,
            route_positions=node.route_positions,
        )
        _push_if_better(heap, best_loss, skip, unavoidable_loss, counter)
        counter += 1

        _, _, total_trip = trip_table[delivery.destination]
        if node.current_time <= delivery.start and total_trip != INF:
            take = _AStarNode(
                index=node.index + 1,
                current_time=delivery.start + int(total_trip),
                loss=node.loss,
                route_positions=node.route_positions + (node.index,),
            )
            _push_if_better(heap, best_loss, take, unavoidable_loss, counter)
            counter += 1

    runtime_ms = (perf_counter() - start_clock) * 1000
    return solution_from_deliveries(
        algorithm="Versao 1 - A* (sem solucao viavel)",
        graph=graph,
        selected=tuple(),
        explored_states=explored,
        runtime_ms=runtime_ms,
        origin=origin,
        details={"loss": total_bonus},
    )


def _push_if_better(
    heap: list[tuple[int, int, int, int, _AStarNode]],
    best_loss: dict[tuple[int, int], int],
    node: _AStarNode,
    heuristic,
    counter: int,
) -> None:
    state = (node.index, node.current_time)
    known_loss = best_loss.get(state, math.inf)
    if node.loss >= known_loss:
        return

    best_loss[state] = node.loss
    h = heuristic(node.index, node.current_time)
    collected_so_far = -node.loss
    heapq.heappush(
        heap,
        (
            node.loss + h,
            node.current_time,
            collected_so_far,
            counter,
            node,
        ),
    )
