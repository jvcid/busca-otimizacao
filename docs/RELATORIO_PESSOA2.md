# Algoritmos genéticos para o caixeiro viajante 3D e a otimização em 50 dimensões

João Victor Martins Cid

Universidade de Fortaleza

Ciência da Computação

Inteligência Artificial, Trabalho AV3

Professor Paulo Cirillo Souza Barbosa

6 de dezembro de 2026

## Resumo

Este estudo apresenta a implementação de dois algoritmos genéticos em Python. O primeiro procura uma rota de baixo custo para o caixeiro viajante em três dimensões. O segundo otimiza uma função de 50 variáveis com representação real. No caixeiro, foram comparadas configurações sem elitismo e com preservação de dois indivíduos. O alvo de custo foi definido em um experimento piloto e mantido durante a comparação. A configuração sem elitismo atingiu esse alvo em 22 de 30 rodadas, enquanto a configuração com duas elites atingiu o alvo em 13. Na função de 50 variáveis, foram avaliadas populações de 30, 50 e 100 indivíduos. A população de 100 apresentou a menor mediana do valor final, mas a de 50 ofereceu uma alternativa de menor consumo de tempo e memória. Nenhuma rodada dessa função atingiu a tolerância adotada em relação ao ótimo. As conclusões se limitam à instância, aos parâmetros e ao orçamento avaliados.

Palavras chave: algoritmos genéticos, caixeiro viajante, elitismo, otimização contínua.

## 1. Introdução

Problemas de otimização podem ter um número de soluções grande demais para que todas sejam examinadas. Os algoritmos genéticos procuram soluções por meio de uma população de candidatos, utilizando seleção, recombinação e mutação ao longo das gerações.

Este estudo corresponde aos blocos do caixeiro viajante e do genético com representação real solicitados no trabalho. No primeiro, o objetivo é encontrar uma trajetória subótima e analisar o efeito do elitismo. No segundo, o objetivo é avaliar como o tamanho da população influencia a qualidade da solução e o custo computacional em 50 dimensões.[^1]

Os métodos e seus operadores foram implementados no projeto. As bibliotecas de apoio foram utilizadas para operações elementares, leitura e gravação de dados, testes e construção dos gráficos. A comparação com Local Random Search, chamado LRS, ainda não faz parte dos resultados apresentados, pois depende da integração da implementação do outro integrante.

## 2. Metodologia

### 2.1. Representação do caixeiro e operadores

Foi utilizado o arquivo CaixeiroGruposGA.csv disponibilizado para o trabalho. Ele contém 160 pontos de visita, distribuídos em quatro regiões com 40 pontos cada, além da origem em (0, 0, 0). A quantidade de pontos por região atende ao intervalo solicitado, maior que 30 e menor que 60. A origem é identificada pelo grupo zero e aparece na linha 120 do arquivo.

Cada indivíduo representa uma ordenação dos 160 destinos, sem repetição. O custo corresponde à soma das distâncias euclidianas em três dimensões, incluindo a saída e o retorno à origem. As regiões identificam os grupos do arquivo, mas não foi imposta a visita consecutiva de todos os pontos de uma mesma região. As distâncias foram calculadas previamente e armazenadas em uma matriz simétrica.

A população inicial foi formada por ordenações aleatórias. A seleção utiliza torneios de três indivíduos. Na recombinação, dois cortes delimitam um trecho de um dos pais, que é preservado no filho. As posições restantes são preenchidas na ordem do outro pai, excluindo pontos já presentes. A mutação tem probabilidade de 1% por descendente e troca duas posições da rota.

Foram comparados Ne=0 e Ne=2. O símbolo Ne representa a quantidade de melhores indivíduos preservados na geração seguinte. Mesmo na configuração sem elitismo, o programa registra a melhor rota já encontrada para apresentar o resultado, sem reinserção automática na população.

| Parâmetro | Configuração |
| --- | --- |
| População | 100 indivíduos |
| Elitismo | Ne=0 e Ne=2 |
| Seleção | Torneio de três participantes |
| Mutação | Troca de duas posições, com probabilidade de 1% |
| Limite de gerações | 200 |
| Orçamento | 10.000 avaliações por rodada |
| Piloto | 10 rodadas por configuração |
| Comparação | 30 rodadas por configuração |

