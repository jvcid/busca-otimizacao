import csv
import json
import statistics
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from busca_otimizacao.caixeiro import (
    ConfiguracaoGenetico,
    Instancia,
    Ponto,
    ResultadoGenetico,
)
from busca_otimizacao.experimentos_caixeiro import (
    RodadaExperimento,
    comparar_pares,
    definir_alvo,
    executar_bateria,
    resumir_rodadas,
    validar_experimento,
)


def rodada(ne, semente, custo, geracao=None, motivo="max_geracoes"):
    cfg = ConfiguracaoGenetico(quantidade_elites=ne, semente=semente)
    resultado = ResultadoGenetico(
        (1,), custo, custo + 1, geracao if geracao is not None else 10,
        100, "custo_alvo" if geracao is not None else motivo, geracao, (),
    )
    return RodadaExperimento(1, cfg, resultado, 0.1)


class TestProtocolo(unittest.TestCase):
    def setUp(self):
        self.base = ConfiguracaoGenetico(tamanho_populacao=6, max_avaliacoes=30)

    def test_validacao_aceita_sementes_separadas(self):
        validar_experimento(self.base, (0, 2), (1000, 1001), (42, 43))

    def test_validacao_rejeita_sobreposicao(self):
        with self.assertRaisesRegex(ValueError, "sobrepor"):
            validar_experimento(self.base, (0, 2), (42, 43), (43, 44))

    def test_validacao_rejeita_configuracoes_invalidas(self):
        for campo, valor in (
            ("tamanho_populacao", 1), ("max_geracoes", 0),
            ("max_avaliacoes", 11), ("tamanho_torneio", 7),
            ("probabilidade_mutacao", 0.1), ("custo_alvo", 100),
        ):
            with self.subTest(campo=campo), self.assertRaises(ValueError):
                validar_experimento(replace(self.base, **{campo: valor}), (0, 2), (1000, 1001), (42, 43))
        for elites in ((0,), (2,), (0, 0, 2), (0, 6)):
            with self.subTest(elites=elites), self.assertRaises(ValueError):
                validar_experimento(self.base, elites, (1000, 1001), (42, 43))

    def test_validacao_rejeita_sementes_repetidas_ou_insuficientes(self):
        for sementes in ((), (42,), (42, 42), (42, 43.5)):
            with self.subTest(sementes=sementes), self.assertRaises(ValueError):
                validar_experimento(self.base, (0, 2), (1000, 1001), sementes)

    def test_alvo_mediana_de_ambos_os_grupos(self):
        piloto = [rodada(0, 1, 100), rodada(0, 2, 300), rodada(2, 1, 20), rodada(2, 2, 40)]
        self.assertEqual(definir_alvo(piloto), 70)

    def test_alvo_rejeita_piloto_incompleto_duplicado_ou_invalido(self):
        for piloto in (
            [], [rodada(0, 1, 10)],
            [rodada(0, 1, 10), rodada(2, 2, 20)],
            [rodada(0, 1, 10), rodada(2, 1, float("nan"))],
            [rodada(0, 1, 10), rodada(0, 1, 20), rodada(2, 1, 30)],
        ):
            with self.subTest(piloto=piloto), self.assertRaises(ValueError):
                definir_alvo(piloto)


class TestResumo(unittest.TestCase):
    def test_multimoda_exclui_falhas_e_inclui_geracao_zero(self):
        dados = [rodada(0, i, 5, g) for i, g in enumerate((0, 0, 3, 3))]
        dados.append(rodada(0, 5, 20))
        resumo = resumir_rodadas(dados, 10)[0]
        self.assertEqual(resumo["sucessos"], 4)
        self.assertEqual(resumo["falhas"], 1)
        self.assertEqual(resumo["modas_geracao_sucessos"], [0, 3])
        self.assertEqual(resumo["frequencia_modal"], 2)
        self.assertEqual(resumo["interpretacao_moda"], "multimodal")
        self.assertEqual(resumo["taxa_sucesso"], 0.8)

    def test_sem_sucessos_nao_inventa_moda(self):
        dados = [rodada(0, 1, 20), rodada(0, 2, 30, motivo="orcamento_avaliacoes")]
        resumo = resumir_rodadas(dados, 10)[0]
        self.assertEqual(resumo["modas_geracao_sucessos"], [])
        self.assertEqual(resumo["interpretacao_moda"], "sem_sucessos")
        self.assertEqual(resumo["motivos_parada"], {"max_geracoes": 1, "orcamento_avaliacoes": 1})
        self.assertEqual(resumo["custo_mediano"], 25)

    def test_geracoes_sem_repeticao_sao_sinalizadas(self):
        resumo = resumir_rodadas([rodada(0, 1, 5, 2), rodada(0, 2, 6, 4)], 10)[0]
        self.assertEqual(resumo["interpretacao_moda"], "sem_repeticao")
        self.assertEqual(resumo["modas_geracao_sucessos"], [2, 4])

    def test_comparacao_pareada_usa_semente_e_sinal_da_diferenca(self):
        dados = [rodada(2, 43, 9), rodada(0, 42, 10), rodada(2, 42, 7), rodada(0, 43, 9)]
        pares = comparar_pares(dados)
        self.assertEqual(pares[0]["semente"], 42)
        self.assertEqual(pares[0]["diferenca_com_menos_sem"], -3)
        self.assertEqual(pares[0]["menor_custo"], "com_elites")
        self.assertEqual(pares[1]["menor_custo"], "empate")

    def test_comparacao_pareada_rejeita_sementes_diferentes(self):
        with self.assertRaisesRegex(ValueError, "mesmas sementes"):
            comparar_pares([rodada(0, 42, 10), rodada(2, 43, 7)])


