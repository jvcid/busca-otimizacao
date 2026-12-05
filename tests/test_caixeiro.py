import math
from random import Random
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from busca_otimizacao.caixeiro import (
    Instancia, Ponto, carregar_instancia, calcular_distancia,
    calcular_custo_rota, construir_matriz_distancias,
    validar_rota, calcular_custo_rota_matriz,
)


class TestCarregadorCaixeiro(unittest.TestCase):
    def carregar_texto(self, texto):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "dados.csv"
            arquivo.write_text(texto, encoding="utf-8")
            return carregar_instancia(arquivo)

    def test_anexo_original(self):
        arquivo = Path(__file__).resolve().parents[1] / "dados" / "CaixeiroGruposGA.csv"
        instancia = carregar_instancia(arquivo)
        self.assertEqual(instancia.origem.identificador, 120)
        self.assertEqual(instancia.origem.grupo, 0)
        self.assertEqual((instancia.origem.x, instancia.origem.y, instancia.origem.z), (0, 0, 0))
        self.assertEqual(len(instancia.destinos), 160)
        self.assertEqual(Counter(p.grupo for p in instancia.destinos), {1: 40, 2: 40, 3: 40, 4: 40})
        self.assertEqual(len({p.identificador for p in instancia.destinos}), 160)
        self.assertNotIn(instancia.origem, instancia.destinos)

    def test_origem_fora_da_primeira_linha_e_notacao_cientifica(self):
        instancia = self.carregar_texto("3e0,4e0,12e0,1e0\n0,0,0,0\n")
        self.assertEqual(instancia.origem.identificador, 2)
        self.assertEqual(instancia.destinos[0].x, 3)

    def test_quatro_colunas(self):
        with self.assertRaisesRegex(ValueError, "Linha 2: esperadas quatro colunas"):
            self.carregar_texto("0,0,0,0\n1,2,3\n")

    def test_numeros_invalidos(self):
        for valor in ("abc", "nan", "inf", "-inf"):
            with self.subTest(valor=valor), self.assertRaisesRegex(ValueError, "Linha 2"):
                self.carregar_texto(f"0,0,0,0\n{valor},2,3,1\n")

    def test_grupo_invalido(self):
        for grupo in ("1.5", "-1"):
            with self.subTest(grupo=grupo), self.assertRaisesRegex(ValueError, "Linha 2"):
                self.carregar_texto(f"0,0,0,0\n1,2,3,{grupo}\n")

    def test_origem_duplicada(self):
        with self.assertRaisesRegex(ValueError, "Linha 2: há mais de uma origem"):
            self.carregar_texto("0,0,0,0\n1,1,1,0\n")

    def test_origem_ausente(self):
        with self.assertRaisesRegex(ValueError, "não contém uma origem"):
            self.carregar_texto("1,2,3,1\n")

    def test_destinos_ausentes(self):
        with self.assertRaisesRegex(ValueError, "não contém pontos de visita"):
            self.carregar_texto("0,0,0,0\n")



class TestCalculoRota(unittest.TestCase):
    def test_distancia_em_tres_dimensoes(self):
        self.assertAlmostEqual(calcular_distancia(Ponto(1, 0, 0, 0, 0), Ponto(2, 3, 4, 12, 1)), 13.0)

    def test_rota_com_retorno_a_origem(self):
        origem = Ponto(1, 0, 0, 0, 0)
        destinos = [Ponto(2, 0, 0, 3, 1), Ponto(3, 0, 4, 3, 1)]
        self.assertAlmostEqual(calcular_custo_rota(origem, destinos), 12.0)

    def test_rota_com_um_destino(self):
        self.assertAlmostEqual(calcular_custo_rota(Ponto(1, 0, 0, 0, 0), [Ponto(2, 0, 0, 3, 1)]), 6.0)

    def test_rota_vazia(self):
        self.assertEqual(calcular_custo_rota(Ponto(1, 0, 0, 0, 0), []), 0.0)


class TestMatrizDistancias(unittest.TestCase):
    def test_matriz_com_distancias_conhecidas(self):
        instancia = Instancia(Ponto(120, 0, 0, 0, 0), (Ponto(1, 0, 0, 3, 1), Ponto(2, 0, 4, 3, 1)))
        self.assertEqual(construir_matriz_distancias(instancia), [[0.0, 3.0, 5.0], [3.0, 0.0, 4.0], [5.0, 4.0, 0.0]])

    def test_matriz_do_anexo_original(self):
        arquivo = Path(__file__).resolve().parents[1] / "dados" / "CaixeiroGruposGA.csv"
        matriz = construir_matriz_distancias(carregar_instancia(arquivo))
        self.assertEqual(len(matriz), 161)
        for i in range(161):
            self.assertEqual(len(matriz[i]), 161)
            self.assertEqual(matriz[i][i], 0.0)
            for j in range(161):
                self.assertTrue(math.isfinite(matriz[i][j]))
                self.assertGreaterEqual(matriz[i][j], 0.0)
                self.assertEqual(matriz[i][j], matriz[j][i])


class TestRotaPorIndices(unittest.TestCase):
    def test_permutacao_valida(self):
        rota = [3, 1, 2]
        validar_rota(rota, 3)
        self.assertEqual(rota, [3, 1, 2])

    def test_rotas_invalidas(self):
        for rota in ([1, 1, 3], [1, 2], [0, 1, 2], [-1, 2, 3], [1, 2, 4], [1.0, 2, 3], [True, 2, 3]):
            with self.subTest(rota=rota), self.assertRaises(ValueError):
                validar_rota(rota, 3)

    def test_custo_conhecido_e_rota_invalida(self):
        matriz = [[0.0, 3.0, 5.0], [3.0, 0.0, 4.0], [5.0, 4.0, 0.0]]
        self.assertAlmostEqual(calcular_custo_rota_matriz(matriz, [1, 2]), 12.0)
        with self.assertRaises(ValueError):
            calcular_custo_rota_matriz(matriz, [1, 1])

    def test_custo_do_anexo_confere_com_calculo_direto(self):
        arquivo = Path(__file__).resolve().parents[1] / "dados" / "CaixeiroGruposGA.csv"
        instancia = carregar_instancia(arquivo)
        matriz = construir_matriz_distancias(instancia)
        rota = list(range(1, len(instancia.destinos) + 1))
        Random(42).shuffle(rota)
        destinos = [instancia.destinos[indice - 1] for indice in rota]
        self.assertAlmostEqual(calcular_custo_rota_matriz(matriz, rota), calcular_custo_rota(instancia.origem, destinos))

    def test_matriz_invalida(self):
        for matriz in ([], [[0.0, 1.0], [1.0]]):
            with self.subTest(matriz=matriz), self.assertRaises(ValueError):
                calcular_custo_rota_matriz(matriz, [])

    def test_somente_origem(self):
        self.assertEqual(calcular_custo_rota_matriz([[0.0]], []), 0.0)


if __name__ == "__main__":
    unittest.main()
