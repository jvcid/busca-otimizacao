import argparse
import hashlib
import json
import math
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import cycle
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


CORES = ["#0072B2", "#D55E00", "#009E73", "#CC79A7"]


def ler_json(caminho):
    return json.loads(caminho.read_text(encoding="utf-8-sig"))


def carregar_bateria(pasta, tipo):
    protocolo = ler_json(pasta / "protocolo.json")
    caixeiro = tipo == "caixeiro"
    grupos = protocolo["elites" if caixeiro else "populacoes"]
    sementes = protocolo["sementes_comparacao" if caixeiro else "sementes"]
    chave_grupo = "quantidade_elites" if caixeiro else "tamanho_populacao"
    campo = "melhor_custo_acumulado" if caixeiro else "melhor_valor_acumulado"
    final = "melhor_custo" if caixeiro else "melhor_valor"
    raiz = pasta / "comparacao" if caixeiro else pasta
    arquivos = sorted(raiz.rglob("resultado.json"))
    registros = defaultdict(list)
    pares = set()
    for arquivo in arquivos:
        dado = ler_json(arquivo)
        cfg, resultado = dado["configuracao"], dado["resultado"]
        par = cfg[chave_grupo], cfg["semente"]
        if par in pares or par[0] not in grupos or par[1] not in sementes:
            raise ValueError(f"Rodada duplicada ou fora do protocolo: {arquivo}")
        if cfg.get("protocolo_id") != protocolo["protocolo_id"]:
            raise ValueError(f"Protocolo divergente: {arquivo}")
        if any(cfg.get(k) != protocolo.get(k) for k in ("python", "plataforma")):
            raise ValueError(f"Ambientes divergentes: {arquivo}")
        historico = resultado["historico"]
        if not historico or historico[0]["geracao"] != 0:
            raise ValueError(f"Histórico ausente ou sem inicialização: {arquivo}")
        for indice, item in enumerate(historico):
            if not math.isfinite(item[campo]):
                raise ValueError(f"Objetivo inválido: {arquivo}")
            if indice and (item["avaliacoes"] <= historico[indice - 1]["avaliacoes"] or item[campo] > historico[indice - 1][campo]):
                raise ValueError(f"Histórico inconsistente: {arquivo}")
        if historico[-1]["avaliacoes"] != resultado["avaliacoes"] or historico[-1][campo] != resultado[final]:
            raise ValueError(f"Histórico e resultado divergentes: {arquivo}")
        if resultado["avaliacoes"] > protocolo["base"]["max_avaliacoes"]:
            raise ValueError(f"Orçamento excedido: {arquivo}")
        if not math.isfinite(dado["tempo_s"]) or dado["tempo_s"] < 0:
            raise ValueError(f"Tempo inválido: {arquivo}")
        pares.add(par)
        registros[par[0]].append(dado)
    if pares != {(g, s) for g in grupos for s in sementes}:
        raise ValueError("Bateria incompleta: não foram encontradas todas as configurações e sementes.")
    for grupo in registros.values():
        grupo.sort(key=lambda d: d["configuracao"]["semente"])
    return protocolo, dict(sorted(registros.items())), arquivos


def amostrar_historico(historico, grade, campo):
    avaliacoes = [item["avaliacoes"] for item in historico]
    if any(limite < avaliacoes[0] for limite in grade):
        raise ValueError("A grade não pode anteceder a população inicial.")
    return [historico[bisect_right(avaliacoes, limite) - 1][campo] for limite in grade]


def salvar_figura(figura, pasta, nome, nota):
    figura.text(0.02, 0.018, nota, fontsize=8, color="#444444")
    figura.tight_layout(rect=(0, 0.065, 1, 1))
    for extensao in ("png", "svg"):
        figura.savefig(pasta / f"{nome}.{extensao}", dpi=300, facecolor="white")
    plt.close(figura)


def desenhar_caixas(eixo, dados, rotulos, unidade):
    caixas = eixo.boxplot(dados, tick_labels=rotulos, patch_artist=True, showfliers=False)
    for caixa, cor in zip(caixas["boxes"], cycle(CORES)):
        caixa.set_facecolor(cor)
        caixa.set_alpha(0.25)
    for i, (valores, cor) in enumerate(zip(dados, cycle(CORES)), 1):
        deslocamentos = np.linspace(-0.12, 0.12, len(valores))
        eixo.scatter(i + deslocamentos, valores, s=15, alpha=0.7, color=cor, zorder=3)
    eixo.set_ylabel(unidade)
    eixo.grid(axis="y", alpha=0.2)


