import argparse
import csv
import hashlib
import json
import math
import platform
import statistics
import sys
import time
import tracemalloc
from bisect import bisect_right
from dataclasses import asdict, replace
from datetime import datetime, timezone
from pathlib import Path

from busca_otimizacao.comparacao_50d import (
    ConfiguracaoGeneticoReal,
    LIMITES_50D,
    DIMENSAO_50D,
    OTIMO_REFERENCIA_50D,
    executar_genetico_real,
    funcao_50d,
)
from busca_otimizacao.continua import lrs


def csv_gravar(caminho, campos, linhas):
    with caminho.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(linhas)


def resumir(valores):
    return {
        "media": statistics.mean(valores),
        "mediana": statistics.median(valores),
        "desvio_padrao_amostral": statistics.stdev(valores),
        "minimo": min(valores),
        "maximo": max(valores),
    }


def executar_lrs(semente, orcamento, sigma, historico):
    return lrs(
        funcao_50d,
        LIMITES_50D,
        "minimizar",
        semente=semente,
        sigma=sigma,
        max_avaliacoes=orcamento,
        max_iteracoes=orcamento - 1,
        estagnacao=None,
        registrar_historico=historico,
    )


def executar_bateria(populacoes, sementes, orcamento, geracoes, sigma, passo_curva):
    base = ConfiguracaoGeneticoReal(
        tamanho_populacao=min(populacoes),
        max_geracoes=geracoes,
        max_avaliacoes=orcamento,
        tolerancia_objetivo=1e-6,
        passo_mutacao=0.01,
        quantidade_elites=2,
    )
    configuracoes = [("lrs", None)] + [("genetico_real", n) for n in populacoes]
    rodadas = []
    for indice, semente in enumerate(sementes):
        ordem = configuracoes[1 + indice % len(populacoes):] + configuracoes[:1 + indice % len(populacoes)]
        for metodo, n in ordem:
            inicio = time.perf_counter()
            if metodo == "lrs":
                resultado = executar_lrs(semente, orcamento, sigma, True)
                historico = list(resultado.historico)
                marcos = list(range(1, len(historico) + 1))
                valor = resultado.valor_objetivo
                solucao = resultado.solucao
                avaliacoes = resultado.avaliacoes
                iteracoes = resultado.iteracoes
                parada = resultado.motivo_parada
                inicial = historico[0]
            else:
                cfg = replace(base, tamanho_populacao=n, semente=semente)
                resultado = executar_genetico_real(cfg, registrar_historico=True)
                historico = [item.melhor_valor_acumulado for item in resultado.historico]
                marcos = [item.avaliacoes for item in resultado.historico]
                valor = resultado.melhor_valor
                solucao = resultado.melhor_solucao
                avaliacoes = resultado.avaliacoes
                iteracoes = resultado.geracoes
                parada = resultado.motivo_parada
                inicial = resultado.valor_inicial
            tempo_s = time.perf_counter() - inicio
            inicio_memoria = time.perf_counter()
            tracemalloc.start()
            if metodo == "lrs":
                memoria_resultado = executar_lrs(semente, orcamento, sigma, False)
                memoria_valor = memoria_resultado.valor_objetivo
            else:
                cfg = replace(base, tamanho_populacao=n, semente=semente)
                memoria_resultado = executar_genetico_real(cfg, registrar_historico=False)
                memoria_valor = memoria_resultado.melhor_valor
            _, pico = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            if not math.isclose(valor, memoria_valor, rel_tol=0.0, abs_tol=1e-12):
                raise RuntimeError(f"Repetição de memória não reproduziu resultado: {metodo}, {n}, {semente}")
            rodadas.append({
                "metodo": metodo,
                "populacao": n or "",
                "semente": semente,
                "valor_inicial": inicial,
                "valor_final": valor,
                "distancia_ao_otimo": math.sqrt(sum(x * x for x in solucao)),
                "sucesso_1e-6": valor <= OTIMO_REFERENCIA_50D + 1e-6,
                "avaliacoes": avaliacoes,
                "iteracoes": iteracoes,
                "motivo_parada": parada,
                "tempo_s": tempo_s,
                "memoria_pico_python_bytes": pico,
                "solucao": json.dumps(solucao, separators=(",", ":")),
                "historico_avaliacoes": marcos,
                "historico_valores": historico,
            })
            print(f"{metodo} N={n or '-'} semente={semente} f={valor:.9f} avaliacoes={avaliacoes} tempo={tempo_s:.4f}s", flush=True)
    return rodadas


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--populacoes", type=int, nargs="+", default=[30, 50, 100])
    parser.add_argument("--sementes", type=int, nargs="+", default=list(range(42, 72)))
    parser.add_argument("--orcamento", type=int, default=10000)
    parser.add_argument("--geracoes", type=int, default=1000)
    parser.add_argument("--sigma", type=float, default=0.1)
    parser.add_argument("--passo-curva", type=int, default=100)
    parser.add_argument("--saida", type=Path, default=Path("resultados/comparacao_lrs_50d"))
    args = parser.parse_args()
    if len(set(args.populacoes)) != len(args.populacoes) or len(args.populacoes) < 2:
        parser.error("Informe ao menos duas populações distintas.")
    if len(set(args.sementes)) != len(args.sementes) or len(args.sementes) < 2:
        parser.error("Informe ao menos duas sementes distintas.")
    if args.orcamento < max(args.populacoes) or args.geracoes < 1 or args.passo_curva < 1:
        parser.error("Orçamento, gerações ou passo de curva incompatível.")

    carimbo = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    destino = args.saida / carimbo
    destino.mkdir(parents=True, exist_ok=False)
    rodadas = executar_bateria(args.populacoes, args.sementes, args.orcamento, args.geracoes, args.sigma, args.passo_curva)
    campos = ["metodo", "populacao", "semente", "valor_inicial", "valor_final", "distancia_ao_otimo", "sucesso_1e-6", "avaliacoes", "iteracoes", "motivo_parada", "tempo_s", "memoria_pico_python_bytes", "solucao"]
    csv_gravar(destino / "rodadas.csv", campos, [{k: v for k, v in r.items() if k in campos} for r in rodadas])

    grupos = {}
    for r in rodadas:
        chave = (r["metodo"], r["populacao"])
        grupos.setdefault(chave, []).append(r)
    resumos = []
    for (metodo, n), grupo in sorted(grupos.items(), key=lambda x: (x[0][0], str(x[0][1]))):
        valores = [r["valor_final"] for r in grupo]
        resumos.append({
            "metodo": metodo,
            "populacao": n,
            "rodadas": len(grupo),
            "sucessos": sum(r["sucesso_1e-6"] for r in grupo),
            "taxa_sucesso": sum(r["sucesso_1e-6"] for r in grupo) / len(grupo),
            **{f"valor_{k}": v for k, v in resumir(valores).items()},
            "distancia_media_ao_otimo": statistics.mean(r["distancia_ao_otimo"] for r in grupo),
            "avaliacoes_medias": statistics.mean(r["avaliacoes"] for r in grupo),
            "tempo_medio_s": statistics.mean(r["tempo_s"] for r in grupo),
            "memoria_pico_media_bytes": statistics.mean(r["memoria_pico_python_bytes"] for r in grupo),
            "motivos_parada": json.dumps({motivo: sum(r["motivo_parada"] == motivo for r in grupo) for motivo in sorted({r["motivo_parada"] for r in grupo})}, sort_keys=True),
        })
    csv_gravar(destino / "resumo.csv", list(resumos[0]), resumos)

    pares = []
    for n in args.populacoes:
        mapa = {r["semente"]: r for r in grupos[("genetico_real", n)]}
        base_lrs = {r["semente"]: r for r in grupos[("lrs", "")]}
        for semente in args.sementes:
            ga, busca = mapa[semente], base_lrs[semente]
            pares.append({
                "semente": semente,
                "populacao_genetica": n,
                "valor_lrs": busca["valor_final"],
                "valor_genetico": ga["valor_final"],
                "diferenca_genetico_menos_lrs": ga["valor_final"] - busca["valor_final"],
                "tempo_lrs_s": busca["tempo_s"],
                "tempo_genetico_s": ga["tempo_s"],
                "memoria_lrs_bytes": busca["memoria_pico_python_bytes"],
                "memoria_genetico_bytes": ga["memoria_pico_python_bytes"],
            })
    csv_gravar(destino / "pares.csv", list(pares[0]), pares)

    curva = []
    inicio_curva = max(args.populacoes)
    pontos = sorted(set(range(inicio_curva, args.orcamento + 1, args.passo_curva)) | {args.orcamento})
    for metodo, n in grupos:
        grupo = grupos[(metodo, n)]
        for avaliacao in pontos:
            observados = []
            for rodada in grupo:
                indice = bisect_right(rodada["historico_avaliacoes"], min(avaliacao, rodada["avaliacoes"])) - 1
                observados.append(rodada["historico_valores"][max(0, indice)])
            curva.append({
                "metodo": metodo,
                "populacao": n,
                "avaliacoes": avaliacao,
                "rodadas": len(grupo),
                "valor_medio": statistics.mean(observados),
                "valor_mediano": statistics.median(observados),
                "q1": statistics.quantiles(observados, n=4, method="inclusive")[0],
                "q3": statistics.quantiles(observados, n=4, method="inclusive")[2],
            })
    csv_gravar(destino / "curvas_avaliacoes.csv", list(curva[0]), curva)

    fontes = [Path("busca_otimizacao/continua.py"), Path("busca_otimizacao/comparacao_50d.py"), Path(__file__)]
    metadados = {
        "experimento": "comparacao_lrs_genetico_50d",
        "dimensoes": DIMENSAO_50D,
        "funcao": "sum(x_i**2 + 10*(1-cos(pi*x_i)))",
        "otimo_referencia": OTIMO_REFERENCIA_50D,
        "limites": [-5.12, 5.12],
        "sementes": args.sementes,
        "populacoes_geneticas": args.populacoes,
        "configuracao_genetico": asdict(ConfiguracaoGeneticoReal(
            tamanho_populacao=args.populacoes[0],
            max_geracoes=args.geracoes,
            max_avaliacoes=args.orcamento,
            tolerancia_objetivo=1e-6,
            passo_mutacao=0.01,
            quantidade_elites=2,
            semente=args.sementes[0],
        )),
        "configuracao_lrs": {"sigma": args.sigma, "max_avaliacoes": args.orcamento, "max_iteracoes": args.orcamento - 1, "estagnacao": None},
        "orcamento_avaliacoes": args.orcamento,
        "tolerancia_sucesso": 1e-6,
        "passo_curva": args.passo_curva,
        "ambiente": {"python": sys.version, "plataforma": platform.platform(), "processador": platform.processor()},
        "medicao_tempo": "Busca com histórico ativado, exportação e resumo fora da medição.",
        "medicao_memoria": "Execução separada sem histórico com tracemalloc, pico de alocação Python.",
        "hashes_sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in fontes},
    }
    (destino / "protocolo.json").write_text(json.dumps(metadados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Resultados: {destino.resolve()}")


if __name__ == "__main__":
    main()
