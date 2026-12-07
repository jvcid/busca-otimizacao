::: {custom-style="Centered"}

**UNIVERSIDADE DE FORTALEZA**  
**CURSO DE CIÊNCIA DA COMPUTAÇÃO**

<br><br><br>

**PAULO DE TARSO NETO**  
RA 2410522

**JOÃO VICTOR MARTINS CID**  
RA 2410447

<br><br><br>

# BUSCA E OTIMIZAÇÃO META HEURÍSTICA

## Implementação e análise de métodos de busca e algoritmos genéticos

Trabalho AV3 da disciplina de Inteligência Artificial  
Professor Paulo Cirillo Souza Barbosa

<br><br>

Repositório de Paulo de Tarso Neto  
https://github.com/tarsopauloneto/busca-otimizacao

Repositório integrado de João Victor Martins Cid  
https://github.com/jvcid/busca-otimizacao

<br><br><br>

Fortaleza  
2026

:::

\newpage

## Resumo

Este trabalho implementa e analisa métodos de busca contínua, têmpera simulada e algoritmos genéticos em problemas combinatórios e contínuos. A primeira etapa compara Hill Climbing, Local Random Search e Global Random Search em seis funções de duas variáveis, com cem rodadas por configuração. A segunda usa têmpera simulada para encontrar as 92 soluções distintas do problema das oito rainhas. A terceira aplica um algoritmo genético ao caixeiro viajante tridimensional com 160 destinos e avalia o efeito da preservação de duas elites. A última compara um algoritmo genético real com o Local Random Search em uma função de 50 variáveis, para populações de 30, 50 e 100 indivíduos. As buscas contínuas atingiram a tolerância em parte das configurações, mas não em todas as funções. A têmpera simulada encontrou as 92 soluções de oito rainhas em 427 tentativas. No caixeiro, a configuração sem elitismo atingiu o alvo experimental em 22 das 30 rodadas, enquanto a configuração com duas elites obteve 13 sucessos. Na comparação em 50 dimensões, os genéticos produziram valores finais menores que o LRS na maioria dos pares de sementes, enquanto o LRS consumiu menos tempo e memória. Os resultados descrevem os protocolos executados e não estabelecem superioridade geral dos métodos.

**Palavras chave:** busca meta heurística, algoritmos genéticos, têmpera simulada, otimização contínua.

## 1. Introdução

Problemas de otimização procuram uma solução que minimize ou maximize uma função objetivo dentro de um domínio definido. Quando o espaço de busca é grande, a enumeração completa pode se tornar impraticável. Métodos meta heurísticos exploram esse espaço por meio de regras de busca e critérios de aceitação que reduzem o custo de procurar uma solução adequada.

O trabalho avalia quatro blocos solicitados no enunciado da AV3. O primeiro compara Hill Climbing, Local Random Search e Global Random Search em seis funções contínuas. O segundo aplica têmpera simulada ao problema das oito rainhas. O terceiro usa algoritmo genético para o caixeiro viajante em três dimensões. O quarto utiliza um algoritmo genético com representação real para minimizar uma função de 50 variáveis e o compara ao LRS. Os problemas, operadores e critérios gerais seguem o enunciado da disciplina [1] e os materiais de aula consultados [2].

A implementação foi dividida entre os integrantes. Paulo de Tarso Neto desenvolveu as seis funções contínuas, os métodos Hill Climbing, LRS e GRS, a têmpera simulada para oito rainhas e a validação do LRS em 50 dimensões. João Victor Martins Cid desenvolveu o carregador dos dados e o algoritmo genético do caixeiro, o algoritmo genético real, as baterias de elitismo e tamanho populacional, e a comparação pareada com o LRS. O código de Paulo está no repositório indicado na capa. A integração das implementações e os experimentos de João estão no repositório de João [3, 4].

## 2. Metodologia

### 2.1. Funções contínuas

Foram implementadas as seis funções bidimensionais do enunciado. A tabela 1 resume o sentido de busca, o domínio e o valor de referência utilizado. As expressões são apresentadas na mesma ordem do enunciado.

