from __future__ import annotations

import argparse
from dataclasses import replace
import math
import random
from typing import Any

from .astar import solve_astar
from .core import Delivery, DeliveryGraph, Solution, format_sequence
from .io_utils import read_connections, read_deliveries
from .metaheuristica import solve_simulated_annealing


WIDTH = 1120
HEIGHT = 720
PANEL_X = 720
ORIGIN = "A"


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulacao grafica do Leilao de Entregas")
    parser.add_argument("--conexoes", default="dados/conexoes.txt")
    parser.add_argument("--entregas", default="dados/entregas.txt")
    args = parser.parse_args()

    try:
        import pygame
    except ImportError:
        print("Pygame nao esta instalado. Rode: python -m pip install -r requirements.txt")
        return

    graph = read_connections(args.conexoes)
    original_deliveries = list(read_deliveries(args.entregas))
    deliveries = list(original_deliveries)
    selected_index = 0
    algorithm = "A*"
    rng = random.Random(7)

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Leilao de Entregas")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 18)
    small = pygame.font.SysFont("arial", 14)
    big = pygame.font.SysFont("arial", 26, bold=True)

    positions = node_positions(graph, WIDTH=660, HEIGHT=HEIGHT)
    solution = compute_solution(graph, tuple(deliveries), algorithm)
    path_nodes = animation_path(solution)
    animation_t = 0.0

    running = True
    while running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                changed, selected_index, algorithm = handle_key(
                    event.key,
                    graph,
                    deliveries,
                    original_deliveries,
                    selected_index,
                    algorithm,
                    rng,
                )
                if event.key == pygame.K_ESCAPE:
                    running = False
                if changed:
                    selected_index = clamp_selected(deliveries, selected_index)
                    solution = compute_solution(graph, tuple(deliveries), algorithm)
                    path_nodes = animation_path(solution)
                    animation_t = 0.0

        if len(path_nodes) > 1:
            animation_t = (animation_t + dt * 0.35) % (len(path_nodes) - 1)

        screen.fill((247, 247, 242))
        draw_graph(pygame, screen, graph, positions, solution, animation_t, path_nodes, font, small)
        draw_panel(
            pygame,
            screen,
            deliveries,
            selected_index,
            algorithm,
            solution,
            font,
            small,
            big,
        )
        pygame.display.flip()

    pygame.quit()


def compute_solution(
    graph: DeliveryGraph,
    deliveries: tuple[Delivery, ...],
    algorithm: str,
) -> Solution:
    if algorithm == "A*":
        return solve_astar(graph, deliveries, origin=ORIGIN)
    return solve_simulated_annealing(
        graph,
        deliveries,
        origin=ORIGIN,
        iterations=1200,
        restarts=3,
        seed=17,
    )


