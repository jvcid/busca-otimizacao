import math
import statistics
from collections import Counter
from dataclasses import dataclass, replace
from time import perf_counter

from .caixeiro import ConfiguracaoGenetico, ResultadoGenetico, executar_genetico


@dataclass(frozen=True)
class RodadaExperimento:
    rodada: int
    configuracao: ConfiguracaoGenetico
    resultado: ResultadoGenetico
    tempo_s: float


def validar_experimento(base, elites, sementes_piloto, sementes_comparacao):
    if not elites or len(set(elites)) != len(elites):
        raise ValueError("Informe configurações de elitismo distintas.")
    if 0 not in elites or not any(ne > 0 for ne in elites):
        raise ValueError("Compare Ne=0 com pelo menos uma configuração Ne>0.")
    if type(base.tamanho_populacao) is not int or base.tamanho_populacao < 2:
        raise ValueError("População deve ser um inteiro de pelo menos 2.")
    if any(type(ne) is not int or not 0 <= ne < base.tamanho_populacao for ne in elites):
        raise ValueError("Elites devem ser inteiros entre zero e N-1.")
    if type(base.max_geracoes) is not int or base.max_geracoes < 1:
        raise ValueError("O experimento exige pelo menos uma geração.")
    if type(base.tamanho_torneio) is not int or not 1 <= base.tamanho_torneio <= base.tamanho_populacao:
        raise ValueError("Torneio incompatível com a população.")
    if base.probabilidade_mutacao != 0.01 or base.custo_alvo is not None:
        raise ValueError("Use mutação de 1% e deixe o piloto definir o alvo.")
    if type(base.max_avaliacoes) is not int or base.max_avaliacoes < 2 * base.tamanho_populacao:
        raise ValueError("O orçamento deve permitir a população inicial e uma geração sem elites.")
    for sementes in (sementes_piloto, sementes_comparacao):
        if len(sementes) < 2 or len(set(sementes)) != len(sementes):
            raise ValueError("Cada fase exige pelo menos duas sementes distintas.")
        if any(type(semente) is not int for semente in sementes):
            raise ValueError("As sementes devem ser inteiras.")
    if set(sementes_piloto) & set(sementes_comparacao):
        raise ValueError("As sementes do piloto e da comparação não podem se sobrepor.")


def executar_bateria(instancia, base, elites, sementes, alvo=None, ao_concluir=None):
    rodadas = []
    for numero, semente in enumerate(sementes, start=1):
        ordem = elites if numero % 2 else tuple(reversed(elites))
        for ne in ordem:
            configuracao = replace(base, quantidade_elites=ne, semente=semente, custo_alvo=alvo)
            inicio = perf_counter()
            resultado = executar_genetico(instancia, configuracao)
            rodada = RodadaExperimento(numero, configuracao, resultado, perf_counter() - inicio)
            rodadas.append(rodada)
            if ao_concluir is not None:
                ao_concluir(rodada)
    return rodadas


def definir_alvo(piloto):
    if not piloto:
        raise ValueError("O piloto não pode estar vazio.")
    custos = [rodada.resultado.melhor_custo for rodada in piloto]
    if any(not math.isfinite(custo) or custo < 0 for custo in custos):
        raise ValueError("Os custos do piloto devem ser finitos e não negativos.")
    grupos = {}
    for rodada in piloto:
        ne = rodada.configuracao.quantidade_elites
        sementes = grupos.setdefault(ne, set())
        if rodada.configuracao.semente in sementes:
            raise ValueError("Há uma semente duplicada na configuração do piloto.")
        sementes.add(rodada.configuracao.semente)
    if 0 not in grupos or len(grupos) < 2 or any(s != grupos[0] for s in grupos.values()):
        raise ValueError("O piloto precisa das mesmas sementes em todas as configurações.")
    return statistics.median(custos)


def resumir_rodadas(rodadas, alvo):
    resumos = []
    for ne in sorted({r.configuracao.quantidade_elites for r in rodadas}):
        grupo = [r for r in rodadas if r.configuracao.quantidade_elites == ne]
        custos = [r.resultado.melhor_custo for r in grupo]
        sucessos = [r for r in grupo if r.resultado.geracao_alvo is not None]
        frequencias = Counter(r.resultado.geracao_alvo for r in sucessos)
        frequencia = max(frequencias.values(), default=0)
        modas = sorted(g for g, n in frequencias.items() if n == frequencia)
        resumos.append({
            "elites": ne,
            "rodadas": len(grupo),
            "custo_alvo": alvo,
            "sucessos": len(sucessos),
            "falhas": len(grupo) - len(sucessos),
            "taxa_sucesso": len(sucessos) / len(grupo),
            "modas_geracao_sucessos": modas,
            "frequencia_modal": frequencia,
            "interpretacao_moda": (
                "sem_sucessos" if not sucessos else
                "sem_repeticao" if frequencia == 1 else
                "unica" if len(modas) == 1 else "multimodal"
            ),
            "frequencias_geracao_sucessos": dict(sorted(frequencias.items())),
            "melhor_custo": min(custos),
            "pior_custo": max(custos),
            "custo_medio": statistics.mean(custos),
            "custo_mediano": statistics.median(custos),
            "desvio_padrao_amostral_custo": statistics.stdev(custos) if len(custos) > 1 else None,
            "avaliacoes_medias": statistics.mean(r.resultado.avaliacoes for r in grupo),
            "tempo_medio_s": statistics.mean(r.tempo_s for r in grupo),
            "motivos_parada": dict(Counter(r.resultado.motivo_parada for r in grupo)),
        })
    return resumos


def comparar_pares(rodadas):
    grupos = {}
    for rodada in rodadas:
        grupo = grupos.setdefault(rodada.configuracao.quantidade_elites, {})
        semente = rodada.configuracao.semente
        if semente in grupo:
            raise ValueError("Há uma rodada duplicada na comparação.")
        grupo[semente] = rodada
    if 0 not in grupos:
        raise ValueError("Falta o grupo sem elitismo.")
    pares = []
    for ne, grupo in sorted(grupos.items()):
        if ne == 0:
            continue
        if grupo.keys() != grupos[0].keys():
            raise ValueError("Os grupos precisam das mesmas sementes.")
        for semente in sorted(grupo):
            com = grupo[semente].resultado
            sem = grupos[0][semente].resultado
            delta = com.melhor_custo - sem.melhor_custo
            pares.append({
                "elites": ne,
                "semente": semente,
                "custo_sem_elites": sem.melhor_custo,
                "custo_com_elites": com.melhor_custo,
                "diferenca_com_menos_sem": delta,
                "menor_custo": "empate" if delta == 0 else "com_elites" if delta < 0 else "sem_elites",
                "sucesso_sem_elites": sem.geracao_alvo is not None,
                "sucesso_com_elites": com.geracao_alvo is not None,
                "avaliacoes_sem_elites": sem.avaliacoes,
                "avaliacoes_com_elites": com.avaliacoes,
            })
    return pares
