import argparse
import csv
import hashlib
import json
import math
import platform
import tracemalloc
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from busca_otimizacao.comparacao_50d import (
    DIMENSAO_50D,
    LIMITES_50D,
    OTIMO_REFERENCIA_50D,
    ConfiguracaoGeneticoReal,
    executar_genetico_real,
)


def medir_memoria(configuracao, resultado_referencia):
    if tracemalloc.is_tracing():
        raise ValueError("A medição de memória exige tracemalloc inicialmente desligado.")
    tracemalloc.start()
    try:
        repeticao = executar_genetico_real(configuracao, registrar_historico=False)
        _, pico = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    campos = ("melhor_solucao", "melhor_valor", "valor_inicial", "geracoes", "avaliacoes", "motivo_parada", "geracao_alvo")
    if any(getattr(repeticao, campo) != getattr(resultado_referencia, campo) for campo in campos):
        raise ValueError("A repetição para medir memória não reproduziu o resultado.")
    return pico


def salvar_resultado_real(
    pasta, configuracao, resultado, tempo, pico,
    rodada=1, experimento="genetico_real_50d_individual", metadados_extras=None,
):
    identificador = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    destino = pasta / f"semente_{configuracao.semente}_{identificador}"
    destino.mkdir(parents=True)
    raiz = Path(__file__).resolve().parent
    metadados = {
        **asdict(configuracao),
        "dimensao": DIMENSAO_50D,
        "limites": LIMITES_50D,
        "formula": "sum(x_i**2 + 10*(1-cos(pi*x_i)))",
        "sentido": "minimizar",
        "otimo_referencia": OTIMO_REFERENCIA_50D,
        "recombinacao": "SBX por coordenada, em todos os pares selecionados",
        "unidade_probabilidade_mutacao": "descendente",
        "desvio_padrao_mutacao": configuracao.passo_mutacao * (LIMITES_50D[0][1] - LIMITES_50D[0][0]),
        "tratamento_limites": "saturacao nas extremidades da caixa",
        "python": platform.python_version(),
        "plataforma": platform.platform(),
        "tempo_metodo": "perf_counter; uma execução sem tracemalloc, incluindo histórico",
        "memoria_metodo": "repetição com mesma semente, tracemalloc, sem histórico" if pico is not None else "nao_medida",
        "memoria_pico_python_bytes": pico,
        "sha256_codigo": {
            nome: hashlib.sha256((raiz / nome).read_bytes()).hexdigest()
            for nome in ("busca_otimizacao/comparacao_50d.py", "executar_genetico_real.py")
        },
        **(metadados_extras or {}),
    }
    registro = {
        "experimento": experimento,
        "rodada": rodada,
        "metodo": "genetico_real_sbx",
        "problema": "funcao_50d_cos_pi",
        "configuracao": json.dumps(metadados, ensure_ascii=False, allow_nan=False),
        "semente": configuracao.semente,
        "solucao": json.dumps(resultado.melhor_solucao, allow_nan=False),
        "valor_objetivo": resultado.melhor_valor,
        "passos": resultado.geracoes,
        "unidade_passos": "geracao",
        "avaliacoes": resultado.avaliacoes,
        "tempo_s": tempo,
        "motivo_parada": resultado.motivo_parada,
    }
    with (destino / "rodadas.csv").open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(registro))
        escritor.writeheader()
        escritor.writerow(registro)
    with (destino / "historico.csv").open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(asdict(resultado.historico[0])))
        escritor.writeheader()
        escritor.writerows(asdict(item) for item in resultado.historico)
    conteudo = {
        "configuracao": metadados,
        "resultado": asdict(resultado),
        "tempo_s": tempo,
        "memoria_pico_python_bytes": pico,
        "erro_objetivo": resultado.melhor_valor - OTIMO_REFERENCIA_50D,
        "distancia_euclidiana_ao_vetor_otimo": math.hypot(*resultado.melhor_solucao),
    }
    (destino / "resultado.json").write_text(
        json.dumps(conteudo, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8",
    )
    return destino


def main():
    raiz = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Algoritmo genético real para a função de 50 variáveis da AV3.")
    parser.add_argument("--populacao", type=int, default=50)
    parser.add_argument("--geracoes", type=int, default=1000)
    parser.add_argument("--max-avaliacoes", type=int, default=10000)
    parser.add_argument("--torneio", type=int, default=3)
    parser.add_argument("--elites", type=int, default=2)
    parser.add_argument("--mutacao", type=float, default=0.01)
    parser.add_argument("--passo-mutacao", type=float, default=0.01)
    parser.add_argument("--tolerancia", type=float, default=1e-6)
    parser.add_argument("--sem-parada-por-alvo", action="store_true")
    parser.add_argument("--semente", type=int, default=42)
    parser.add_argument("--medir-memoria", action="store_true")
    parser.add_argument("--saida", type=Path, default=raiz / "resultados" / "genetico_real")
    args = parser.parse_args()
    try:
        cfg = ConfiguracaoGeneticoReal(
            tamanho_populacao=args.populacao, max_geracoes=args.geracoes,
            max_avaliacoes=args.max_avaliacoes, tamanho_torneio=args.torneio,
            quantidade_elites=args.elites, probabilidade_mutacao=args.mutacao,
            passo_mutacao=args.passo_mutacao,
            tolerancia_objetivo=None if args.sem_parada_por_alvo else args.tolerancia,
            semente=args.semente,
        )
        inicio = perf_counter()
        resultado = executar_genetico_real(cfg)
        tempo = perf_counter() - inicio
        pico = medir_memoria(cfg, resultado) if args.medir_memoria else None
        destino = salvar_resultado_real(args.saida, cfg, resultado, tempo, pico)
        print(f"Dimensoes: {DIMENSAO_50D}")
        print("Dominio por variavel: [-5.12, 5.12]")
        print(f"Otimo de referencia: {OTIMO_REFERENCIA_50D:.6f}")
        print(f"Melhor valor inicial: {resultado.valor_inicial:.6f}")
        print(f"Melhor valor encontrado: {resultado.melhor_valor:.6f}")
        print(f"Geracoes: {resultado.geracoes}")
        print(f"Avaliacoes: {resultado.avaliacoes}")
        print(f"Parada: {resultado.motivo_parada}")
        print(f"Tempo (s): {tempo:.6f}")
        if pico is not None:
            print(f"Pico de memoria Python (bytes): {pico}")
        print(f"Resultados: {destino.resolve()}")
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Erro: {erro}\n")


if __name__ == "__main__":
    main()
