# Decisões experimentais

Este documento registra escolhas da equipe para os experimentos do caixeiro viajante e da função de 50 variáveis. Os detalhes do protocolo completo e a interpretação dos resultados estão no [relatório final](RELATORIO_FINAL_AV3.md).

## Caixeiro viajante tridimensional

O enunciado pede encerramento por custo aceitável, mas o material disponibilizado não informa um valor numérico para a instância. A equipe definiu o alvo antes da comparação como a mediana dos melhores custos finais de vinte rodadas piloto, dez para cada configuração de elitismo. O valor obtido foi 6832,091434250673.

Esse valor é um limiar experimental para comparar as configurações. Não é o ótimo da rota nem um critério numérico atribuído ao professor. As sementes do piloto foram 10000 a 10009. A comparação usou sementes distintas de 42 a 71, população de 100 rotas, torneio de três, até 200 gerações e orçamento de 10000 avaliações.

## Função de 50 variáveis

O enunciado não define o domínio dessa etapa. A equipe adotou o intervalo de −5,12 a 5,12 em cada coordenada. A função usada foi

`f(x) = soma de i=1 até 50 de [x_i² + 10(1 − cos(πx_i))]`.

Cada parcela é não negativa e o vetor zero tem valor 0, usado como ótimo de referência. O genético real e o LRS usam a mesma função, domínio e orçamento. A bateria comparativa utiliza 30 sementes pareadas, de 42 a 71, até 10000 avaliações e tolerância de 10⁻⁶.

## Interpretação

As conclusões são restritas aos protocolos registrados no relatório. Nenhuma rodada da comparação em 50 dimensões alcançou a tolerância. A comparação foi executada em Linux com Python 3.12.16. As medições anteriores do caixeiro e da bateria isolada entre populações foram feitas em Windows e não devem ser comparadas diretamente com os tempos e picos de memória da execução Linux.
