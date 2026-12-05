import argparse
import csv
import hashlib
import json
import platform
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from busca_otimizacao.caixeiro import ConfiguracaoGenetico, carregar_instancia, executar_genetico


def salvar_resultado(
    pasta, instancia, configuracao, resultado, tempo, arquivo_dados,
    rodada=1, experimento="caixeiro_3d", metadados_extras=None,
):
    pasta.mkdir(parents=True, exist_ok=True)
    identificador = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    destino = pasta / f"semente_{configuracao.semente}_{identificador}"
    destino.mkdir()
    metadados = {
        **asdict(configuracao),
        "python": platform.python_version(),
        "plataforma": platform.platform(),
        "quantidade_destinos": len(instancia.destinos),
        "sha256_dados": hashlib.sha256(arquivo_dados.read_bytes()).hexdigest(),
        "sentido": "minimizar",
        "alvo_academico_validado": False,
        **(metadados_extras or {}),
    }
    pontos = (instancia.origem,) + instancia.destinos
    ciclo = (0,) + resultado.melhor_rota + (0,)
    rota = [
        {"ordem": ordem, "indice_matriz": indice, **asdict(pontos[indice])}
        for ordem, indice in enumerate(ciclo)
    ]
    registro = {
        "experimento": experimento,
        "rodada": rodada,
        "metodo": "genetico_permutacao",
        "problema": "caixeiro_3d",
        "configuracao": json.dumps(metadados, ensure_ascii=False),
        "semente": configuracao.semente,
        "solucao": json.dumps(resultado.melhor_rota),
        "valor_objetivo": resultado.melhor_custo,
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
        "rota_com_origem_e_retorno": rota,
    }
    (destino / "resultado.json").write_text(
        json.dumps(conteudo, ensure_ascii=False, indent=2, allow_nan=False),
        encoding="utf-8",
    )
    return destino


def main() -> None:
    pasta_projeto = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Leitura dos pontos e algoritmo genético do caixeiro 3D.")
    parser.add_argument("--dados", type=Path, default=pasta_projeto / "dados" / "CaixeiroGruposGA.csv")
    parser.add_argument("--otimizar", action="store_true")
    parser.add_argument("--populacao", type=int, default=100)
    parser.add_argument("--geracoes", type=int, default=200)
    parser.add_argument("--torneio", type=int, default=3)
    parser.add_argument("--elites", type=int, default=2)
    parser.add_argument("--semente", type=int, default=42)
    parser.add_argument("--alvo", type=float, default=None)
    parser.add_argument("--max-avaliacoes", type=int, default=None)
    parser.add_argument("--saida", type=Path, default=pasta_projeto / "resultados" / "caixeiro")
    args = parser.parse_args()
    try:
        instancia = carregar_instancia(args.dados)
        contagens = Counter(p.grupo for p in instancia.destinos)
        print(f"Registros carregados: {len(instancia.destinos) + 1}")
        print(f"Origem: ({instancia.origem.x:.1f}, {instancia.origem.y:.1f}, {instancia.origem.z:.1f})")
        print(f"Pontos de visita: {len(instancia.destinos)}")
        print(f"Regioes: {len(contagens)}")
        for grupo, quantidade in sorted(contagens.items()):
            print(f"Grupo {grupo}: {quantidade} pontos")
        if not args.otimizar:
            return
        configuracao = ConfiguracaoGenetico(
            tamanho_populacao=args.populacao,
            max_geracoes=args.geracoes,
            tamanho_torneio=args.torneio,
            quantidade_elites=args.elites,
            semente=args.semente,
            custo_alvo=args.alvo,
            max_avaliacoes=args.max_avaliacoes,
        )
        inicio = perf_counter()
        resultado = executar_genetico(instancia, configuracao)
        tempo = perf_counter() - inicio
        destino = salvar_resultado(args.saida, instancia, configuracao, resultado, tempo, args.dados)
        print(f"Melhor custo inicial: {resultado.custo_inicial:.6f}")
        print(f"Melhor custo encontrado: {resultado.melhor_custo:.6f}")
        print(f"Geracoes: {resultado.geracoes}")
        print(f"Avaliacoes: {resultado.avaliacoes}")
        print(f"Parada: {resultado.motivo_parada}")
        print(f"Tempo (s): {tempo:.6f}")
        print(f"Resultados: {destino.resolve()}")
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Erro: {erro}\n")


if __name__ == "__main__":
    main()
