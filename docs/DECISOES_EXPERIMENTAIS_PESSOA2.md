# Decisões experimentais da Pessoa 2

Registro de 05/12/2026. Incorporar estas justificativas à metodologia e discutir suas limitações nos resultados e conclusões do relatório. Estas são decisões da equipe; não atribuí-las ao professor.

## Fontes e lacunas

O enunciado da AV3, página 8, solicita a parada do caixeiro por máximo de gerações ou custo aceitável e remete ao slide 31/61. No arquivo `baseTeoricaIAC.pdf` recebido, o tópico correspondente está na página 87, slide 77/108. O slide apresenta o conceito, mas não fornece custo de referência ou tolerância numérica para os pontos do anexo. O integrante informou que também não recebeu esses valores em aula.

A expressão impressa no slide, `Ψ(xi) ≤ |Ψ(x*) − ε|`, não pode ser transposta automaticamente para um custo positivo de minimização: dependendo da referência e da tolerância, exigiria um valor inferior ao próprio ótimo. Como não conhecemos o ótimo desta instância, não substituímos esse valor pelo melhor custo observado nem afirmamos implementar uma garantia de erro em relação ao ótimo.

O domínio da função de 50 variáveis não aparece no enunciado nem foi localizado no material recebido. O domínio `[-5, 5]` do último slide pertence a um exemplo de outra função.

## Domínio da função de 50 variáveis

Adotamos `[-5.12, 5.12]` em cada uma das 50 coordenadas. Trata-se de uma escolha experimental da equipe, já prevista provisoriamente no planejamento, agora mantida por não haver especificação adicional. A caixa é limitada, simétrica e contém a solução de referência `x = 0`.

Preservar a função do enunciado: `f(x) = 10*n + soma(x_i**2 - 10*cos(pi*x_i))`, com `n = 50`. Não substituir `pi` por `2*pi`. Cada parcela pode ser escrita como `x_i**2 + 10*(1 - cos(pi*x_i))`, não negativa. Assim, `f(0) = 0` é o mínimo global de referência dentro da caixa escolhida.

O genético real e o LRS deverão usar exatamente a mesma função, domínio e orçamento. Esta decisão precisa acompanhar a integração com a Pessoa 1. O núcleo genético e a execução individual em 50 dimensões estão implementados. A comparação entre populações e a integração experimental com o LRS continuam pendentes.

## Calibração do alvo do caixeiro

Antes de executar a comparação, definimos a regra do alvo como a mediana dos melhores custos finais de todas as rodadas do piloto. Usamos o mesmo número de sementes para cada configuração de elitismo, evitando calibrar o alvo exclusivamente a partir de uma configuração. A mediana fornece uma referência de desempenho típica do piloto e reduz a influência de resultados extremos.

Esse valor é um **limiar experimental de aceitação**, não um ótimo conhecido, aproximação com erro garantido ou requisito numérico do professor. A regra foi definida antes de observar os resultados da bateria. A mediana não garante uma taxa de sucesso de 50% na comparação, pois as sementes são diferentes.

Procedimento do executor:

1. Salvar `plano.json` antes do piloto, registrando regra, configurações, sementes, ambiente e hashes dos dados e do código.
2. Executar o piloto sem parada por alvo, com as mesmas sementes e limites em cada configuração.
3. Calcular a mediana conjunta, mantendo a precisão numérica completa.
4. Salvar `protocolo.json` com o alvo e seu identificador antes de executar qualquer rodada comparativa.
5. Executar a comparação com novas sementes, mantendo o alvo fixo e os mesmos limites para todos os grupos.

As sementes das duas fases não podem se sobrepor. Não selecionar outro alvo após observar a comparação para favorecer uma configuração. Uma mudança de protocolo deve gerar um experimento novo, com justificativa e divulgação do anterior.

## Configuração padrão

| Parâmetro | Escolha |
| --- | --- |
| Dados | CSV original, 160 destinos e origem fixa; 40 pontos por região |
| População | 100 rotas |
| Torneio | 3 participantes |
| Recombinação | Dois cortes, preservação do trecho e preenchimento sem repetição |
| Mutação | Troca de dois genes, probabilidade de 1% por descendente |
| Elitismo | Ne=0 e Ne=2 |
| Teto de gerações | 200 |
| Teto de avaliações | 10.000, incluindo a população inicial |
| Piloto | 10 sementes por configuração, 10000 a 10009 |
| Comparação | 30 sementes por configuração, 42 a 71 |
| Parada comparativa | Primeiro entre alvo atingido, teto de gerações ou orçamento insuficiente para uma geração completa |