class TestExecucaoExperimento(unittest.TestCase):
    def test_bateria_reproduz_resultados_e_alterna_ordem(self):
        instancia = Instancia(Ponto(1, 0, 0, 0, 0), (Ponto(2, 3, 0, 0, 1), Ponto(3, 0, 4, 0, 1)))
        base = ConfiguracaoGenetico(tamanho_populacao=6, max_geracoes=3, max_avaliacoes=24)
        notificadas = []
        primeira = executar_bateria(instancia, base, (0, 2), (42, 43), ao_concluir=notificadas.append)
        segunda = executar_bateria(instancia, base, (0, 2), (42, 43))
        self.assertEqual([r.resultado for r in primeira], [r.resultado for r in segunda])
        self.assertEqual([r.configuracao.quantidade_elites for r in primeira], [0, 2, 2, 0])
        self.assertEqual(notificadas, primeira)
        self.assertTrue(all(r.resultado.avaliacoes <= 24 for r in primeira))

    def test_cli_exporta_protocolo_resumos_rotas_e_contrato(self):
        raiz = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temporario:
            pasta = Path(temporario)
            dados = pasta / "dados.csv"
            dados.write_text("0,0,0,0\n3,0,0,1\n0,4,0,1\n", encoding="utf-8")
            processo = subprocess.run([
                sys.executable, str(raiz / "executar_experimentos_caixeiro.py"),
                "--dados", str(dados), "--saida", str(pasta / "saida"),
                "--populacao", "6", "--geracoes", "3", "--max-avaliacoes", "24",
                "--rodadas-piloto", "2", "--rodadas", "2",
            ], cwd=pasta, capture_output=True, text=True)
            self.assertEqual(processo.returncode, 0, processo.stderr)
            destino = next((pasta / "saida").iterdir())
            protocolo = json.loads((destino / "protocolo.json").read_text(encoding="utf-8"))
            self.assertFalse(set(protocolo["sementes_piloto"]) & set(protocolo["sementes_comparacao"]))
            with (destino / "piloto" / "rodadas.csv").open(encoding="utf-8", newline="") as arquivo:
                piloto = list(csv.DictReader(arquivo))
            self.assertEqual(protocolo["custo_alvo"], statistics.median(float(r["valor_objetivo"]) for r in piloto))
            with (destino / "comparacao" / "rodadas.csv").open(encoding="utf-8", newline="") as arquivo:
                comparacao = list(csv.DictReader(arquivo))
            self.assertEqual(len(comparacao), 4)
            self.assertEqual(list(comparacao[0]), [
                "experimento", "rodada", "metodo", "problema", "configuracao", "semente",
                "solucao", "valor_objetivo", "passos", "unidade_passos", "avaliacoes", "tempo_s", "motivo_parada",
            ])
            self.assertEqual({r["rodada"] for r in comparacao}, {"1", "2"})
            for registro in comparacao:
                cfg = json.loads(registro["configuracao"])
                self.assertEqual(cfg["protocolo_id"], protocolo["protocolo_id"])
                self.assertEqual(cfg["custo_alvo"], protocolo["custo_alvo"])
                self.assertEqual(sorted(json.loads(registro["solucao"])), [1, 2])
            resumo = json.loads((destino / "resumo.json").read_text(encoding="utf-8"))
            self.assertEqual([r["sucessos"] for r in resumo], [2, 2])
            self.assertEqual([r["modas_geracao_sucessos"] for r in resumo], [[0], [0]])
            self.assertEqual(len(list((destino / "comparacao").glob("ne_*/*/resultado.json"))), 4)
            for nome in ("resumo.csv", "resumo.md", "pares.csv", "comparacao/historicos.csv", "plano.json"):
                self.assertTrue((destino / nome).is_file())


if __name__ == "__main__":
    unittest.main()
