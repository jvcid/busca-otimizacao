import csv
import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from busca_otimizacao.comparacao_50d import (
    ConfiguracaoGeneticoReal, RegistroGeracaoReal, ResultadoGeneticoReal, funcao_50d,
)
from busca_otimizacao.experimentos_50d import (
    RodadaReal, comparar_populacoes_pareadas, construir_curvas_avaliacoes,
    ordem_populacoes, resumir_populacoes, validar_bateria_real,
)


def rodada(n, semente, valor, memoria=None, historico=None, sucesso=False):
    cfg = ConfiguracaoGeneticoReal(tamanho_populacao=n, semente=semente)
    h = historico or (RegistroGeracaoReal(0, valor, valor, n),)
    resultado = ResultadoGeneticoReal(
        (1.0,) * 50, valor, h[0].melhor_valor_acumulado,
        h[-1].geracao, h[-1].avaliacoes,
        "tolerancia_objetivo" if sucesso else "orcamento_avaliacoes",
        h[-1].geracao if sucesso else None, tuple(h),
    )
    return RodadaReal(1, cfg, resultado, 0.1, memoria)


class TestPlanoPopulacoes(unittest.TestCase):
    def test_plano_aceita_condicoes_comuns(self):
        validar_bateria_real(ConfiguracaoGeneticoReal(), (30, 50, 100), (42, 43), 100)

    def test_plano_rejeita_repeticoes_e_orcamento_insuficiente(self):
        base = ConfiguracaoGeneticoReal()
        casos = (
            (base, (30,), (42, 43), 100),
            (base, (30, 30), (42, 43), 100),
            (base, (30, 50), (42, 42), 100),
            (base, (30, 50), (42,), 100),
            (base, (30, 50), (42, 43), 0),
            (replace(base, max_avaliacoes=150), (30, 100), (42, 43), 100),
            (replace(base, max_geracoes=0), (30, 50), (42, 43), 100),
        )
        for caso in casos:
            with self.subTest(caso=caso), self.assertRaises(ValueError):
                validar_bateria_real(*caso)

    def test_ordem_gira_sem_perder_configuracoes(self):
        p = (30, 50, 100)
        self.assertEqual([ordem_populacoes(p, i) for i in range(4)], [
            (30, 50, 100), (50, 100, 30), (100, 30, 50), (30, 50, 100),
        ])


class TestResumoPopulacoes(unittest.TestCase):
    def test_resumo_valores_dispersao_sucessos_e_memoria(self):
        dados = [rodada(30, 42, 2, 1000, sucesso=True), rodada(30, 43, 4, 2000)]
        r = resumir_populacoes(dados)[0]
        self.assertEqual(r["valor_medio"], 3)
        self.assertEqual(r["valor_mediano"], 3)
        self.assertAlmostEqual(r["desvio_padrao_amostral"], 2 ** 0.5)
        self.assertEqual(r["sucessos_tolerancia"], 1)
        self.assertEqual(r["taxa_sucesso"], 0.5)
        self.assertEqual(r["memoria_pico_media_bytes"], 1500)
        self.assertEqual(r["memoria_pico_maxima_bytes"], 2000)

    def test_memoria_ausente_nao_vira_zero(self):
        r = resumir_populacoes([rodada(30, 42, 2), rodada(30, 43, 4)])[0]
        self.assertIsNone(r["memoria_pico_media_bytes"])
        self.assertEqual(r["medicoes_memoria"], 0)

    def test_pares_por_semente_e_referencia_menor_populacao(self):
        dados = [rodada(50, 43, 4), rodada(30, 42, 10), rodada(50, 42, 7), rodada(30, 43, 4)]
        pares = comparar_populacoes_pareadas(dados)
        self.assertEqual(pares[0]["populacao_referencia"], 30)
        self.assertEqual(pares[0]["semente"], 42)
        self.assertEqual(pares[0]["diferenca_comparado_menos_referencia"], -3)
        self.assertEqual(pares[1]["diferenca_comparado_menos_referencia"], 0)

    def test_pares_rejeitam_sementes_incompativeis(self):
        with self.assertRaisesRegex(ValueError, "mesmas sementes"):
            comparar_populacoes_pareadas([rodada(30, 42, 1), rodada(50, 43, 2)])
        with self.assertRaisesRegex(ValueError, "duplicada"):
            comparar_populacoes_pareadas([rodada(30, 42, 1), rodada(30, 42, 2)])

    def test_curva_nao_antecipa_melhoria_e_mantem_valor_apos_parada(self):
        h1 = (RegistroGeracaoReal(0, 100, 100, 6), RegistroGeracaoReal(1, 60, 60, 10), RegistroGeracaoReal(2, 20, 20, 14))
        h2 = (RegistroGeracaoReal(0, 90, 90, 10), RegistroGeracaoReal(1, 40, 40, 18))
        curvas = construir_curvas_avaliacoes([rodada(6, 42, 20, historico=h1), rodada(10, 42, 40, historico=h2)], 25, 7)
        pequena = [r for r in curvas if r["populacao"] == 6]
        grande = [r for r in curvas if r["populacao"] == 10]
        self.assertEqual([r["avaliacoes_grade"] for r in pequena], [10, 17, 24, 25])
        self.assertEqual([r["melhor_valor_medio"] for r in pequena], [60, 20, 20, 20])
        self.assertEqual([r["melhor_valor_medio"] for r in grande], [90, 90, 40, 40])

    def test_curva_rejeita_historico_desordenado(self):
        h = (RegistroGeracaoReal(0, 100, 100, 6), RegistroGeracaoReal(1, 50, 50, 5))
        with self.assertRaisesRegex(ValueError, "crescentes"):
            construir_curvas_avaliacoes([rodada(6, 42, 50, historico=h)], 20, 5)


