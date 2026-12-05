import argparse
from collections import Counter
from pathlib import Path

from busca_otimizacao.caixeiro import carregar_instancia


def main() -> None:
    pasta_projeto = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Etapa 1: leitura dos pontos do drone.")
    parser.add_argument(
        "--dados",
        type=Path,
        default=pasta_projeto / "dados" / "CaixeiroGruposGA.csv",
        help="Caminho do CSV sem cabeçalho.",
    )
    argumentos = parser.parse_args()

    try:
        instancia = carregar_instancia(argumentos.dados)
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Erro ao carregar os dados: {erro}\n")

    origem = instancia.origem
    contagens = Counter(ponto.grupo for ponto in instancia.destinos)
    print(f"Registros carregados: {len(instancia.destinos) + 1}")
    print(f"Origem: ({origem.x:.1f}, {origem.y:.1f}, {origem.z:.1f})")
    print(f"Pontos de visita: {len(instancia.destinos)}")
    print(f"Regioes: {len(contagens)}")
    for grupo, quantidade in sorted(contagens.items()):
        print(f"Grupo {grupo}: {quantidade} pontos")


if __name__ == "__main__":
    main()
