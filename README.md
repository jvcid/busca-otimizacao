# Busca e otimização meta-heurística

Trabalho AV3 de Inteligência Artificial. Organização conforme `PLANEJAMENTO.md` e `PLANEJAMENTO_PESSOA_2.md`.

## Estado atual da Pessoa 2

Implementados: leitura validada do CSV, distâncias 3D, matriz simétrica, validação de permutações, população inicial, torneio, recombinação de dois cortes, mutação por troca, elitismo opcional, evolução, paradas e exportação de uma rodada.

Disponível também o executor de piloto e comparação de elitismo, com alvo experimental fixado antes da comparação, sementes separadas, moda, sucessos e falhas. Pendentes: reproduzir e interpretar a bateria no ambiente do integrante, preparar figuras, implementar o genético real de 50 variáveis, integrar o LRS e escrever os resultados finais. A etapa 4 completa ainda não está validada; o núcleo e a execução curta estão testados. A integração das funções e rainhas da Pessoa 1 continua independente.

## Ambiente

O planejamento define Python 3.15.0. O integrante validou os 38 testes do núcleo nesse ambiente. A atualização de experimentos contém 51 testes; consulte `docs/VALIDACAO_ELITISMO.md` para a validação local e execute novamente em 3.15.0. Usa somente a biblioteca padrão, sem pacotes externos ou algoritmos prontos.

Na raiz do projeto:

```powershell
py -m unittest discover -s tests -v
py executar_caixeiro.py
```

O segundo comando apenas confere os dados: 161 registros, origem `(0, 0, 0)`, 160 destinos e quatro grupos de 40 pontos.

## Executar o genético

Rodada curta de verificação:

```powershell
py executar_caixeiro.py --otimizar --populacao 30 --geracoes 50 --torneio 3 --elites 2 --semente 42
```

Valores padrão ao usar `--otimizar`: 100 indivíduos, 200 gerações, torneio de 3, 2 elites, mutação de 1% por descendente e semente 42. Esses parâmetros são uma configuração inicial, não uma escolha demonstrada como ótima.

Use `--elites 0` para desabilitar elitismo. `--max-avaliacoes N` limita avaliações incluindo toda a população inicial. Elites mantêm o custo já conhecido e não são reavaliadas. Se não houver orçamento para uma geração inteira, a execução termina antes de iniciá-la; parte do orçamento pode sobrar. Registre essa diferença ao comparar configurações. `--geracoes 0` avalia somente a população inicial.

`--alvo VALOR` permite uma parada experimental por custo, inclusive na geração zero. Os slides recebidos não especificam custo de referência ou tolerância para esta instância. O executor de experimentos calibra um limiar pela mediana de um piloto independente. O registro mantém `alvo_academico_validado: false`, pois esse número é uma decisão experimental da equipe. A justificativa está em `docs/DECISOES_EXPERIMENTAIS_PESSOA2.md`. A melhor rota observada é sempre preservada no resultado, mesmo quando não há elitismo na população.

## Representação e operadores

O CSV original tem quatro colunas sem cabeçalho: x, y, z e grupo. O ID do ponto é a linha original, contada a partir de 1; o grupo 0 identifica a origem. O carregador aceita instâncias pequenas para testes. As contagens exatas do anexo são verificadas pelos testes.

A posição zero da matriz representa a origem. As posições de 1 a 160 representam os destinos na ordem carregada; não são os IDs originais. A rota é uma permutação desses índices e não inclui zero. O custo soma saída, visitas e retorno à origem. O arquivo exportado inclui também os IDs e as coordenadas, permitindo reconstruir o percurso.

A população inicial usa embaralhamentos independentes. Indivíduos diferentes podem ter rotas iguais. O torneio sorteia participantes sem reposição e escolhe o menor custo. Na recombinação, dois cortes selecionam um trecho de cada pai que permanece na mesma posição no filho; os espaços são preenchidos da esquerda para a direita na ordem do outro pai, excluindo genes já presentes. A mutação testa uma probabilidade de 1% por filho e, quando ocorre, troca duas posições distintas. Nenhum operador altera os pais recebidos. O elitismo copia os Ne menores custos para a próxima geração.

## Arquivos gerados

Cada execução cria uma subpasta exclusiva em `resultados/caixeiro/`, preservando execuções anteriores. `--saida CAMINHO` altera a pasta de destino.

| Arquivo | Conteúdo |
| --- | --- |
| rodadas.csv | Uma linha por rodada com todos os campos do contrato do planejamento |
| historico.csv | Melhor custo da geração e acumulado, com contagem de avaliações desde a geração zero |
| resultado.json | Parâmetros, semente, ambiente, hash do CSV, resultado e rota completa com origem e retorno |

