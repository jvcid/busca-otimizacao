"""Têmpera Simulada para o problema das oito rainhas."""

from dataclasses import dataclass
from math import exp, isfinite
from random import Random

TAMANHO = 8
APTIDAO_OTIMA = TAMANHO * (TAMANHO - 1) // 2
TOTAL_SOLUCOES = 92


@dataclass(frozen=True)
class ConfiguracaoTempera:
    temperatura_inicial: float = 2.0
    resfriamento: float = 0.995
    max_iteracoes: int = 2000

    def __post_init__(self):
        if not isfinite(self.temperatura_inicial) or self.temperatura_inicial <= 0:
            raise ValueError("A temperatura inicial deve ser finita e positiva.")
        if not 0 < self.resfriamento < 1:
            raise ValueError("O fator de resfriamento deve estar entre 0 e 1.")
        if type(self.max_iteracoes) is not int or self.max_iteracoes < 0:
            raise ValueError("O teto de iterações deve ser um inteiro não negativo.")


@dataclass(frozen=True)
class ResultadoTempera:
    solucao: tuple[int, ...]
    valor_objetivo: int
    iteracoes: int
    avaliacoes: int
    motivo_parada: str


def _validar_tabuleiro(tabuleiro):
    if len(tabuleiro) != TAMANHO or any(type(linha) is not int or not 1 <= linha <= TAMANHO for linha in tabuleiro):
        raise ValueError("Informe oito linhas inteiras entre 1 e 8, uma por coluna.")


def aptidao(tabuleiro):
    """Calcula 28 menos a quantidade de pares atacantes."""
    _validar_tabuleiro(tabuleiro)
    return _aptidao(tabuleiro)


def _aptidao(tabuleiro):
    linhas = [0] * TAMANHO
    diagonais_soma = [0] * (2 * TAMANHO - 1)
    diagonais_diferenca = [0] * (2 * TAMANHO - 1)
    ataques = 0
    for coluna, linha in enumerate(tabuleiro):
        linha -= 1
        soma = linha + coluna
        diferenca = linha - coluna + TAMANHO - 1
        # Cada ocupante anterior da mesma linha ou diagonal forma um novo par.
        ataques += linhas[linha] + diagonais_soma[soma] + diagonais_diferenca[diferenca]
        linhas[linha] += 1
        diagonais_soma[soma] += 1
        diagonais_diferenca[diferenca] += 1
    return APTIDAO_OTIMA - ataques


def _vizinho(tabuleiro, sorteio):
    coluna = sorteio.randrange(TAMANHO)
    linha = sorteio.randrange(1, TAMANHO)
    if linha >= tabuleiro[coluna]:
        linha += 1
    return tabuleiro[:coluna] + (linha,) + tabuleiro[coluna + 1:]


def tempera_simulada(*, semente, configuracao=ConfiguracaoTempera(), estado_inicial=None):
    """Executa uma tentativa e devolve o melhor tabuleiro visitado."""
    sorteio = Random(semente)
    if estado_inicial is None:
        atual = tuple(sorteio.randint(1, TAMANHO) for _ in range(TAMANHO))
    else:
        atual = tuple(estado_inicial)
        _validar_tabuleiro(atual)

    valor_atual = melhor_valor = _aptidao(atual)
    melhor = atual
    temperatura = configuracao.temperatura_inicial
    iteracoes = 0
    while iteracoes < configuracao.max_iteracoes and melhor_valor < APTIDAO_OTIMA:
        candidato = _vizinho(atual, sorteio)
        valor_candidato = _aptidao(candidato)
        delta = valor_candidato - valor_atual
        if delta >= 0 or (temperatura > 0 and sorteio.random() < exp(delta / temperatura)):
            atual, valor_atual = candidato, valor_candidato
            if valor_atual > melhor_valor:
                melhor, melhor_valor = atual, valor_atual
        temperatura *= configuracao.resfriamento
        iteracoes += 1

    motivo = "otimo" if melhor_valor == APTIDAO_OTIMA else "max_iteracoes"
    return ResultadoTempera(melhor, melhor_valor, iteracoes, 1 + iteracoes, motivo)
