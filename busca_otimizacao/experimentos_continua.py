"""Executa a bateria de busca contínua e exporta rodadas e resumos em CSV."""

import argparse
import csv
import json
import platform
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

from .continua import PROBLEMAS, TOLERANCIA_OBJETIVO, grs, hill_climbing, lrs

METODOS = {"hill_climbing": hill_climbing, "lrs": lrs, "grs": grs}
EPSILONS = (0.01, 0.025, 0.05, 0.1, 0.2, 0.4)
SIGMAS = (0.01, 0.025, 0.05, 0.1, 0.2, 0.4, 0.8)
CASAS_MODA = 4
VIZINHOS_POR_ITERACAO = 10
FASES = {
    "base": [("hill_climbing", {"epsilon": 0.1}), ("lrs", {"sigma": 0.1}), ("grs", {})],
    "varredura_epsilon": [("hill_climbing", {"epsilon": valor}) for valor in EPSILONS],
    "varredura_sigma": [("lrs", {"sigma": valor}) for valor in SIGMAS],
}
CAMPOS_RODADA = (
    "experimento", "rodada", "metodo", "problema", "configuracao", "semente", "solucao",
    "valor_objetivo", "passos", "unidade_passos", "avaliacoes", "tempo_s", "motivo_parada",
)


def resumir_valores(valores, referencia):
    """Agrupa por arredondamento e conta sucessos pelos valores brutos."""
    contagens = Counter(round(valor, CASAS_MODA) for valor in valores)
    frequencia = max(contagens.values())
    modas = sorted(valor for valor, contagem in contagens.items() if contagem == frequencia)
    sucessos = sum(abs(valor - referencia) <= TOLERANCIA_OBJETIVO for valor in valores)
    estado = "unica"
    if len(modas) > 1:
        estado = "sem_repeticao" if frequencia == 1 else "empate"
    return {
        "rodadas": len(valores), "referencia": referencia, "sucessos": sucessos,
        "falhas": len(valores) - sucessos, "taxa_sucesso": sucessos / len(valores),
        "modas": json.dumps(modas), "frequencia_moda": frequencia, "estado_moda": estado,
    }


def _executar_fase(destino, fase, sementes, max_iteracoes, estagnacao):
    resumos = []
    with (destino / f"{fase}.csv").open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=CAMPOS_RODADA)
        escritor.writeheader()
        for numero, problema in PROBLEMAS.items():
            for metodo, parametros in FASES[fase]:
                opcoes = {"max_iteracoes": max_iteracoes, "estagnacao": estagnacao, **parametros}
                if metodo == "hill_climbing":
                    opcoes["vizinhos_por_iteracao"] = VIZINHOS_POR_ITERACAO
                configuracao = json.dumps({"limites": problema.limites, "sentido": problema.sentido, **opcoes})
                executar = METODOS[metodo]
                valores = []
                for rodada, semente in enumerate(sementes, start=1):
                    inicio = perf_counter()
                    resultado = executar(
                        problema.avaliar, problema.limites, problema.sentido, semente=semente, **opcoes,
                    )
                    tempo = perf_counter() - inicio
                    valores.append(resultado.valor_objetivo)
                    escritor.writerow({
                        "experimento": fase, "rodada": rodada, "metodo": metodo, "problema": f"F{numero}",
                        "configuracao": configuracao, "semente": semente, "solucao": json.dumps(resultado.solucao),
                        "valor_objetivo": resultado.valor_objetivo, "passos": resultado.iteracoes,
                        "unidade_passos": "iteracao", "avaliacoes": resultado.avaliacoes,
                        "tempo_s": tempo, "motivo_parada": resultado.motivo_parada,
                    })
                resumos.append({
                    "problema": f"F{numero}", "metodo": metodo,
                    "epsilon": parametros.get("epsilon"), "sigma": parametros.get("sigma"),
                    **resumir_valores(valores, problema.valor_referencia),
                })
    return resumos


