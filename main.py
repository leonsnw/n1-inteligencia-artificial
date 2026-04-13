from __future__ import annotations

import argparse

from leilao_entregas.astar import solve_astar
from leilao_entregas.core import describe_solution, format_sequence
from leilao_entregas.io_utils import read_connections, read_deliveries
from leilao_entregas.metaheuristica import solve_simulated_annealing


def main() -> None:
    parser = argparse.ArgumentParser(description="Leilao de Entregas")
    parser.add_argument("--conexoes", default="dados/conexoes.txt")
    parser.add_argument("--entregas", default="dados/entregas.txt")
    parser.add_argument("--origem", default="A")
    parser.add_argument("--iteracoes", type=int, default=5000)
    parser.add_argument("--semente", type=int, default=42)
    args = parser.parse_args()

    graph = read_connections(args.conexoes)
    deliveries = read_deliveries(args.entregas)

    print("Entregas programadas para o dia:")
    print(f"  {format_sequence(deliveries)}")
    print()

    astar = solve_astar(graph, deliveries, origin=args.origem)
    annealing = solve_simulated_annealing(
        graph,
        deliveries,
        origin=args.origem,
        iterations=args.iteracoes,
        seed=args.semente,
    )

    print(describe_solution(astar))
    print()
    print(describe_solution(annealing))


if __name__ == "__main__":
    main()
