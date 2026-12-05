# Busca e otimização meta-heurística

Base da Pessoa 2 para a AV3 de Inteligência Artificial. Organização conforme
`PLANEJAMENTO.md` e `PLANEJAMENTO_PESSOA_2.md`.

## Estado atual

- Implementados: modelo de ponto, separação entre origem e destinos e leitura validada do CSV.
- Conferidos pelos testes: origem na linha 120, 160 destinos, quatro regiões com 40 pontos e identificação de entradas inválidas.
- Pendentes: cálculo das rotas, algoritmo genético do caixeiro, genético real com SBX e mutação gaussiana, integração do LRS e experimentos.
- A base compartilhada ainda depende das funções da Pessoa 1 e da validação conjunta. Nenhuma etapa completa do planejamento geral foi marcada como concluída.

## Ambiente e execução

O planejamento da dupla define Python 3.15.0. Esta base usa apenas a biblioteca
padrão e foi verificada aqui em Python 3.12.16; a execução em 3.15.0 ainda deve
ser conferida no ambiente da dupla. Não há dependências externas para instalar.

Na raiz do repositório, execute no Windows:

```powershell
py --version
py -m unittest discover -s tests
py executar_caixeiro.py
```

Em ambientes que utilizam o comando `python`, substitua `py` por `python`.
A leitura é determinística e não utiliza gerador aleatório nem semente.

Saída esperada:

```text
Registros carregados: 161
Origem: (0.0, 0.0, 0.0)
Pontos de visita: 160
Regioes: 4
Grupo 1: 40 pontos
Grupo 2: 40 pontos
Grupo 3: 40 pontos
Grupo 4: 40 pontos
```

## Arquivos

| Caminho | Responsabilidade |
| --- | --- |
| busca_otimizacao/caixeiro.py | Modelos, leitura do CSV e futuro algoritmo genético para rotas 3D |
| busca_otimizacao/comparacao_50d.py | Futuro algoritmo genético real e comparação com LRS |
| executar_caixeiro.py | Entrada de terminal para conferir os dados |
| dados/CaixeiroGruposGA.csv | CSV original, preservado |
| tests/test_caixeiro.py | Verificação dos dados e dos erros de leitura |

O CSV não tem cabeçalho: cada linha contém x, y, z e grupo. O identificador
é a linha original (contada a partir de 1). O grupo 0 identifica a origem;
os grupos positivos representam regiões, não identificadores únicos.
O carregador valida a estrutura de cada registro, números finitos, grupo
inteiro não negativo e origem única. As contagens específicas do anexo são
conferidas pela suíte de testes. A ordem lida ainda não é uma rota otimizada.

A estrutura anterior, organizada em pastas separadas por algoritmo, foi
consolidada nos módulos previstos pelo planejamento do repositório.
