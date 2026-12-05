import argparse
import csv
import hashlib
import json
import platform
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from busca_otimizacao.caixeiro import ConfiguracaoGenetico, carregar_instancia
from busca_otimizacao.experimentos_caixeiro import (
    comparar_pares,
    definir_alvo,
    executar_bateria,
    resumir_rodadas,
    validar_experimento,
)
from executar_caixeiro import salvar_resultado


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


def registrar_bateria(pasta, instancia, base, elites, sementes, dados, alvo, protocolo_id):
    registros = []
    historicos = []

    def registrar(rodada):
        cfg, resultado = rodada.configuracao, rodada.resultado
        destino = salvar_resultado(
            pasta / f"ne_{cfg.quantidade_elites}", instancia, cfg,
            resultado, rodada.tempo_s, dados,
            rodada=rodada.rodada,
            experimento=f"caixeiro_elitismo_{pasta.name}",
            metadados_extras={
                "fase": pasta.name,
                "protocolo_id": protocolo_id,
                "tipo_alvo": "mediana_piloto" if alvo is not None else "sem_alvo",
            },
        )
        with (destino / "rodadas.csv").open(encoding="utf-8", newline="") as arquivo:
            registros.extend(csv.DictReader(arquivo))
        historicos.extend({
            "elites": cfg.quantidade_elites,
            "semente": cfg.semente,
            **asdict(item),
        } for item in resultado.historico)
        print(
            f"{pasta.name}: rodada {rodada.rodada}/{len(sementes)}, "
            f"Ne={cfg.quantidade_elites}, custo={resultado.melhor_custo:.6f}, "
            f"parada={resultado.motivo_parada}", flush=True,
        )

    rodadas = executar_bateria(instancia, base, elites, sementes, alvo, registrar)
    salvar_csv(pasta / "rodadas.csv", registros)
    salvar_csv(pasta / "historicos.csv", historicos)
    return rodadas


def main():
    raiz = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Piloto e comparação independente de elitismo no caixeiro.")
    parser.add_argument("--dados", type=Path, default=raiz / "dados" / "CaixeiroGruposGA.csv")
    parser.add_argument("--saida", type=Path, default=raiz / "resultados" / "elitismo")
    parser.add_argument("--populacao", type=int, default=100)
    parser.add_argument("--geracoes", type=int, default=200)
    parser.add_argument("--torneio", type=int, default=3)
    parser.add_argument("--elites", nargs="+", type=int, default=[0, 2])
    parser.add_argument("--max-avaliacoes", type=int, default=10000)
    parser.add_argument("--rodadas-piloto", type=int, default=10)
    parser.add_argument("--rodadas", type=int, default=30)
    parser.add_argument("--semente-piloto", type=int, default=10000)
    parser.add_argument("--semente", type=int, default=42)
    args = parser.parse_args()
    try:
        base = ConfiguracaoGenetico(
            tamanho_populacao=args.populacao, max_geracoes=args.geracoes,
            tamanho_torneio=args.torneio, max_avaliacoes=args.max_avaliacoes,
        )
        elites = tuple(sorted(args.elites))
        piloto_sementes = tuple(range(args.semente_piloto, args.semente_piloto + args.rodadas_piloto))
        comparacao_sementes = tuple(range(args.semente, args.semente + args.rodadas))
        validar_experimento(base, elites, piloto_sementes, comparacao_sementes)
        instancia = carregar_instancia(args.dados)
        plano = {
            "versao": 1,
            "regra_alvo": "mediana dos melhores custos finais de todas as rodadas do piloto",
            "natureza_alvo": "limiar experimental; não é ótimo conhecido nem valor fornecido pelo professor",
            "base": asdict(base),
            "elites": elites,
            "sementes_piloto": piloto_sementes,
            "sementes_comparacao": comparacao_sementes,
            "sha256_dados": hashlib.sha256(args.dados.read_bytes()).hexdigest(),
            "sha256_codigo": {
                nome: hashlib.sha256((raiz / nome).read_bytes()).hexdigest()
                for nome in (
                    "busca_otimizacao/caixeiro.py",
                    "busca_otimizacao/experimentos_caixeiro.py",
                    "executar_caixeiro.py",
                    "executar_experimentos_caixeiro.py",
                )
            },
            "python": platform.python_version(),
            "plataforma": platform.platform(),
        }
        identificador = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
        pasta = args.saida / identificador
        pasta.mkdir(parents=True)
        salvar_json(pasta / "plano.json", plano)
        piloto = registrar_bateria(
            pasta / "piloto", instancia, base, elites, piloto_sementes, args.dados, None, None,
        )
        alvo = definir_alvo(piloto)
        protocolo = {**plano, "custo_alvo": alvo}
        protocolo_id = hashlib.sha256(json.dumps(protocolo, sort_keys=True).encode("utf-8")).hexdigest()
        protocolo["protocolo_id"] = protocolo_id
        salvar_json(pasta / "protocolo.json", protocolo)
        print(f"Alvo experimental fixado antes da comparação: {alvo:.6f}", flush=True)
        comparacao = registrar_bateria(
            pasta / "comparacao", instancia, base, elites,
            comparacao_sementes, args.dados, alvo, protocolo_id,
        )
        resumos = resumir_rodadas(comparacao, alvo)
        salvar_json(pasta / "resumo.json", resumos)
        salvar_csv(pasta / "resumo.csv", resumos)
        salvar_csv(pasta / "pares.csv", comparar_pares(comparacao))
        linhas = [
            "# Comparação de elitismo no caixeiro", "",
            f"Alvo experimental: {alvo:.6f}. Identificador: `{protocolo_id}`.", "",
            "| Ne | Sucessos | Custo mediano | Avaliações médias | Tempo médio (s) | Modas das gerações bem-sucedidas |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for resumo in resumos:
            linhas.append(
                f"| {resumo['elites']} | {resumo['sucessos']}/{resumo['rodadas']} | "
                f"{resumo['custo_mediano']:.6f} | {resumo['avaliacoes_medias']:.2f} | "
                f"{resumo['tempo_medio_s']:.6f} | {resumo['modas_geracao_sucessos']} "
                f"({resumo['interpretacao_moda']}) |"
            )
            print(
                f"Ne={resumo['elites']}: sucessos={resumo['sucessos']}/{resumo['rodadas']}, "
                f"modas={resumo['modas_geracao_sucessos']} ({resumo['interpretacao_moda']})"
            )
        linhas.extend([
            "", "O alvo foi calibrado em sementes separadas, com igual número de rodadas por configuração.",
            "Os limites de gerações e avaliações são iguais; o consumo efetivo pode diferir por parada antecipada e gerações completas.",
            "Custos finais são medidos no momento da parada. Não representam a qualidade de todos os métodos após gastar o orçamento inteiro.",
            "As modas usam gerações inteiras, sem agrupamento, somente das rodadas bem-sucedidas. Sem repetição, não há moda informativa.",
            "Sucesso significa atingir este limiar; não demonstra proximidade ao ótimo global. As comparações são descritivas, sem teste de significância.",
            "Consulte docs/DECISOES_EXPERIMENTAIS_PESSOA2.md antes de escrever as conclusões.",
        ])
        (pasta / "resumo.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
        print(f"Resultados: {pasta.resolve()}")
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Erro: {erro}\n")


if __name__ == "__main__":
    main()