def _menores_parametros(varreduras):
    linhas = []
    for numero in PROBLEMAS:
        problema = f"F{numero}"
        for parametro in ("epsilon", "sigma"):
            grupos = [linha for linha in varreduras if linha["problema"] == problema and linha[parametro] is not None]
            melhor = min(
                (linha for linha in grupos if linha["sucessos"]), key=lambda linha: linha[parametro], default=None,
            )
            linhas.append({
                "problema": problema, "metodo": grupos[0]["metodo"], "parametro": parametro,
                "menor_valor": melhor[parametro] if melhor else None,
                "sucessos": melhor["sucessos"] if melhor else 0,
                "rodadas_por_valor": grupos[0]["rodadas"],
                "taxa_sucesso": melhor["taxa_sucesso"] if melhor else 0,
                "estado": "alvo_atingido" if melhor else "alvo_nao_atingido",
            })
    return linhas


def _salvar_resumo(caminho, linhas):
    with caminho.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]))
        escritor.writeheader()
        escritor.writerows(linhas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rodadas", type=int, default=100, help="Rodadas por problema e configuração.")
    parser.add_argument("--max-iteracoes", type=int, default=1000, help="Teto por rodada, de 0 a 1000.")
    parser.add_argument("--estagnacao", type=int, default=200, help="Iterações sem melhora para parar. Use 0 para desativar.")
    parser.add_argument("--semente", type=int, default=42, help="Primeira semente da sequência de rodadas.")
    parser.add_argument("--saida", type=Path, default=Path("resultados/continua"), help="Pasta que recebe a execução.")
    args = parser.parse_args()
    if args.rodadas < 1 or not 0 <= args.max_iteracoes <= 1000 or args.estagnacao < 0:
        parser.error("Use pelo menos uma rodada, de 0 a 1000 iterações e estagnação não negativa.")

    sementes = range(args.semente, args.semente + args.rodadas)
    estagnacao = args.estagnacao or None
    destino = args.saida / datetime.now(UTC).strftime("%Y%m%dT%H%M%S_%fZ")
    destino.mkdir(parents=True)
    configuracao = {
        "python": platform.python_version(), "plataforma": platform.platform(), "processador": platform.processor(),
        "rodadas_por_configuracao": args.rodadas, "sementes": list(sementes), "fases": FASES,
        "max_iteracoes": args.max_iteracoes, "estagnacao": estagnacao,
        "vizinhos_por_iteracao": VIZINHOS_POR_ITERACAO,
        "teto_avaliacoes_por_rodada": {
            "hill_climbing": 1 + args.max_iteracoes * VIZINHOS_POR_ITERACAO,
            "lrs": 1 + args.max_iteracoes, "grs": 1 + args.max_iteracoes,
        },
        "tolerancia_absoluta_objetivo": TOLERANCIA_OBJETIVO, "casas_decimais_moda": CASAS_MODA,
        "problemas": {
            f"F{numero}": {"nome": p.nome, "limites": p.limites, "sentido": p.sentido, "referencia": p.valor_referencia}
            for numero, p in PROBLEMAS.items()
        },
    }
    (destino / "configuracao.json").write_text(
        json.dumps(configuracao, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
    )

    base = _executar_fase(destino, "base", sementes, args.max_iteracoes, estagnacao)
    varreduras = _executar_fase(destino, "varredura_epsilon", sementes, args.max_iteracoes, estagnacao)
    varreduras += _executar_fase(destino, "varredura_sigma", sementes, args.max_iteracoes, estagnacao)
    _salvar_resumo(destino / "modas.csv", base)
    _salvar_resumo(destino / "resumo_varreduras.csv", varreduras)
    _salvar_resumo(destino / "menores_parametros.csv", _menores_parametros(varreduras))
    print(destino.resolve())


if __name__ == "__main__":
    main()
