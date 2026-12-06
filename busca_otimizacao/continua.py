"""Funções objetivo e problemas de busca contínua da AV3."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from math import cos, e, exp, expm1, pi, sin, sqrt, tau
from typing import Literal

Ponto = tuple[float, float]
TOLERANCIA_OBJETIVO = 1e-4


@dataclass(frozen=True)
class ProblemaContinuo:
    nome: str
    _funcao: Callable[[float, float], float]
    limites: tuple[Ponto, Ponto]
    sentido: Literal["minimizar", "maximizar"]
    ponto_referencia: Ponto
    valor_referencia: float

    def avaliar(self, ponto: Sequence[float]) -> float:
        """Avalia um vetor de duas coordenadas dentro dos limites inclusivos."""
        if len(ponto) != 2:
            raise ValueError("O ponto deve ter duas coordenadas.")
        if not all(
            inferior <= valor <= superior
            for valor, (inferior, superior) in zip(ponto, self.limites)
        ):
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
