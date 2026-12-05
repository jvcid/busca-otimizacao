from collections.abc import Sequence
import csv
import math
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Ponto:
    identificador: int
    x: float
    y: float
    z: float
    grupo: int

@dataclass(frozen=True)
class Instancia:
    origem: Ponto
    destinos: tuple[Ponto, ...]

def carregar_instancia(caminho: Path) -> Instancia:
    origem = None
    destinos = []
    with caminho.open(encoding='utf-8-sig', newline='') as arquivo:
        for linha, campos in enumerate(csv.reader(arquivo), start=1):
            if not campos:
                continue
            if len(campos) != 4:
                raise ValueError(f'Linha {linha}: esperadas quatro colunas.')
            try:
                x, y, z, grupo_numerico = map(float, campos)
            except ValueError as erro:
                raise ValueError(f'Linha {linha}: valor não numérico.') from erro
            if not all((math.isfinite(v) for v in (x, y, z, grupo_numerico))):
                raise ValueError(f'Linha {linha}: valores devem ser finitos.')
            if not grupo_numerico.is_integer() or grupo_numerico < 0:
                raise ValueError(f'Linha {linha}: grupo deve ser inteiro não negativo.')
            ponto = Ponto(linha, x, y, z, int(grupo_numerico))
            if ponto.grupo == 0:
                if origem is not None:
                    raise ValueError(f'Linha {linha}: há mais de uma origem (grupo 0).')
                origem = ponto
            else:
                destinos.append(ponto)
    if origem is None:
        raise ValueError('O arquivo não contém uma origem (grupo 0).')
    if not destinos:
        raise ValueError('O arquivo não contém pontos de visita.')
    return Instancia(origem, tuple(destinos))


def calcular_distancia(ponto1: Ponto, ponto2: Ponto) -> float:
    dx = ponto2.x - ponto1.x
    dy = ponto2.y - ponto1.y
    dz = ponto2.z - ponto1.z
    return math.sqrt(dx ** 2 + dy ** 2 + dz ** 2)


def calcular_custo_rota(origem: Ponto, destinos: Sequence[Ponto]) -> float:
    custo_total = 0.0
    ponto_atual = origem
    for destino in destinos:
        custo_total += calcular_distancia(ponto_atual, destino)
        ponto_atual = destino
    custo_total += calcular_distancia(ponto_atual, origem)
    return custo_total


def construir_matriz_distancias(instancia: Instancia) -> list[list[float]]:
    pontos = (instancia.origem,) + instancia.destinos
    quantidade = len(pontos)
    matriz = [[0.0 for _ in range(quantidade)] for _ in range(quantidade)]
    for i in range(quantidade):
        for j in range(i + 1, quantidade):
            distancia = calcular_distancia(pontos[i], pontos[j])
            matriz[i][j] = distancia
            matriz[j][i] = distancia
    return matriz


def validar_rota(rota: Sequence[int], quantidade_destinos: int) -> None:
    if type(quantidade_destinos) is not int or quantidade_destinos < 0:
        raise ValueError("A quantidade de destinos deve ser um inteiro não negativo.")
    if len(rota) != quantidade_destinos:
        raise ValueError("A rota deve conter todos os destinos exatamente uma vez.")
    for indice in rota:
        if type(indice) is not int or not 1 <= indice <= quantidade_destinos:
            raise ValueError("A rota deve conter índices inteiros de 1 até a quantidade de destinos.")
    if len(set(rota)) != quantidade_destinos:
        raise ValueError("A rota não pode repetir destinos.")


def calcular_custo_rota_matriz(
    matriz: Sequence[Sequence[float]],
    rota: Sequence[int],
) -> float:
    quantidade = len(matriz)
    if quantidade == 0 or any(len(linha) != quantidade for linha in matriz):
        raise ValueError("A matriz deve ser quadrada e conter a origem.")
    validar_rota(rota, quantidade - 1)
    custo_total = 0.0
    ponto_atual = 0
    for destino in rota:
        custo_total += matriz[ponto_atual][destino]
        ponto_atual = destino
    custo_total += matriz[ponto_atual][0]
    return custo_total
