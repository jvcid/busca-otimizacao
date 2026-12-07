import json
import math
import unittest
from dataclasses import replace
from itertools import accumulate
from random import Random

from busca_otimizacao.comparacao_50d import LIMITES_50D, funcao_50d, validar_vetor_50d
from busca_otimizacao.continua import PROBLEMAS, grs, hill_climbing, lrs
from busca_otimizacao.experimentos_continua import resumir_valores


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


class TestBuscaContinua(unittest.TestCase):
    def test_hill_climbing_parte_do_limite_inferior_e_respeita_epsilon(self):
        pontos = []

        def funcao(ponto):
            pontos.append(ponto)
            return sum(ponto)

        limites = ((-1, 1), (-3, -2.9))
        resultado = hill_climbing(funcao, limites, "maximizar", semente=42, epsilon=0.1, max_iteracoes=5)
        self.assertEqual(pontos[0], (-1, -3))
        melhor = pontos[0]
        melhorias = 0
        for candidato in pontos[1:]:
            self.assertLessEqual(max(abs(a - b) for a, b in zip(melhor, candidato)), 0.1 + 1e-12)
            self.assertTrue(all(a <= x <= b for x, (a, b) in zip(candidato, limites)))
            if sum(candidato) > sum(melhor):
                melhor = candidato
                melhorias += 1
        self.assertEqual(resultado.solucao, melhor)
        self.assertEqual(melhorias, resultado.iteracoes)
        self.assertGreater(resultado.avaliacoes, 1 + melhorias)

    def test_lrs_usa_sorteio_uniforme_e_recorta_perturbacao_gaussiana(self):
        limites = ((-0.01, 0.01), (1, 1.01), (-0.5, 0.5))
        pontos = []

        def funcao(ponto):
            pontos.append(ponto)
            return sum(ponto)

        resultado = lrs(funcao, limites, "minimizar", semente=42, sigma=0.9, max_iteracoes=1)
        rng = Random(42)
        inicio = tuple(rng.uniform(a, b) for a, b in limites)
        bruto = tuple(rng.gauss(x, 0.9) for x in inicio)
        candidato = tuple(min(b, max(a, x)) for x, (a, b) in zip(bruto, limites))
        self.assertNotEqual(bruto, candidato)
        self.assertEqual(pontos, [inicio, candidato])
        self.assertEqual(resultado.valor_objetivo, min(map(sum, pontos)))

    def test_grs_sorteia_candidatos_independentes_da_melhor_solucao(self):
        rng = Random(42)
        amostras = [(rng.uniform(-3, 1), rng.uniform(0, 5)) for _ in range(6)]
        for sentido, escolher in (("minimizar", min), ("maximizar", max)):
            with self.subTest(sentido=sentido):
                pontos = []

                def funcao(ponto):
                    pontos.append(ponto)
                    return sum(ponto)

                resultado = grs(funcao, ((-3, 1), (0, 5)), sentido, semente=42, max_iteracoes=5)
                self.assertEqual(pontos, amostras)
                self.assertEqual(resultado.solucao, escolher(amostras, key=sum))

    def test_metodos_respeitam_sentido_e_reproduzem_execucao_com_mesma_semente(self):
        for buscar in (hill_climbing, lrs, grs):
            for sentido, escolher in (("minimizar", min), ("maximizar", max)):
                with self.subTest(metodo=buscar.__name__, sentido=sentido):
                    valores = []

                    def funcao(ponto):
                        valor = sum(ponto)
                        valores.append(valor)
                        return valor

                    opcoes = {"semente": 42, "max_iteracoes": 20}
                    resultado = buscar(funcao, ((-1, 1),), sentido, **opcoes)
                    self.assertEqual(resultado.valor_objetivo, escolher(valores))
                    self.assertEqual(resultado.avaliacoes, len(valores))
                    self.assertEqual(resultado, buscar(sum, ((-1, 1),), sentido, **opcoes))

    def test_empates_preservam_inicio_e_contam_para_estagnacao(self):
        for buscar, avaliacoes_por_iteracao in ((hill_climbing, 10), (lrs, 1), (grs, 1)):
            with self.subTest(metodo=buscar.__name__):
                opcoes = {"semente": 42, "estagnacao": 3}
                inicio = buscar(lambda _: 1, ((-1, 1),), "minimizar", max_iteracoes=0, **opcoes)
                resultado = buscar(lambda _: 1, ((-1, 1),), "minimizar", max_iteracoes=5, **opcoes)
                self.assertEqual(inicio.motivo_parada, "max_iteracoes")
                self.assertEqual(inicio.avaliacoes, 1)
                self.assertEqual(resultado.solucao, inicio.solucao)
                self.assertEqual(resultado.motivo_parada, "estagnacao")
                self.assertEqual(resultado.iteracoes, 3)
                self.assertEqual(resultado.avaliacoes, 1 + 3 * avaliacoes_por_iteracao)

    def test_lrs_conta_avaliacao_inicial_no_orcamento(self):
        for orcamento, teto, avaliacoes, motivo in (
            (1, None, 1, "max_avaliacoes"),
            (7, 15, 7, "max_avaliacoes"),
            (7, 2, 3, "max_iteracoes"),
        ):
            with self.subTest(orcamento=orcamento, teto=teto):
                resultado = lrs(
                    sum, ((-1, 1),) * 3, "minimizar", semente=42,
                    max_avaliacoes=orcamento, max_iteracoes=teto, registrar_historico=True,
                )
                self.assertEqual(resultado.avaliacoes, avaliacoes)
                self.assertEqual(resultado.iteracoes, avaliacoes - 1)
                self.assertEqual(resultado.motivo_parada, motivo)
                self.assertEqual(len(resultado.historico), avaliacoes)
                self.assertEqual(resultado.historico[-1], resultado.valor_objetivo)

    def test_lrs_na_funcao_compartilhada_em_50_dimensoes(self):
        avaliacoes = []

        def avaliar(ponto):
            validar_vetor_50d(ponto)
            valor = funcao_50d(ponto)
            avaliacoes.append((ponto, valor))
            return valor

        orcamento = 100
        opcoes = {"semente": 42, "sigma": 0.1, "max_avaliacoes": orcamento}
        resultado = lrs(avaliar, LIMITES_50D, "minimizar", registrar_historico=True, **opcoes)

        self.assertEqual(len(avaliacoes), orcamento)
        self.assertEqual(resultado.avaliacoes, orcamento)
        self.assertEqual(resultado.iteracoes, orcamento - 1)
        self.assertEqual(resultado.motivo_parada, "max_avaliacoes")
        melhor_ponto, melhor_valor = min(avaliacoes, key=lambda avaliacao: avaliacao[1])
        self.assertEqual(resultado.solucao, melhor_ponto)
        self.assertEqual(resultado.valor_objetivo, melhor_valor)
        self.assertEqual(resultado.historico, tuple(accumulate((valor for _, valor in avaliacoes), min)))
        self.assertEqual(
            replace(resultado, historico=()), lrs(funcao_50d, LIMITES_50D, "minimizar", **opcoes),
        )

    def test_melhoria_reinicia_contagem_de_estagnacao(self):
        valores = iter([0, 0, 1, 1, 2, 2, 2])
        resultado = grs(lambda _: next(valores), ((0, 1),), "maximizar", semente=42, estagnacao=2)
        self.assertEqual(resultado.iteracoes, 6)
        self.assertEqual(resultado.valor_objetivo, 2)
        self.assertEqual(resultado.motivo_parada, "estagnacao")

    def test_rejeita_configuracoes_invalidas(self):
        for limites in ((), ((2, 1),), ((0, math.inf),), ((math.nan, 0),)):
            with self.subTest(limites=limites), self.assertRaisesRegex(ValueError, "caixa"):
                grs(sum, limites, "minimizar", semente=42)
        with self.assertRaisesRegex(ValueError, "epsilon"):
            hill_climbing(sum, ((-1, 1),), "minimizar", semente=42, epsilon=0)
        with self.assertRaisesRegex(ValueError, "sigma"):
            lrs(sum, ((-1, 1),), "minimizar", semente=42, sigma=1)
        with self.assertRaisesRegex(ValueError, "max_avaliacoes"):
            lrs(sum, ((-1, 1),), "minimizar", semente=42, max_avaliacoes=0)


class TestResumoBuscaContinua(unittest.TestCase):
    def test_moda_com_empate_e_sucesso_usa_valor_bruto(self):
        resumo = resumir_valores([0.00006, 0.00014, 1.00002, 1.00004, 2.0], 0.0)
        self.assertEqual(json.loads(resumo["modas"]), [0.0001, 1.0])
        self.assertEqual(resumo["frequencia_moda"], 2)
        self.assertEqual(resumo["estado_moda"], "empate")
        self.assertEqual(resumo["sucessos"], 1)
        self.assertEqual(resumo["falhas"], 4)
        self.assertEqual(resumo["taxa_sucesso"], 0.2)

    def test_moda_unica_e_ausencia_de_repeticao(self):
        self.assertEqual(resumir_valores([1, 1, 2], 0)["estado_moda"], "unica")
        resumo = resumir_valores([1, 2, 3], 0)
        self.assertEqual(resumo["estado_moda"], "sem_repeticao")
        self.assertEqual(resumo["frequencia_moda"], 1)
        self.assertEqual(json.loads(resumo["modas"]), [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
