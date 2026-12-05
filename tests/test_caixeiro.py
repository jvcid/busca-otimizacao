import csv
import json
import subprocess
import sys
from dataclasses import replace
from unittest.mock import Mock, patch
import math
from random import Random
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from busca_otimizacao.caixeiro import (
    ConfiguracaoGenetico, executar_genetico, criar_populacao, selecionar_torneio,
    recombinar_dois_pontos, mutar_troca,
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



class TestOperadoresGeneticos(unittest.TestCase):
    def test_populacao_reproduzivel_e_sem_compartilhar_listas(self):
        populacao = criar_populacao(8, 10, Random(42))
        self.assertEqual(populacao, criar_populacao(8, 10, Random(42)))
        self.assertEqual(len({id(rota) for rota in populacao}), 10)
        for rota in populacao:
            validar_rota(rota, 8)

    def test_torneio_escolhe_menor_custo_dos_sorteados(self):
        rng = Mock()
        rng.sample.return_value = [0, 2]
        populacao = [[1, 2, 3], [2, 3, 1], [3, 1, 2]]
        vencedor = selecionar_torneio(populacao, [9, 1, 4], 2, rng)
        self.assertEqual(vencedor, populacao[2])
        self.assertIsNot(vencedor, populacao[2])

    def test_recombinacao_preserva_trecho_e_ordem_do_outro_pai(self):
        rng = Mock()
        rng.sample.return_value = [1, 3]
        pai1 = [1, 2, 3, 4, 5]
        pai2 = [5, 4, 3, 2, 1]
        filho1, filho2 = recombinar_dois_pontos(pai1, pai2, rng)
        self.assertEqual(filho1, [5, 2, 3, 4, 1])
        self.assertEqual(filho2, [1, 4, 3, 2, 5])
        self.assertEqual(pai1, [1, 2, 3, 4, 5])
        self.assertEqual(pai2, [5, 4, 3, 2, 1])

    def test_operadores_preservam_permutacoes(self):
        rng = Random(42)
        for n in (1, 2, 8, 160):
            for _ in range(20):
                pais = criar_populacao(n, 2, rng)
                for filho in recombinar_dois_pontos(*pais, rng):
                    validar_rota(mutar_troca(filho, 1.0, rng), n)

    def test_mutacao_troca_exatamente_dois_genes(self):
        rng = Mock()
        rng.random.return_value = 0.005
        rng.sample.return_value = [0, 2]
        pai = [1, 2, 3, 4]
        self.assertEqual(mutar_troca(pai, 0.01, rng), [3, 2, 1, 4])
        self.assertEqual(pai, [1, 2, 3, 4])

    def test_mutacao_nao_ocorre_fora_do_um_por_cento(self):
        rng = Mock()
        rng.random.return_value = 0.01
        pai = [1, 2, 3]
        filho = mutar_troca(pai, 0.01, rng)
        self.assertEqual(filho, pai)
        self.assertIsNot(filho, pai)
        rng.sample.assert_not_called()

    def test_parametros_invalidos_dos_operadores(self):
        with self.assertRaises(ValueError):
            criar_populacao(0, 10, Random(42))
        with self.assertRaises(ValueError):
            selecionar_torneio([[1]], [1.0], 2, Random(42))
        with self.assertRaises(ValueError):
            recombinar_dois_pontos([1, 2], [1, 1], Random(42))
        with self.assertRaises(ValueError):
            mutar_troca([1, 2], -0.1, Random(42))


class TestEvolucaoGenetica(unittest.TestCase):
    def setUp(self):
        self.instancia = Instancia(Ponto(1, 0, 0, 0, 0), (
            Ponto(2, 0, 0, 3, 1), Ponto(3, 0, 4, 3, 1),
            Ponto(4, 2, 5, 1, 1), Ponto(5, 4, 0, 2, 1),
        ))
        self.config = ConfiguracaoGenetico(tamanho_populacao=7, max_geracoes=5, quantidade_elites=2)

    def test_reproduzibilidade_sem_alterar_instancia(self):
        antes = self.instancia.destinos
        primeiro = executar_genetico(self.instancia, self.config)
        self.assertEqual(primeiro, executar_genetico(self.instancia, self.config))
        self.assertEqual(antes, self.instancia.destinos)
        validar_rota(primeiro.melhor_rota, 4)
        destinos = [antes[i - 1] for i in primeiro.melhor_rota]
        self.assertAlmostEqual(primeiro.melhor_custo, calcular_custo_rota(self.instancia.origem, destinos))

    def test_limite_de_geracoes_e_contagem_de_avaliacoes(self):
        for elites in (0, 1, 2):
            with self.subTest(elites=elites):
                resultado = executar_genetico(self.instancia, replace(self.config, quantidade_elites=elites))
                self.assertEqual(resultado.geracoes, 5)
                self.assertEqual(resultado.avaliacoes, 7 + 5 * (7 - elites))
                self.assertEqual(resultado.motivo_parada, 'max_geracoes')
                self.assertIsNone(resultado.geracao_alvo)
                self.assertEqual(len(resultado.historico), 6)

    def test_elitismo_preserva_melhor_custo_da_geracao(self):
        resultado = executar_genetico(self.instancia, self.config)
        custos = [r.melhor_custo_geracao for r in resultado.historico]
        self.assertTrue(all(b <= a for a, b in zip(custos, custos[1:])))

    def test_melhor_observado_preservado_sem_elitismo(self):
        resultado = executar_genetico(self.instancia, replace(self.config, quantidade_elites=0))
        self.assertEqual(resultado.melhor_custo, min(r.melhor_custo_geracao for r in resultado.historico))
        self.assertLessEqual(resultado.melhor_custo, resultado.custo_inicial)

    def test_alvo_alcancado_na_populacao_inicial(self):
        instancia = Instancia(Ponto(1, 0, 0, 0, 0), (Ponto(2, 0, 0, 3, 1),))
        resultado = executar_genetico(instancia, replace(self.config, custo_alvo=6.0))
        self.assertEqual(resultado.geracao_alvo, 0)
        self.assertEqual(resultado.geracoes, 0)
        self.assertEqual(resultado.avaliacoes, 7)
        self.assertEqual(resultado.motivo_parada, 'custo_alvo')

    def test_alvo_inatingivel_para_no_teto(self):
        resultado = executar_genetico(self.instancia, replace(self.config, custo_alvo=0))
        self.assertEqual(resultado.motivo_parada, 'max_geracoes')
        self.assertIsNone(resultado.geracao_alvo)

    def test_alvo_alcancado_apos_uma_geracao(self):
        instancia = Instancia(Ponto(1, 0, 0, 0, 0), (
            Ponto(2, 1, 0, 0, 1), Ponto(3, 1, 1, 0, 1), Ponto(4, 0, 1, 0, 1),
        ))
        config = ConfiguracaoGenetico(
            tamanho_populacao=2, tamanho_torneio=2, quantidade_elites=0,
            max_geracoes=3, custo_alvo=4.0, probabilidade_mutacao=0.0,
        )
        with patch('busca_otimizacao.caixeiro.criar_populacao', return_value=[[1, 3, 2], [2, 3, 1]]):
            with patch('busca_otimizacao.caixeiro.recombinar_dois_pontos', return_value=([1, 2, 3], [3, 2, 1])):
                resultado = executar_genetico(instancia, config)
        self.assertGreater(resultado.custo_inicial, 4.0)
        self.assertEqual(resultado.melhor_custo, 4.0)
        self.assertEqual(resultado.geracao_alvo, 1)
        self.assertEqual(resultado.geracoes, 1)
        self.assertEqual(resultado.avaliacoes, 4)
        self.assertEqual(resultado.motivo_parada, 'custo_alvo')

    def test_orcamento_nao_excedido(self):
        for limite, geracoes, avaliacoes in ((7, 0, 7), (16, 1, 12), (17, 2, 17)):
            with self.subTest(limite=limite):
                resultado = executar_genetico(self.instancia, replace(self.config, max_avaliacoes=limite))
                self.assertEqual(resultado.geracoes, geracoes)
                self.assertEqual(resultado.avaliacoes, avaliacoes)
                self.assertEqual(resultado.motivo_parada, 'orcamento_avaliacoes')

    def test_zero_geracoes_avalia_populacao_inicial(self):
        resultado = executar_genetico(self.instancia, replace(self.config, max_geracoes=0))
        self.assertEqual(resultado.geracoes, 0)
        self.assertEqual(resultado.avaliacoes, 7)
        self.assertEqual(resultado.custo_inicial, resultado.melhor_custo)

    def test_configuracoes_invalidas(self):
        casos = [dict(tamanho_populacao=1), dict(max_geracoes=-1), dict(quantidade_elites=7),
                 dict(tamanho_torneio=8), dict(probabilidade_mutacao=float('nan')),
                 dict(custo_alvo=-1), dict(max_avaliacoes=6), dict(semente=True)]
        for valores in casos:
            with self.subTest(valores=valores), self.assertRaises(ValueError):
                executar_genetico(self.instancia, replace(self.config, **valores))

    def test_execucao_exporta_rota_e_contrato_csv(self):
        raiz = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as pasta:
            processo = subprocess.run([
                sys.executable, str(raiz / 'executar_caixeiro.py'), '--otimizar',
                '--populacao', '7', '--geracoes', '2', '--elites', '2', '--semente', '42',
                '--saida', pasta,
            ], cwd=pasta, capture_output=True, text=True)
            self.assertEqual(processo.returncode, 0, processo.stderr)
            arquivos = list(Path(pasta).glob('*/resultado.json'))
            self.assertEqual(len(arquivos), 1)
            dados = json.loads(arquivos[0].read_text(encoding='utf-8'))
            rota = dados['rota_com_origem_e_retorno']
            self.assertEqual(len(rota), 162)
            self.assertEqual(rota[0]['indice_matriz'], 0)
            self.assertEqual(rota[-1]['indice_matriz'], 0)
            self.assertEqual(len({p['identificador'] for p in rota[1:-1]}), 160)
            custo = sum(math.dist((a['x'], a['y'], a['z']), (b['x'], b['y'], b['z'])) for a, b in zip(rota, rota[1:]))
            self.assertAlmostEqual(custo, dados['resultado']['melhor_custo'])
            self.assertEqual(dados['configuracao']['probabilidade_mutacao'], 0.01)
            with (arquivos[0].parent / 'rodadas.csv').open(encoding='utf-8', newline='') as f:
                leitor = csv.DictReader(f)
                self.assertEqual(leitor.fieldnames, ['experimento', 'rodada', 'metodo', 'problema', 'configuracao', 'semente', 'solucao', 'valor_objetivo', 'passos', 'unidade_passos', 'avaliacoes', 'tempo_s', 'motivo_parada'])
                registros = list(leitor)
            self.assertEqual(len(registros), 1)
            self.assertEqual(int(registros[0]['avaliacoes']), 17)
            self.assertEqual(json.loads(registros[0]['solucao']), dados['resultado']['melhor_rota'])


if __name__ == "__main__":
    unittest.main()
