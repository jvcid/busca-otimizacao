from collections.abc import Sequence
import csv
import math
from dataclasses import dataclass
from pathlib import Path
from random import Random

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


@dataclass(frozen=True)
class ConfiguracaoGenetico:
    tamanho_populacao: int = 100
    max_geracoes: int = 200
    tamanho_torneio: int = 3
    probabilidade_mutacao: float = 0.01
    quantidade_elites: int = 2
    semente: int = 42
    custo_alvo: float | None = None
    max_avaliacoes: int | None = None


@dataclass(frozen=True)
class RegistroGeracao:
    geracao: int
    melhor_custo_geracao: float
    melhor_custo_acumulado: float
    avaliacoes: int


@dataclass(frozen=True)
class ResultadoGenetico:
    melhor_rota: tuple[int, ...]
    melhor_custo: float
    custo_inicial: float
    geracoes: int
    avaliacoes: int
    motivo_parada: str
    geracao_alvo: int | None
    historico: tuple[RegistroGeracao, ...]


def criar_populacao(
    quantidade_destinos: int,
    tamanho_populacao: int,
    gerador: Random,
) -> list[list[int]]:
    if type(quantidade_destinos) is not int or quantidade_destinos < 1:
        raise ValueError("A população precisa de pelo menos um destino.")
    if type(tamanho_populacao) is not int or tamanho_populacao < 2:
        raise ValueError("A população precisa de pelo menos dois indivíduos.")
    return [
        gerador.sample(range(1, quantidade_destinos + 1), quantidade_destinos)
        for _ in range(tamanho_populacao)
    ]


def selecionar_torneio(
    populacao: Sequence[Sequence[int]],
    custos: Sequence[float],
    tamanho_torneio: int,
    gerador: Random,
) -> list[int]:
    if len(populacao) != len(custos) or not populacao:
        raise ValueError("Cada indivíduo deve possuir um custo.")
    if type(tamanho_torneio) is not int or not 1 <= tamanho_torneio <= len(populacao):
        raise ValueError("O tamanho do torneio deve estar entre 1 e o tamanho da população.")
    if any(not math.isfinite(custo) for custo in custos):
        raise ValueError("Os custos devem ser finitos.")
    candidatos = gerador.sample(range(len(populacao)), tamanho_torneio)
    vencedor = min(candidatos, key=lambda indice: custos[indice])
    return list(populacao[vencedor])


def recombinar_dois_pontos(
    pai1: Sequence[int],
    pai2: Sequence[int],
    gerador: Random,
) -> tuple[list[int], list[int]]:
    quantidade = len(pai1)
    validar_rota(pai1, quantidade)
    validar_rota(pai2, quantidade)
    if quantidade < 2:
        return list(pai1), list(pai2)
    inicio, fim = sorted(gerador.sample(range(quantidade + 1), 2))

    def construir_filho(base, outro):
        trecho = list(base[inicio:fim])
        utilizados = set(trecho)
        restantes = [gene for gene in outro if gene not in utilizados]
        return restantes[:inicio] + trecho + restantes[inicio:]

    return construir_filho(pai1, pai2), construir_filho(pai2, pai1)


def mutar_troca(
    rota: Sequence[int],
    probabilidade: float,
    gerador: Random,
) -> list[int]:
    if not math.isfinite(probabilidade) or not 0 <= probabilidade <= 1:
        raise ValueError("A probabilidade de mutação deve estar entre 0 e 1.")
    validar_rota(rota, len(rota))
    filho = list(rota)
    if len(filho) >= 2 and gerador.random() < probabilidade:
        i, j = gerador.sample(range(len(filho)), 2)
        filho[i], filho[j] = filho[j], filho[i]
    return filho


