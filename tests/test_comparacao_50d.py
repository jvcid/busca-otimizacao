import csv
import json
import math
import random
import subprocess
import sys
import tempfile
import tracemalloc
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, patch

from busca_otimizacao.comparacao_50d import (
    LIMITES_50D,
    ConfiguracaoGeneticoReal,
    criar_populacao_real,
    executar_genetico_real,
    funcao_50d,
    mutar_gaussiana,
    recombinar_sbx,
    selecionar_torneio_real,
    validar_configuracao_real,
    validar_vetor_50d,
)
from executar_genetico_real import medir_memoria


class TestFuncao50D(unittest.TestCase):
    def test_otimo_na_origem(self):
        self.assertEqual(funcao_50d([0.0] * 50), 0.0)

    def test_valores_conhecidos_distinguem_pi_de_dois_pi(self):
        for x, esperado in ((1, 1050), (2, 200), (0.5, 512.5)):
            with self.subTest(x=x):
                self.assertAlmostEqual(funcao_50d([x] * 50), esperado)
        self.assertAlmostEqual(funcao_50d([1] + [0] * 49), 21)

    def test_formula_equivalente_e_simetria(self):
        gerador = random.Random(9)
        for _ in range(20):
            vetor = [gerador.uniform(-5.12, 5.12) for _ in range(50)]
            esperado = 500 + sum(x * x - 10 * math.cos(math.pi * x) for x in vetor)
            self.assertAlmostEqual(funcao_50d(vetor), esperado)
            self.assertEqual(funcao_50d(vetor), funcao_50d([-x for x in vetor]))
            self.assertGreaterEqual(funcao_50d(vetor), 0)

    def test_dimensoes_e_numeros_invalidos(self):
        for vetor in ([], [0] * 49, [0] * 51):
            with self.subTest(tamanho=len(vetor)), self.assertRaisesRegex(ValueError, "50 variáveis"):
                funcao_50d(vetor)
        for valor in (float("nan"), float("inf"), -float("inf"), "1", True):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                funcao_50d([valor] + [0] * 49)
        with self.assertRaises(ValueError):
            funcao_50d([1e308] * 50)

    def test_caixa_inclui_extremidades_e_rejeita_excesso(self):
        for x in (-5.12, 0, 5.12):
            validar_vetor_50d([x] * 50)
        for x in (-5.120001, 5.120001):
            with self.subTest(x=x), self.assertRaisesRegex(ValueError, "caixa"):
                validar_vetor_50d([x] * 50)
        self.assertEqual(LIMITES_50D, ((-5.12, 5.12),) * 50)


