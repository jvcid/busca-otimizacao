import argparse
import csv
import hashlib
import json
import platform
from dataclasses import asdict, replace
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from busca_otimizacao.comparacao_50d import LIMITES_50D, ConfiguracaoGeneticoReal, executar_genetico_real
from busca_otimizacao.experimentos_50d import (
    RodadaReal,
    comparar_populacoes_pareadas,
    construir_curvas_avaliacoes,
    ordem_populacoes,
    resumir_populacoes,
    validar_bateria_real,
)
from executar_genetico_real import medir_memoria, salvar_resultado_real


def salvar_json(caminho, conteudo):
    caminho.write_text(json.dumps(conteudo, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")


def salvar_csv(caminho, registros):
    with caminho.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(registros[0]))
        escritor.writeheader()
        for registro in registros:
            escritor.writerow({
                chave: json.dumps(valor, ensure_ascii=False) if isinstance(valor, (list, dict)) else valor
                for chave, valor in registro.items()
            })


def main():
    raiz = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Comparação entre populações do genético real; LRS ainda não incluído.")
    parser.add_argument("--populacoes", nargs="+", type=int, default=[30, 50, 100])
    parser.add_argument("--rodadas", type=int, default=30)
    parser.add_argument("--semente", type=int, default=42)
    parser.add_argument("--max-avaliacoes", type=int, default=10000)
    parser.add_argument("--geracoes", type=int, default=1000)
    parser.add_argument("--torneio", type=int, default=3)
    parser.add_argument("--elites", type=int, default=2)
    parser.add_argument("--mutacao", type=float, default=0.01)
    parser.add_argument("--passo-mutacao", type=float, default=0.01)
    parser.add_argument("--tolerancia", type=float, default=1e-6)
    parser.add_argument("--sem-parada-por-alvo", action="store_true")
    parser.add_argument("--passo-curva", type=int, default=100)
    parser.add_argument("--medir-memoria", action="store_true")
    parser.add_argument("--saida", type=Path, default=raiz / "resultados" / "populacoes_50d")
    args = parser.parse_args()
    try:
        base = ConfiguracaoGeneticoReal(
            max_avaliacoes=args.max_avaliacoes, max_geracoes=args.geracoes,
            tamanho_torneio=args.torneio, quantidade_elites=args.elites,
            probabilidade_mutacao=args.mutacao, passo_mutacao=args.passo_mutacao,
            tolerancia_objetivo=None if args.sem_parada_por_alvo else args.tolerancia,
        )
        populacoes = tuple(sorted(args.populacoes))
        sementes = tuple(range(args.semente, args.semente + args.rodadas))
        validar_bateria_real(base, populacoes, sementes, args.passo_curva)
        protocolo = {
            "versao": 1,
            "escopo": "comparacao entre populacoes do genetico real",
            "lrs_incluido": False,
            "populacoes": populacoes,
            "sementes": sementes,
            "base": {k: v for k, v in asdict(base).items() if k not in ("tamanho_populacao", "semente")},
            "limites": LIMITES_50D,
            "formula": "sum(x_i**2 + 10*(1-cos(pi*x_i)))",
            "otimo_referencia": 0.0,
            "passo_curva": args.passo_curva,
            "regra_curva": "ultimo melhor valor de uma geracao completa ate o limite; sem antecipar valores futuros",
            "medir_memoria": args.medir_memoria,
            "tempo": "execucao sem tracemalloc, com historico; exportacao excluida",
            "memoria": "repeticao com mesma semente sem historico; pico Python tracemalloc, nao RSS",
            "ordem": "rotacao dos tamanhos de populacao a cada semente",
            "python": platform.python_version(),
            "plataforma": platform.platform(),
            "sha256_codigo": {
                nome: hashlib.sha256((raiz / nome).read_bytes()).hexdigest()
                for nome in (
                    "busca_otimizacao/comparacao_50d.py", "busca_otimizacao/experimentos_50d.py",
                    "executar_genetico_real.py", "executar_experimentos_50d.py",
                )
            },
        }
        protocolo_id = hashlib.sha256(json.dumps(protocolo, sort_keys=True).encode("utf-8")).hexdigest()
        protocolo["protocolo_id"] = protocolo_id
        identificador = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
        pasta = args.saida / identificador
        pasta.mkdir(parents=True)
        salvar_json(pasta / "protocolo.json", protocolo)
        print("Comparacao entre populacoes do genetico real. LRS nao incluido.", flush=True)
        rodadas, registros, historicos = [], [], []
        for indice, semente in enumerate(sementes):
            for n in ordem_populacoes(populacoes, indice):
                cfg = replace(base, tamanho_populacao=n, semente=semente)
                inicio = perf_counter()
                resultado = executar_genetico_real(cfg)
                tempo = perf_counter() - inicio
                pico = medir_memoria(cfg, resultado) if args.medir_memoria else None
                rodada = RodadaReal(indice + 1, cfg, resultado, tempo, pico)
                rodadas.append(rodada)
                destino = salvar_resultado_real(
                    pasta / f"populacao_{n}", cfg, resultado, tempo, pico,
                    rodada=indice + 1, experimento="genetico_real_populacoes",
                    metadados_extras={"protocolo_id": protocolo_id, "lrs_incluido": False},
                )
                with (destino / "rodadas.csv").open(encoding="utf-8", newline="") as arquivo:
                    registros.extend(csv.DictReader(arquivo))
                historicos.extend({
                    "populacao": n, "semente": semente, **asdict(item),
                } for item in resultado.historico)
                print(
                    f"Rodada {indice + 1}/{len(sementes)}, N={n}, "
                    f"valor={resultado.melhor_valor:.6f}, avaliacoes={resultado.avaliacoes}, "
                    f"parada={resultado.motivo_parada}", flush=True,
                )
        resumos = resumir_populacoes(rodadas)
        salvar_csv(pasta / "rodadas.csv", registros)
        salvar_csv(pasta / "historicos.csv", historicos)
        salvar_csv(pasta / "curvas_avaliacoes.csv", construir_curvas_avaliacoes(rodadas, args.max_avaliacoes, args.passo_curva))
        salvar_csv(pasta / "pares.csv", comparar_populacoes_pareadas(rodadas))
        salvar_csv(pasta / "resumo.csv", resumos)
        salvar_json(pasta / "resumo.json", resumos)
        linhas = [
            "# Comparação entre populações do genético real", "",
            "Escopo: apenas algoritmo genético. LRS não incluído; comparação final entre métodos pendente.", "",
            f"Protocolo: `{protocolo_id}`. Rodadas por população: {len(sementes)}.", "",
            "| População | Objetivo mediano | Desvio-padrão | Avaliações médias | Tempo médio (s) | Pico médio Python (KiB) | Sucessos |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for resumo in resumos:
            memoria = resumo["memoria_pico_media_bytes"]
            memoria_texto = "não medida" if memoria is None else f"{memoria / 1024:.2f}"
            linhas.append(
                f"| {resumo['populacao']} | {resumo['valor_mediano']:.6f} | "
                f"{resumo['desvio_padrao_amostral']:.6f} | {resumo['avaliacoes_medias']:.2f} | "
                f"{resumo['tempo_medio_s']:.6f} | {memoria_texto} | {resumo['sucessos_tolerancia']}/{resumo['rodadas']} |"
            )
            print(f"N={resumo['populacao']}: mediana={resumo['valor_mediano']:.6f}, sucessos={resumo['sucessos_tolerancia']}/{resumo['rodadas']}")
        linhas.extend([
            "", "Objetivo menor é melhor. Erro no objetivo coincide com o valor porque o ótimo de referência é zero.",
            "Mesmos limites de avaliações, gerações, sementes, domínio e operadores; tamanhos de população diferentes.",
            "Gerações completas podem deixar saldo de avaliações. A parada por tolerância, quando ativa, também pode reduzir o consumo.",
            "Curvas começam no maior custo de inicialização e carregam o último valor conhecido; não interpolam melhorias futuras.",
            "O histórico registra gerações completas. Uma curva constante até o orçamento após parada não significa que a busca continuou.",
            "O pareamento usa a menor população como referência. Diferença negativa favorece o objetivo da população comparada.",
            "Tempo e memória são medições distintas. Memória é o pico rastreado pelo Python sem histórico, não o consumo total do processo.",
            "As diferenças são descritivas, sem teste de significância. Não declarar um tamanho universalmente melhor.",
        ])
        (pasta / "resumo.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
        print(f"Resultados: {pasta.resolve()}")
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Erro: {erro}\n")


if __name__ == "__main__":
    main()
