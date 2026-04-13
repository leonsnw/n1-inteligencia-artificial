from __future__ import annotations

import math
import random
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


def solve_simulated_annealing(
    graph: DeliveryGraph,
    deliveries: tuple[Delivery, ...],
    origin: str = "A",
    iterations: int = 5000,
    restarts: int = 6,
    seed: int | None = 42,
) -> Solution:
    start_clock = perf_counter()
    rng = random.Random(seed)
    ordered = ordered_deliveries(deliveries)
    trip_table = compute_trip_table(graph, ordered, origin)
    n = len(ordered)
    evaluations = 0

    def evaluate(mask: tuple[bool, ...]) -> tuple[int, tuple[Delivery, ...], int]:
        current_time = 0
        selected: list[Delivery] = []
        profit = 0
        for enabled, delivery in zip(mask, ordered):
            if not enabled:
                continue
            _, _, total_trip = trip_table[delivery.destination]
            if current_time <= delivery.start and total_trip != INF:
                selected.append(delivery)
                profit += delivery.bonus
                current_time = delivery.start + int(total_trip)
        return profit, tuple(selected), current_time

    def random_mask(probability: float = 0.5) -> tuple[bool, ...]:
        return tuple(rng.random() < probability for _ in range(n))

    def neighbor(mask: tuple[bool, ...]) -> tuple[bool, ...]:
        if n == 0:
            return mask
        mutated = list(mask)
        changes = 1 if rng.random() < 0.85 else 2
        for _ in range(changes):
            position = rng.randrange(n)
            mutated[position] = not mutated[position]
        return tuple(mutated)

    initial_masks = [tuple(False for _ in range(n)), tuple(True for _ in range(n))]
    initial_masks.extend(random_mask() for _ in range(max(0, restarts - len(initial_masks))))

    best_profit = -math.inf
    best_selected: tuple[Delivery, ...] = tuple()
    best_return_time = 0
    total_bonus = sum(delivery.bonus for delivery in ordered)
    start_temperature = max(1.0, total_bonus / 2)

    for initial in initial_masks:
        current = initial
        current_profit, current_selected, current_return_time = evaluate(current)
        evaluations += 1

        if current_profit > best_profit:
            best_profit = current_profit
            best_selected = current_selected
            best_return_time = current_return_time

        temperature = start_temperature
        for _ in range(iterations):
            candidate = neighbor(current)
            candidate_profit, candidate_selected, candidate_return_time = evaluate(candidate)
            evaluations += 1

            delta = candidate_profit - current_profit
            if delta >= 0 or rng.random() < math.exp(delta / max(temperature, 0.001)):
                current = candidate
                current_profit = candidate_profit
                current_selected = candidate_selected
                current_return_time = candidate_return_time

            if (
                current_profit > best_profit
                or (
                    current_profit == best_profit
                    and current_return_time < best_return_time
                )
            ):
                best_profit = current_profit
                best_selected = current_selected
                best_return_time = current_return_time

            temperature *= 0.995
            if temperature < 0.01:
                temperature = start_temperature

    runtime_ms = (perf_counter() - start_clock) * 1000
    return solution_from_deliveries(
        algorithm="Versao 2 - Simulated Annealing",
        graph=graph,
        selected=best_selected,
        explored_states=evaluations,
        runtime_ms=runtime_ms,
        origin=origin,
        details={
            "iterations": iterations,
            "restarts": restarts,
            "seed": seed if seed is not None else -1,
        },
    )