class TestOperadoresReais(unittest.TestCase):
    def test_populacao_reproduzivel_na_caixa_sem_compartilhar_listas(self):
        primeira = criar_populacao_real(7, random.Random(42))
        self.assertEqual(primeira, criar_populacao_real(7, random.Random(42)))
        self.assertNotEqual(primeira, criar_populacao_real(7, random.Random(43)))
        self.assertEqual(len({id(v) for v in primeira}), 7)
        for vetor in primeira:
            validar_vetor_50d(vetor)
            self.assertNotEqual(vetor, [0] * 50)

    def test_torneio_escolhe_menor_entre_sorteados_e_copia(self):
        populacao = [[x] * 50 for x in (0, 1, 2)]
        gerador = Mock()
        gerador.sample.return_value = [1, 2]
        filho = selecionar_torneio_real(populacao, [0, 5, 3], 2, gerador)
        self.assertEqual(filho, populacao[2])
        self.assertIsNot(filho, populacao[2])

    def test_sbx_formula_conhecida_para_ambos_ramos(self):
        gerador = Mock()
        pai1, pai2 = [-1.0] * 50, [1.0] * 50
        for r, magnitude in ((0, 0), (0.125, 0.5), (0.5, 1), (0.875, 2)):
            with self.subTest(r=r):
                gerador.random.return_value = r
                f1, f2 = recombinar_sbx(pai1, pai2, gerador)
                self.assertEqual(f1, [-magnitude] * 50)
                self.assertEqual(f2, [magnitude] * 50)
        self.assertEqual(pai1, [-1.0] * 50)
        self.assertEqual(pai2, [1.0] * 50)

    def test_sbx_corrige_extrapolacao_e_pais_iguais(self):
        gerador = Mock()
        gerador.random.return_value = 0.9999
        f1, f2 = recombinar_sbx([-1] * 50, [1] * 50, gerador)
        self.assertEqual(f1, [-5.12] * 50)
        self.assertEqual(f2, [5.12] * 50)
        f1, f2 = recombinar_sbx([2] * 50, [2] * 50, gerador)
        self.assertEqual(f1, [2] * 50)
        self.assertEqual(f2, [2] * 50)
        self.assertIsNot(f1, f2)

    def test_mutacao_por_descendente_escala_gaussiana_e_copia(self):
        gerador = Mock()
        gerador.random.return_value = 0.009
        gerador.gauss.side_effect = [1, -1] * 25
        original = [0.0] * 50
        filho = mutar_gaussiana(original, 0.01, 0.01, gerador)
        self.assertEqual(gerador.random.call_count, 1)
        self.assertEqual(gerador.gauss.call_count, 50)
        self.assertEqual(filho, [0.1024, -0.1024] * 25)
        self.assertEqual(original, [0.0] * 50)

    def test_mutacao_limite_da_probabilidade_e_saturacao(self):
        gerador = Mock()
        gerador.random.return_value = 0.01
        original = [5.0] * 50
        filho = mutar_gaussiana(original, 0.01, 0.01, gerador)
        self.assertEqual(filho, original)
        self.assertIsNot(filho, original)
        gerador.gauss.assert_not_called()
        gerador.random.return_value = 0
        gerador.gauss.side_effect = [100, -100] * 25
        self.assertEqual(mutar_gaussiana([0] * 50, 1, 0.01, gerador), [5.12, -5.12] * 25)

    def test_operadores_mantem_dimensao_finitude_e_caixa(self):
        gerador = random.Random(8)
        pais = criar_populacao_real(2, gerador)
        for _ in range(100):
            filhos = recombinar_sbx(*pais, gerador)
            pais = [mutar_gaussiana(filho, 1, 0.1, gerador) for filho in filhos]
            for filho in pais:
                validar_vetor_50d(filho)

    def test_operadores_rejeitam_parametros_invalidos(self):
        gerador = random.Random(42)
        for eta in (0, 2, float("nan"), True):
            with self.subTest(eta=eta), self.assertRaises(ValueError):
                recombinar_sbx([0] * 50, [1] * 50, gerador, eta)
        for probabilidade, passo in ((-1, 0.01), (1.1, 0.01), (0.1, -1), (0.1, float("nan"))):
            with self.subTest(probabilidade=probabilidade, passo=passo), self.assertRaises(ValueError):
                mutar_gaussiana([0] * 50, probabilidade, passo, gerador)
        with self.assertRaises(ValueError):
            criar_populacao_real(1, gerador)
        with self.assertRaises(ValueError):
            selecionar_torneio_real([[0] * 50], [float("nan")], 1, gerador)