**Tabela 1. Funções utilizadas, domínios e valores de referência**

| Função | Expressão | Objetivo | Domínio por variável | Referência |
| --- | --- | --- | --- | --- |
| F1 | x₁² + x₂² | Minimizar | x₁ e x₂ em [−100, 100] | 0 |
| F2 | exp[−(x₁² + x₂²)] + 2 exp[−((x₁ − 1,7)² + (x₂ − 1,7)²)] | Maximizar | x₁ em [−2, 4], x₂ em [−2, 5] | 2,003116746063 |
| F3 | −20 exp[−0,2 √((x₁² + x₂²) / 2)] − exp[(cos(2πx₁) + cos(2πx₂)) / 2] + 20 + e | Minimizar | x₁ e x₂ em [−8, 8] | 0 |
| F4 | x₁² − 10 cos(2πx₁) + 10 + x₂² − 10 cos(2πx₂) + 10 | Minimizar | x₁ e x₂ de −5,12 até 5,12 | 0 |
| F5 | x₁ cos(x₁) / 20 + 2 exp[−x₁² − (x₂ − 1)²] + 0,01x₁x₂ | Maximizar | x₁ e x₂ em [−10, 10] | 2,000449969062 |
| F6 | x₁ sin(4πx₁) − x₂ sin(4πx₂ + π) + 1 | Maximizar | x₁ e x₂ em [−1, 3] | 6,252410380629 |

As referências de F1, F3 e F4 são zero. Em F2 e F6, as referências numéricas foram obtidas por redução da busca a uma dimensão e refinamento numérico. Em F5, o ponto de referência foi identificado por busca em grade e refinamento do gradiente. As interpretações das expressões seguem o enunciado e os gráficos fornecidos. Em F2, o segundo expoente foi interpretado como a soma dos quadrados das diferenças para 1,7. Em F3, os termos constantes ficam fora da exponencial dos cossenos. Essas leituras estão documentadas com seus métodos de verificação no projeto [5].

### 2.2. Busca contínua

Hill Climbing inicia no limite inferior de cada variável e sorteia candidatos dentro de uma vizinhança de abertura ε. A primeira melhora estrita é aceita, com até dez candidatos por iteração. O LRS começa com ponto uniforme no domínio e perturba cada coordenada do melhor ponto conhecido por ruído gaussiano com desvio padrão σ. O GRS sorteia cada novo candidato uniformemente em toda a caixa e mantém o melhor observado. Candidatos fora dos limites são ajustados ao limite mais próximo.

A bateria base usou ε = 0,1 e σ = 0,1. Foram executadas cem rodadas para cada método e função, com sementes de 42 a 141, limite de mil iterações e parada após duzentas iterações sem melhora. A varredura de ε testou 0,01, 0,025, 0,05, 0,1, 0,2 e 0,4. A varredura de σ testou 0,01, 0,025, 0,05, 0,1, 0,2, 0,4 e 0,8. O GRS não possui parâmetro σ na definição estudada e, por isso, não foi incluído na varredura desse parâmetro.

O sucesso foi definido pela diferença absoluta de até 0,0001 entre o valor observado e o valor de referência. A moda foi calculada após arredondamento a quatro casas decimais. Todos os empates foram preservados. Quando nenhum valor arredondado se repetiu, o resumo registrou ausência de moda única. O critério e as referências numéricas foram aplicados igualmente às cem rodadas de cada configuração [5].

### 2.3. Têmpera simulada para oito rainhas

Cada solução candidata é um vetor de oito valores inteiros. O índice representa a coluna e o valor representa a linha da rainha naquela coluna. A aptidão maximizada é 28 − h(x), em que h(x) conta os pares de rainhas que se atacam na mesma linha ou diagonal. A aptidão máxima é 28.

