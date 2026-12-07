# Busca e otimização meta heurística

Trabalho da disciplina de Inteligência Artificial da Universidade de Fortaleza. O projeto implementa e avalia métodos de busca e algoritmos genéticos em problemas contínuos e combinatórios.

## Integrantes

| Integrante | Identificação | Repositório |
| --- | --- | --- |
| Paulo de Tarso Neto | RA 2410522 | [busca-otimizacao](https://github.com/tarsopauloneto/busca-otimizacao) |
| João Victor Martins Cid | RA 2410447 | [busca-otimizacao](https://github.com/jvcid/busca-otimizacao) |

## Conteúdo

- Busca contínua em seis funções com Hill Climbing, Local Random Search e Global Random Search.
- Têmpera simulada para o problema das oito rainhas.
- Algoritmo genético para o caixeiro viajante tridimensional com 160 destinos.
- Algoritmo genético real para uma função de 50 variáveis e comparação com Local Random Search.

As implementações de busca contínua e oito rainhas foram desenvolvidas por Paulo. O caixeiro tridimensional, o genético real e as comparações experimentais foram desenvolvidos por João. O relatório final descreve os protocolos, decisões e resultados da dupla.

## Requisitos

Python 3.12 ou superior. O núcleo do projeto usa a biblioteca padrão. Para gerar gráficos, instale as dependências listadas em `requirements-graficos.txt`.

## Executar

Na raiz do repositório, execute os testes:

```powershell
py -m unittest discover -s tests -v
```

Para conferir o carregamento dos dados do caixeiro:

```powershell
py executar_caixeiro.py
```

Para rodar uma instância do algoritmo genético do caixeiro:

```powershell
py executar_caixeiro.py --otimizar --populacao 30 --geracoes 50 --torneio 3 --elites 2 --semente 42
```

Os demais executores disponíveis são `executar_experimentos_caixeiro.py`, `executar_genetico_real.py`, `executar_experimentos_50d.py` e `executar_comparacao_lrs_50d.py`. Cada um aceita opções de terminal para ajustar o protocolo. Consulte a opção `--help` para ver os parâmetros.

## Relatório e dados

O relatório acadêmico da dupla está disponível em [PDF](docs/Relatorio_Final_AV3.pdf) e em [formato editável](docs/Relatorio_Final_AV3.docx). A versão em Markdown está em `docs/RELATORIO_FINAL_AV3.md`.

Os protocolos e resultados agregados ficam em `resultados/`. A justificativa das decisões experimentais está em `docs/DECISOES_EXPERIMENTAIS_PESSOA2.md`. A documentação dos métodos contínuos está em `docs/FUNCOES_CONTINUAS.md`.