class TestGeneticoReal(unittest.TestCase):
    def setUp(self):
        self.cfg = ConfiguracaoGeneticoReal(
            tamanho_populacao=7, max_geracoes=5, max_avaliacoes=100,
            quantidade_elites=2, tolerancia_objetivo=None,
        )

    def test_reproduz_resultado_e_nao_altera_gerador_global(self):
        estado = random.getstate()
        resultado = executar_genetico_real(self.cfg)
        self.assertEqual(resultado, executar_genetico_real(self.cfg))
        self.assertEqual(random.getstate(), estado)
        validar_vetor_50d(resultado.melhor_solucao)
        self.assertEqual(funcao_50d(resultado.melhor_solucao), resultado.melhor_valor)

    def test_contagem_real_de_chamadas_com_populacao_impar(self):
        for elites in (0, 1, 2, 6):
            with self.subTest(elites=elites):
                cfg = replace(self.cfg, quantidade_elites=elites)
                with patch("busca_otimizacao.comparacao_50d.funcao_50d", wraps=funcao_50d) as funcao:
                    resultado = executar_genetico_real(cfg)
                self.assertEqual(resultado.avaliacoes, 7 + 5 * (7 - elites))
                self.assertEqual(funcao.call_count, resultado.avaliacoes)
                self.assertEqual(len(resultado.historico), 6)
                self.assertEqual(resultado.motivo_parada, "max_geracoes")

    def test_orcamento_nao_inicia_geracao_parcial(self):
        for orcamento, geracoes, avaliacoes in ((7, 0, 7), (11, 0, 7), (12, 1, 12), (17, 2, 17)):
            with self.subTest(orcamento=orcamento):
                resultado = executar_genetico_real(replace(self.cfg, max_avaliacoes=orcamento))
                self.assertEqual((resultado.geracoes, resultado.avaliacoes), (geracoes, avaliacoes))
                self.assertEqual(resultado.motivo_parada, "orcamento_avaliacoes")

    def test_elitismo_preserva_melhor_da_populacao(self):
        resultado = executar_genetico_real(self.cfg)
        valores = [h.melhor_valor_geracao for h in resultado.historico]
        self.assertTrue(all(atual <= anterior for anterior, atual in zip(valores, valores[1:])))

    def test_melhor_observado_preservado_sem_elitismo(self):
        cfg = replace(self.cfg, quantidade_elites=0, max_geracoes=1)
        with patch("busca_otimizacao.comparacao_50d.criar_populacao_real", return_value=[[0.1] * 50 for _ in range(7)]), patch(
            "busca_otimizacao.comparacao_50d.recombinar_sbx", return_value=([5] * 50, [5] * 50)
        ):
            resultado = executar_genetico_real(replace(cfg, probabilidade_mutacao=0))
        self.assertAlmostEqual(resultado.melhor_valor, funcao_50d([0.1] * 50))
        self.assertGreater(resultado.historico[-1].melhor_valor_geracao, resultado.melhor_valor)

    def test_parada_por_tolerancia_na_populacao_inicial(self):
        cfg = replace(self.cfg, tolerancia_objetivo=1050)
        with patch("busca_otimizacao.comparacao_50d.criar_populacao_real", return_value=[[1] * 50 for _ in range(7)]):
            resultado = executar_genetico_real(cfg)
        self.assertEqual(resultado.motivo_parada, "tolerancia_objetivo")
        self.assertEqual(resultado.geracao_alvo, 0)
        self.assertEqual(resultado.avaliacoes, 7)

    def test_parada_por_tolerancia_depois_da_recombinacao(self):
        cfg = replace(self.cfg, tolerancia_objetivo=1e-6, probabilidade_mutacao=0)
        with patch("busca_otimizacao.comparacao_50d.recombinar_sbx", return_value=([0] * 50, [0] * 50)):
            resultado = executar_genetico_real(cfg)
        self.assertEqual(resultado.motivo_parada, "tolerancia_objetivo")
        self.assertEqual(resultado.geracao_alvo, 1)
        self.assertEqual(resultado.avaliacoes, 12)

    def test_zero_geracoes_e_tolerancia_desativada(self):
        resultado = executar_genetico_real(replace(self.cfg, max_geracoes=0))
        self.assertEqual(resultado.avaliacoes, 7)
        self.assertEqual(resultado.motivo_parada, "max_geracoes")
        self.assertEqual(len(resultado.historico), 1)
        with patch("busca_otimizacao.comparacao_50d.criar_populacao_real", return_value=[[0] * 50 for _ in range(7)]):
            resultado = executar_genetico_real(replace(self.cfg, probabilidade_mutacao=0))
        self.assertEqual(resultado.geracoes, 5)
        self.assertIsNone(resultado.geracao_alvo)

    def test_sem_historico_preserva_resultado(self):
        completo = executar_genetico_real(self.cfg)
        compacto = executar_genetico_real(self.cfg, registrar_historico=False)
        self.assertEqual(replace(completo, historico=()), compacto)

    def test_configuracoes_invalidas(self):
        for campo, valor in (
            ("tamanho_populacao", 1), ("tamanho_populacao", True),
            ("max_geracoes", -1), ("max_avaliacoes", 6),
            ("tamanho_torneio", 8), ("quantidade_elites", 7),
            ("quantidade_elites", -1), ("eta_sbx", 2),
            ("probabilidade_mutacao", float("nan")), ("probabilidade_mutacao", 1.1),
            ("passo_mutacao", -1), ("tolerancia_objetivo", -1), ("semente", 1.5),
        ):
            with self.subTest(campo=campo), self.assertRaises(ValueError):
                validar_configuracao_real(replace(self.cfg, **{campo: valor}))