Cada tentativa começa com um vetor aleatório. O vizinho muda a linha de uma rainha em uma coluna sorteada. A temperatura inicial é 2,0 e, após cada iteração, é multiplicada por 0,995. Melhoras e empates são aceitos. Uma piora de valor Δ é aceita com probabilidade exp(Δ/T). Cada tentativa termina ao encontrar aptidão 28 ou ao alcançar duas mil iterações. As sementes foram incrementadas a partir de 42 e a busca foi reiniciada até encontrar as 92 soluções distintas indicadas no enunciado [1].

Depois da busca, as soluções encontradas foram comparadas a uma enumeração independente de permutações de linhas. Essa validação não participou da busca e foi usada para verificar que as 92 configurações eram válidas e distintas.

### 2.4. Algoritmo genético para o caixeiro viajante tridimensional

O arquivo de entrada contém 161 registros sem cabeçalho. Um registro é a origem, localizada em (0, 0, 0), e os outros 160 são destinos. Os destinos estão divididos em quatro grupos com 40 pontos. Assim, cada região atende à condição 30 < Npontos < 60 do enunciado. A origem permanece fixa e cada indivíduo representa uma permutação dos destinos.

O custo da rota é a soma das distâncias euclidianas tridimensionais entre pontos consecutivos, incluindo a saída e o retorno à origem. As distâncias foram calculadas previamente em uma matriz simétrica. A população inicial contém permutações aleatórias. A seleção usa torneio de três indivíduos. A recombinação preserva um trecho delimitado por dois cortes de um dos pais e completa as posições restantes com a ordem do outro pai, sem repetir destinos. A mutação, aplicada com probabilidade de 1% por descendente, troca dois genes.

As baterias compararam Ne = 0 e Ne = 2, em que Ne é o número de melhores indivíduos preservados na geração seguinte. Em ambas, a população foi de 100 indivíduos, com limite de 200 gerações e dez mil avaliações. O orçamento foi adotado para controlar o custo de busca. O critério de parada por custo aceitável do enunciado não especifica um valor numérico para esta instância. Por isso, o alvo experimental foi definido antes da comparação como a mediana dos melhores custos finais de vinte rodadas piloto, dez por configuração. O alvo calculado foi 6832,091434250673. Ele não é um ótimo conhecido nem um valor atribuído ao professor [1, 6].

As sementes 10000 a 10009 foram reservadas ao piloto. A comparação utilizou as sementes 42 a 71. As falhas por orçamento foram contadas separadamente dos sucessos. A geração da primeira solução que atingiu o alvo foi registrada apenas nas rodadas bem sucedidas.

### 2.5. Algoritmo genético real e comparação com LRS em 50 dimensões

O problema contínuo usa a função

**f(x) = Σᵢ₌₁⁵⁰ [xᵢ² + 10(1 − cos(πxᵢ))].**

Cada parcela é não negativa e o vetor zero produz f(0) = 0. Esse é o ótimo de referência. O enunciado não fixa o domínio para o caso de 50 variáveis. Foi adotado o intervalo [−5,12, 5,12] para cada coordenada, decisão registrada antes da comparação [1, 6].

O genético real inicializa cada coordenada uniformemente no domínio. A seleção usa torneios de três indivíduos e preserva duas elites. A recombinação SBX usa η = 1. A mutação gaussiana tem probabilidade de 1% por descendente e desvio padrão 0,1024 em cada coordenada selecionada. Valores fora do domínio são limitados à fronteira. Foram comparadas populações de 30, 50 e 100 indivíduos.

O LRS utiliza o mesmo domínio e função, com σ = 0,1. A comparação integrada executou 30 rodadas com sementes pareadas de 42 a 71 para o LRS e para cada tamanho populacional. O orçamento máximo foi de dez mil avaliações por rodada. A tolerância de sucesso foi f(x) ≤ 10⁻⁶. O algoritmo genético termina somente após gerações completas, por isso algumas configurações usam um pouco menos que o teto de avaliações.

O tempo foi medido durante inicialização e busca com histórico. A memória foi medida em uma execução separada, com a mesma semente e sem histórico, por meio de tracemalloc. Essa métrica representa as alocações Python rastreadas, não o consumo total do processo. A comparação integrada foi executada em Linux com Python 3.12.16. As baterias anteriores do caixeiro e da comparação isolada entre populações foram executadas em Windows com Python 3.15.2. Os tempos e picos de memória desses ambientes não são comparáveis diretamente.