class TestExecutorPopulacoes(unittest.TestCase):
    def test_cli_exporta_bateria_sem_inventar_lrs(self):
        raiz = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temporario:
            pasta = Path(temporario)
            processo = subprocess.run([
                sys.executable, str(raiz / "executar_experimentos_50d.py"),
                "--populacoes", "6", "10", "--rodadas", "2", "--geracoes", "3",
                "--max-avaliacoes", "40", "--passo-curva", "7", "--medir-memoria",
                "--saida", str(pasta / "saida"),
            ], cwd=pasta, capture_output=True, text=True)
            self.assertEqual(processo.returncode, 0, processo.stderr)
            destino = next((pasta / "saida").iterdir())
            protocolo = json.loads((destino / "protocolo.json").read_text(encoding="utf-8"))
            self.assertFalse(protocolo["lrs_incluido"])
            self.assertEqual(protocolo["populacoes"], [6, 10])
            with (destino / "rodadas.csv").open(encoding="utf-8", newline="") as arquivo:
                registros = list(csv.DictReader(arquivo))
            self.assertEqual(len(registros), 4)
            self.assertEqual({r["rodada"] for r in registros}, {"1", "2"})
            self.assertEqual({r["semente"] for r in registros}, {"42", "43"})
            self.assertEqual({r["metodo"] for r in registros}, {"genetico_real_sbx"})
            for r in registros:
                cfg = json.loads(r["configuracao"])
                self.assertEqual(cfg["protocolo_id"], protocolo["protocolo_id"])
                self.assertEqual(cfg["max_avaliacoes"], 40)
                self.assertGreater(cfg["memoria_pico_python_bytes"], 0)
                self.assertLessEqual(int(r["avaliacoes"]), 40)
                self.assertEqual(funcao_50d(json.loads(r["solucao"])), float(r["valor_objetivo"]))
            resumo = json.loads((destino / "resumo.json").read_text(encoding="utf-8"))
            self.assertEqual([r["rodadas"] for r in resumo], [2, 2])
            self.assertEqual(len(list(destino.glob("populacao_*/*/resultado.json"))), 4)
            for nome in ("resumo.md", "resumo.csv", "pares.csv", "curvas_avaliacoes.csv", "historicos.csv"):
                self.assertTrue((destino / nome).is_file())

    def test_cli_rejeita_rodadas_insuficientes_antes_de_escrever(self):
        raiz = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temporario:
            saida = Path(temporario) / "saida"
            processo = subprocess.run([
                sys.executable, str(raiz / "executar_experimentos_50d.py"),
                "--rodadas", "1", "--saida", str(saida),
            ], capture_output=True, text=True)
            self.assertNotEqual(processo.returncode, 0)
            self.assertFalse(saida.exists())


if __name__ == "__main__":
    unittest.main()