def executar_genetico(
    instancia: Instancia,
    configuracao: ConfiguracaoGenetico = ConfiguracaoGenetico(),
) -> ResultadoGenetico:
    cfg = configuracao
    inteiros = (
        cfg.tamanho_populacao, cfg.max_geracoes,
        cfg.tamanho_torneio, cfg.quantidade_elites, cfg.semente,
    )
    if any(type(valor) is not int for valor in inteiros):
        raise ValueError("População, gerações, torneio, elites e semente devem ser inteiros.")
    if cfg.tamanho_populacao < 2 or cfg.max_geracoes < 0:
        raise ValueError("Use população de pelo menos 2 e gerações não negativas.")
    if not 1 <= cfg.tamanho_torneio <= cfg.tamanho_populacao:
        raise ValueError("Tamanho de torneio incompatível com a população.")
    if not 0 <= cfg.quantidade_elites < cfg.tamanho_populacao:
        raise ValueError("O elitismo deve preservar de zero a N-1 indivíduos.")
    if not math.isfinite(cfg.probabilidade_mutacao) or not 0 <= cfg.probabilidade_mutacao <= 1:
        raise ValueError("Probabilidade de mutação inválida.")
    if cfg.custo_alvo is not None and (not math.isfinite(cfg.custo_alvo) or cfg.custo_alvo < 0):
        raise ValueError("O custo alvo deve ser finito e não negativo.")
    if cfg.max_avaliacoes is not None and (
        type(cfg.max_avaliacoes) is not int or cfg.max_avaliacoes < cfg.tamanho_populacao
    ):
        raise ValueError("O orçamento deve permitir avaliar toda a população inicial.")
    if not instancia.destinos:
        raise ValueError("A instância precisa de pelo menos um destino.")
    pontos = (instancia.origem,) + instancia.destinos
    if any(not all(math.isfinite(v) for v in (p.x, p.y, p.z)) for p in pontos):
        raise ValueError("As coordenadas devem ser finitas.")
    if len({p.identificador for p in pontos}) != len(pontos):
        raise ValueError("Os pontos devem possuir identificadores distintos.")

    gerador = Random(cfg.semente)
    matriz = construir_matriz_distancias(instancia)
    populacao = criar_populacao(len(instancia.destinos), cfg.tamanho_populacao, gerador)
    custos = [calcular_custo_rota_matriz(matriz, rota) for rota in populacao]
    if any(not math.isfinite(custo) for custo in custos):
        raise ValueError("As distâncias calculadas devem ser finitas.")
    avaliacoes = len(populacao)
    indice = min(range(len(custos)), key=custos.__getitem__)
    melhor_rota = tuple(populacao[indice])
    melhor_custo = custo_inicial = custos[indice]
    historico = [RegistroGeracao(0, min(custos), melhor_custo, avaliacoes)]
    geracoes = 0
    geracao_alvo = None
    motivo = "max_geracoes"

    while True:
        if cfg.custo_alvo is not None and melhor_custo <= cfg.custo_alvo:
            motivo = "custo_alvo"
            geracao_alvo = geracoes
            break
        if geracoes >= cfg.max_geracoes:
            break
        novos_individuos = cfg.tamanho_populacao - cfg.quantidade_elites
        if cfg.max_avaliacoes is not None and avaliacoes + novos_individuos > cfg.max_avaliacoes:
            motivo = "orcamento_avaliacoes"
            break

        indices_elites = sorted(range(len(custos)), key=custos.__getitem__)[:cfg.quantidade_elites]
        nova_populacao = [list(populacao[i]) for i in indices_elites]
        novos_custos = [custos[i] for i in indices_elites]

        while len(nova_populacao) < cfg.tamanho_populacao:
            pai1 = selecionar_torneio(populacao, custos, cfg.tamanho_torneio, gerador)
            pai2 = selecionar_torneio(populacao, custos, cfg.tamanho_torneio, gerador)
            for filho in recombinar_dois_pontos(pai1, pai2, gerador):
                if len(nova_populacao) == cfg.tamanho_populacao:
                    break
                filho = mutar_troca(filho, cfg.probabilidade_mutacao, gerador)
                nova_populacao.append(filho)
                novos_custos.append(calcular_custo_rota_matriz(matriz, filho))
                avaliacoes += 1

        populacao, custos = nova_populacao, novos_custos
        geracoes += 1
        indice = min(range(len(custos)), key=custos.__getitem__)
        if custos[indice] < melhor_custo:
            melhor_custo = custos[indice]
            melhor_rota = tuple(populacao[indice])
        historico.append(RegistroGeracao(geracoes, min(custos), melhor_custo, avaliacoes))

    return ResultadoGenetico(
        melhor_rota, melhor_custo, custo_inicial, geracoes,
        avaliacoes, motivo, geracao_alvo, tuple(historico),
    )
