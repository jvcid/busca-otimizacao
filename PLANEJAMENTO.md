# Planejamento geral — Busca e Otimização Meta-heurística

AV3 de Inteligência Artificial da Unifor. Entregar implementações locais em Python 3.15.0, testes, dados, resultados reproduzíveis e relatório. A execução será pelo terminal. Interface gráfica, banco de dados e deploy ficam fora do escopo. Aplicam-se as regras de [AGENTS.md](AGENTS.md).

## Divisão e dependências

| Plano | Responsabilidade |
| --- | --- |
| [Pessoa 1](PLANEJAMENTO_PESSOA_1.md) | Funções contínuas, oito rainhas e LRS em 50 dimensões |
| [Pessoa 2](PLANEJAMENTO_PESSOA_2.md) | Caixeiro-viajante 3D, genético real e execução da comparação em 50 dimensões |
| Dupla | Base compartilhada, interpretação da comparação, revisão e entrega |

Na etapa 1, as seis funções e o leitor do CSV podem ser feitos em paralelo. Depois da validação, a Pessoa 1 pode avançar nas etapas 2 e 3 enquanto a Pessoa 2 trabalha na etapa 4 e prepara o genético da etapa 5. A Pessoa 2 testa o genético com a função de 50 variáveis enquanto a Pessoa 1 desenvolve o LRS. Os dois métodos se encontram no executor da comparação. Na revisão cruzada, execute uma rodada curta pelo README. Cada pessoa vincula as tabelas e os gráficos dos próprios blocos às evidências.

Se adotarem Git, branches sugeridas: `chore/base`, `feat/funcoes-continuas`, `feat/oito-rainhas`, `feat/caixeiro-3d`, `feat/lrs-50d`, `feat/genetico-real`, `feat/comparacao-50d` e `docs/entrega`. Combine a edição de arquivos compartilhados como o executor, o README e o relatório. Commits e PRs seguem a autorização exigida em [AGENTS.md](AGENTS.md).

## Etapa 1 — Base compartilhada

**Modelo** `gpt-6.2-sol`, esforço médio.

- [ ] Preparar a estrutura abaixo com Python 3.15.0 e documentar os comandos no README.
- [ ] Integrar as seis funções da Pessoa 1 conforme seu plano.
- [ ] Integrar o CSV original e o carregador da Pessoa 2 conforme seu plano.
- [ ] Rodar `python -m unittest discover -s tests` e confirmar que os testes de funções e dados passam.
- [ ] Conferir em dupla a leitura de um exemplo de saída conforme o contrato comum.

### Estrutura mínima

```text
README.md
busca_otimizacao/
  __init__.py
  continua.py        # Pessoa 1: seis funções, Hill Climbing, LRS e GRS
  rainhas.py         # Pessoa 1: Têmpera Simulada
  caixeiro.py        # Pessoa 2: CSV, rota e genético 3D
  comparacao_50d.py  # Pessoa 2: função de 50D, genético real e comparação
dados/
  CaixeiroGruposGA.csv
tests/
  test_continua.py
  test_rainhas.py
  test_caixeiro.py
  test_comparacao_50d.py
resultados/          # Criada pelos experimentos
```

## Contrato de experimentos

- Um CSV UTF-8 por experimento, com uma linha por rodada e os campos `experimento`, `rodada`, `metodo`, `problema`, `configuracao`, `semente`, `solucao`, `valor_objetivo`, `passos`, `unidade_passos`, `avaliacoes`, `tempo_s` e `motivo_parada`. Use ponto decimal, vetores em JSON e `iteracao` ou `geracao` como unidade.
- Salve dados brutos e configurações por bloco em `resultados/`. Registre limites, parâmetros, tolerância, sementes, orçamento, versão de Python e ambiente de medição. Preserve a precisão original e documente agrupamento da moda, empates, sucessos e falhas. Distinga ótimo de referência, melhor solução observada e alvo aceitável.
- O LRS em `continua.py` recebe função objetivo, um par de limites por variável, sentido, semente e orçamento de avaliações. A dimensão vem dos limites. O retorno inclui melhor solução, valor objetivo, iterações, avaliações e motivo de parada. O executor de `comparacao_50d.py` importa o LRS ao rodar a comparação.
- Na etapa 5, use a mesma função, limites, sentido, lista de sementes e orçamento para os dois métodos. Conte todas as chamadas à função objetivo, inclusive a avaliação inicial do LRS e as da população inicial. Nenhuma geração pode exceder o orçamento. Compare progresso por avaliações e meça tempo e memória de pico com o mesmo procedimento e ambiente.

## Etapa 6 — Relatório e entrega

**Modelo** `gpt-6.2-sol`, esforço médio. Depende das etapas 2 a 5 validadas e do modelo acadêmico.

- [ ] Consolidar título, resumo, introdução, metodologia, resultados, conclusões e referências no modelo indicado. Identificar os integrantes e reunir as evidências dos quatro blocos, com condições, interpretações e métricas de cada experimento.
- [ ] Revisar o texto em dupla e escrever as conclusões.
- [ ] Preparar PDF e ZIP com código dos quatro blocos, testes, CSV original, resultados, gráficos utilizados, cópia do relatório e README com integrantes, versão de Python, instalação e comandos. Incluir dependências ou configuração de build se aplicável. Registrar no README se bastar a biblioteca padrão.
- [ ] Confirmar prazo, formato e canal no AVA. O envio das implementações é obrigatório e código e relatório passam por verificação de plágio.
- [ ] Após uma pessoa consolidar o relatório, a outra extrai o ZIP em uma pasta limpa, executa a suíte e roda um exemplo de cada bloco seguindo apenas o README.
- [ ] Conferir em dupla se o PDF corresponde aos resultados e se o pacote está completo.

Fontes: [Enunciado da AV3](https://chatgpt.com/library?file_id=libfile_52d2d0de27ac8191975524f5dcf33e73&account_id=personal) e [CSV fornecido](https://chatgpt.com/library?file_id=libfile_80c35935d6f881919c794c5dfc46a601&account_id=personal).
