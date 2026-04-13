# Relatorio - Leilao de Entregas

## Objetivo

O problema foi modelado como uma selecao de entregas urbanas que sempre partem
de `A`, fazem uma carga unica e retornam para `A`. Cada entrega possui horario
fixo de saida, destino e bonus. A meta e maximizar o bonus total obtido.

## Entradas usadas

Matriz de adjacencia:

```text
A,B,C,D
A,0,5,0,2
B,5,0,3,0
C,0,3,0,8
D,2,0,8,0
```

Entregas:

```text
0,B,1
5,C,10
10,D,8
```

## Versao 1 - A*

O A* foi implementado como minimizacao de perda de bonus.

Estado:

```text
(indice_da_entrega, tempo_atual)
```

Acoes:

- Perder a entrega atual, somando seu bonus ao custo.
- Fazer a entrega atual, quando `tempo_atual <= horario_da_entrega`.

Heuristica:

```text
soma dos bonus das entregas futuras que ja ficaram impossiveis
```

Essa heuristica e admissivel, pois so considera perdas que nao podem mais ser
evitadas pelo estado atual.

## Versao 2 - Simulated Annealing

A meta-heuristica usa um vetor booleano para indicar quais entregas tentar.
Cada candidato e avaliado em ordem de horario: se a entrega estiver habilitada
e ainda for viavel, ela entra na rota; caso contrario, e ignorada. Vizinhos sao
criados alternando uma ou duas posicoes do vetor.

## Resultado do exemplo

As duas versoes escolheram a mesma sequencia:

```text
(5, C, 10)
```

Detalhamento:

```text
sai de A no minuto 5
chega em C no minuto 13
retorna a A no minuto 21
lucro esperado: 10
```

Essa escolha supera a rota `B -> D`, que teria lucro `1 + 8 = 9`.

## Comparacao de desempenho

Os testes foram gerados com instancias aleatorias reprodutiveis e 5 repeticoes
por tamanho. Os artefatos estao em:

- `resultados/comparacao.csv`
- `resultados/grafico_tempo.svg`
- `resultados/grafico_lucro.svg`
- `resultados/grafico_estados.svg`

Resumo medio obtido nesta execucao:

| Entregas | Algoritmo | Lucro medio | Tempo medio (ms) | Estados/Avaliacoes |
|---:|---|---:|---:|---:|
| 3 | A* | 38.0 | 0.076 | 4.2 |
| 3 | Simulated Annealing | 38.0 | 10.786 | 6004.0 |
| 6 | A* | 61.2 | 0.138 | 10.8 |
| 6 | Simulated Annealing | 61.2 | 16.384 | 6004.0 |
| 10 | A* | 81.8 | 0.160 | 21.6 |
| 10 | Simulated Annealing | 81.8 | 13.385 | 6004.0 |
| 15 | A* | 121.0 | 0.338 | 63.0 |
| 15 | Simulated Annealing | 121.0 | 15.336 | 6004.0 |
| 25 | A* | 209.8 | 0.894 | 190.8 |
| 25 | Simulated Annealing | 209.8 | 21.264 | 6004.0 |
| 40 | A* | 274.0 | 2.639 | 499.8 |
| 40 | Simulated Annealing | 273.2 | 27.196 | 6004.0 |

## Conclusao

Nesta modelagem, o A* encontrou a melhor solucao com menos tempo de execucao nas
instancias testadas, porque a ordem temporal restringe bastante o espaco de
estados. O Simulated Annealing tambem encontrou solucoes muito proximas ou iguais,
mas usa um numero fixo maior de avaliacoes e por isso teve maior tempo medio.

## Simulacao grafica

A simulacao esta em `simulacao.py` e permite:

- alternar entre A* e Simulated Annealing;
- selecionar uma entrega;
- alterar bonus, horario e destino;
- adicionar, apagar ou restaurar entregas;
- visualizar a rota selecionada no grafo.