def handle_key(
    key: int,
    graph: DeliveryGraph,
    deliveries: list[Delivery],
    original_deliveries: list[Delivery],
    selected_index: int,
    algorithm: str,
    rng: random.Random,
) -> tuple[bool, int, str]:
    try:
        import pygame
    except ImportError:
        return False, selected_index, algorithm

    changed = False
    if key == pygame.K_a:
        algorithm = "A*"
        changed = True
    elif key == pygame.K_s:
        algorithm = "Simulated Annealing"
        changed = True
    elif key == pygame.K_UP:
        selected_index = max(0, selected_index - 1)
    elif key == pygame.K_DOWN:
        selected_index = min(max(0, len(deliveries) - 1), selected_index + 1)
    elif key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS) and deliveries:
        delivery = deliveries[selected_index]
        deliveries[selected_index] = replace(delivery, bonus=delivery.bonus + 1)
        changed = True
    elif key in (pygame.K_MINUS, pygame.K_KP_MINUS) and deliveries:
        delivery = deliveries[selected_index]
        deliveries[selected_index] = replace(delivery, bonus=max(0, delivery.bonus - 1))
        changed = True
    elif key == pygame.K_RIGHTBRACKET and deliveries:
        delivery = deliveries[selected_index]
        deliveries[selected_index] = replace(delivery, start=delivery.start + 1)
        changed = True
    elif key == pygame.K_LEFTBRACKET and deliveries:
        delivery = deliveries[selected_index]
        deliveries[selected_index] = replace(delivery, start=max(0, delivery.start - 1))
        changed = True
    elif key == pygame.K_TAB and deliveries:
        delivery = deliveries[selected_index]
        choices = [label for label in graph.labels if label != ORIGIN]
        pos = choices.index(delivery.destination) if delivery.destination in choices else -1
        deliveries[selected_index] = replace(delivery, destination=choices[(pos + 1) % len(choices)])
        changed = True
    elif key == pygame.K_n:
        choices = [label for label in graph.labels if label != ORIGIN]
        next_index = max((item.index for item in deliveries), default=-1) + 1
        deliveries.append(
            Delivery(
                index=next_index,
                start=rng.randint(0, 30),
                destination=rng.choice(choices),
                bonus=rng.randint(1, 15),
            )
        )
        selected_index = len(deliveries) - 1
        changed = True
    elif key == pygame.K_d and deliveries:
        deliveries.pop(selected_index)
        selected_index = clamp_selected(deliveries, selected_index)
        changed = True
    elif key == pygame.K_r:
        deliveries[:] = list(original_deliveries)
        selected_index = 0
        changed = True

    return changed, selected_index, algorithm


def clamp_selected(deliveries: list[Delivery], selected_index: int) -> int:
    if not deliveries:
        return 0
    return min(max(0, selected_index), len(deliveries) - 1)


