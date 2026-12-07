# Planejamento — Pessoa 2

Siga as regras e o contrato de experimentos do [planejamento geral](PLANEJAMENTO.md). Escreva a metodologia e os resultados do caixeiro e do genético real, incluindo o protocolo de comparação. Interprete os resultados comparativos com a Pessoa 1.

Trabalhe em `caixeiro.py` e `comparacao_50d.py`, com testes em `test_caixeiro.py` e `test_comparacao_50d.py`. Valide o genético real com a função de 50 variáveis antes de integrar o LRS no executor.

## Etapa 1 — CSV do caixeiro

Parte da [base compartilhada](PLANEJAMENTO.md#etapa-1--base-compartilhada).

O PDF cita `CaixeiroGrupos.csv`. O anexo tem 161 linhas sem cabeçalho, com coordenadas distintas, quatro grupos de 40 pontos e o ponto `(0, 0, 0)` no grupo 0, linha 120.

- [x] Incorporar `CaixeiroGruposGA.csv` em `dados/`.
- [x] Implementar o carregador com o índice da linha como ID e validar quatro campos por linha, coordenadas finitas, grupo inteiro, contagem por região e origem única.
- [x] Testar a origem, os 160 pontos agrupados e a indicação da linha problemática quando aplicável a dados inválidos.

## Etapa 4 — Genético para o caixeiro-viajante 3D

**Modelo** `gpt-6.2-astra`, esforço alto. Depende da etapa 1.

- [x] Use os 40 pontos por região, dentro de `30 < Npontos < 60`. A proposta é uma rota pelos 160 pontos com origem fixa. Represente a rota como uma permutação e some distâncias euclidianas 3D pré-calculadas, incluindo saída e retorno à origem.
- [x] Defina população, inicialização, tamanho do torneio e teto de gerações. Use seleção por torneio, recombinação de dois cortes com preenchimento na ordem do outro pai sem duplicatas e mutação por troca de dois genes com probabilidade de 1% por descendente. Registre a melhor rota observada.
- [x] Pare pelo teto ou pelo custo aceitável. Consulte o slide 31/61 antes de validar os experimentos até o alvo. Enquanto isso, é possível desenvolver e testar com o teto.
- [x] Compare `Ne = 0` e configurações com elitismo sob as mesmas sementes e orçamentos. Registre distâncias, avaliações, tempo, taxa de sucesso e a moda da primeira geração a atingir o alvo entre as rodadas bem-sucedidas. Conte separadamente as rodadas que esgotaram o teto.
- [x] **Aceite** Os testes verificam custo conhecido, permutações, torneio e paradas. Confira a rota salva, as 160 visitas e o retorno. A análise documenta o alvo e o efeito do elitismo na qualidade ou no custo.

## Etapa 5B — Genético real e comparação em 50 dimensões

**Modelo** `gpt-6.2-astra`, esforço alto. O genético pode começar após a etapa 1. A bateria comparativa depende do [LRS da etapa 5A](PLANEJAMENTO_PESSOA_1.md#etapa-5a--lrs-em-50-dimensões) e do domínio registrado.

- [x] Implemente a função compartilhada da página 8 para minimizar com `n = 50` e `cos(πxᵢ)`. O mínimo de referência é `f(0) = 0`, pois cada parcela `xᵢ² + 10(1 − cos(πxᵢ))` é não negativa. Adotada a faixa de −5,12 a 5,12 por variável como decisão da equipe após consultar o material, que não especifica o domínio deste problema. Justificativa em `docs/DECISOES_EXPERIMENTAIS_PESSOA2.md`.
- [x] Implemente o genético com representação real, SBX com `η = 1` e mutação gaussiana. Registre seleção, tratamento de candidatos fora da caixa, probabilidade de mutação e desvio-padrão.
- [ ] Compare diferentes populações com o LRS no executor comum. Relate distância ao ótimo, dispersão, tempo, memória de pico e curvas por avaliações. Justifique o tamanho de população que equilibra qualidade e custo nas condições testadas.
- [ ] **Aceite** Os testes verificam valores conhecidos, dimensões, caixa, filhos válidos e orçamento. Tabelas e curvas incluem o LRS e todos os tamanhos de população e sustentam a conclusão da dupla.

### Evidência do núcleo da etapa 5B

Implementado e testado em `comparacao_50d.py`, com executor `executar_genetico_real.py`. A suíte completa passou em 78 testes no Python 3.12.16. Execução curta: N=30, 50 gerações, orçamento 2000, semente 42; 1430 avaliações e valor final 549.561184. Execução padrão: N=50, 9986 avaliações e valor final 253.674210. Operadores, configuração, caixa, medição e limitações estão documentados.

A etapa 5B inteira não está concluída: falta a comparação com o LRS da Pessoa 1. A análise entre populações e as curvas do genético estão concluídas.

### Bateria entre populações da etapa 5B

Disponível `executar_experimentos_50d.py`, com populações padrão 30, 50 e 100, sementes pareadas, resumo, tempo, medição opcional de memória e curvas tabulares por avaliações. Suíte completa: 89 testes aprovados localmente. O LRS ainda não foi localizado nos repositórios, portanto o item de comparação entre métodos permanece desmarcado. Não confundir a conclusão desta bateria parcial com o aceite da etapa inteira.


### Consolidação da Pessoa 2 em 06/12/2026

- [x] Conferir as 60 rodadas comparativas do caixeiro e suas rotas salvas.
- [x] Conferir as 90 rodadas entre populações do Windows, incluindo soluções, objetivos, domínio, histórico, tempo, memória e hashes do código.
- [x] Produzir nove figuras em PNG e SVG a partir das baterias completas, com gerador reproduzível.
- [x] Redigir metodologia, resultados, justificativas e conclusões da Pessoa 2 em Markdown, DOCX e PDF.
- [ ] Integrar o LRS, executar a comparação conjunta e atualizar sua conclusão.
- [ ] Revisar com a Pessoa 1 e consolidar os quatro blocos no modelo acadêmico final.

A marcação do caixeiro registra a conclusão sob o alvo experimental adotado e documentado; não indica conhecimento do ótimo da rota. As conclusões da comparação entre populações são descritivas e restritas ao protocolo avaliado.