Esses tamanhos e limites são escolhas operacionais para uma comparação local viável e repetida; não foram demonstrados como ótimos. No total, o padrão executa 20 rodadas de piloto e 60 rodadas comparativas. O teste curto usa limites menores apenas para verificar o fluxo e não deve ser misturado à bateria padrão.

As mesmas sementes produzem a mesma população inicial entre configurações, mas as trajetórias aleatórias subsequentes diferem. A ordem de execução das configurações é invertida a cada semente para reduzir um possível efeito sistemático da ordem na medição de tempo.

## Orçamento, tempo e qualidade

Uma avaliação corresponde ao cálculo do custo de uma rota. Custos das elites são reaproveitados. Portanto, uma geração custa `N - Ne` novas avaliações. A matriz de distâncias é construída uma vez por rodada e não conta como avaliação da função de custo de uma rota.

Os tetos são iguais, mas os consumos efetivos podem diferir. Sem alvo, o padrão permite 99 gerações e 10.000 avaliações em Ne=0; em Ne=2 permite 101 gerações e 9.998 avaliações. O executor não cria uma geração parcial para gastar o saldo. Essa diferença deve aparecer na interpretação: há igualdade de limites, não identidade do número de gerações ou de avaliações usadas.

O tempo inclui matriz, população inicial e busca; exclui leitura do CSV, exportação, resumo e mensagens de progresso. Tempos dependem do computador e da versão do Python. Não comparar tempos obtidos em máquinas diferentes como se fossem medições do mesmo ambiente.

Na comparação, a execução para ao atingir o alvo. Logo, os custos finais medem qualidade no momento da parada, não qualidade após consumir todo o orçamento. Avaliar em conjunto taxa de sucesso, avaliações, tempo, custo e dispersão. Uma afirmação específica sobre qualidade ao fim de um orçamento integral exigiria outro experimento, sem parada antecipada.

## Moda, falhas e pares

- Sucesso: custo menor ou igual ao alvo fixado, inclusive na geração zero.
- Falha experimental: alvo não atingido até um dos limites; não significa erro de execução.
- Moda: primeira geração a atingir o alvo, somente entre os sucessos, usando números inteiros sem agrupamento em faixas.
- Empate de frequência máxima: registrar todas as modas e a frequência correspondente.
- Todas as gerações distintas: registrar `sem_repeticao`; não destacar uma delas como moda representativa.
- Nenhum sucesso: lista de modas vazia e indicação `sem_sucessos`.
- Separar quantas rodadas terminaram por teto de gerações e por orçamento.
- Em `pares.csv`, comparar a mesma semente entre Ne=0 e cada Ne>0. A diferença é custo com elites menos custo sem elites; um valor negativo favorece o custo com elites na parada. Essa análise é descritiva, não um teste de significância.

Um erro de configuração ou execução encerra o programa com erro, em vez de ser contado como falha na obtenção do alvo. As saídas já escritas ficam preservadas; só considerar uma bateria completa se os resumos finais tiverem sido gerados.

## Evidências e próximos passos

O núcleo anterior passou nos 38 testes e a rodada do integrante apresentou custo inicial 13925.690738 e final 9815.823507, com população 30, 50 gerações e semente 42. Essa rodada serve como verificação, não como resultado da comparação de elitismo.

A atualização dos experimentos inclui testes da separação de sementes, cálculo do alvo, multimoda, ausência de sucessos, pareamento, reprodução e exportação. Consultar `VALIDACAO_ELITISMO.md` para os comandos e evidências desta versão.

A bateria do caixeiro foi reproduzida no ambiente do integrante e incluída no PR #2, integrado à main. Antes de finalizar a etapa: consolidar a interpretação dos arquivos efetivamente produzidos, preparar as figuras e revisar a conclusão com a dupla. Não declarar superioridade geral do elitismo a partir desta única instância e deste conjunto de parâmetros.

## Genético real: implementação inicial

