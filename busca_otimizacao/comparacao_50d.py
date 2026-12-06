import math
from collections.abc import Sequence
from dataclasses import dataclass
from random import Random


DIMENSAO_50D = 50
LIMITE_INFERIOR_50D = -5.12
LIMITE_SUPERIOR_50D = 5.12
LIMITES_50D = ((LIMITE_INFERIOR_50D, LIMITE_SUPERIOR_50D),) * DIMENSAO_50D
OTIMO_REFERENCIA_50D = 0.0


def _numero_finito(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool) and math.isfinite(valor)


def validar_vetor_50d(vetor: Sequence[float], exigir_caixa: bool = True) -> None:
    if len(vetor) != DIMENSAO_50D:
        raise ValueError("O vetor deve conter exatamente 50 variáveis.")
    if any(not _numero_finito(valor) for valor in vetor):
        raise ValueError("As coordenadas devem ser números finitos.")
    if exigir_caixa and any(not LIMITE_INFERIOR_50D <= valor <= LIMITE_SUPERIOR_50D for valor in vetor):
        raise ValueError("As coordenadas devem estar na caixa [-5.12, 5.12].")


def funcao_50d(vetor: Sequence[float]) -> float:
    validar_vetor_50d(vetor, exigir_caixa=False)
    try:
        valor = math.fsum(x * x + 10 * (1 - math.cos(math.pi * x)) for x in vetor)
    except (OverflowError, ValueError) as erro:
        raise ValueError("O cálculo da função deve produzir um valor finito.") from erro
    if not math.isfinite(valor):
        raise ValueError("O cálculo da função deve produzir um valor finito.")
    return valor


def _limitar(valor):
    return min(LIMITE_SUPERIOR_50D, max(LIMITE_INFERIOR_50D, valor))


@dataclass(frozen=True)
class ConfiguracaoGeneticoReal:
    tamanho_populacao: int = 50
    max_geracoes: int = 1000
    max_avaliacoes: int = 10000
    tamanho_torneio: int = 3
    quantidade_elites: int = 2
    eta_sbx: float = 1.0
    probabilidade_mutacao: float = 0.01
    passo_mutacao: float = 0.01
    tolerancia_objetivo: float | None = 1e-6
    semente: int = 42


@dataclass(frozen=True)
class RegistroGeracaoReal:
    geracao: int
    melhor_valor_geracao: float
    melhor_valor_acumulado: float
    avaliacoes: int


@dataclass(frozen=True)
class ResultadoGeneticoReal:
    melhor_solucao: tuple[float, ...]
    melhor_valor: float
    valor_inicial: float
    geracoes: int
    avaliacoes: int
    motivo_parada: str
    geracao_alvo: int | None
    historico: tuple[RegistroGeracaoReal, ...]


def validar_configuracao_real(cfg: ConfiguracaoGeneticoReal) -> None:
    inteiros = (
        cfg.tamanho_populacao, cfg.max_geracoes, cfg.max_avaliacoes,
        cfg.tamanho_torneio, cfg.quantidade_elites, cfg.semente,
    )
    if any(type(valor) is not int for valor in inteiros):
        raise ValueError("População, gerações, avaliações, torneio, elites e semente devem ser inteiros.")
    if cfg.tamanho_populacao < 2 or cfg.max_geracoes < 0:
        raise ValueError("Use população de pelo menos 2 e gerações não negativas.")
    if cfg.max_avaliacoes < cfg.tamanho_populacao:
        raise ValueError("O orçamento deve permitir avaliar toda a população inicial.")
    if not 1 <= cfg.tamanho_torneio <= cfg.tamanho_populacao:
        raise ValueError("Tamanho de torneio incompatível com a população.")
    if not 0 <= cfg.quantidade_elites < cfg.tamanho_populacao:
        raise ValueError("Elites devem estar entre zero e N-1.")
    if not _numero_finito(cfg.eta_sbx) or cfg.eta_sbx != 1:
        raise ValueError("O enunciado exige eta do SBX igual a 1.")
    if not _numero_finito(cfg.probabilidade_mutacao) or not 0 <= cfg.probabilidade_mutacao <= 1:
        raise ValueError("Probabilidade de mutação deve estar entre 0 e 1.")
    if not _numero_finito(cfg.passo_mutacao) or not 0 <= cfg.passo_mutacao <= 1:
        raise ValueError("Passo de mutação deve estar entre 0 e 1.")
    if cfg.tolerancia_objetivo is not None and (
        not _numero_finito(cfg.tolerancia_objetivo) or cfg.tolerancia_objetivo < 0
    ):
        raise ValueError("Tolerância deve ser finita e não negativa.")


def criar_populacao_real(tamanho: int, gerador: Random) -> list[list[float]]:
    if type(tamanho) is not int or tamanho < 2:
        raise ValueError("A população deve conter pelo menos dois indivíduos.")
    return [
        [gerador.uniform(LIMITE_INFERIOR_50D, LIMITE_SUPERIOR_50D) for _ in range(DIMENSAO_50D)]
        for _ in range(tamanho)
    ]


