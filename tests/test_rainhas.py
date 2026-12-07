import csv
import json
import unittest
from math import exp
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, call, patch

from busca_otimizacao.experimentos_rainhas import executar
from busca_otimizacao.rainhas import ConfiguracaoTempera, ResultadoTempera, _vizinho, aptidao, tempera_simulada

SOLUCAO = (1, 5, 8, 6, 3, 7, 2, 4)
QUASE_SOLUCAO = (5,) + SOLUCAO[1:]


class RainhasTest(unittest.TestCase):
    def test_aptidao_conta_pares_por_linha_e_diagonal(self):
        self.assertEqual(aptidao(SOLUCAO), 28)
        self.assertEqual(aptidao(QUASE_SOLUCAO), 27)
        self.assertEqual(aptidao((1,) * 8), 0)
        self.assertEqual(aptidao(tuple(range(1, 9))), 0)
        self.assertEqual(aptidao(tuple(range(8, 0, -1))), 0)
        self.assertEqual(aptidao((5, 1, 4, 2, 6, 1, 4, 7)), 21)

    def test_rejeita_tabuleiros_e_configuracoes_invalidos(self):
        for linhas in (SOLUCAO[:-1], (0,) + SOLUCAO[1:], (9,) + SOLUCAO[1:], (1.0,) + SOLUCAO[1:]):
            with self.subTest(linhas=linhas), self.assertRaises(ValueError):
                aptidao(linhas)
        for opcoes in (
            {"temperatura_inicial": 0}, {"temperatura_inicial": float("inf")},
            {"resfriamento": 1}, {"resfriamento": 0}, {"max_iteracoes": -1}, {"max_iteracoes": 2.5},
        ):
            with self.subTest(opcoes=opcoes), self.assertRaises(ValueError):
                ConfiguracaoTempera(**opcoes)

    def test_vizinhanca_pode_mudar_uma_rainha_para_qualquer_outra_linha(self):
        for coluna, linha_atual in enumerate(SOLUCAO):
            vizinhos = set()
            for linha_sorteada in range(1, 8):
                sorteio = Mock()
                sorteio.randrange.side_effect = [coluna, linha_sorteada]
                vizinho = _vizinho(SOLUCAO, sorteio)
                self.assertEqual(vizinho[:coluna] + vizinho[coluna + 1:], SOLUCAO[:coluna] + SOLUCAO[coluna + 1:])
                vizinhos.add(vizinho[coluna])
            self.assertEqual(vizinhos, set(range(1, 9)) - {linha_atual})

    def test_piora_aceita_com_resfriamento_geometrico_e_preserva_melhor(self):
        primeira_piora = (2,) + SOLUCAO[1:]
        segunda_piora = (6,) + SOLUCAO[1:]
        configuracao = ConfiguracaoTempera(temperatura_inicial=2.0, resfriamento=0.5, max_iteracoes=2)
        with (
            patch("busca_otimizacao.rainhas.Random") as gerador,
            patch("busca_otimizacao.rainhas._vizinho", side_effect=[primeira_piora, segunda_piora]) as vizinho,
            patch("busca_otimizacao.rainhas.exp", wraps=exp) as exponencial,
        ):
            sorteio = gerador.return_value
            sorteio.random.return_value = 0.1
            resultado = tempera_simulada(semente=42, configuracao=configuracao, estado_inicial=QUASE_SOLUCAO)

        self.assertEqual(exponencial.call_args_list, [call(-0.5), call(-1.0)])
        self.assertEqual(vizinho.call_args_list, [call(QUASE_SOLUCAO, sorteio), call(primeira_piora, sorteio)])
        self.assertEqual(resultado, ResultadoTempera(QUASE_SOLUCAO, 27, 2, 3, "max_iteracoes"))

    def test_rejeita_piora_e_para_ao_encontrar_otimo(self):
        piora = (2,) + SOLUCAO[1:]
        with (
            patch("busca_otimizacao.rainhas.Random") as gerador,
            patch("busca_otimizacao.rainhas._vizinho", side_effect=[piora, SOLUCAO]) as vizinho,
        ):
            sorteio = gerador.return_value
            sorteio.random.return_value = 0.99
            resultado = tempera_simulada(semente=42, estado_inicial=QUASE_SOLUCAO)

        self.assertEqual(vizinho.call_args_list, [call(QUASE_SOLUCAO, sorteio)] * 2)
        self.assertEqual(resultado, ResultadoTempera(SOLUCAO, 28, 2, 3, "otimo"))

    def test_so_avalia_estado_inicial_quando_ja_e_otimo_ou_teto_zero(self):
        inicial_otimo = tempera_simulada(semente=42, estado_inicial=SOLUCAO)
        self.assertEqual(inicial_otimo, ResultadoTempera(SOLUCAO, 28, 0, 1, "otimo"))
        sem_passos = tempera_simulada(semente=42, configuracao=ConfiguracaoTempera(max_iteracoes=0))
        self.assertEqual((sem_passos.iteracoes, sem_passos.avaliacoes, sem_passos.motivo_parada), (0, 1, "max_iteracoes"))
        self.assertEqual(sem_passos.valor_objetivo, aptidao(sem_passos.solucao))

    def test_semente_reproduz_busca(self):
        self.assertEqual(tempera_simulada(semente=42), tempera_simulada(semente=42))

    def test_experimento_preserva_orientacoes_e_registra_duplicatas_e_custo(self):
        espelhada = SOLUCAO[::-1]
        otimo = ResultadoTempera(SOLUCAO, 28, 1, 2, "otimo")
        tentativas = [
            ResultadoTempera(QUASE_SOLUCAO, 27, 5, 6, "max_iteracoes"),
            otimo, otimo, ResultadoTempera(espelhada, 28, 2, 3, "otimo"),
        ]
        with TemporaryDirectory() as pasta:
            destino = Path(pasta) / "experimento"
            with patch("busca_otimizacao.experimentos_rainhas.tempera_simulada", side_effect=tentativas):
                resumo = executar(destino, ConfiguracaoTempera(max_iteracoes=5), 42, max_tentativas=4)
            with (destino / "rodadas.csv").open(encoding="utf-8", newline="") as arquivo:
                rodadas = list(csv.DictReader(arquivo))
            with (destino / "descobertas.csv").open(encoding="utf-8", newline="") as arquivo:
                descobertas = list(csv.DictReader(arquivo))

        self.assertEqual([int(rodada["semente"]) for rodada in rodadas], [42, 43, 44, 45])
        self.assertEqual([tuple(json.loads(linha["solucao"])) for linha in descobertas], [SOLUCAO, espelhada])
        self.assertEqual([int(linha["rodada"]) for linha in descobertas], [2, 4])
        self.assertEqual([int(linha["avaliacoes_acumuladas"]) for linha in descobertas], [8, 13])
        self.assertEqual(resumo["tentativas"], 4)
        self.assertEqual(resumo["tentativas_sem_otimo"], 1)
        self.assertEqual(resumo["solucoes_distintas"], 2)
        self.assertEqual(resumo["duplicatas"], 1)
        self.assertEqual(resumo["avaliacoes"], 13)
        self.assertEqual(resumo["motivo_parada"], "max_tentativas")
