# Busca e otimização meta-heurística

Trabalho AV3 de Inteligência Artificial. Organização conforme `PLANEJAMENTO.md` e `PLANEJAMENTO_PESSOA_2.md`.

## Estado atual da Pessoa 2

Implementados e validados: caixeiro-viajante 3D, comparação de elitismo, genético real de 50 variáveis e comparação entre populações 30, 50 e 100. A suíte possui 89 testes. As baterias completas do integrante foram conferidas, e os gráficos e a contribuição da Pessoa 2 ao relatório estão em `docs/`. A comparação com LRS e a consolidação dos blocos da Pessoa 1 permanecem pendentes.

O executor de elitismo registra piloto independente, alvo experimental, sementes separadas, modas, sucessos e falhas. As análises das baterias completas e as figuras da Pessoa 2 estão concluídas. Restam integrar o LRS, realizar a revisão cruzada e consolidar o relatório da dupla no modelo solicitado pelo professor.

## Ambiente

O planejamento inicial citava Python 3.15.0. O protocolo da bateria completa do integrante registra Python 3.15.2 no Windows, com os 51 testes do caixeiro aprovados. A atualização do genético real e de sua bateria foi validada em Python 3.12.16 e amplia a suíte para 89 testes; execute novamente no ambiente do integrante. Usa somente a biblioteca padrão, sem pacotes externos ou algoritmos prontos.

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
| busca_otimizacao/comparacao_50d.py | Função de 50 variáveis, operadores reais e execução do genético; integração com LRS pendente |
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

## Genético real de 50 variáveis

O módulo `busca_otimizacao/comparacao_50d.py` implementa a função do enunciado com `cos(pi*x)`, população real, torneio, SBX com eta=1, mutação gaussiana, elitismo e paradas. Esta atualização ainda não integra nem executa o LRS da Pessoa 1. As decisões metodológicas estão em `docs/DECISOES_EXPERIMENTAIS_PESSOA2.md`.

Validação e execução curta:

```powershell
py -m unittest discover -s tests -v
py executar_genetico_real.py --populacao 30 --geracoes 50 --max-avaliacoes 2000 --semente 42
```

Execução padrão, incluindo medição separada da memória:

```powershell
py executar_genetico_real.py --medir-memoria
```

Padrões: 50 indivíduos, 50 coordenadas em `[-5.12, 5.12]`, torneio de 3, 2 elites, SBX com eta=1 em todos os pares selecionados, mutação em 1% dos descendentes, passo gaussiano de 0,01 vezes a largura do domínio, até 1.000 gerações e até 10.000 avaliações. Tolerância no valor objetivo: `1e-6`, em relação ao mínimo conhecido zero. Esses parâmetros iniciais não foram demonstrados como os melhores.

`--populacao`, `--geracoes`, `--max-avaliacoes`, `--torneio`, `--elites`, `--mutacao`, `--passo-mutacao`, `--tolerancia`, `--semente` e `--saida` são configuráveis. `--sem-parada-por-alvo` desativa a parada por tolerância. O domínio e eta=1 permanecem fixos para preservar o protocolo e o enunciado.

O tempo vem de uma execução sem rastreamento de memória. Com `--medir-memoria`, outra execução com a mesma semente mede o pico de alocações Python usando `tracemalloc`, sem armazenar o histórico. O resultado da repetição é conferido contra o primeiro. Isso não mede a memória total do processo, e as duas execuções não são somadas como uma rodada com orçamento dobrado. A comparação futura com LRS deverá aplicar a mesma política aos dois métodos.

Cada chamada cria uma pasta exclusiva em `resultados/genetico_real/`, com:

| Arquivo | Conteúdo |
| --- | --- |
| rodadas.csv | Registro no contrato comum, vetor de 50 posições e configuração |
| historico.csv | Valores da população e melhores acumulados por geração e avaliações |
| resultado.json | Solução, histórico, ambiente, hashes do código, erro no objetivo e distância ao vetor ótimo |

A memória, quando solicitada, também é registrada no JSON e na configuração do CSV. O erro no valor objetivo e a distância euclidiana até o vetor zero são métricas diferentes.

Validação em Python 3.12.16: **78 testes aprovados**, sendo 27 novos do bloco real. Na execução curta acima: valor inicial 764.560608, final 549.561184, 50 gerações e 1430 avaliações. Na padrão: valor inicial 764.560608, final 253.674210, 207 gerações e 9986 avaliações, parada por orçamento. O saldo de 14 avaliações não comporta outra geração de 48 filhos. Nenhuma dessas duas execuções atingiu a tolerância.

Esses resultados são verificações de funcionamento de uma semente, não a bateria comparativa nem evidência suficiente para escolher o melhor tamanho de população.

## Comparar tamanhos de população em 50 dimensões

A bateria implementada em `executar_experimentos_50d.py` compara somente configurações do genético real. O LRS não é substituído nem simulado: sua integração depende da implementação da Pessoa 1, ainda não encontrada nos repositórios consultados em 05/12/2026. Essa limitação também aparece no protocolo e nos resultados gerados.