### 2.2. Alvo experimental e critérios de parada

O enunciado solicita que o algoritmo pare ao atingir um custo aceitável, mas o material consultado não fornece um valor numérico para a instância utilizada. Os slides apresentam uma regra geral de aceitação, sem indicar o ótimo dos pontos fornecidos. Por isso, foi necessário estabelecer um alvo experimental e registrar essa decisão, sem atribuir ao professor um valor que não foi informado.[^2]

A regra adotada foi utilizar a mediana dos melhores custos finais de 20 rodadas piloto, sendo dez para cada configuração de elitismo. O piloto não utilizou parada por custo alvo. A mediana obtida foi 6832,091434250673. Esse valor foi registrado antes da comparação e permaneceu fixo nas rodadas seguintes.

As sementes do piloto foram de 10000 a 10009. A comparação utilizou sementes de 42 a 71, sem sobreposição com o piloto. A ordem das configurações foi alternada entre as rodadas. A separação evita escolher o alvo depois de observar qual configuração seria favorecida. Atingir esse alvo não significa encontrar o ótimo da instância.

A execução termina ao atingir o alvo, alcançar o limite de gerações ou não possuir avaliações suficientes para outra geração completa. A população inicial entra na contagem de avaliações. As elites mantêm seu custo conhecido, de modo que cada nova geração consome N−Ne avaliações. O orçamento de avaliações foi adotado como limite adicional para comparar o esforço de busca.

A moda da geração de sucesso foi calculada somente entre as rodadas que atingiram o alvo. As falhas foram contabilizadas separadamente. Como existe parada antecipada, o custo final representa a qualidade no momento da parada, sem pressupor que todas as rodadas tenham consumido o orçamento inteiro.

### 2.3. Genético com representação real

Foi utilizada a função de 50 variáveis apresentada no enunciado, preservando o termo cos(πxᵢ):

f(x) = Σᵢ₌₁⁵⁰ [xᵢ² + 10(1 − cos(πxᵢ))].

Cada parcela é não negativa e o vetor zero produz f(0)=0. Assim, zero é o valor ótimo de referência. Como não foi identificado um domínio específico para essa função no material consultado, foi adotado o intervalo [−5,12, 5,12] para cada coordenada. Essa é uma decisão experimental, que deverá ser mantida na comparação posterior com o LRS. O vetor ótimo não foi inserido na população inicial.

Cada indivíduo possui 50 números reais, inicialmente sorteados de forma uniforme e independente no domínio. A seleção usa torneios de três participantes. A recombinação utiliza SBX com η=1 em todos os pares selecionados, com sorteio independente por coordenada. A mutação gaussiana ocorre com probabilidade de 1% por descendente. Quando selecionado, o indivíduo recebe perturbações independentes em suas 50 coordenadas, com desvio padrão de 0,1024. Valores fora do domínio são limitados às suas extremidades.

Foram avaliadas populações de 30, 50 e 100 indivíduos, mantendo duas elites. Cada tamanho foi executado com 30 sementes, de 42 a 71. A ordem dos tamanhos foi alternada entre as rodadas. O limite foi de 1.000 gerações e 10.000 avaliações, com tolerância de f(x)≤10⁻⁶. A manutenção de duas elites faz sua proporção variar conforme o tamanho da população. Essa condição faz parte das configurações comparadas.

### 2.4. Medições e validação

As baterias analisadas foram executadas em Windows 11 com Python 3.15.2. O tempo foi medido durante a inicialização e a busca, incluindo o registro do histórico e excluindo a gravação dos arquivos de saída. Para o genético real, a memória foi medida em uma repetição separada, com a mesma semente e sem armazenamento do histórico, utilizando tracemalloc. O programa verifica se essa repetição reproduz a solução e os indicadores da execução principal.

A medida de memória corresponde ao pico de alocações Python rastreadas, não à memória total do processo. As duas execuções servem a medições diferentes e não são somadas como uma busca com orçamento dobrado. O mesmo procedimento deverá ser aplicado ao LRS.