def gerar(pasta, destino, tipo):
    protocolo, grupos, arquivos = carregar_bateria(pasta, tipo)
    destino.mkdir(parents=True, exist_ok=True)
    caixeiro = tipo == "caixeiro"
    campo = "melhor_custo_acumulado" if caixeiro else "melhor_valor_acumulado"
    final = "melhor_custo" if caixeiro else "melhor_valor"
    rotulos = [f"Ne={g}" if caixeiro else f"N={g}" for g in grupos]
    inicial = max(d["resultado"]["historico"][0]["avaliacoes"] for r in grupos.values() for d in r)
    teto = protocolo["base"]["max_avaliacoes"]
    grade = sorted(set(range(inicial, teto + 1, 100)) | {teto})
    curvas = []
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for (grupo, rodadas), rotulo, cor in zip(grupos.items(), rotulos, cycle(CORES)):
        valores = np.asarray([amostrar_historico(d["resultado"]["historico"], grade, campo) for d in rodadas])
        q1, q2, q3 = np.percentile(valores, [25, 50, 75], axis=0)
        ax.step(grade, q2, where="post", label=rotulo, color=cor, linewidth=2)
        ax.fill_between(grade, q1, q3, step="post", color=cor, alpha=0.16)
        curvas.extend({"grupo": grupo, "avaliacoes": a, "q1": float(b), "mediana": float(c), "q3": float(d)} for a, b, c, d in zip(grade, q1, q2, q3))
    if caixeiro:
        ax.axhline(protocolo["custo_alvo"], color="#555555", linestyle="--", label="Alvo experimental")
    ax.set(title="Evolução do caixeiro 3D" if caixeiro else "Evolução do genético real em 50 dimensões", xlabel="Orçamento de avaliações", ylabel="Melhor custo acumulado" if caixeiro else "Melhor valor acumulado de f(x)")
    ax.grid(alpha=0.2)
    ax.legend()
    salvar_figura(fig, destino, f"{tipo}_convergencia", "Linha: mediana; faixa: quartis 25–75%. Último registro disponível, mantido após a parada.\nAs faixas mostram dispersão entre rodadas, não intervalos de confiança.")
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    desenhar_caixas(ax, [[d["resultado"][final] for d in r] for r in grupos.values()], rotulos, "Custo final" if caixeiro else "Valor final de f(x)")
    ax.set_title("Qualidade na parada — caixeiro 3D" if caixeiro else "Qualidade na parada — 50 dimensões")
    if caixeiro:
        ax.axhline(protocolo["custo_alvo"], color="#555555", linestyle="--", label="Alvo experimental")
        ax.legend()
    salvar_figura(fig, destino, f"{tipo}_qualidade", "Cada ponto representa uma rodada; caixa: quartis e mediana; bigodes: até 1,5 IQR.\nObjetivo menor é melhor. Incluídas todas as rodadas, inclusive as que não atingiram o alvo.")
    if caixeiro:
        fig, eixos = plt.subplots(1, 2, figsize=(10, 4.5))
        for i, ((grupo, rodadas), rotulo, cor) in enumerate(zip(grupos.items(), rotulos, cycle(CORES))):
            geracoes = [d["resultado"]["geracao_alvo"] for d in rodadas if d["resultado"]["geracao_alvo"] is not None]
            taxa = 100 * len(geracoes) / len(rodadas)
            eixos[0].bar(i, taxa, color=cor, width=0.55)
            eixos[0].text(i, taxa + 2, f"{len(geracoes)}/{len(rodadas)}", ha="center")
            frequencias = Counter(geracoes)
            eixos[1].scatter(list(frequencias), list(frequencias.values()), label=rotulo, color=cor, marker="o" if i == 0 else "x")
        eixos[0].set(xticks=range(len(rotulos)), xticklabels=rotulos, ylim=(0, 105), ylabel="Rodadas que atingiram o alvo (%)", title="Sucesso experimental")
        eixos[1].set(xlabel="Primeira geração a atingir o alvo", ylabel="Frequência exata", title="Gerações entre os sucessos")
        maior_frequencia = max((p.get_offsets()[:, 1].max() for p in eixos[1].collections if len(p.get_offsets())), default=1)
        eixos[1].set_yticks(range(max(2, int(maior_frequencia)) + 1))
        eixos[1].legend()
        salvar_figura(fig, destino, "caixeiro_sucessos", "Alvo fixado pelo piloto antes da comparação. Falhas não entram na distribuição das gerações.\nFrequências unitárias não fornecem uma moda representativa.")
        melhor = min((d for r in grupos.values() for d in r), key=lambda d: d["resultado"][final])
        rota = melhor["rota_com_origem_e_retorno"]
        fig = plt.figure(figsize=(8, 6))
        ax = fig.add_subplot(111, projection="3d")
        ax.plot([p["x"] for p in rota], [p["y"] for p in rota], [p["z"] for p in rota], color="#666666", alpha=0.6, linewidth=0.8)
        for grupo, cor in zip(sorted({p["grupo"] for p in rota if p["grupo"]}), cycle(CORES)):
            pontos = [p for p in rota if p["grupo"] == grupo]
            ax.scatter([p["x"] for p in pontos], [p["y"] for p in pontos], [p["z"] for p in pontos], color=cor, s=15, label=f"Região {grupo}")
        ax.scatter([rota[0]["x"]], [rota[0]["y"]], [rota[0]["z"]], color="black", marker="*", s=120, label="Origem")
        ax.set(xlabel="x", ylabel="y", zlabel="z", title=f"Melhor rota da comparação: custo {melhor['resultado'][final]:.3f}")
        ax.legend(loc="upper left", fontsize=8)
        salvar_figura(fig, destino, "caixeiro_rota", f"160 destinos, saída e retorno à origem; Ne={melhor['configuracao']['quantidade_elites']}, semente {melhor['configuracao']['semente']}.\nMelhor entre as rodadas comparativas; não é uma certificação de rota ótima.")
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    desenhar_caixas(ax, [[d["tempo_s"] for d in r] for r in grupos.values()], rotulos, "Tempo por execução (s)")
    ax.set_title("Tempo de execução — caixeiro 3D" if caixeiro else "Tempo de execução — 50 dimensões")
    salvar_figura(fig, destino, f"{tipo}_tempo", f"{protocolo['plataforma']}; Python {protocolo['python']}.\nTempo da busca sem exportação; não comparar diretamente com outro ambiente.")
    if not caixeiro and protocolo.get("medir_memoria"):
        dados = [[d["memoria_pico_python_bytes"] for d in r] for r in grupos.values()]
        if any(v is None or not math.isfinite(v) or v < 0 for linha in dados for v in linha):
            raise ValueError("Medições de memória ausentes ou inválidas.")
        fig, ax = plt.subplots(figsize=(7.5, 4.6))
        desenhar_caixas(ax, [[v / 1024 for v in linha] for linha in dados], rotulos, "Pico de alocações Python (KiB)")
        ax.set_title("Memória de trabalho — 50 dimensões")
        salvar_figura(fig, destino, "populacoes_memoria", "tracemalloc em repetição com mesma semente, sem histórico. 1 KiB = 1.024 bytes.\nEsta medida não representa o RSS nem a memória total do processo.")
    resumo = {str(g): {"rodadas": len(r), "mediana_objetivo": median(d["resultado"][final] for d in r)} for g, r in grupos.items()}
    manifesto = {"bateria": pasta.name, "tipo": tipo, "protocolo_id": protocolo["protocolo_id"], "python_experimento": protocolo["python"], "plataforma_experimento": protocolo["plataforma"], "resumo": resumo, "curvas": curvas, "sha256_fontes": {str(p.relative_to(pasta)): hashlib.sha256(p.read_bytes()).hexdigest() for p in [pasta / "protocolo.json", *arquivos]}}
    (destino / f"{tipo}_fontes.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    print(f"{tipo}: {sum(len(r) for r in grupos.values())} rodadas validadas; figuras em {destino.resolve()}")


def main():
    parser = argparse.ArgumentParser(description="Gera figuras a partir das baterias completas, sem executar os algoritmos.")
    parser.add_argument("--caixeiro", type=Path)
    parser.add_argument("--populacoes", type=Path)
    parser.add_argument("--saida", type=Path, default=Path("docs/figuras"))
    args = parser.parse_args()
    if not args.caixeiro and not args.populacoes:
        parser.error("Informe --caixeiro e/ou --populacoes com a pasta que contém protocolo.json.")
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none"})
    try:
        for tipo, pasta in (("caixeiro", args.caixeiro), ("populacoes", args.populacoes)):
            if pasta is not None:
                gerar(pasta, args.saida, tipo)
    except (OSError, ValueError, KeyError) as erro:
        parser.exit(1, f"Erro: {erro}\n")


if __name__ == "__main__":
    main()
