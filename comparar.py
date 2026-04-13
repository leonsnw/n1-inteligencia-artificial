from __future__ import annotations

from collections import defaultdict

from leilao_entregas.benchmark import run_benchmark, summarize


def main() -> None:
    rows = run_benchmark(output_dir="resultados")
    summary = summarize(rows)
    by_size = defaultdict(dict)
    for row in summary:
        by_size[int(row["entregas"])][str(row["algoritmo"])] = row

    print("Comparacao media gerada em resultados/comparacao.csv")
    print("Graficos gerados:")
    print("  resultados/grafico_tempo.svg")
    print("  resultados/grafico_lucro.svg")
    print("  resultados/grafico_estados.svg")
    print()
    print("Resumo:")
    print("entregas | algoritmo             | lucro | tempo_ms | estados")
    print("-" * 64)
    for size in sorted(by_size):
        for algorithm in ("A*", "Simulated Annealing"):
            row = by_size[size].get(algorithm)
            if not row:
                continue
            print(
                f"{size:8d} | {algorithm:21s} | "
                f"{float(row['lucro']):5.1f} | "
                f"{float(row['tempo_ms']):8.3f} | "
                f"{float(row['estados']):7.1f}"
            )


if __name__ == "__main__":
    main()
