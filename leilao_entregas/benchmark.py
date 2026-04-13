from __future__ import annotations

import csv
from pathlib import Path
import random
from statistics import mean

from .astar import solve_astar
from .core import Delivery, DeliveryGraph
from .metaheuristica import solve_simulated_annealing


def make_random_instance(
    n_deliveries: int,
    n_nodes: int = 8,
    seed: int = 1,
) -> tuple[DeliveryGraph, tuple[Delivery, ...]]:
    rng = random.Random(seed)
    labels = ["A"] + [chr(ord("B") + i) for i in range(n_nodes - 1)]
    matrix = [[0 for _ in labels] for _ in labels]

    for i in range(len(labels)):
        for j in range(i + 1, len(labels)):
            weight = rng.randint(2, 18)
            matrix[i][j] = weight
            matrix[j][i] = weight

    deliveries = []
    for index in range(n_deliveries):
        deliveries.append(
            Delivery(
                index=index,
                start=rng.randint(0, max(20, n_deliveries * 5)),
                destination=rng.choice(labels[1:]),
                bonus=rng.randint(1, 40),
            )
        )

    return DeliveryGraph.from_matrix(labels, matrix), tuple(deliveries)


def run_benchmark(
    output_dir: str | Path = "resultados",
    sizes: tuple[int, ...] = (3, 6, 10, 15, 25, 40),
    repetitions: int = 5,
) -> list[dict[str, str | int | float]]:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, str | int | float]] = []

    for size in sizes:
        for repetition in range(repetitions):
            graph, deliveries = make_random_instance(
                n_deliveries=size,
                seed=1000 + size * 31 + repetition,
            )
            astar = solve_astar(graph, deliveries)
            annealing = solve_simulated_annealing(
                graph,
                deliveries,
                iterations=1500,
                restarts=4,
                seed=2000 + size * 17 + repetition,
            )
            rows.extend(
                [
                    _row(size, repetition, astar.algorithm, astar.profit, astar.runtime_ms, astar.explored_states),
                    _row(
                        size,
                        repetition,
                        annealing.algorithm,
                        annealing.profit,
                        annealing.runtime_ms,
                        annealing.explored_states,
                    ),
                ]
            )

    csv_path = output_path / "comparacao.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["entregas", "repeticao", "algoritmo", "lucro", "tempo_ms", "estados"],
        )
        writer.writeheader()
        writer.writerows(rows)

    summary = summarize(rows)
    write_bar_svg(
        summary,
        output_path / "grafico_tempo.svg",
        metric="tempo_ms",
        title="Tempo medio de execucao por quantidade de entregas",
        unit="ms",
    )
    write_bar_svg(
        summary,
        output_path / "grafico_lucro.svg",
        metric="lucro",
        title="Lucro medio obtido por quantidade de entregas",
        unit="bonus",
    )
    write_bar_svg(
        summary,
        output_path / "grafico_estados.svg",
        metric="estados",
        title="Estados ou avaliacoes por quantidade de entregas",
        unit="qtde",
    )
    return rows


def _row(
    size: int,
    repetition: int,
    algorithm: str,
    profit: int,
    runtime_ms: float,
    states: int,
) -> dict[str, str | int | float]:
    short_name = "A*" if "A*" in algorithm else "Simulated Annealing"
    return {
        "entregas": size,
        "repeticao": repetition,
        "algoritmo": short_name,
        "lucro": profit,
        "tempo_ms": round(runtime_ms, 4),
        "estados": states,
    }


def summarize(rows: list[dict[str, str | int | float]]) -> list[dict[str, str | int | float]]:
    grouped: dict[tuple[int, str], list[dict[str, str | int | float]]] = {}
    for row in rows:
        key = (int(row["entregas"]), str(row["algoritmo"]))
        grouped.setdefault(key, []).append(row)

    summary: list[dict[str, str | int | float]] = []
    for (size, algorithm), items in sorted(grouped.items()):
        summary.append(
            {
                "entregas": size,
                "algoritmo": algorithm,
                "lucro": round(mean(float(item["lucro"]) for item in items), 2),
                "tempo_ms": round(mean(float(item["tempo_ms"]) for item in items), 4),
                "estados": round(mean(float(item["estados"]) for item in items), 2),
            }
        )
    return summary