A função é calculada pela forma equivalente `sum(x_i**2 + 10*(1 - cos(pi*x_i)))`, usando `math.fsum`. Isso mantém a expressão do enunciado e evita subtrair uma soma grande de 500 perto do mínimo. A função compartilhada recebe exatamente 50 valores finitos; a restrição de caixa é validada nos operadores e na produção de candidatos. O mínimo de referência conhecido não é inserido na população inicial.

| Componente | Decisão inicial e justificativa |
| --- | --- |
| População | 50 indivíduos, cada coordenada inicial uniforme e independente na caixa; tamanho configurável para os futuros experimentos |
| Seleção | Torneio de 3 participantes sorteados sem reposição; vence o menor valor objetivo |
| Recombinação | SBX em todos os pares selecionados, com um sorteio independente por coordenada e eta=1, conforme o enunciado |
| Mutação | Probabilidade de 1% por descendente; ao selecionar um descendente, perturbar suas 50 coordenadas com ruídos normais independentes |
| Escala da mutação | Passo 0,01 multiplicado pela largura 10,24 do domínio, produzindo desvio-padrão 0,1024 por coordenada |
| Limites | Saturação: um valor abaixo de -5,12 vira -5,12; um valor acima de 5,12 vira 5,12, tanto após SBX quanto após mutação |
| Elitismo | Preservar 2 indivíduos por padrão, sem reavaliá-los; quantidade configurável |
| Orçamento | Até 10.000 avaliações e 1.000 gerações; contar população inicial e cada filho avaliado |
| Parada por qualidade | Erro no valor objetivo de até 1e-6 em relação a zero; configurável e desativável |

O enunciado exige SBX com eta=1 e mutação gaussiana. População, torneio, chance de mutação, escala, elitismo, orçamento, tolerância e política de limites são escolhas experimentais da equipe. Os valores de mutação seguem como referência o exemplo de representação real dos slides; não são uma exigência numérica da seção 2.3. O eta do SBX é um índice de distribuição e não é o passo da mutação.

A saturação garante candidatos válidos, mas pode concentrar valores nos limites e romper a simetria original dos filhos quando há correção. Não descrevê-la como amostragem uniforme na caixa ou como operador SBX limitado sem alteração.

O resultado do caixeiro não determina qual elitismo será melhor na representação real. Ne=2 é uma configuração inicial, não uma conclusão transferida entre problemas. A escolha final de tamanho da população depende das futuras rodadas comparativas, com o mesmo domínio, sementes e orçamento do LRS.

Não há gerações parciais. Cada geração avalia `N - Ne` filhos, preservando os custos das elites. Com N=50 e Ne=2, 207 gerações consomem `50 + 207*48 = 9986` avaliações; o saldo de 14 não permite outra geração inteira. Esse saldo deve aparecer na análise comparativa. A tolerância se aplica ao valor da função, não a cada coordenada nem à distância euclidiana até zero.

## Medições do genético real

O executor individual registra uma execução com `perf_counter`, sem `tracemalloc`, incluindo inicialização, avaliações, operadores e histórico. A exportação dos arquivos fica fora desse tempo.

Opcionalmente, `--medir-memoria` realiza outra execução com a mesma configuração e semente, sem guardar o histórico. Usa `tracemalloc` para medir o pico de alocações Python durante essa repetição. A trajetória determinística deve produzir a mesma solução, objetivo, gerações, avaliações e parada. O executor verifica essa igualdade.

A repetição de medição não representa mais oportunidades de busca nem altera a solução exportada. Cada execução respeita o próprio orçamento; não somar as avaliações das duas como se pertencessem a uma única execução de otimização. A memória rastreada não equivale ao RSS nem ao consumo total do processo.

Remover o histórico da medição de memória evita que o número de registros de evolução domine a comparação da memória de trabalho dos algoritmos. Na integração com o LRS, ambos precisarão seguir essa política. A coleta de histórico durante a medição de tempo também deve ser coordenada entre os métodos antes de concluir sobre eficiência.

## Evidência inicial em 50 dimensões

Validação em 05/12/2026, Python 3.12.16, Linux: 78 testes aprovados na suíte completa. Foram adicionados 27 testes com valores analíticos da função, dimensões, caixa, fórmulas dos dois ramos do SBX, mutação por descendente, preservação de pais, orçamento por chamadas reais à função, elitismo, paradas, reprodução, medição e arquivos exportados.

