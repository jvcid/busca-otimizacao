"""Base do algoritmo genético para o caixeiro-viajante 3D: modelos e CSV."""

import csv
import math
from dataclasses import dataclass
from pathlib import Path



@dataclass(frozen=True)
class Ponto:
    """Um registro do CSV. O identificador corresponde à linha do arquivo."""

    identificador: int
    x: float
    y: float
    z: float
    grupo: int


@dataclass(frozen=True)
class Instancia:
    """A origem fica separada dos pontos cuja ordem será otimizada."""

    origem: Ponto
    destinos: tuple[Ponto, ...]





def carregar_instancia(caminho: Path) -> Instancia:
    """Lê quatro colunas sem cabeçalho: x, y, z e grupo.

    Convenção adotada para o arquivo fornecido: grupo 0 é a origem;
    grupos positivos identificam as regiões dos pontos de visita.
    """
    origem = None
    destinos = []

    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        for linha, campos in enumerate(csv.reader(arquivo), start=1):
            if not campos:
                continue
            if len(campos) != 4:
                raise ValueError(f"Linha {linha}: esperadas quatro colunas.")

            try:
                # float também interpreta a notação científica presente no CSV.
                x, y, z, grupo_numerico = map(float, campos)
            except ValueError as erro:
                raise ValueError(f"Linha {linha}: valor não numérico.") from erro

            if not all(math.isfinite(v) for v in (x, y, z, grupo_numerico)):
                raise ValueError(f"Linha {linha}: valores devem ser finitos.")
            if not grupo_numerico.is_integer() or grupo_numerico < 0:
                raise ValueError(f"Linha {linha}: grupo deve ser inteiro não negativo.")

            ponto = Ponto(linha, x, y, z, int(grupo_numerico))
            if ponto.grupo == 0:
                if origem is not None:
                    raise ValueError(f"Linha {linha}: há mais de uma origem (grupo 0).")
                origem = ponto
            else:
                destinos.append(ponto)

    if origem is None:
        raise ValueError("O arquivo não contém uma origem (grupo 0).")
    if not destinos:
        raise ValueError("O arquivo não contém pontos de visita.")

    return Instancia(origem, tuple(destinos))
