import math
import unittest

from busca_otimizacao.continua import PROBLEMAS


class TestFuncoesContinuas(unittest.TestCase):
    def test_valores_conhecidos_fora_das_referencias(self):
        casos = (
            (1, (3, -4), 25),
            (1, (-100, 100), 20_000),
            (2, (0, 0), 1.006177430816),
            (2, (1.7, 1.7), 2.003088715408),
            (3, (1, 1), 20 * (1 - math.exp(-0.2))),
            (3, (0.5, 0.5), 20 * (1 - math.exp(-0.1)) + math.e - 1 / math.e),
            (4, (0.5, -0.5), 40.5),
            (4, (1, -2), 5),
            (5, (0, 1), 2),
            (5, (2, 3), math.cos(2) / 10 + 2 * math.exp(-8) + 0.06),
            (6, (0.125, 0.375), 0.75),
            (6, (-0.125, 2.625), 3.75),
        )
        for numero, ponto, esperado in casos:
            with self.subTest(problema=numero, ponto=ponto):
                self.assertAlmostEqual(PROBLEMAS[numero].avaliar(ponto), esperado, delta=1e-10)

    def test_limites_e_sentido_do_enunciado(self):
        especificacoes = {
            1: (((-100, 100), (-100, 100)), "minimizar"),
            2: (((-2, 4), (-2, 5)), "maximizar"),
            3: (((-8, 8), (-8, 8)), "minimizar"),
            4: (((-5.12, 5.12), (-5.12, 5.12)), "minimizar"),
            5: (((-10, 10), (-10, 10)), "maximizar"),
            6: (((-1, 3), (-1, 3)), "maximizar"),
        }
        self.assertEqual(PROBLEMAS.keys(), especificacoes.keys())
        for numero, (limites, sentido) in especificacoes.items():
            with self.subTest(problema=numero):
                problema = PROBLEMAS[numero]
                self.assertEqual(problema.limites, limites)
                self.assertEqual(problema.sentido, sentido)
                (a, b), (c, d) = limites
                for ponto in ((a, c), (a, d), (b, c), (b, d)):
                    self.assertTrue(math.isfinite(problema.avaliar(ponto)))
                for ponto in ((a - 0.01, c), (b + 0.01, c), (a, c - 0.01), (a, d + 0.01)):
                    with self.subTest(ponto=ponto), self.assertRaisesRegex(ValueError, "fora do domínio"):
                        problema.avaliar(ponto)

    def test_rejeita_dimensao_incorreta_e_coordenadas_nao_finitas(self):
        problema = PROBLEMAS[1]
        for ponto in ((), (0,), (0, 0, 0)):
            with self.subTest(ponto=ponto), self.assertRaisesRegex(ValueError, "duas coordenadas"):
                problema.avaliar(ponto)
        for ponto in ((math.nan, 0), (0, math.inf), (-math.inf, 0)):
            with self.subTest(ponto=ponto), self.assertRaisesRegex(ValueError, "fora do domínio"):
                problema.avaliar(ponto)

    def test_referencias_superam_pontos_conhecidos_no_sentido_definido(self):
        pontos_comparacao = {1: (1, 1), 2: (1.7, 1.7), 3: (1, 1), 4: (1, 1), 5: (0, 1), 6: (2.625, 2.625)}
        for numero, problema in PROBLEMAS.items():
            with self.subTest(problema=numero):
                referencia = problema.avaliar(problema.ponto_referencia)
                comparacao = problema.avaliar(pontos_comparacao[numero])
                self.assertAlmostEqual(referencia, problema.valor_referencia, delta=1e-10)
                if problema.sentido == "minimizar":
                    self.assertLess(referencia, comparacao)
                else:
                    self.assertGreater(referencia, comparacao)


if __name__ == "__main__":
    unittest.main()