Com semente 42, a execução curta de N=30 e 50 gerações reduziu o valor de 764.560608 para 549.561184 usando 1430 avaliações. A execução padrão com N=50 reduziu o mesmo valor inicial para 253.674210 usando 9986 avaliações. O valor inicial coincidiu porque o melhor indivíduo dos primeiros 30 sorteios também foi o melhor entre os primeiros 50 nessa semente.

Não foi atingido o ótimo de referência nem a tolerância nessas execuções. Essa é uma verificação inicial e não permite declarar convergência ao ótimo global ou vantagem sobre LRS. A comparação com o LRS, diferentes tamanhos de população, tabelas e curvas ainda está pendente.

O protocolo do caixeiro produzido no computador do integrante registra Python **3.15.2**, corrigindo a referência inicial a 3.15.0 do planejamento. Registrar sempre a versão efetiva de cada experimento no relatório.

## Comparação entre tamanhos de população do genético real

Bateria definida antes da execução: populações 30, 50 e 100, 30 sementes de 42 a 71, orçamento de 10.000 avaliações, teto de 1.000 gerações e os mesmos operadores e parâmetros da configuração inicial. Manter 2 elites em todas as populações significa variar a proporção de elites (2/N); registrar essa escolha na análise, sem afirmar que todas as proporções foram controladas. Os três tamanhos fornecem uma primeira comparação de configurações menores, intermediárias e maiores, sem afirmar que esgotam as possibilidades.

A ordem das populações gira a cada semente: 30/50/100, 50/100/30, 100/30/50. As sementes são pareadas entre configurações para tornar o protocolo reproduzível. Diferentes tamanhos não compartilham a mesma população inteira ou a mesma trajetória posterior; apenas usam a mesma semente e a mesma regra de geração.

O protocolo é salvo antes das rodadas. A memória, quando solicitada, é medida por repetição separada, sem histórico, com conferência da solução reproduzida. O tempo principal não inclui o rastreamento, a exportação ou as mensagens. Essa medição é descritiva e depende do ambiente; não interpretar pequenas diferenças de tempo como evidência de superioridade.

Sem atingir a tolerância, os padrões consomem:

| População | Gerações completas | Avaliações | Saldo não utilizado |
| --- | --- | --- | --- |
| 30 | 356 | 9998 | 2 |
| 50 | 207 | 9986 | 14 |
| 100 | 101 | 9998 | 2 |

Os limites são iguais, mas o consumo efetivo difere porque não se iniciam gerações parciais. O teste curto, por sua vez, pode parar por gerações antes de se aproximar do orçamento: serve para validar o fluxo e não deve embasar a escolha de tamanho.

As curvas usam a quantidade de avaliações, começando no custo de inicialização da maior população. Para cada ponto da grade, carregar o último melhor valor de uma geração já concluída. Não interpolar linearmente nem usar uma geração que só terminou depois daquele ponto. Depois da parada, manter o último valor observado; a linha constante não significa continuação da busca. A resolução das curvas é limitada pelos registros por geração.

Relatar valor objetivo médio e mediano, desvio-padrão amostral, extremos, sucessos na tolerância, avaliações, tempo e pico de memória Python. O erro objetivo coincide com f(x), pois f(0)=0; a distância euclidiana até o vetor zero é registrada separadamente. O pareamento toma a menor população como referência; diferença negativa significa menor objetivo na população comparada. Não aplicar rótulos de significância estatística sem realizar uma análise específica.

Na consulta aos repositórios `jvcid/busca-otimizacao` e `tarsopauloneto/busca-otimizacao`, em 05/12/2026, não foi localizada a implementação do LRS. Esta bateria contém apenas o genético real e registra `lrs_incluido: false`. A comparação final entre métodos permanece pendente. Não tratar essa ausência como falha do algoritmo LRS nem atribuir a ele métricas produzidas por outro código.

Para integrar o LRS, confirmar a função de entrada, configuração e formato de retorno da Pessoa 1. Conforme o planejamento, ele deverá receber a função `funcao_50d`, os pares de limites `LIMITES_50D`, sentido de minimização, semente e orçamento. Cada avaliação inicial e candidata deverá ser contada, com os limites respeitados. A tolerância, tratamento de limites, registro de evolução e política de medição precisam ser compatibilizados antes da bateria entre métodos.