### 2.6. Implementação e validação

Os métodos solicitados foram implementados no projeto. As bibliotecas foram usadas para operações matemáticas elementares, leitura e gravação de arquivos, testes e geração dos gráficos. As baterias de funções contínuas e oito rainhas foram executadas no Windows 11 com Python 3.15.0. As baterias do caixeiro e do genético real foram executadas no Windows 11 com Python 3.15.2. A comparação integrada com o LRS foi executada em Linux com Python 3.12.16. O registro da Pessoa 1 informa 112 testes aprovados na validação que integrou as funções contínuas, a têmpera simulada e o LRS em 50 dimensões. O registro da Pessoa 2 informa 89 testes aprovados no bloco genético real antes da comparação integrada. Esses números correspondem a etapas distintas e não são apresentados como uma única execução final da suíte após a integração [3, 4, 5, 6].

## 3. Resultados

### 3.1. Busca nas funções contínuas

A tabela 2 mostra a mediana do valor final nas cem rodadas da configuração base. Entre parênteses está o número de sucessos. Como há problemas de minimização e maximização, a leitura de cada valor considera o sentido definido na tabela 1.

**Tabela 2. Mediana do valor final e sucessos na busca contínua**

| Função | Hill Climbing | LRS | GRS |
| --- | ---: | ---: | ---: |
| F1 | 8892,8728 (0) | 1702,3932 (13) | 25,2114 (0) |
| F2 | 1,0064 (0) | 2,0029 (32) | 1,9595 (0) |
| F3 | 15,9590 (0) | 11,8123 (0) | 2,6967 (0) |
| F4 | 49,7479 (0) | 16,9191 (0) | 2,7102 (0) |
| F5 | 1,4370 (0) | 0,9765 (8) | 1,5432 (0) |
| F6 | 1,0000 (0) | 3,2459 (0) | 5,2400 (0) |

A tabela 3 apresenta a moda das cem soluções finais de cada configuração, com os valores agrupados a quatro casas decimais e sua frequência entre parênteses. Quando há vários valores modais, todos são informados. A expressão sem repetição indica que os cem valores arredondados ocorreram uma vez cada.

**Tabela 3. Moda das soluções finais na configuração base**

| Função | Hill Climbing | LRS | GRS |
| --- | --- | --- | --- |
| F1 | Sem repetição | 0,0000 (9) | Sem repetição |
| F2 | 1,0064 (100) | 1,0064 (29) | 1,9205, 1,9804 e 1,9947 (2 cada) |
| F3 | 15,9590 (53) | 7,1813, 10,6458, 12,6330 e 13,5977 (2 cada) | Sem repetição |
| F4 | 49,7478 (14) | 16,9529 e 24,8739 (2 cada) | Sem repetição |
| F5 | 1,4370 (96) | 0,5316 (35) | Sem repetição |
| F6 | 1,0000 (100) | 1,7725, 2,2561, 2,2594, 2,2715, 2,2717, 2,6268, 3,7523 e 3,7698 (2 cada) | Sem repetição |

Na configuração base, o LRS atingiu a tolerância em F1, F2 e F5. O GRS apresentou medianas menores que os outros métodos em F1, F3 e F4, mas não atingiu a tolerância em nenhuma das seis funções. Para os problemas de maximização F2, F5 e F6, a maior proximidade da referência exige valores maiores. F2 teve a maior taxa de sucesso base, com 32 sucessos em cem rodadas do LRS.

A tabela 4 registra o menor parâmetro testado que obteve ao menos um sucesso na varredura. Esse valor não garante sucesso em todas as sementes. Hill Climbing só alcançou a referência de F1 na varredura de ε. O LRS alcançou a referência em F1, F2, F5 e F6 com σ = 0,01, mas não em F3 ou F4. Nenhum ε testado levou Hill Climbing ao valor de referência de F2 a F6.

