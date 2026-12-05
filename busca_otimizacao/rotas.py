from math import sqrt

from .caixeiro import Ponto


def calcular_distancia(ponto1: Ponto, ponto2: Ponto) -> float:
    dx = ponto2.x - ponto1.x
    dy = ponto2.y - ponto1.y
    dz = ponto2.z - ponto1.z

    return sqrt(dx ** 2 + dy ** 2 + dz ** 2)