def node_positions(graph: DeliveryGraph, WIDTH: int, HEIGHT: int) -> dict[str, tuple[int, int]]:
    center = (WIDTH // 2, HEIGHT // 2)
    radius = min(WIDTH, HEIGHT) // 3
    positions: dict[str, tuple[int, int]] = {}
    labels = list(graph.labels)
    for index, label in enumerate(labels):
        angle = -math.pi / 2 + 2 * math.pi * index / len(labels)
        positions[label] = (
            int(center[0] + radius * math.cos(angle)),
            int(center[1] + radius * math.sin(angle)),
        )
    return positions


def animation_path(solution: Solution) -> list[str]:
    nodes = [ORIGIN]
    for item in solution.scheduled:
        for path in (item.outbound_path, item.inbound_path):
            for node in path:
                if nodes[-1] != node:
                    nodes.append(node)
    return nodes


def route_edges(solution: Solution) -> set[tuple[str, str]]:
    edges: set[tuple[str, str]] = set()
    for item in solution.scheduled:
        for path in (item.outbound_path, item.inbound_path):
            for source, target in zip(path, path[1:]):
                edges.add(tuple(sorted((source, target))))
    return edges


def draw_graph(
    pygame: Any,
    screen: Any,
    graph: DeliveryGraph,
    positions: dict[str, tuple[int, int]],
    solution: Solution,
    animation_t: float,
    path_nodes: list[str],
    font: Any,
    small: Any,
) -> None:
    highlighted = route_edges(solution)
    seen: set[tuple[str, str]] = set()

    for source in graph.labels:
        for target, weight in graph.adjacency[source]:
            key = tuple(sorted((source, target)))
            if key in seen:
                continue
            seen.add(key)
            color = (232, 72, 85) if key in highlighted else (150, 150, 145)
            width = 5 if key in highlighted else 2
            pygame.draw.line(screen, color, positions[source], positions[target], width)
            mid = (
                (positions[source][0] + positions[target][0]) // 2,
                (positions[source][1] + positions[target][1]) // 2,
            )
            draw_label(screen, small, str(weight), mid, (34, 34, 34))

    delivered_destinations = {item.delivery.destination for item in solution.scheduled}
    for label, position in positions.items():
        fill = (27, 153, 139) if label == ORIGIN else (255, 255, 255)
        border = (232, 72, 85) if label in delivered_destinations else (34, 34, 34)
        pygame.draw.circle(screen, border, position, 27)
        pygame.draw.circle(screen, fill, position, 23)
        draw_label(screen, font, label, position, (255, 255, 255) if label == ORIGIN else (34, 34, 34))

    courier = courier_position(path_nodes, positions, animation_t)
    pygame.draw.circle(screen, (246, 196, 83), courier, 11)
    pygame.draw.circle(screen, (34, 34, 34), courier, 11, 2)


def courier_position(
    path_nodes: list[str],
    positions: dict[str, tuple[int, int]],
    animation_t: float,
) -> tuple[int, int]:
    if len(path_nodes) <= 1:
        return positions.get(ORIGIN, (0, 0))
    segment = min(int(animation_t), len(path_nodes) - 2)
    progress = animation_t - segment
    source = positions[path_nodes[segment]]
    target = positions[path_nodes[segment + 1]]
    return (
        int(source[0] + (target[0] - source[0]) * progress),
        int(source[1] + (target[1] - source[1]) * progress),
    )


def draw_panel(
    pygame: Any,
    screen: Any,
    deliveries: list[Delivery],
    selected_index: int,
    algorithm: str,
    solution: Solution,
    font: Any,
    small: Any,
    big: Any,
) -> None:
    pygame.draw.rect(screen, (255, 255, 255), (PANEL_X, 0, WIDTH - PANEL_X, HEIGHT))
    pygame.draw.line(screen, (34, 34, 34), (PANEL_X, 0), (PANEL_X, HEIGHT), 2)

    x = PANEL_X + 24
    y = 28
    screen.blit(big.render("Leilao de Entregas", True, (34, 34, 34)), (x, y))
    y += 42
    for line in [
        f"Algoritmo: {algorithm}",
        f"Lucro esperado: {solution.profit}",
        f"Retorno ao A: minuto {solution.return_time}",
        f"Sequencia: {format_sequence(solution.delivery_sequence)}",
    ]:
        y = draw_wrapped(screen, font, line, x, y, WIDTH - PANEL_X - 44)

    y += 14
    screen.blit(font.render("Entregas", True, (34, 34, 34)), (x, y))
    y += 30
    for index, delivery in enumerate(deliveries):
        row = (x - 8, y - 5, WIDTH - PANEL_X - 36, 30)
        if index == selected_index:
            pygame.draw.rect(screen, (246, 196, 83), row, border_radius=6)
        text = f"{index + 1}. t={delivery.start}  dest={delivery.destination}  bonus={delivery.bonus}"
        screen.blit(small.render(text, True, (34, 34, 34)), (x, y))
        y += 32

    y += 16
    controls = [
        "A: usar A*",
        "S: usar Simulated Annealing",
        "Setas cima/baixo: selecionar",
        "+/-: alterar bonus",
        "[/]: alterar horario",
        "TAB: trocar destino",
        "N: nova entrega",
        "D: apagar entrega",
        "R: restaurar exemplo",
        "ESC: sair",
    ]
    screen.blit(font.render("Controles", True, (34, 34, 34)), (x, y))
    y += 28
    for line in controls:
        screen.blit(small.render(line, True, (70, 70, 70)), (x, y))
        y += 22


def draw_label(screen: Any, font: Any, text: str, center: tuple[int, int], color: tuple[int, int, int]) -> None:
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=center)
    screen.blit(rendered, rect)


def draw_wrapped(screen: Any, font: Any, text: str, x: int, y: int, max_width: int) -> int:
    words = text.split()
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if font.size(candidate)[0] <= max_width:
            line = candidate
            continue
        screen.blit(font.render(line, True, (34, 34, 34)), (x, y))
        y += 24
        line = word
    if line:
        screen.blit(font.render(line, True, (34, 34, 34)), (x, y))
        y += 24
    return y