**Tabela 4. Menor parâmetro com sucesso na varredura**

| Função | Menor ε com sucesso em Hill Climbing | Sucessos | Menor σ com sucesso no LRS | Sucessos |
| --- | ---: | ---: | ---: | ---: |
| F1 | 0,4 | 74 de 100 | 0,01 | 1 de 100 |
| F2 | Não atingido | 0 de 100 | 0,01 | 54 de 100 |
| F3 | Não atingido | 0 de 100 | Não atingido | 0 de 100 |
| F4 | Não atingido | 0 de 100 | Não atingido | 0 de 100 |
| F5 | Não atingido | 0 de 100 | 0,01 | 10 de 100 |
| F6 | Não atingido | 0 de 100 | 0,01 | 1 de 100 |

Os resultados mostram que a escolha do método e do tamanho da vizinhança depende da função. O LRS encontrou o alvo em mais de uma configuração, mas não o alcançou em todas as funções. O GRS teve boas medianas para algumas funções, embora não tenha chegado à tolerância definida. As buscas partiram de pontos e sementes distintos por rodada. Por isso, as diferenças observadas são descritivas e não demonstram uma ordenação universal dos métodos.

![Figura 1. Taxa de sucesso dos três métodos na configuração base das seis funções.](figuras/busca_continua_sucessos.png)

### 3.2. Problema das oito rainhas

A têmpera simulada encontrou as 92 soluções distintas com aptidão 28 após 427 tentativas. Dessas tentativas, 92 produziram uma solução nova, 300 repetiram uma solução já encontrada e 35 terminaram sem atingir a aptidão máxima. A busca acumulou 350979 iterações e 351406 avaliações, em aproximadamente 0,459 segundo no ambiente registrado.

A validação independente enumerou as permutações possíveis e confirmou que cada solução encontrada pertence ao conjunto das 92 configurações válidas. A busca, portanto, atingiu a quantidade solicitada e preservou as orientações distintas do tabuleiro. A maior parte das tentativas posteriores à descoberta de soluções contribuiu para localizar configurações que ainda não haviam aparecido.

![Figura 2. Quantidade acumulada de soluções distintas de oito rainhas por tentativa.](figuras/rainhas_descobertas.png)

### 3.3. Caixeiro viajante tridimensional

O piloto produziu o alvo experimental 6832,091434250673. Na comparação, Ne = 0 teve 22 sucessos em 30 rodadas e Ne = 2 teve 13. Nenhuma rodada terminou pelo limite de 200 gerações. As oito falhas de Ne = 0 e as 17 falhas de Ne = 2 ocorreram quando o orçamento restante não permitia completar outra geração.

**Tabela 5. Resultados da comparação de elitismo no caixeiro**

| Medida | Ne = 0 | Ne = 2 |
| --- | ---: | ---: |
| Sucessos | 22 de 30 | 13 de 30 |
| Taxa de sucesso | 73,33% | 43,33% |
| Custo mediano na parada | 6818,672667 | 6889,824141 |
| Custo médio na parada | 6920,849158 | 7060,345470 |
| Desvio padrão amostral | 258,056053 | 336,121776 |
| Melhor custo na comparação | 6700,009089 | 6779,379726 |
| Avaliações médias | 8690,00 | 8848,13 |
| Tempo médio em segundos | 0,419075 | 0,418758 |

Sem elitismo, as gerações de sucesso 65, 75, 89 e 95 apareceram duas vezes cada. Com duas elites, as 13 gerações de sucesso foram distintas. A configuração sem elitismo apresentou maior taxa de sucesso e menor custo mediano na parada, mas o resultado não demonstra que a preservação de elites seja prejudicial em outros problemas. O alvo depende do piloto e não representa um ótimo conhecido da rota.

![Figura 3. Taxa de sucesso e frequência das gerações de sucesso nas duas configurações de elitismo.](figuras/caixeiro_sucessos.png)