A suíte passou em 89 testes. Também foram conferidos os custos das 60 rotas comparativas do caixeiro e os valores das 90 soluções da função contínua. As rodadas curtas de verificação não entraram nas estatísticas. Os gráficos de evolução usam o último valor conhecido até cada posição de uma grade comum de avaliações. Quando uma rodada termina, seu valor final é mantido apenas para alinhar as curvas, sem simular melhorias posteriores.

## 3. Resultados

### 3.1. Caixeiro viajante e elitismo

Na bateria completa, a configuração sem elitismo atingiu o alvo em 22 rodadas. Com duas elites, foram 13. As oito falhas de Ne=0 e as 17 falhas de Ne=2 ocorreram por esgotamento do orçamento disponível para uma nova geração. Nenhuma rodada comparativa terminou pelo limite de gerações.

| Indicador | Ne=0 | Ne=2 |
| --- | --- | --- |
| Sucessos | 22 de 30 | 13 de 30 |
| Taxa de sucesso | 73,33% | 43,33% |
| Custo mediano | 6818,672667 | 6889,824141 |
| Custo médio | 6920,849158 | 7060,345470 |
| Desvio padrão amostral | 258,056053 | 336,121776 |
| Melhor custo comparativo | 6700,009089 | 6779,379726 |
| Avaliações médias | 8690,00 | 8848,13 |
| Tempo médio em segundos | 0,419075 | 0,418758 |

Sem elitismo, as gerações 65, 75, 89 e 95 ocorreram duas vezes cada entre os sucessos, formando quatro modas. Com duas elites, as 13 gerações de sucesso foram distintas. Nesse caso, não há uma moda representativa. A taxa de sucesso deve acompanhar essa análise, pois considerar apenas as rodadas bem sucedidas esconderia as diferenças na quantidade de falhas.

![Figura 1. Taxa de sucesso e frequência das gerações de sucesso. Fonte: resultados da bateria do caixeiro no Windows.](figuras/caixeiro_sucessos.png)

A configuração sem elitismo apresentou maior taxa de sucesso e menor custo mediano na parada. Os tempos médios foram próximos, sem evidência suficiente para atribuir vantagem computacional a uma das configurações. Esse resultado não demonstra que o elitismo seja desnecessário em outras instâncias ou condições. A diversidade da população não foi medida, portanto uma explicação baseada em sua perda permaneceria uma hipótese.

A melhor rota da fase comparativa foi encontrada com Ne=0 e semente 43, com custo 6700,009089. Ela contém os 160 destinos e o retorno à origem. Essa é a melhor rota da comparação, não de todas as execuções incluindo o piloto, nem uma rota certificada como ótima.

![Figura 2. Melhor rota entre as 60 rodadas comparativas. Fonte: resultado de Ne=0 com semente 43.](figuras/caixeiro_rota.png)

### 3.2. Tamanhos de população em 50 dimensões

Nenhuma das 90 rodadas atingiu a tolerância de 10⁻⁶. Todas terminaram por orçamento de avaliações. A população de 100 apresentou a menor mediana e a menor dispersão amostral. A população de 50 produziu o menor valor individual, mas também apresentou maior dispersão. Por isso, o melhor resultado isolado não foi usado como único critério de comparação.

| N | Mediana de f(x) | Média de f(x) | Desvio padrão | Melhor valor |
| --- | --- | --- | --- | --- |
| 30 | 317,233215 | 321,685261 | 47,110811 | 237,447655 |
| 50 | 271,968472 | 271,717085 | 52,632443 | 155,834809 |
| 100 | 260,850616 | 266,041451 | 34,614441 | 192,362273 |

Como o valor ótimo é zero, o erro no objetivo coincide com f(x). A distância euclidiana média entre a solução e o vetor ótimo foi de 16,071120 para N=30, 15,133524 para N=50 e 14,279983 para N=100. Essa distância entre vetores é diferente do erro no valor da função.

![Figura 3. Distribuição do valor final nas 30 rodadas de cada população. Fonte: bateria de 50 dimensões no Windows.](figuras/populacoes_qualidade.png)