def selecionar_torneio_real(populacao, valores, tamanho_torneio, gerador):
    if not populacao or len(populacao) != len(valores):
        raise ValueError("Cada indivíduo deve possuir um valor objetivo.")
    if type(tamanho_torneio) is not int or not 1 <= tamanho_torneio <= len(populacao):
        raise ValueError("Tamanho de torneio incompatível com a população.")
    if any(not _numero_finito(valor) for valor in valores):
        raise ValueError("Os valores objetivos devem ser finitos.")
    candidatos = gerador.sample(range(len(populacao)), tamanho_torneio)
    indice = min(candidatos, key=valores.__getitem__)
    return list(populacao[indice])


def recombinar_sbx(pai1, pai2, gerador, eta=1.0):
    validar_vetor_50d(pai1)
    validar_vetor_50d(pai2)
    if not _numero_finito(eta) or eta != 1:
        raise ValueError("O enunciado exige eta do SBX igual a 1.")
    filho1, filho2 = [], []
    for x1, x2 in zip(pai1, pai2):
        r = gerador.random()
        beta = (2 * r) ** (1 / (eta + 1)) if r <= 0.5 else (1 / (2 * (1 - r))) ** (1 / (eta + 1))
        meio = 0.5 * (x1 + x2)
        deslocamento = 0.5 * beta * (x1 - x2)
        filho1.append(_limitar(meio + deslocamento))
        filho2.append(_limitar(meio - deslocamento))
    return filho1, filho2


def mutar_gaussiana(vetor, probabilidade, passo, gerador):
    validar_vetor_50d(vetor)
    if not _numero_finito(probabilidade) or not 0 <= probabilidade <= 1:
        raise ValueError("Probabilidade de mutação deve estar entre 0 e 1.")
    if not _numero_finito(passo) or not 0 <= passo <= 1:
        raise ValueError("Passo de mutação deve estar entre 0 e 1.")
    filho = list(vetor)
    if gerador.random() < probabilidade:
        desvio_padrao = passo * (LIMITE_SUPERIOR_50D - LIMITE_INFERIOR_50D)
        filho = [_limitar(x + desvio_padrao * gerador.gauss(0, 1)) for x in filho]
    return filho


def executar_genetico_real(
    configuracao: ConfiguracaoGeneticoReal = ConfiguracaoGeneticoReal(),
    registrar_historico: bool = True,
) -> ResultadoGeneticoReal:
    cfg = configuracao
    validar_configuracao_real(cfg)
    gerador = Random(cfg.semente)
    populacao = criar_populacao_real(cfg.tamanho_populacao, gerador)
    valores = [funcao_50d(vetor) for vetor in populacao]
    avaliacoes = cfg.tamanho_populacao
    indice = min(range(len(valores)), key=valores.__getitem__)
    melhor_solucao = tuple(populacao[indice])
    melhor_valor = valor_inicial = valores[indice]
    historico = []
    if registrar_historico:
        historico.append(RegistroGeracaoReal(0, min(valores), melhor_valor, avaliacoes))
    geracoes = 0
    geracao_alvo = None
    motivo = "max_geracoes"

    while True:
        if cfg.tolerancia_objetivo is not None and melhor_valor <= OTIMO_REFERENCIA_50D + cfg.tolerancia_objetivo:
            motivo = "tolerancia_objetivo"
            geracao_alvo = geracoes
            break
        if geracoes >= cfg.max_geracoes:
            break
        if avaliacoes + cfg.tamanho_populacao - cfg.quantidade_elites > cfg.max_avaliacoes:
            motivo = "orcamento_avaliacoes"
            break
        indices = sorted(range(len(valores)), key=valores.__getitem__)[:cfg.quantidade_elites]
        nova_populacao = [list(populacao[i]) for i in indices]
        novos_valores = [valores[i] for i in indices]
        while len(nova_populacao) < cfg.tamanho_populacao:
            pai1 = selecionar_torneio_real(populacao, valores, cfg.tamanho_torneio, gerador)
            pai2 = selecionar_torneio_real(populacao, valores, cfg.tamanho_torneio, gerador)
            filhos = recombinar_sbx(pai1, pai2, gerador, cfg.eta_sbx)
            for filho in filhos:
                if len(nova_populacao) == cfg.tamanho_populacao:
                    break
                filho = mutar_gaussiana(filho, cfg.probabilidade_mutacao, cfg.passo_mutacao, gerador)
                novos_valores.append(funcao_50d(filho))
                nova_populacao.append(filho)
                avaliacoes += 1
        populacao, valores = nova_populacao, novos_valores
        geracoes += 1
        indice = min(range(len(valores)), key=valores.__getitem__)
        if valores[indice] < melhor_valor:
            melhor_valor = valores[indice]
            melhor_solucao = tuple(populacao[indice])
        if registrar_historico:
            historico.append(RegistroGeracaoReal(geracoes, min(valores), melhor_valor, avaliacoes))

    return ResultadoGeneticoReal(
        melhor_solucao, melhor_valor, valor_inicial, geracoes,
        avaliacoes, motivo, geracao_alvo, tuple(historico),
    )