A melhor rota da comparação foi encontrada com Ne = 0 e semente 43, com custo 6700,009089. Ela contém os 160 destinos sem repetição e retorna à origem. A rota é a melhor observada na fase comparativa e não é uma solução comprovadamente ótima.

![Figura 4. Melhor rota observada nas 60 rodadas comparativas do caixeiro viajante.](figuras/caixeiro_rota.png)

### 3.4. Algoritmo genético em 50 dimensões

Na bateria isolada do genético real, as 90 rodadas terminaram pelo orçamento de avaliações e nenhuma atingiu f(x) ≤ 10⁻⁶. A população de 100 apresentou a menor mediana final e a menor dispersão amostral. A população de 50 encontrou o menor valor individual, mas teve a maior dispersão.

**Tabela 6. Qualidade final por tamanho de população**

| População | Mediana final | Média final | Desvio padrão | Melhor valor |
| --- | ---: | ---: | ---: | ---: |
| 30 | 317,233215 | 321,685261 | 47,110811 | 237,447655 |
| 50 | 271,968472 | 271,717085 | 52,632443 | 155,834809 |
| 100 | 260,850616 | 266,041451 | 34,614441 | 192,362273 |

**Tabela 7. Tempo e memória por tamanho de população**

| População | Tempo médio em segundos | Pico médio de memória Python |
| --- | ---: | ---: |
| 30 | 0,519928 | 105,53 KiB |
| 50 | 0,563288 | 172,57 KiB |
| 100 | 0,628578 | 340,07 KiB |

O tempo e o pico de memória aumentaram com o tamanho da população. A população de 100 reduziu a mediana final em relação a N = 30, enquanto N = 50 ficou entre as duas configurações em qualidade e custo. Em comparação com N = 100, a mediana de N = 50 foi 4,26% maior, com tempo médio 10,39% menor e pico médio de memória 49,25% menor. Assim, N = 100 favoreceu a qualidade final e N = 50 ofereceu uma alternativa intermediária nas medições feitas no Windows.

![Figura 5. Distribuição do valor final nas 30 rodadas por tamanho de população.](figuras/populacoes_qualidade.png)

![Figura 6. Evolução do melhor valor em função do número de avaliações.](figuras/populacoes_convergencia.png)

### 3.5. Comparação pareada entre o genético real e o LRS

A comparação integrada reuniu 120 rodadas de busca, com 30 sementes comuns para o LRS e para cada população genética. Todas as rodadas terminaram pelo orçamento e nenhuma atingiu a tolerância de 10⁻⁶. As medianas finais dos genéticos foram menores que a mediana do LRS nas três configurações.

**Tabela 8. Resultados da comparação entre o LRS e o genético real**

| Método | Mediana final | Média final | Desvio padrão | Tempo médio em segundos | Pico médio de memória Python |
| --- | ---: | ---: | ---: | ---: | ---: |
| LRS | 405,557031 | 408,429023 | 35,807827 | 0,258665 | 8,54 KiB |
| Genético N = 30 | 317,233215 | 321,685261 | 47,110811 | 0,343496 | 106,03 KiB |
| Genético N = 50 | 271,968472 | 271,717085 | 52,632443 | 0,358703 | 173,05 KiB |
| Genético N = 100 | 260,850616 | 266,041451 | 34,614441 | 0,397267 | 340,53 KiB |

**Tabela 9. Resultados pareados por sementes**

| Comparação pareada | Rodadas com menor valor no genético | Mediana da diferença entre genético e LRS |
| --- | ---: | ---: |
| N = 30 contra LRS | 26 de 30 | −87,917360 |
| N = 50 contra LRS | 30 de 30 | −139,190289 |
| N = 100 contra LRS | 30 de 30 | −142,462313 |

A mediana final do genético foi 21,78% menor que a do LRS para N = 30, 32,94% menor para N = 50 e 35,68% menor para N = 100. Em contrapartida, o tempo médio do LRS foi de 24,70% a 34,89% menor e seu pico médio de memória foi de 91,94% a 97,49% menor que o das populações genéticas. A comparação indica uma troca entre qualidade final e custo computacional nas condições testadas.