Vetores e configuração usam JSON no CSV; valores numéricos mantêm a precisão original. Cada execução atual representa uma rodada (campo `rodada = 1`). O executor de experimentos reúne várias sementes em CSVs agregados, com número da rodada e identificador do protocolo. O tempo mede a construção da matriz, inicialização e busca; exclui leitura do CSV e gravação dos resultados. Tempo e nome da pasta variam, mesmo com semente fixa; rota, custos e histórico são reproduzíveis no mesmo ambiente.

## Validação do núcleo

Os 38 testes cobrem leitura, distâncias, permutações, reprodução com semente, torneio, herança dos trechos, mutação, elitismo, contagem de avaliações, limites, alvo inicial e após geração, e exportação de uma rota com 160 visitas únicas e retorno.

Rodada curta executada em Python 3.12.16, população 30, gerações 50, torneio 3, elites 2, semente 42: custo inicial 13925.690738; melhor custo 9815.823507; 1430 avaliações; parada por `max_geracoes`. É uma evidência de funcionamento, não uma conclusão sobre qualidade ótima ou vantagem do elitismo.

## Organização

| Arquivo | Responsabilidade |
| --- | --- |
| busca_otimizacao/caixeiro.py | Dados, rotas, operadores e execução do genético 3D |
| busca_otimizacao/rotas.py | Compatibilidade com o import antigo da função de distância, sem implementação duplicada |
| busca_otimizacao/comparacao_50d.py | Espaço reservado para a etapa posterior de 50 variáveis |
| executar_caixeiro.py | Leitura, opções de terminal e exportação |
| tests/test_caixeiro.py | Testes da Pessoa 2 para o caixeiro |

O CSV, os planejamentos e o código da Pessoa 1 não foram alterados nesta atualização. O genético não exige que o PR da base já esteja integrado: pode ser executado localmente sobre a branch que contém a base de 20 testes.

## Comparar elitismo

Leia `docs/DECISOES_EXPERIMENTAIS_PESSOA2.md`: as decisões sobre o alvo do caixeiro e o domínio de 50 variáveis devem constar no relatório. Os arquivos novos desta atualização são completos; copie as pastas preservando a estrutura da raiz.

Primeiro, valide os testes e o fluxo curto:

```powershell
py -m unittest discover -s tests -v
py executar_experimentos_caixeiro.py --populacao 30 --geracoes 20 --max-avaliacoes 600 --rodadas-piloto 2 --rodadas 3
```

Depois, execute a bateria padrão:

```powershell
py executar_experimentos_caixeiro.py
```

Esse comando realiza automaticamente o piloto, salva o alvo e executa a comparação com outras sementes. São 10 sementes de piloto e 30 de comparação para cada grupo, Ne=0 e Ne=2: 80 execuções no total. População 100, torneio 3, teto de 200 gerações e 10.000 avaliações por execução. A mutação permanece em 1%.

Cada chamada cria uma pasta com data e hora em `resultados/elitismo/`. O terminal mostra o caminho ao terminar. Não misture os resultados curtos aos resultados padrão.

| Saída | Conteúdo |
| --- | --- |
| plano.json | Regra e configurações registradas antes do piloto |
| protocolo.json | Plano acrescido do alvo fixado antes da comparação e identificador |
| piloto/rodadas.csv | Rodadas de calibração sem alvo |
| comparacao/rodadas.csv | Rodadas comparativas no contrato comum |
| piloto/historicos.csv e comparacao/historicos.csv | Histórico por semente, elitismo, geração e avaliações |
| resumo.json e resumo.csv | Sucessos, falhas, todas as modas, custos, dispersão e tempo por configuração |
| resumo.md | Tabela para leitura e limitações da interpretação |
| pares.csv | Comparação entre configurações usando a mesma semente |
| piloto/ne_*/ e comparacao/ne_*/ | Resultado completo, histórico e rota de cada execução |

`--elites 0 2 5` permite mais configurações. `--rodadas`, `--rodadas-piloto`, `--semente`, `--semente-piloto`, `--populacao`, `--geracoes`, `--torneio`, `--max-avaliacoes`, `--dados` e `--saida` são configuráveis. Alterar os parâmetros define outro experimento; não escolher uma nova configuração apenas para melhorar o resultado já observado.

Módulo da bateria: `busca_otimizacao/experimentos_caixeiro.py`. Testes: `tests/test_experimentos_caixeiro.py`. O executor individual `executar_caixeiro.py` continua compatível com os comandos anteriores.
