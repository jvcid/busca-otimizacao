import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


CORES = {"lrs": "#555555", "30": "#0072B2", "50": "#D55E00", "100": "#009E73"}


def ler_csv(caminho):
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def salvar(figura, destino, nome, nota):
    figura.text(0.02, 0.015, nota, fontsize=8, color="#444444")
    figura.tight_layout(rect=(0, 0.06, 1, 1))
    figura.savefig(destino / f"{nome}.png", dpi=300, facecolor="white")
    figura.savefig(destino / f"{nome}.svg", facecolor="white")
    plt.close(figura)


def gerar(pasta_resultados, destino):
    protocolo = json.loads((pasta_resultados / "protocolo.json").read_text(encoding="utf-8"))
    rodadas = ler_csv(pasta_resultados / "rodadas.csv")
    curvas = ler_csv(pasta_resultados / "curvas_avaliacoes.csv")
    esperadas = len(protocolo["sementes"]) * (len(protocolo["populacoes_geneticas"]) + 1)
    if len(rodadas) != esperadas or any(r["sucesso_1e-6"].lower() != "false" for r in rodadas):
        raise ValueError("A bateria está incompleta ou contém valores fora do critério esperado.")
    destino.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none"})

    categorias = [("lrs", "LRS"), *(("genetico_real", f"Genético N={n}") for n in protocolo["populacoes_geneticas"])]
    dados = [[float(r["valor_final"]) for r in rodadas if r["metodo"] == metodo and (metodo == "lrs" or int(r["populacao"]) == n)] for metodo, rotulo in categorias for n in ([None] if metodo == "lrs" else [int(rotulo.split("=")[1])])]
    rotulos = [rotulo for _, rotulo in categorias]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    caixas = ax.boxplot(dados, tick_labels=rotulos, patch_artist=True, showfliers=False)
    for caixa, (metodo, rotulo) in zip(caixas["boxes"], categorias):
        cor = CORES["lrs"] if metodo == "lrs" else CORES[rotulo.split("=")[1]]
        caixa.set_facecolor(cor)
        caixa.set_alpha(0.24)
    for i, ((metodo, rotulo), valores) in enumerate(zip(categorias, dados), 1):
        cor = CORES["lrs"] if metodo == "lrs" else CORES[rotulo.split("=")[1]]
        ax.scatter(i + np.linspace(-0.12, 0.12, len(valores)), valores, s=14, alpha=0.65, color=cor, zorder=3)
    ax.set(title="Qualidade final no problema de 50 variáveis", ylabel="Valor final de f(x), menor é melhor")
    ax.grid(axis="y", alpha=0.2)
    salvar(fig, destino, "lrs_50d_qualidade", "30 sementes pareadas por método, orçamento máximo de 10.000 avaliações. Caixa: quartis e mediana.")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    for metodo, rotulo in categorias:
        n = "" if metodo == "lrs" else rotulo.split("=")[1]
        serie = [r for r in curvas if r["metodo"] == metodo and r["populacao"] == n]
        serie.sort(key=lambda r: int(r["avaliacoes"]))
        x = [int(r["avaliacoes"]) for r in serie]
        mediana = [float(r["valor_mediano"]) for r in serie]
        q1 = [float(r["q1"]) for r in serie]
        q3 = [float(r["q3"]) for r in serie]
        cor = CORES["lrs"] if metodo == "lrs" else CORES[n]
        ax.step(x, mediana, where="post", label=rotulo, color=cor, linewidth=2)
        ax.fill_between(x, q1, q3, step="post", color=cor, alpha=0.13)
    ax.set(title="Convergência por avaliações", xlabel="Avaliações da função objetivo", ylabel="Melhor valor acumulado de f(x)")
    ax.grid(alpha=0.2)
    ax.legend()
    salvar(fig, destino, "lrs_50d_convergencia", "Linha: mediana. Faixa: quartis de 25% a 75%. Valores carregados após a parada.")

    fontes = {str(p.name): hashlib.sha256(p.read_bytes()).hexdigest() for p in (pasta_resultados / "rodadas.csv", pasta_resultados / "curvas_avaliacoes.csv", pasta_resultados / "protocolo.json")}
    (destino / "lrs_50d_fontes.json").write_text(json.dumps({"bateria": str(pasta_resultados), "hashes_sha256": fontes, "figuras": ["lrs_50d_qualidade", "lrs_50d_convergencia"]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Figuras geradas em {destino.resolve()}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--resultados", required=True, type=Path)
    parser.add_argument("--saida", default=Path("docs/figuras"), type=Path)
    args = parser.parse_args()
    gerar(args.resultados, args.saida)


if __name__ == "__main__":
    main()
