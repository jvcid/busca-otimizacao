# Decisões experimentais da Pessoa 2

Registro de 05/12/2026. Incorporar estas justificativas à metodologia e discutir suas limitações nos resultados e conclusões do relatório. Estas são decisões da equipe; não atribuí-las ao professor.

## Fontes e lacunas

O enunciado da AV3, página 8, solicita a parada do caixeiro por máximo de gerações ou custo aceitável e remete ao slide 31/61. No arquivo `baseTeoricaIAC.pdf` recebido, o tópico correspondente está na página 87, slide 77/108. O slide apresenta o conceito, mas não fornece custo de referência ou tolerância numérica para os pontos do anexo. O integrante informou que também não recebeu esses valores em aula.

A expressão impressa no slide, `Ψ(xi) ≤ |Ψ(x*) − ε|`, não pode ser transposta automaticamente para um custo positivo de minimização: dependendo da referência e da tolerância, exigiria um valor inferior ao próprio ótimo. Como não conhecemos o ótimo desta instância, não substituímos esse valor pelo melhor custo observado nem afirmamos implementar uma garantia de erro em relação ao ótimo.

O domínio da função de 50 variáveis não aparece no enunciado nem foi localizado no material recebido. O domínio `[-5, 5]` do último slide pertence a um exemplo de outra função.

## Domínio da função de 50 variáveis

Adotamos `[-5.12, 5.12]` em cada uma das 50 coordenadas. Trata-se de uma escolha experimental da equipe, já prevista provisoriamente no planejamento, agora mantida por não haver especificação adicional. A caixa é limitada, simétrica e contém a solução de referência `x = 0`.

Preservar a função do enunciado: `f(x) = 10*n + soma(x_i**2 - 10*cos(pi*x_i))`, com `n = 50`. Não substituir `pi` por `2*pi`. Cada parcela pode ser escrita como `x_i**2 + 10*(1 - cos(pi*x_i))`, não negativa. Assim, `f(0) = 0` é o mínimo global de referência dentro da caixa escolhida.

O genético real e o LRS deverão usar exatamente a mesma função, domínio e orçamento. Esta decisão precisa acompanhar a integração com a Pessoa 1. A implementação e os experimentos de 50 dimensões continuam pendentes.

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

Antes de finalizar a etapa: reproduzir a bateria no ambiente do integrante, interpretar os arquivos efetivamente produzidos, preparar as figuras e revisar a conclusão com a dupla. Não declarar superioridade geral do elitismo a partir desta única instância e deste conjunto de parâmetros.
