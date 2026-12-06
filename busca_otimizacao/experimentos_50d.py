import math
import statistics
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass, replace

from .comparacao_50d import ConfiguracaoGeneticoReal, ResultadoGeneticoReal, validar_configuracao_real


@dataclass(frozen=True)
class RodadaReal:
    rodada: int
    configuracao: ConfiguracaoGeneticoReal
    resultado: ResultadoGeneticoReal
    tempo_s: float
    memoria_pico_python_bytes: int | None


def validar_bateria_real(base, populacoes, sementes, passo_curva):
    if len(populacoes) < 2 or any(type(n) is not int for n in populacoes):
        raise ValueError("Informe pelo menos dois tamanhos inteiros de população.")
    if len(set(populacoes)) != len(populacoes):
        raise ValueError("Os tamanhos de população não podem se repetir.")
    if len(sementes) < 2 or any(type(s) is not int for s in sementes) or len(set(sementes)) != len(sementes):
        raise ValueError("Informe pelo menos duas sementes inteiras distintas.")
    if type(passo_curva) is not int or passo_curva < 1:
        raise ValueError("O passo da curva deve ser um inteiro positivo.")
    for n in populacoes:
        validar_configuracao_real(replace(base, tamanho_populacao=n))
        if base.max_geracoes < 1 or base.max_avaliacoes < 2 * n - base.quantidade_elites:
            raise ValueError("Cada configuração deve permitir ao menos uma geração completa.")


def ordem_populacoes(populacoes, indice_rodada):
    deslocamento = indice_rodada % len(populacoes)
    return tuple(populacoes[deslocamento:]) + tuple(populacoes[:deslocamento])


def resumir_populacoes(rodadas):
    resumos = []
    for n in sorted({r.configuracao.tamanho_populacao for r in rodadas}):
        grupo = [r for r in rodadas if r.configuracao.tamanho_populacao == n]
        valores = [r.resultado.melhor_valor for r in grupo]
        memorias = [r.memoria_pico_python_bytes for r in grupo if r.memoria_pico_python_bytes is not None]
        sucessos = sum(r.resultado.geracao_alvo is not None for r in grupo)
        resumos.append({
            "populacao": n,
            "rodadas": len(grupo),
            "melhor_valor": min(valores),
            "pior_valor": max(valores),
            "valor_medio": statistics.mean(valores),
            "valor_mediano": statistics.median(valores),
            "desvio_padrao_amostral": statistics.stdev(valores) if len(valores) > 1 else None,
            "distancia_euclidiana_media_ao_otimo": statistics.mean(math.hypot(*r.resultado.melhor_solucao) for r in grupo),
            "sucessos_tolerancia": sucessos,
            "taxa_sucesso": sucessos / len(grupo),
            "avaliacoes_medias": statistics.mean(r.resultado.avaliacoes for r in grupo),
            "geracoes_medias": statistics.mean(r.resultado.geracoes for r in grupo),
            "tempo_medio_s": statistics.mean(r.tempo_s for r in grupo),
            "tempo_mediano_s": statistics.median(r.tempo_s for r in grupo),
            "medicoes_memoria": len(memorias),
            "memoria_pico_media_bytes": statistics.mean(memorias) if memorias else None,
            "memoria_pico_maxima_bytes": max(memorias) if memorias else None,
            "motivos_parada": dict(Counter(r.resultado.motivo_parada for r in grupo)),
        })
    return resumos


def construir_curvas_avaliacoes(rodadas, orcamento, passo):
    if not rodadas or type(passo) is not int or passo < 1:
        raise ValueError("Informe rodadas e um passo inteiro positivo.")
    inicio = max(r.configuracao.tamanho_populacao for r in rodadas)
    if type(orcamento) is not int or orcamento < inicio:
        raise ValueError("Orçamento incompatível com as populações iniciais.")
    grade = sorted(set(range(inicio, orcamento + 1, passo)) | {orcamento})
    curvas = []
    for n in sorted({r.configuracao.tamanho_populacao for r in rodadas}):
        grupo = [r for r in rodadas if r.configuracao.tamanho_populacao == n]
        historicos = []
        for rodada in grupo:
            h = rodada.resultado.historico
            if not h or h[0].avaliacoes > inicio:
                raise ValueError("O histórico deve incluir a população inicial.")
            avaliacoes = [item.avaliacoes for item in h]
            if any(a >= b for a, b in zip(avaliacoes, avaliacoes[1:])):
                raise ValueError("As avaliações no histórico devem ser estritamente crescentes.")
            historicos.append((avaliacoes, [item.melhor_valor_acumulado for item in h]))
        for limite in grade:
            valores = [custos[bisect_right(avaliacoes, limite) - 1] for avaliacoes, custos in historicos]
            curvas.append({
                "populacao": n,
                "avaliacoes_grade": limite,
                "rodadas": len(grupo),
                "melhor_valor_medio": statistics.mean(valores),
                "melhor_valor_mediano": statistics.median(valores),
                "minimo": min(valores),
                "maximo": max(valores),
            })
    return curvas


def comparar_populacoes_pareadas(rodadas):
    grupos = {}
    for rodada in rodadas:
        grupo = grupos.setdefault(rodada.configuracao.tamanho_populacao, {})
        semente = rodada.configuracao.semente
        if semente in grupo:
            raise ValueError("Rodada duplicada para a população e semente.")
        grupo[semente] = rodada
    if len(grupos) < 2:
        raise ValueError("A comparação exige pelo menos duas populações.")
    referencia = min(grupos)
    pares = []
    for n, grupo in sorted(grupos.items()):
        if n == referencia:
            continue
        if grupo.keys() != grupos[referencia].keys():
            raise ValueError("As populações precisam das mesmas sementes.")
        for semente in sorted(grupo):
            atual = grupo[semente]
            base = grupos[referencia][semente]
            pares.append({
                "populacao_referencia": referencia,
                "populacao_comparada": n,
                "semente": semente,
                "valor_referencia": base.resultado.melhor_valor,
                "valor_comparado": atual.resultado.melhor_valor,
                "diferenca_comparado_menos_referencia": atual.resultado.melhor_valor - base.resultado.melhor_valor,
                "avaliacoes_referencia": base.resultado.avaliacoes,
                "avaliacoes_comparado": atual.resultado.avaliacoes,
            })
    return pares