| N | Gerações | Avaliações | Tempo médio em segundos | Pico médio Python em KiB |
| --- | --- | --- | --- | --- |
| 30 | 356 | 9998 | 0,519928 | 105,53 |
| 50 | 207 | 9986 | 0,563288 | 172,57 |
| 100 | 101 | 9998 | 0,628578 | 340,07 |

Os consumos de avaliações ficaram próximos, mas não idênticos, porque o algoritmo executa gerações completas. Com duas elites, cada geração avalia N−2 descendentes. Assim, sobraram duas avaliações para N=30 e N=100 e 14 para N=50. Comparar somente o número de gerações ocultaria essa diferença no custo de cada geração.

![Figura 4. Evolução do melhor valor por orçamento de avaliações. As linhas mostram medianas e as faixas mostram os quartis de 25% a 75%. Fonte: históricos da bateria de 50 dimensões no Windows.](figuras/populacoes_convergencia.png)

As populações menores reduziram o objetivo mais rapidamente no início. A população de 100 alcançou a melhor mediana perto do fim do orçamento. As faixas dos gráficos descrevem a dispersão entre rodadas e não são intervalos de confiança. A comparação é descritiva, sem teste de significância estatística.

Entre as configurações avaliadas, N=50 oferece uma alternativa de equilíbrio. Sua mediana foi 4,26% maior que a de N=100, enquanto o pico médio de memória Python foi 49,25% menor e o tempo médio foi 10,39% menor. Se a prioridade for a menor mediana final, os resultados favorecem N=100. Se a prioridade for reduzir o consumo medido, N=30 foi o menor, com perda de qualidade típica. A escolha depende da importância atribuída a esses critérios.

## 4. Conclusões

O algoritmo do caixeiro encontrou rotas válidas e permitiu analisar o elitismo nas condições propostas. A configuração sem preservação de elites atingiu o alvo experimental com maior frequência. A definição desse alvo por um piloto separado tornou possível avaliar sucesso e moda de gerações, mantendo explícito que o limiar não foi fornecido pelo professor e não representa um ótimo conhecido.

No genético real, N=100 apresentou a menor mediana final, enquanto N=50 ofereceu uma relação favorável entre qualidade, tempo e memória entre as configurações avaliadas. Nenhuma rodada atingiu a tolerância em relação ao ótimo, portanto os resultados mostram melhora da função objetivo, sem demonstrar convergência ao mínimo global.

A comparação entre métodos permanece pendente. Para concluir essa comparação, será necessário integrar o LRS e executar as medições com a mesma função, domínio, sementes, orçamento e política de tempo e memória. As conclusões atuais se restringem aos algoritmos genéticos e não permitem afirmar superioridade sobre o método ainda não avaliado.

## Referências

BARBOSA, Paulo Cirillo Souza. Trabalho AV3: Busca e Otimização Meta Heurística. Universidade de Fortaleza, disciplina de Inteligência Artificial, 2026. Seções 2.2 e 2.3 e orientações para o relatório, páginas 7 e 8.

BASE TEÓRICA IAC. Material de aula fornecido na disciplina. Arquivo baseTeoricaIAC.pdf. Critério de parada na página 87, recombinação SBX e mutação gaussiana nas páginas 110, 114 e 115. Sem data indicada no material consultado.

CID, João Victor Martins. Resultados experimentais dos algoritmos genéticos. Bateria de elitismo de 5 de dezembro de 2026, identificador 20261205T192011_747210Z. Bateria de populações de 6 de dezembro de 2026, identificador 20261206T152721_759669Z. Protocolos, históricos e resultados individuais preservados nos arquivos do projeto.

[^1]: Paulo Cirillo Souza Barbosa, Trabalho AV3: Busca e Otimização Meta Heurística, Universidade de Fortaleza, 2026, páginas 7 e 8.
[^2]: Base Teórica IAC, material de aula fornecido em PDF, página 87. O enunciado faz referência ao slide 31/61, enquanto o arquivo consultado apresenta o critério no slide 77/108.
