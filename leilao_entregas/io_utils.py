from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from .core import Delivery, DeliveryGraph


def _clean_rows(path: str | Path) -> list[list[str]]:
    cleaned: list[list[str]] = []
    with Path(path).open("r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.split("#", 1)[0].strip()
            if not line:
                continue
            line = line.replace(";", ",").replace("(", "").replace(")", "")
            if "," in line:
                cells = next(csv.reader([line], skipinitialspace=True))
            else:
                cells = line.split()
            cleaned.append([cell.strip() for cell in cells if cell.strip()])
    return cleaned


def read_connections(path: str | Path) -> DeliveryGraph:
    rows = _clean_rows(path)
    if not rows:
        raise ValueError("Arquivo de conexoes vazio.")

    labels = rows[0]
    matrix: list[list[int]] = []
    expected_with_label = len(labels) + 1

    for raw_row in rows[1:]:
        row = raw_row
        if len(row) == expected_with_label:
            label = row[0]
            if label not in labels:
                raise ValueError(f"Linha de matriz com rotulo desconhecido: {label}")
            row = row[1:]
        elif len(row) == len(labels):
            first_cell = row[0].split()
            if len(first_cell) == 2 and first_cell[0] in labels:
                row = [first_cell[1], *row[1:]]
        if len(row) != len(labels):
            raise ValueError(f"Linha de matriz invalida: {raw_row}")
        matrix.append([int(value) for value in row])

    return DeliveryGraph.from_matrix(labels, matrix)


def read_deliveries(path: str | Path) -> tuple[Delivery, ...]:
    rows = _clean_rows(path)
    deliveries: list[Delivery] = []

    for index, row in enumerate(rows):
        if len(row) != 3:
            raise ValueError(f"Linha de entrega invalida: {row}")
        start, destination, bonus = row
        deliveries.append(
            Delivery(
                index=index,
                start=int(start),
                destination=destination,
                bonus=int(bonus),
            )
        )

    return tuple(deliveries)


def write_deliveries(path: str | Path, deliveries: Iterable[Delivery]) -> None:
    with Path(path).open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["tempo_inicio", "destino", "bonus"])
        for delivery in deliveries:
            writer.writerow([delivery.start, delivery.destination, delivery.bonus])