class TestExecutorReal(unittest.TestCase):
    def test_memoria_mede_repeticao_sem_modificar_resultado(self):
        cfg = ConfiguracaoGeneticoReal(tamanho_populacao=6, max_geracoes=2, max_avaliacoes=20)
        resultado = executar_genetico_real(cfg)
        pico = medir_memoria(cfg, resultado)
        self.assertGreater(pico, 0)
        self.assertFalse(tracemalloc.is_tracing())
        self.assertEqual(resultado, executar_genetico_real(cfg))

    def test_memoria_finaliza_rastreamento_em_caso_de_erro(self):
        with patch("executar_genetico_real.executar_genetico_real", side_effect=ValueError("falha")):
            with self.assertRaisesRegex(ValueError, "falha"):
                medir_memoria(ConfiguracaoGeneticoReal(), None)
        self.assertFalse(tracemalloc.is_tracing())

    def test_cli_exporta_vetor_historico_e_contrato(self):
        raiz = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temporario:
            pasta = Path(temporario)
            processo = subprocess.run([
                sys.executable, str(raiz / "executar_genetico_real.py"),
                "--populacao", "6", "--geracoes", "3", "--max-avaliacoes", "20",
                "--medir-memoria", "--saida", str(pasta / "saida"),
            ], cwd=pasta, capture_output=True, text=True)
            self.assertEqual(processo.returncode, 0, processo.stderr)
            destino = next((pasta / "saida").iterdir())
            dados = json.loads((destino / "resultado.json").read_text(encoding="utf-8"))
            resultado = dados["resultado"]
            validar_vetor_50d(resultado["melhor_solucao"])
            self.assertEqual(funcao_50d(resultado["melhor_solucao"]), resultado["melhor_valor"])
            self.assertEqual(resultado["avaliacoes"], 18)
            self.assertEqual(dados["erro_objetivo"], resultado["melhor_valor"])
            self.assertAlmostEqual(dados["distancia_euclidiana_ao_vetor_otimo"], math.sqrt(sum(x*x for x in resultado["melhor_solucao"])))
            self.assertGreater(dados["memoria_pico_python_bytes"], 0)
            with (destino / "rodadas.csv").open(encoding="utf-8", newline="") as arquivo:
                registros = list(csv.DictReader(arquivo))
            self.assertEqual(len(registros), 1)
            self.assertEqual(list(registros[0]), [
                "experimento", "rodada", "metodo", "problema", "configuracao", "semente",
                "solucao", "valor_objetivo", "passos", "unidade_passos", "avaliacoes", "tempo_s", "motivo_parada",
            ])
            self.assertEqual(json.loads(registros[0]["solucao"]), resultado["melhor_solucao"])
            with (destino / "historico.csv").open(encoding="utf-8", newline="") as arquivo:
                self.assertEqual(len(list(csv.DictReader(arquivo))), 4)

    def test_cli_rejeita_configuracao_sem_criar_resultados(self):
        raiz = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temporario:
            saida = Path(temporario) / "saida"
            processo = subprocess.run([
                sys.executable, str(raiz / "executar_genetico_real.py"),
                "--populacao", "1", "--saida", str(saida),
            ], capture_output=True, text=True)
            self.assertNotEqual(processo.returncode, 0)
            self.assertIn("Erro:", processo.stderr)
            self.assertFalse(saida.exists())


if __name__ == "__main__":
    unittest.main()