A curva mediana do LRS melhora mais rapidamente no início. As curvas genéticas para N = 30 e N = 50 passam a apresentar valores medianos menores que o LRS por volta de 2800 avaliações. Para N = 100, isso ocorre por volta de 4800 avaliações. Ao final do orçamento, os três tamanhos populacionais terminam com mediana menor que a do LRS. As faixas do gráfico representam quartis entre rodadas e não intervalos de confiança. A análise é descritiva e não foi aplicado teste de significância estatística.

![Figura 7. Distribuição dos valores finais na comparação pareada de 50 dimensões.](figuras/lrs_50d_qualidade.png)

![Figura 8. Curvas da mediana do melhor valor por número de avaliações na comparação entre métodos.](figuras/lrs_50d_convergencia.png)

## 4. Conclusões

O trabalho resultou em implementações para seis funções contínuas, três métodos de busca, têmpera simulada para oito rainhas, algoritmo genético para uma rota tridimensional e algoritmo genético real para 50 variáveis. Os experimentos atenderam aos protocolos definidos para cada bloco e preservaram os dados das rodadas, as configurações e as sementes.

Nas funções contínuas, o desempenho variou conforme o problema e o parâmetro. O LRS alcançou a tolerância em F1, F2 e F5 na configuração base, enquanto nenhuma configuração base atingiu a referência em F3, F4 ou F6. Na varredura, Hill Climbing alcançou a referência apenas em F1. A Têmpera Simulada encontrou as 92 soluções de oito rainhas e foi validada por enumeração independente.

No caixeiro, a configuração sem elitismo teve maior taxa de sucesso e menor mediana de custo na parada que a configuração com duas elites. Essa conclusão se restringe ao alvo experimental, à instância, às sementes e ao orçamento usados. Na função de 50 variáveis, a população de 100 teve a menor mediana final entre as populações genéticas. A comparação com o LRS favoreceu os genéticos em qualidade final e favoreceu o LRS em tempo e memória. Nenhum método atingiu o ótimo de referência dentro da tolerância.

Os resultados não justificam uma conclusão de superioridade geral. O domínio adotado para a função de 50 variáveis, o alvo do caixeiro, os operadores e os orçamentos são escolhas experimentais descritas neste relatório. As medições de tempo e memória dependem do ambiente, e a comparação integrada foi executada em sistema diferente das baterias anteriores. A integração final deve ser acompanhada pela execução da suíte completa e pela revisão dos quatro blocos pelos dois integrantes.

## 5. Referências

[1] BARBOSA, Paulo Cirillo Souza. **Trabalho AV3: Busca e Otimização Meta Heurística.** Universidade de Fortaleza, disciplina de Inteligência Artificial, 2026.

[2] BARBOSA, Paulo Cirillo Souza. **Base Teórica IAC.** Material de aula da disciplina de Inteligência Artificial. Arquivo baseTeoricaIAC.pdf.

[3] NETO, Paulo de Tarso. **Busca e Otimização.** Repositório de código, implementações de busca contínua, têmpera simulada e LRS. Disponível em: https://github.com/tarsopauloneto/busca-otimizacao. Acesso em 7 dez. 2026.

[4] CID, João Victor Martins. **Busca e Otimização.** Repositório integrado, implementação do caixeiro viajante, algoritmo genético real, experimentos e relatório. Disponível em: https://github.com/jvcid/busca-otimizacao. Acesso em 7 dez. 2026.

[5] NETO, Paulo de Tarso. **Resultados experimentais de busca contínua e oito rainhas.** Arquivos de configuração, rodadas e resumos em resultados/continua/20261206T135422_745552Z e resultados/rainhas/20261206T142117_839586Z.

[6] CID, João Victor Martins. **Resultados experimentais de algoritmos genéticos e comparação com LRS.** Protocolos e dados em resultados/elitismo/20261205T192011_747210Z, resultados/populacoes_50d/20261206T152721_759669Z e resultados/comparacao_lrs_50d/20261207T031101Z.