### Validação local da bateria de populações

Execução em 05/12/2026, Python 3.12.16, Linux, comando `python executar_experimentos_50d.py --medir-memoria`. Concluídas 90 rodadas e suas 90 repetições instrumentadas. O integrante confirmou que o LRS da Pessoa 1 ainda não está pronto.

| População | Objetivo médio | Objetivo mediano | Desvio-padrão amostral | Tempo médio local (s) | Pico médio Python (bytes) | Sucessos |
| --- | --- | --- | --- | --- | --- | --- |
| 30 | 321,685261 | 317,233215 | 47,110811 | 0,358098 | 108417,07 | 0/30 |
| 50 | 271,717085 | 271,968472 | 52,632443 | 0,371988 | 177045,87 | 0/30 |
| 100 | 266,041451 | 260,850616 | 34,614441 | 0,408700 | 348541,33 | 0/30 |

Nessa bateria, N=100 apresentou o menor objetivo mediano e N=30 consumiu menos memória rastreada. N=50 é um candidato a compromisso entre qualidade e memória: teve mediana aproximadamente 4,3% maior que N=100, usando aproximadamente 50,8% da memória rastreada daquela configuração. Essa interpretação é descritiva, restrita ao protocolo, sem afirmação de diferença estatisticamente significativa. A avaliação final deve considerar também o LRS e os resultados reproduzidos no computador do integrante.

Todas as rodadas terminaram por orçamento. Nenhuma atingiu a tolerância de 1e-6 ou o ótimo zero. Os tempos foram medidos em uma sessão de desenvolvimento, sem isolamento de carga do sistema; são referências locais, não uma conclusão robusta de velocidade. Não misturar esses tempos com os do Windows do integrante.

Foram conferidas as 90 soluções de 50 coordenadas: caixa, custo recalculado, contagem de avaliações, semente, protocolo e memória medida. Também foram conferidos os 300 pontos agregados da grade de avaliações contra os históricos de cada rodada. A suíte completa passou em 89 testes.

Reproduzir com o mesmo comando no ambiente do integrante e preservar a pasta completa de resultados. Os CSVs de curva são insumos para figuras posteriores; ainda faltam os gráficos finais e a integração com o LRS.


## Consolidação das baterias do integrante — 06/12/2026

As figuras em `figuras/` e o texto `RELATORIO_PESSOA2.md` usam exclusivamente resultados do Windows, Python 3.15.2. A bateria do caixeiro contém 60 rodadas comparativas e 20 de piloto. A de 50 dimensões contém 90 rodadas, com 30 por população, e protocolo `caa68e8488c3bb3b3eb0617c8ae3f69775bf77fe196dc78d203165f568af6591`. Os quatro hashes de código desse protocolo coincidem com a implementação publicada. As referências anteriores à validação Linux permanecem como histórico de desenvolvimento, não como fonte das tabelas finais do integrante.

No caixeiro, Ne=0 obteve 22/30 sucessos e Ne=2, 13/30. As modas para Ne=0 são 65, 75, 89 e 95, frequência 2; Ne=2 não apresentou repetição de gerações entre os sucessos. A melhor rota da comparação custa 6700,009089, Ne=0, semente 43; não confundir com o melhor custo do piloto ou com o ótimo desconhecido.

Em 50 dimensões, as medianas de N=30/50/100 foram 317,233215; 271,968472; 260,850616. Tempos médios no Windows: 0,519928; 0,563288; 0,628578 s. Picos médios Python: 105,53; 172,57; 340,07 KiB. Nenhuma rodada atingiu 1e-6. N=50 é uma escolha de compromisso entre as configurações testadas: objetivo mediano 4,26% maior que N=100, com 49,25% menos pico médio Python e 10,39% menos tempo médio. Não é uma escolha universal ou uma conclusão contra LRS, ainda não integrado.

O gráfico de convergência usa último valor conhecido em grade de avaliações, mediana e quartis 25–75%. Valores são mantidos após a parada apenas para alinhamento. Essas faixas são dispersão, não intervalos de confiança. Cada manifesto de figuras registra hashes dos arquivos utilizados, protocolo e valores agregados. As interpretações são descritivas, sem alegar significância estatística.
