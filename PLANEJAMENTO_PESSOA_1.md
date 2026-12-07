# Planejamento — Pessoa 1

Siga as regras e o contrato de experimentos do [planejamento geral](PLANEJAMENTO.md). Escreva a metodologia e os resultados da busca contínua, das oito rainhas e do LRS usado na comparação.

Trabalhe em `continua.py` e `rainhas.py`, com testes em `test_continua.py` e `test_rainhas.py`. Na etapa 2, implemente o LRS com dimensão definida pelos limites do problema. Na etapa 5A, valide a mesma implementação em 50 dimensões.

## Etapa 1 — Seis funções objetivo

Parte da [base compartilhada](PLANEJAMENTO.md#etapa-1--base-compartilhada).

| Função | Objetivo | Domínio de x₁ | Domínio de x₂ |
| --- | --- | --- | --- |
| 1. Soma de quadrados | Minimizar | [−100, 100] | [−100, 100] |
| 2. Dois termos exponenciais | Maximizar | [−2, 4] | [−2, 5] |
| 3. Ackley | Minimizar | [−8, 8] | [−8, 8] |
| 4. Rastrigin 2D | Minimizar | [−5,12 a 5,12] | [−5,12 a 5,12] |
| 5. Cosseno e exponencial | Maximizar | [−10, 10] | [−10, 10] |
| 6. Oscilatória com senos | Maximizar | [−1, 3] | [−1, 3] |

- [x] Conferir as fórmulas nas páginas 2 a 5 e registrar as interpretações. Na função 2, verificar se o expoente do segundo termo é `-((x1 - 1.7)**2 + (x2 - 1.7)**2)`, leitura compatível com a escala do gráfico. Na função 3, conferir o fechamento do expoente dos cossenos.
- [x] Implementar as seis funções com domínio, sentido e ótimo analítico ou referência numérica independente. Documentar método, precisão e tolerância no valor objetivo.
- [x] Testar valores conhecidos, limites e sentido nas seis funções.

**Validação no Python 3.15.0.** A suíte completa passou nos 55 testes. A rodada curta com semente 42 foi reproduzida. As fórmulas, referências e comandos estão em [Funções contínuas da AV3](docs/FUNCOES_CONTINUAS.md).

## Etapa 2 — Busca contínua

**Modelo** `gpt-6.2-sol`, esforço médio. Depende da etapa 1.

- [x] Implemente Hill Climbing, LRS e GRS com função, caixa e sentido configuráveis. Valide candidatos contra a caixa e use até 1.000 iterações por rodada, com parada antecipada configurável por estagnação.
- [x] Hill Climbing começa no vetor de limites inferiores. Restrinja cada componente do deslocamento a `ε`, com 0,1 como referência, e documente vizinhança e desempate. LRS parte de sorteio uniforme na caixa e usa perturbação gaussiana com `0 < σ < 1`. GRS amostra uniformemente toda a caixa. Confira no material de aula a menção a `σ` no GRS.
- [x] Execute 100 rodadas para cada uma das 18 combinações, totalizando 1.800 rodadas-base. Faça as varreduras de `ε` e `σ` separadamente. Relate o menor valor testado que atingiu a referência dentro da tolerância, a taxa de sucesso e os casos em que nenhum valor atingiu o alvo. Calcule a moda do valor objetivo com precisão declarada e registre empates.
- [x] **Aceite** Os testes cobrem início, caixa, sentido, reprodutibilidade, paradas, moda e empates. As saídas contêm as 18 combinações, os 1.800 registros, varreduras e tabela de modas por problema e método.

**Operadores.** O Hill Climbing sorteia cada coordenada uniformemente na interseção de `[xᵢ − ε, xᵢ + ε]` com a caixa. A partir dos limites inferiores, aceita a primeira melhora estrita em até 10 vizinhos por iteração, conforme o procedimento dos slides 18–19. O LRS parte de um sorteio uniforme e soma ruído `N(0, σ²)` independente a cada coordenada, ajustando violações ao extremo mais próximo, conforme os slides 29 e 31. O GRS sorteia uniformemente em toda a caixa a cada avaliação, conforme os slides 40–41. A menção a `σ` para GRS na página 2 do enunciado diverge da definição dos slides de `IA_Busca_Otimizacao.pdf`. Os três métodos preservam o ponto atual em empates. Cada chamada à função objetivo conta como uma avaliação, incluindo o ponto inicial. O Hill Climbing pode usar mais avaliações por iteração.

**Protocolo.** Cada configuração usa as sementes 42 a 141, teto de 1.000 iterações e parada após 200 iterações consecutivas sem melhora. A base usa `ε = 0.1` e `σ = 0.1`. A varredura usa `0.01`, `0.025`, `0.05`, `0.1`, `0.2` e `0.4` para ambos, além de `0.8` para `σ`. Sucesso exige diferença absoluta de até `0.0001` em relação à referência. O menor parâmetro é o menor valor testado com pelo menos um sucesso. A moda agrupa os valores finais em 4 casas decimais, conserva todos os empates e sinaliza quando nenhum valor arredondado se repete. O tempo mede inicialização e busca, com a exportação fora da medição.

**Validação no Python 3.15.0.** Os 65 testes passaram. Duas execuções curtas com a semente inicial 42 reproduziram as 192 rodadas e os resumos, com variação no tempo medido. A bateria completa gerou 1.800 rodadas-base, 3.600 rodadas de `ε` e 4.200 de `σ`. A conferência recalculou os valores objetivos a partir das soluções, as taxas de sucesso, as modas e os menores parâmetros.

```powershell
python -m unittest discover -s tests
python -m busca_otimizacao.experimentos_continua --rodadas 2 --max-iteracoes 25 --semente 42 --saida "$env:TEMP\busca-etapa2-verificacao"
python -m busca_otimizacao.experimentos_continua
```

**Evidências.** [Bateria completa](resultados/continua/20261206T135422_745552Z), com [modas e sucessos da base](resultados/continua/20261206T135422_745552Z/modas.csv) e [menores parâmetros por função](resultados/continua/20261206T135422_745552Z/menores_parametros.csv). Nenhum parâmetro testado atingiu a referência de F3 ou F4. A consolidação da metodologia e dos resultados no relatório fica para a etapa 6.

## Etapa 3 — Têmpera Simulada para oito rainhas

**Modelo** `gpt-6.2-sol`, esforço médio. Depende da etapa 1.

- [x] Represente uma rainha por coluna com linhas de 1 a 8. Maximize `28 - h(x)`, em que `h(x)` conta pares atacantes na linha ou diagonal. Defina temperatura inicial, resfriamento geométrico e vizinhança que muda uma rainha de linha. Aceite pioras probabilisticamente e encerre no valor 28 ou no teto de iterações.
- [x] Reinicie com estados aleatórios até obter 92 tuplas distintas. Preserve orientações diferentes e registre tentativas, avaliações, tempo, duplicatas e evolução das descobertas.
- [x] **Aceite** Testes cobrem tabuleiros válidos e colisões por linha ou diagonal, vizinhança, resfriamento e parada. Um validador independente confirma as 92 tuplas e a aptidão 28. O custo da busca fica registrado.

**Protocolo.** Cada tentativa sorteia uma linha uniforme e independente para cada coluna. O vizinho sorteia uma coluna e uma das outras sete linhas, ambas uniformemente. A temperatura começa em `2.0` e é multiplicada por `0.995` após cada iteração. Melhoras e empates são aceitos. Uma piora de variação `Δ < 0` é aceita com probabilidade `exp(Δ/T)`. A tentativa devolve o melhor estado visitado e termina com aptidão `28` ou após `2.000` iterações. A bateria começa na semente `42` e usa a semente seguinte a cada reinício.

**Validação no Python 3.15.0.** Os 73 testes passaram. Duas execuções curtas com a semente 42 reproduziram as 12 tentativas e descobertas, com variação nos tempos. Após a busca completa, o validador enumerou as permutações de linhas e filtrou as colisões por diagonais. As 92 soluções obtidas coincidiram com o conjunto enumerado e tiveram aptidão `28`.

**Custo observado.** A execução completa fez 427 tentativas, com 92 descobertas, 300 soluções repetidas e 35 tentativas que atingiram o teto. Foram 350.979 iterações e 351.406 avaliações. A soma dos tempos das tentativas foi de 0,459 s, contando a geração do estado inicial e a busca. A escrita dos CSVs e a validação por permutações ocorrem fora dessa medição. A 46ª solução apareceu na tentativa 65, e as outras 46 exigiram mais 362 tentativas. A avaliação conta os pares com tabelas de ocupação em `O(n)` para `n` rainhas, com uma avaliação inicial e outra por iteração.

```powershell
python -m unittest discover -s tests
python -m busca_otimizacao.experimentos_rainhas --max-tentativas 12 --semente 42 --saida "$env:TEMP\busca-etapa3-verificacao"
python -m busca_otimizacao.experimentos_rainhas
```

**Evidências.** [Configuração e ambiente](resultados/rainhas/20261206T142117_839586Z/configuracao.json), [tentativas](resultados/rainhas/20261206T142117_839586Z/rodadas.csv), [ordem das descobertas](resultados/rainhas/20261206T142117_839586Z/descobertas.csv) e [resumo](resultados/rainhas/20261206T142117_839586Z/resumo.json). A consolidação no relatório fica para a etapa 6.

## Etapa 5A — LRS em 50 dimensões

**Modelo** `gpt-6.2-sol`, esforço médio. Depende da etapa 2. A rodada de integração usa a função da [etapa 5B](PLANEJAMENTO_PESSOA_2.md#etapa-5b--genético-real-e-comparação-em-50-dimensões).

- [x] Confirmar que os testes em 2D continuam passando.
- [x] Validar o LRS de `continua.py` com semente fixa em 50 dimensões, respeitando limites e orçamento de avaliações.
- [ ] Entregar à Pessoa 2 o ponto de chamada, a configuração e o resultado.
- [ ] Revisar com a Pessoa 2 a análise comparativa.

**Validação no Python 3.15.0.** `python -m unittest discover -s tests` passou com 112 testes, incluindo o novo caso de integração em 50 dimensões. A rodada curta com semente `42` e 100 avaliações foi reproduzida e chegou a `642.913529818951`.

**Ponto de chamada para a Pessoa 2.** O [LRS](busca_otimizacao/continua.py) minimiza a [função compartilhada](busca_otimizacao/comparacao_50d.py) com `cos(πx)` e 50 limites de `[-5.12, 5.12]`. O desvio-padrão `sigma = 0.1` vem da configuração-base da etapa 2. Cada coordenada perturbada que ultrapassa a caixa é ajustada ao limite mais próximo antes da avaliação. Com os parâmetros abaixo, o LRS conta o ponto inicial e usa uma avaliação por iteração até esgotar o orçamento, com a parada por estagnação desativada. Para a bateria, repita a chamada para cada semente usada no genético real.

```python
from busca_otimizacao.comparacao_50d import LIMITES_50D, funcao_50d
from busca_otimizacao.continua import lrs

resultado = lrs(
    funcao_50d, LIMITES_50D, "minimizar", semente=42, sigma=0.1,
    max_avaliacoes=10_000, registrar_historico=True,
)
curva = enumerate(resultado.historico, start=1)
```

O retorno inclui `solucao`, `valor_objetivo`, `iteracoes`, `avaliacoes` e `motivo_parada`. A curva fornece pares de número da avaliação e melhor valor acumulado, começando no ponto inicial. Com `registrar_historico=False`, o histórico fica vazio e o resultado da busca é o mesmo. O [teste de integração](tests/test_continua.py) confere a curva contra os valores realmente avaliados. Para repetir a rodada curta, use `max_avaliacoes=100`.

**Resultado.** A rodada de 10.000 avaliações e 9.999 iterações reduziu o objetivo de `1011.773672570447502` para `479.954856551425848`, com parada `max_avaliacoes`. O erro em relação a `f(0) = 0` foi `479.954856551425848`, acima da tolerância de `1e-6`. A repetição confirmou o mesmo resultado, as 50 coordenadas dentro de `[-5.12, 5.12]` em todas as avaliações e a contagem das chamadas. Consulte a [configuração](resultados/lrs_50d/20261206T192616_320761Z/configuracao.json) e o [registro com a solução](resultados/lrs_50d/20261206T192616_320761Z/rodadas.csv).
