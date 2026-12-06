"""Reinicia a Têmpera Simulada até encontrar as 92 soluções das oito rainhas."""

import argparse
import csv
import json
import platform
from dataclasses import asdict
from datetime import UTC, datetime
from itertools import count, permutations
from pathlib import Path
from time import perf_counter

from .rainhas import APTIDAO_OTIMA, TAMANHO, TOTAL_SOLUCOES, ConfiguracaoTempera, tempera_simulada

CAMPOS_RODADA = (
    "experimento", "rodada", "metodo", "problema", "configuracao", "semente", "solucao",
    "valor_objetivo", "passos", "unidade_passos", "avaliacoes", "tempo_s", "motivo_parada",
)
CAMPOS_DESCOBERTA = (
    "descoberta", "rodada", "semente", "solucao", "valor_objetivo", "iteracoes_acumuladas",
    "avaliacoes_acumuladas", "tempo_busca_acumulado_s",
)


def _salvar_json(caminho, dados):
    caminho.write_text(json.dumps(dados, indent=2) + "\n", encoding="utf-8")


def _validar_solucoes(solucoes):
    # A enumeração independente acontece somente depois da busca.
    exatas = {
        linhas for linhas in permutations(range(1, TAMANHO + 1))
        if len({linha + coluna for coluna, linha in enumerate(linhas)}) == TAMANHO
        and len({linha - coluna for coluna, linha in enumerate(linhas)}) == TAMANHO
    }
    if len(exatas) != TOTAL_SOLUCOES or not solucoes <= exatas:
        raise RuntimeError("As descobertas não conferem com o validador independente.")


def executar(destino, configuracao, semente_inicial, max_tentativas=None):
    """Exporta cada tentativa, as primeiras descobertas e o custo acumulado."""
    destino.mkdir(parents=True)
    parametros = {"limites": [1, TAMANHO], "sentido": "maximizar", **asdict(configuracao)}
    _salvar_json(destino / "configuracao.json", {
        "python": platform.python_version(), "plataforma": platform.platform(),
        "processador": platform.processor(), **parametros,
        "semente_inicial": semente_inicial, "incremento_semente": 1,
        "max_tentativas": max_tentativas, "aptidao_otima": APTIDAO_OTIMA,
        "alvo_solucoes_distintas": TOTAL_SOLUCOES,
    })
    parametros_json = json.dumps(parametros)
    rodadas = count(1) if max_tentativas is None else range(1, max_tentativas + 1)

    solucoes = set()
    tentativas = duplicatas = iteracoes = avaliacoes = 0
    tempo_busca = 0.0
    with (
        (destino / "rodadas.csv").open("w", encoding="utf-8", newline="") as arquivo_rodadas,
        (destino / "descobertas.csv").open("w", encoding="utf-8", newline="") as arquivo_descobertas,
    ):
        escritor_rodadas = csv.DictWriter(arquivo_rodadas, fieldnames=CAMPOS_RODADA)
        escritor_descobertas = csv.DictWriter(arquivo_descobertas, fieldnames=CAMPOS_DESCOBERTA)
        escritor_rodadas.writeheader()
        escritor_descobertas.writeheader()
        for tentativas in rodadas:
            semente = semente_inicial + tentativas - 1
            inicio = perf_counter()
            resultado = tempera_simulada(semente=semente, configuracao=configuracao)
            tempo = perf_counter() - inicio
            tempo_busca += tempo
            iteracoes += resultado.iteracoes
            avaliacoes += resultado.avaliacoes
            solucao_json = json.dumps(resultado.solucao)
            escritor_rodadas.writerow({
                "experimento": "oito_rainhas", "rodada": tentativas, "metodo": "tempera_simulada",
                "problema": "oito_rainhas", "configuracao": parametros_json, "semente": semente,
                "solucao": solucao_json, "valor_objetivo": resultado.valor_objetivo,
                "passos": resultado.iteracoes, "unidade_passos": "iteracao", "avaliacoes": resultado.avaliacoes,
                "tempo_s": tempo, "motivo_parada": resultado.motivo_parada,
            })
            if resultado.valor_objetivo != APTIDAO_OTIMA:
                continue
            if resultado.solucao in solucoes:
                duplicatas += 1
                continue
            solucoes.add(resultado.solucao)
            escritor_descobertas.writerow({
                "descoberta": len(solucoes), "rodada": tentativas, "semente": semente,
                "solucao": solucao_json, "valor_objetivo": resultado.valor_objetivo,
                "iteracoes_acumuladas": iteracoes, "avaliacoes_acumuladas": avaliacoes,
                "tempo_busca_acumulado_s": tempo_busca,
            })
            if len(solucoes) == TOTAL_SOLUCOES:
                break

    _validar_solucoes(solucoes)
    resumo = {
        "tentativas": tentativas, "solucoes_distintas": len(solucoes), "duplicatas": duplicatas,
        "tentativas_sem_otimo": tentativas - len(solucoes) - duplicatas,
        "iteracoes": iteracoes, "avaliacoes": avaliacoes, "tempo_busca_s": tempo_busca,
        "motivo_parada": "todas_solucoes" if len(solucoes) == TOTAL_SOLUCOES else "max_tentativas",
    }
    _salvar_json(destino / "resumo.json", resumo)
    return resumo


def main():
    padrao = ConfiguracaoTempera()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--semente", type=int, default=42, help="Primeira semente da sequência de tentativas.")
    parser.add_argument("--temperatura-inicial", type=float, default=padrao.temperatura_inicial)
    parser.add_argument("--resfriamento", type=float, default=padrao.resfriamento)
    parser.add_argument("--max-iteracoes", type=int, default=padrao.max_iteracoes, help="Teto por tentativa.")
    parser.add_argument("--max-tentativas", type=int, help="Limite de tentativas para rodadas curtas.")
    parser.add_argument("--saida", type=Path, default=Path("resultados/rainhas"))
    args = parser.parse_args()
    try:
        configuracao = ConfiguracaoTempera(args.temperatura_inicial, args.resfriamento, args.max_iteracoes)
    except ValueError as erro:
        parser.error(str(erro))
    if args.max_tentativas is not None and args.max_tentativas < 1:
        parser.error("O limite de tentativas deve ser positivo.")

    destino = args.saida / datetime.now(UTC).strftime("%Y%m%dT%H%M%S_%fZ")
    resumo = executar(destino, configuracao, args.semente, args.max_tentativas)
    print(f"{resumo['solucoes_distintas']}/{TOTAL_SOLUCOES} soluções em {resumo['tentativas']} tentativas.")
    print(destino.resolve())


if __name__ == "__main__":
    main()
