# Leilao de Entregas - N1 IA Parte 1

Projeto em Python para o problema do Leilao de Entregas.

## O que foi entregue

- Leitura de uma matriz de conexoes entre destinos.
- Leitura de uma lista de entregas com horario, destino e bonus.
- Versao 1 com busca deterministica A*, modelada como minimizacao da perda de bonus.
- Versao 2 com busca combinatoria/estocastica usando Simulated Annealing.
- Comparacao de desempenho com CSV e graficos SVG.
- Simulacao visual interativa em Pygame para alterar parametros e ver a selecao.

## Arquivos principais

- `dados/conexoes.txt`: matriz de adjacencia do exemplo do PDF.
- `dados/entregas.txt`: entregas do exemplo do PDF.
- `main.py`: executa as duas versoes e mostra a sequencia escolhida.
- `comparar.py`: gera a comparacao de desempenho e os graficos.
- `simulacao.py`: abre a simulacao interativa com Pygame.
- `leilao_entregas/`: codigo fonte dos solvers e utilitarios.
- `resultados/`: pasta onde ficam CSV, graficos e relatorios gerados.

## Como executar

Use Python 3.10 ou superior.

```bash
python3 main.py
```

Para gerar a comparacao:

```bash
python3 comparar.py
```

Para abrir a simulacao grafica:

```bash
python3 -m pip install -r requirements.txt
python3 simulacao.py
```

Em Debian/Ubuntu recentes, o `pip` do sistema pode bloquear instalacoes diretas
por causa do PEP 668. Nesse caso, use uma destas opcoes:

```bash
sudo apt install python3-pygame
python3 simulacao.py
```

ou:

```bash
sudo apt install python3.12-venv
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python simulacao.py
```

## Formato das entradas

Conexoes:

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

## Modelagem

Toda entrega parte de `A`, usa carga unica e retorna a `A` antes de iniciar outra entrega. Se o entregador chega em `A` antes do horario de uma entrega, ele pode esperar. Se chega depois, a entrega fica perdida.

O A* usa estados no formato `(indice_da_entrega, tempo_atual)`. A cada estado existem duas acoes: perder a entrega atual ou realizar a entrega se ainda houver tempo. O custo acumulado e a soma dos bonus perdidos. A heuristica soma os bonus de entregas futuras que ja ficaram impossiveis pelo tempo atual ou por falta de caminho.

O Simulated Annealing representa uma solucao como um vetor booleano indicando quais entregas tentar. A avaliacao percorre a agenda em ordem, aceita apenas entregas viaveis e soma os bonus. Vizinhos sao gerados alternando uma ou duas decisoes do vetor.

## Adaptacoes usadas

1. A matriz pode ser dirigida ou nao dirigida. Para o tempo completo da entrega, o sistema calcula o menor caminho de ida `A -> destino` e o menor caminho de volta `destino -> A`.
2. A meta-heuristica usa semente fixa por padrao para permitir reproducao dos resultados; a semente pode ser alterada nos argumentos do programa.
3. Os graficos comparativos sao gerados em SVG com biblioteca padrao, evitando depender de Matplotlib. Pygame continua sendo usado na simulacao visual.

## Resultado esperado para o exemplo

Com os dados do PDF, a melhor escolha e esperar a entrega de `C`:

```text
Sequencia: (5, C, 10)
Lucro esperado: 10
```
