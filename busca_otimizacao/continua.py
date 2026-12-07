"""Funções objetivo e algoritmos de busca contínua da AV3."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from math import cos, e, exp, expm1, isfinite, pi, sin, sqrt, tau
from random import Random
from typing import Literal

Ponto = tuple[float, float]
Vetor = tuple[float, ...]
Sentido = Literal["minimizar", "maximizar"]
TOLERANCIA_OBJETIVO = 1e-4


@dataclass(frozen=True)
class ProblemaContinuo:
    nome: str
    _funcao: Callable[[float, float], float]
    limites: tuple[Ponto, Ponto]
    sentido: Sentido
    ponto_referencia: Ponto
    valor_referencia: float

    def avaliar(self, ponto: Sequence[float]) -> float:
        """Avalia um vetor de duas coordenadas dentro dos limites inclusivos."""
        if len(ponto) != 2:
            raise ValueError("O ponto deve ter duas coordenadas.")
        if not _na_caixa(ponto, self.limites):
            raise ValueError(f"Ponto fora do domínio de {self.nome}: {ponto}.")
        return self._funcao(*ponto)


def _soma_quadrados(x1: float, x2: float) -> float:
    return x1**2 + x2**2


def _dois_exponenciais(x1: float, x2: float) -> float:
    return exp(-(x1**2 + x2**2)) + 2 * exp(-((x1 - 1.7)**2 + (x2 - 1.7)**2))


def _ackley(x1: float, x2: float) -> float:
    raio = sqrt((x1**2 + x2**2) / 2)
    media_cossenos = (cos(tau * x1) + cos(tau * x2)) / 2
    return -20 * expm1(-0.2 * raio) - e * expm1(media_cossenos - 1)


def _rastrigin(x1: float, x2: float) -> float:
    return x1**2 + x2**2 + 10 * (1 - cos(tau * x1)) + 10 * (1 - cos(tau * x2))


def _cosseno_exponencial(x1: float, x2: float) -> float:
    return x1 * cos(x1) / 20 + 2 * exp(-x1**2 - (x2 - 1)**2) + 0.01 * x1 * x2


def _oscilatoria(x1: float, x2: float) -> float:
    return x1 * sin(2 * tau * x1) - x2 * sin(2 * tau * x2 + pi) + 1


PROBLEMAS = {
    1: ProblemaContinuo(
        "Soma de quadrados", _soma_quadrados, ((-100, 100), (-100, 100)),
        "minimizar", (0.0, 0.0), 0.0,
    ),
    2: ProblemaContinuo(
        "Dois termos exponenciais", _dois_exponenciais, ((-2, 4), (-2, 5)),
        "maximizar", (1.697330700235, 1.697330700235), 2.003116746063,
    ),
    3: ProblemaContinuo(
        "Ackley", _ackley, ((-8, 8), (-8, 8)),
        "minimizar", (0.0, 0.0), 0.0,
    ),
    4: ProblemaContinuo(
        "Rastrigin 2D", _rastrigin, ((-5.12, 5.12), (-5.12, 5.12)),
        "minimizar", (0.0, 0.0), 0.0,
    ),
    5: ProblemaContinuo(
        "Cosseno e exponencial", _cosseno_exponencial, ((-10, 10), (-10, 10)),
        "maximizar", (0.014999249705, 1.000037506561), 2.000449969062,
    ),
    6: ProblemaContinuo(
        "Oscilatória com senos", _oscilatoria, ((-1, 3), (-1, 3)),
        "maximizar", (2.627409460265, 2.627409460265), 6.252410380629,
    ),
}


@dataclass(frozen=True)
class ResultadoBusca:
    solucao: Vetor
    valor_objetivo: float
    iteracoes: int
    avaliacoes: int
    motivo_parada: Literal["max_iteracoes", "max_avaliacoes", "estagnacao"]
    historico: tuple[float, ...] = ()


def hill_climbing(
    funcao: Callable[[Vetor], float],
    limites: Sequence[Ponto],
    sentido: Sentido,
    *,
    semente: int,
    epsilon: float = 0.1,
    vizinhos_por_iteracao: int = 10,
    max_iteracoes: int = 1000,
    estagnacao: int | None = None,
) -> ResultadoBusca:
    """Parte dos limites inferiores e aceita o primeiro vizinho que melhora."""
    if not isfinite(epsilon) or epsilon <= 0:
        raise ValueError("epsilon deve ser finito e positivo.")
    if not isinstance(vizinhos_por_iteracao, int) or vizinhos_por_iteracao < 1:
        raise ValueError("vizinhos_por_iteracao deve ser um inteiro positivo.")
    return _buscar(
        funcao, limites, sentido, "hill_climbing", semente, max_iteracoes, estagnacao,
        passo=epsilon, tentativas_por_iteracao=vizinhos_por_iteracao,
    )


def lrs(
    funcao: Callable[[Vetor], float],
    limites: Sequence[Ponto],
    sentido: Sentido,
    *,
    semente: int,
    sigma: float = 0.1,
    max_avaliacoes: int | None = None,
    max_iteracoes: int | None = None,
    estagnacao: int | None = None,
    registrar_historico: bool = False,
) -> ResultadoBusca:
    """Perturba o melhor vetor com ruído gaussiano em cada coordenada.

    O orçamento conta a avaliação inicial. Sem teto de iterações explícito,
    usa o orçamento informado ou 1.000 iterações quando não houver orçamento.
    Com registrar_historico, historico[i] guarda o melhor valor após i + 1
    avaliações. Por padrão, o histórico é vazio.
    """
    if not 0 < sigma < 1:
        raise ValueError("sigma deve satisfazer 0 < sigma < 1.")
    if max_avaliacoes is not None and (
        not isinstance(max_avaliacoes, int) or max_avaliacoes < 1
    ):
        raise ValueError("max_avaliacoes deve ser um inteiro positivo.")
    if max_iteracoes is None:
        max_iteracoes = 1000 if max_avaliacoes is None else max_avaliacoes - 1
    return _buscar(
        funcao, limites, sentido, "lrs", semente, max_iteracoes, estagnacao,
        passo=sigma, max_avaliacoes=max_avaliacoes, registrar_historico=registrar_historico,
    )


def grs(
    funcao: Callable[[Vetor], float],
    limites: Sequence[Ponto],
    sentido: Sentido,
    *,
    semente: int,
    max_iteracoes: int = 1000,
    estagnacao: int | None = None,
) -> ResultadoBusca:
    """Sorteia o vetor inicial e todos os candidatos uniformemente na caixa."""
    return _buscar(funcao, limites, sentido, "grs", semente, max_iteracoes, estagnacao)


def _na_caixa(ponto: Sequence[float], limites: Sequence[Ponto]) -> bool:
    return all(inferior <= valor <= superior for valor, (inferior, superior) in zip(ponto, limites))


def _sortear_uniforme(rng: Random, limites: Sequence[Ponto]) -> Vetor:
    return tuple(rng.uniform(inferior, superior) for inferior, superior in limites)


def _gerar_candidato(rng: Random, metodo: str, melhor: Vetor, limites: Sequence[Ponto], passo: float) -> Vetor:
    if metodo == "hill_climbing":
        return tuple(
            rng.uniform(max(inferior, valor - passo), min(superior, valor + passo))
            for valor, (inferior, superior) in zip(melhor, limites)
        )
    if metodo == "lrs":
        return tuple(
            min(superior, max(inferior, rng.gauss(valor, passo)))
            for valor, (inferior, superior) in zip(melhor, limites)
        )
    return _sortear_uniforme(rng, limites)


def _buscar(
    funcao: Callable[[Vetor], float],
    limites: Sequence[Ponto],
    sentido: Sentido,
    metodo: str,
    semente: int,
    max_iteracoes: int,
    estagnacao: int | None,
    *,
    passo: float = 0,
    tentativas_por_iteracao: int = 1,
    max_avaliacoes: int | None = None,
    registrar_historico: bool = False,
) -> ResultadoBusca:
    if not limites or any(
        not (inferior <= superior and isfinite(superior - inferior))
        for inferior, superior in limites
    ):
        raise ValueError("Informe uma caixa com intervalos ordenados e amplitude finita.")
    if sentido not in ("minimizar", "maximizar"):
        raise ValueError("sentido deve ser 'minimizar' ou 'maximizar'.")
    if not isinstance(max_iteracoes, int) or max_iteracoes < 0:
        raise ValueError("max_iteracoes deve ser um inteiro não negativo.")
    if estagnacao is not None and (not isinstance(estagnacao, int) or estagnacao < 1):
        raise ValueError("estagnacao deve ser um inteiro positivo ou None.")

    def avaliar(ponto: Vetor) -> float:
        if not _na_caixa(ponto, limites):
            raise ValueError(f"Candidato fora da caixa: {ponto}.")
        valor = funcao(ponto)
        if not isfinite(valor):
            raise ValueError("A função objetivo deve retornar um valor finito.")
        return valor

    rng = Random(semente)
    melhor = tuple(inferior for inferior, _ in limites) if metodo == "hill_climbing" else _sortear_uniforme(rng, limites)
    melhor_valor = avaliar(melhor)
    historico = [melhor_valor] if registrar_historico else None
    fator = 1 if sentido == "maximizar" else -1
    avaliacoes = 1
    iteracoes = 0
    sem_melhora = 0

    while True:
        if max_avaliacoes is not None and avaliacoes >= max_avaliacoes:
            motivo = "max_avaliacoes"
            break
        if iteracoes >= max_iteracoes:
            motivo = "max_iteracoes"
            break
        if estagnacao is not None and sem_melhora >= estagnacao:
            motivo = "estagnacao"
            break

        iteracoes += 1
        for _ in range(tentativas_por_iteracao):
            candidato = _gerar_candidato(rng, metodo, melhor, limites, passo)
            valor = avaliar(candidato)
            avaliacoes += 1
            melhorou = fator * valor > fator * melhor_valor
            if melhorou:
                melhor, melhor_valor = candidato, valor
                sem_melhora = 0
            if historico is not None:
                historico.append(melhor_valor)
            if melhorou:
                break
        else:
            sem_melhora += 1

    return ResultadoBusca(
        melhor, melhor_valor, iteracoes, avaliacoes, motivo,
        historico=tuple(historico) if historico is not None else (),
    )