def write_bar_svg(
    summary: list[dict[str, str | int | float]],
    path: Path,
    metric: str,
    title: str,
    unit: str,
) -> None:
    sizes = sorted({int(row["entregas"]) for row in summary})
    algorithms = ["A*", "Simulated Annealing"]
    values = {
        (int(row["entregas"]), str(row["algoritmo"])): float(row[metric])
        for row in summary
    }
    max_value = max(values.values(), default=1.0)
    max_value = max(max_value, 1.0)

    width = 980
    height = 520
    margin_left = 72
    margin_right = 32
    margin_top = 72
    margin_bottom = 92
    chart_w = width - margin_left - margin_right
    chart_h = height - margin_top - margin_bottom
    group_w = chart_w / max(len(sizes), 1)
    bar_w = min(44, group_w / 4)
    colors = {"A*": "#1b998b", "Simulated Annealing": "#e84855"}

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#f7f7f2"/>',
        f'<text x="{width / 2}" y="34" text-anchor="middle" font-family="Arial" font-size="22" font-weight="700">{title}</text>',
        f'<text x="22" y="{height / 2}" transform="rotate(-90 22 {height / 2})" text-anchor="middle" font-family="Arial" font-size="14">{unit}</text>',
        f'<line x1="{margin_left}" y1="{margin_top + chart_h}" x2="{margin_left + chart_w}" y2="{margin_top + chart_h}" stroke="#222" stroke-width="1"/>',
        f'<line x1="{margin_left}" y1="{margin_top}" x2="{margin_left}" y2="{margin_top + chart_h}" stroke="#222" stroke-width="1"/>',
    ]

    for tick in range(6):
        value = max_value * tick / 5
        y = margin_top + chart_h - (value / max_value) * chart_h
        parts.append(f'<line x1="{margin_left}" y1="{y:.2f}" x2="{margin_left + chart_w}" y2="{y:.2f}" stroke="#d8d8d8" stroke-width="1"/>')
        parts.append(f'<text x="{margin_left - 10}" y="{y + 4:.2f}" text-anchor="end" font-family="Arial" font-size="12">{value:.1f}</text>')

    for group_index, size in enumerate(sizes):
        center_x = margin_left + group_w * group_index + group_w / 2
        parts.append(f'<text x="{center_x:.2f}" y="{height - 48}" text-anchor="middle" font-family="Arial" font-size="13">{size}</text>')
        for algorithm_index, algorithm in enumerate(algorithms):
            value = values.get((size, algorithm), 0)
            bar_h = (value / max_value) * chart_h
            x = center_x + (algorithm_index - 0.5) * (bar_w + 8) - bar_w / 2
            y = margin_top + chart_h - bar_h
            parts.append(
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{bar_w:.2f}" height="{bar_h:.2f}" '
                f'fill="{colors[algorithm]}" rx="4"/>'
            )
            parts.append(
                f'<text x="{x + bar_w / 2:.2f}" y="{y - 6:.2f}" text-anchor="middle" '
                f'font-family="Arial" font-size="11">{value:.1f}</text>'
            )

    legend_x = margin_left
    legend_y = height - 28
    for index, algorithm in enumerate(algorithms):
        x = legend_x + index * 210
        parts.append(f'<rect x="{x}" y="{legend_y - 12}" width="14" height="14" fill="{colors[algorithm]}" rx="3"/>')
        parts.append(f'<text x="{x + 22}" y="{legend_y}" font-family="Arial" font-size="13">{algorithm}</text>')

    parts.append(f'<text x="{width / 2}" y="{height - 14}" text-anchor="middle" font-family="Arial" font-size="12">Quantidade de entregas</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")
