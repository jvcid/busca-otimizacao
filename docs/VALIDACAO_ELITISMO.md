# Validação do executor de elitismo

Data: 05/12/2026. Ambiente desta validação: Python 3.12.16, Linux. Reproduzir no Python 3.15.0 do integrante. Não usar os tempos abaixo como medições do computador do integrante.

## Testes

Comando: `python -m unittest discover -s tests`.

Resultado: **51 testes aprovados**. São os 38 testes anteriores e 13 novos testes do protocolo, estatísticas e executor. Não houve alteração dos operadores ou da evolução em `caixeiro.py` nesta etapa.

## Verificação curta

```powershell
py executar_experimentos_caixeiro.py --populacao 30 --geracoes 20 --max-avaliacoes 600 --rodadas-piloto 2 --rodadas 3
```

Alvo do piloto: 10914.702646. Sucessos Ne=0: 2/3; Ne=2: 3/3. Os sucessos não repetiram gerações; o resumo sinalizou `sem_repeticao`. Este teste verifica o fluxo e não compõe a bateria padrão.

A execução individual anterior também foi repetida com população 30, 50 gerações, torneio 3, Ne=2 e semente 42. Preservou custo inicial 13925.690738, custo final 9815.823507 e 1430 avaliações.

## Bateria padrão

```powershell
py executar_experimentos_caixeiro.py
```

Foram concluídas 20 execuções de piloto e 60 de comparação. Todos os parâmetros e sementes seguem `DECISOES_EXPERIMENTAIS_PESSOA2.md`. O piloto definiu o alvo **6832.091434250673**, salvo antes da comparação. O pacote de atualização inclui os registros desta validação em `evidencias/Elitismo_Python312.zip`; a execução local gera resultados novos em `resultados/elitismo/`.

| Medida | Ne=0 | Ne=2 |
| --- | --- | --- |
| Sucessos | 22/30 | 13/30 |
| Taxa de sucesso | 73,33% | 43,33% |
| Falhas por orçamento | 8 | 17 |
| Falhas por teto de gerações | 0 | 0 |
| Custo mediano na parada | 6818,672667 | 6889,824141 |
| Custo médio na parada | 6920,849158 | 7060,345470 |
| Desvio-padrão amostral do custo | 258,056053 | 336,121776 |
| Avaliações médias | 8690 | 8848,133333 |
| Tempo médio nesta máquina (s) | 0,243994 | 0,243767 |
| Modas das gerações entre os sucessos | 65, 75, 89 e 95; frequência 2 cada | Sem repetição; nenhuma moda informativa |

Nas condições testadas, Ne=0 apresentou maior taxa de sucesso, menor custo mediano e menor média de avaliações. Isso não estabelece superioridade geral do método sem elitismo. Não houve teste de significância; os resultados dependem da instância, alvo, sementes, população, operadores e limites escolhidos. As médias de tempo são próximas e não sustentam uma conclusão robusta de vantagem temporal.

As rodadas pararam ao atingir o alvo ou esgotar o orçamento disponível para uma geração inteira. Assim, o custo final não mede o resultado de todos os grupos depois de consumirem exatamente o mesmo número de avaliações. O limite de 200 gerações não foi atingido nesta bateria.

## Auditoria das saídas

Além dos testes automatizados, foram conferidos os 80 arquivos `resultado.json`:

- Cada rota contém exatamente os índices 1 a 160, sem repetição.
- O ciclo exportado contém 162 posições: origem, 160 visitas e retorno à origem.
- O custo foi recalculado a partir dos pontos 3D e corresponde ao valor salvo.
- Nenhuma rodada ultrapassou 10.000 avaliações.
- A contagem coincide com `100 + geracoes * (100 - Ne)`.
- Nas rodadas com alvo, `geracao_alvo` coincide com a primeira geração do histórico que atingiu o limiar.
- Os hashes dos quatro arquivos de execução correspondem ao código que produziu a bateria.

Os resumos finais foram gerados. Ainda faltam reprodução no ambiente do integrante, figuras, interpretação conjunta e redação final para encerrar a etapa acadêmica.