Primeiro, confira a suíte completa e o fluxo curto:

```powershell
py -m unittest discover -s tests -v
py executar_experimentos_50d.py --populacoes 10 20 30 --rodadas 3 --geracoes 20 --max-avaliacoes 600 --medir-memoria
```

Depois, execute a bateria padrão:

```powershell
py executar_experimentos_50d.py --medir-memoria
```

São 30 sementes (42 a 71) para cada população (30, 50 e 100), totalizando 90 execuções de otimização. Com a opção de memória, há também 90 repetições instrumentadas. Cada execução tem teto de 10.000 avaliações e 1.000 gerações; as demais configurações são as mesmas do executor individual. O terminal mostra o progresso por rodada.

`--populacoes`, `--rodadas`, `--semente`, `--max-avaliacoes`, `--geracoes`, `--torneio`, `--elites`, `--mutacao`, `--passo-mutacao`, `--tolerancia`, `--sem-parada-por-alvo`, `--passo-curva`, `--medir-memoria` e `--saida` são opções disponíveis. Sem `--medir-memoria`, a memória é registrada como não medida, nunca como zero.

Cada chamada salva uma pasta exclusiva em `resultados/populacoes_50d/`. O teste curto e a bateria padrão ficam separados.

| Arquivo | Conteúdo |
| --- | --- |
| protocolo.json | Configurações, sementes, domínio, fórmula, hashes e indicação de ausência do LRS |
| rodadas.csv | Todas as rodadas no contrato comum |
| historicos.csv | Evolução por população, semente, geração e avaliações |
| curvas_avaliacoes.csv | Médias, medianas e extremos numa grade comum de avaliações |
| pares.csv | Diferença por semente em relação à menor população |
| resumo.json, resumo.csv e resumo.md | Qualidade, dispersão, tolerância, avaliações, tempo e memória |
| populacao_N/semente_.../ | Solução completa e arquivos individuais de cada execução |

Os arquivos CSV de curvas são dados tabulares; as figuras correspondentes são produzidas por `gerar_graficos.py`. Usam o último valor conhecido de uma geração completa, sem antecipar a melhoria da geração seguinte. Os resumos só aparecem ao completar a bateria; uma interrupção preserva as saídas já escritas, mas não constitui um experimento completo.

A suíte agora contém **89 testes**: os 78 anteriores e 11 testes de validação da bateria, estatísticas, pareamento, curvas por avaliações e exportação. Nenhum teste ou resultado é apresentado como validação de um LRS ainda ausente.

Validação local da bateria padrão, Python 3.12.16: 90 rodadas concluídas e conferidas. Objetivos medianos: N=30 → 317.233215; N=50 → 271.968472; N=100 → 260.850616. Nenhuma rodada atingiu a tolerância de 1e-6; todas pararam por orçamento. Tempos e memória dependem do ambiente. A tabela completa e as limitações estão em `docs/DECISOES_EXPERIMENTAIS_PESSOA2.md`.


## Gráficos e contribuição ao relatório

Os algoritmos e os testes usam a biblioteca padrão. Para gerar as figuras, instale a dependência de visualização:

```powershell
py -m pip install -r requirements-graficos.txt
py gerar_graficos.py --caixeiro resultados/elitismo/20261205T192011_747210Z --populacoes resultados/populacoes_50d/20261206T152721_759669Z
```

A bateria completa de 50 dimensões acompanha o repositório em `resultados/populacoes_50d_20261206T152721_759669Z.zip`. Se a pasta original ainda não estiver presente após clonar, extraia uma vez no PowerShell:

```powershell
Expand-Archive resultados/populacoes_50d_20261206T152721_759669Z.zip -DestinationPath resultados
```

O gerador lê os resultados existentes; não executa novamente as baterias. Produz nove figuras em PNG e SVG em `docs/figuras/`, além de manifestos com hashes das fontes e os valores das curvas. Recusa baterias incompletas, sementes duplicadas, protocolos ou ambientes divergentes e históricos inconsistentes. Os gráficos de memória usam KiB e descrevem alocações Python rastreadas, não RSS.

A contribuição escrita está em `docs/RELATORIO_PESSOA2.md`, `docs/Relatorio_Pessoa2.docx` e `docs/Relatorio_Pessoa2.pdf`. A redação explica o alvo experimental do caixeiro, o domínio adotado em 50 dimensões, as medições do Windows, a recomendação de N=50 como compromisso e as limitações. Falta incorporar a comparação com o LRS e os blocos da Pessoa 1 ao relatório conjunto, além de ajustar o documento ao modelo acadêmico indicado quando ele estiver disponível.

As figuras e tabelas usam apenas as baterias completas do Windows, Python 3.15.2: elitismo de 05/12/2026 e populações de 06/12/2026. Resultados curtos e medições de desenvolvimento no Linux não entram nessas estatísticas.
