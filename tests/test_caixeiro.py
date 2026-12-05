import tempfile
import unittest
from collections import Counter
from pathlib import Path

from busca_otimizacao.caixeiro import carregar_instancia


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


if __name__ == "__main__":
    unittest.main()
