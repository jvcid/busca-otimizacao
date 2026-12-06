# Funções contínuas da AV3

As funções seguem as páginas 2 a 5 do [enunciado](https://chatgpt.com/library?file_id=libfile_52d2d0de27ac8191975524f5dcf33e73&account_id=personal). Em [`continua.py`](../busca_otimizacao/continua.py), `PROBLEMAS` usa a numeração do enunciado. Cada problema expõe `avaliar(ponto)`, `limites`, `sentido`, `ponto_referencia` e `valor_referencia`. Os limites são inclusivos e a avaliação recebe um vetor com duas coordenadas.

## Fórmulas e referências

- **F2**. O segundo expoente é `-((x1 - 1.7)**2 + (x2 - 1.7)**2)`. A expressão impressa deixa o agrupamento ambíguo. Com sinal positivo no termo de `x2`, o valor em `(1.7, 4)` ultrapassaria 390. O gráfico mostra um pico próximo de 2 e decaimento nas duas direções em torno do centro.
- **F3**. O segundo expoente termina após a média dos cossenos, `(cos(2πx1) + cos(2πx2))/2`. Os termos `+20 + e` ficam fora da exponencial, dando `f(0, 0) = 0`. A implementação usa `expm1` para preservar a precisão próxima da origem.
- **F1, F4, F5 e F6**. As expressões seguem o enunciado. Em F6, o segundo seno tem fase `+π` e seu termo é subtraído.

| Função | Sentido | Ponto de referência `(x1, x2)` | Valor | Origem da referência |
| --- | --- | --- | ---: | --- |
| F1 | Minimizar | `(0, 0)` | 0 | Soma de quadrados não negativos |
| F2 | Maximizar | `(1.697330700235, 1.697330700235)` | 2.003116746063 | Redução à diagonal e bisseção |
| F3 | Minimizar | `(0, 0)` | 0 | A origem zera o raio e faz ambos os cossenos atingirem 1 |
| F4 | Minimizar | `(0, 0)` | 0 | Cada parcela é `x² + 10(1 − cos(2πx))` e é não negativa |
| F5 | Maximizar | `(0.014999249705, 1.000037506561)` | 2.000449969062 | Grade bidimensional e refinamento do gradiente |
| F6 | Maximizar | `(2.627409460265, 2.627409460265)` | 6.252410380629 | Separação em duas parcelas iguais e bisseção |

As referências numéricas foram calculadas independentemente das buscas da etapa 2, com aritmética de ponto flutuante de dupla precisão. Coordenadas e valores foram registrados com 12 casas decimais.

- **F2**. Na rotação da caixa, escreva `x1 = t + d` e `x2 = t − d`. A função tem o fator `exp(−2d²)` e uma parcela em `t` cujo máximo está em `[0, 1.7]`, trecho da diagonal contido na caixa. Avalie as extremidades e localize mudanças da derivada de positiva para negativa em uma grade de passo `0.001`. Refine os intervalos encontrados por 60 passos de bisseção e compare os valores objetivos.
- **F5**. Avalie a caixa inteira, incluindo as bordas, com grades de passos `0.02` e `0.01` em cada eixo. Na grade mais fina, o maior valor foi `2.0003999849998753` em `(0.01, 1)`. A partir desse ponto, aplique oito iterações de Newton ao gradiente, usando a Hessiana da expressão do enunciado. O valor refinado é uma referência numérica.
- **F6**. Pela identidade `sin(θ + π) = −sin(θ)`, basta maximizar `g(t) = t sin(4πt)` em `[-1, 3]`. Para `t ≤ 2.625`, vale `g(t) ≤ 2.625`. De `2.75` a `3`, o seno é não positivo. Entre `2.625` e `2.75`, a derivada decresce e cruza zero uma vez. Use 60 passos de bisseção nesse intervalo e calcule `1 + 2 g(t)`.

A tolerância experimental inicial é absoluta, `abs(valor_objetivo − valor_referencia) ≤ 0.0001`, comum às seis funções. Os testes verificam a reprodução dos valores de referência com tolerância absoluta de `1e-10`.

## Executar e verificar

Execute na raiz com Python 3.15.0. Esta etapa usa apenas a biblioteca padrão.

```powershell
python -m unittest discover -s tests
python -c "from busca_otimizacao.continua import PROBLEMAS; p = PROBLEMAS[2]; print(p.sentido, p.limites, p.avaliar((1.7, 1.7)))"
```

Na rodada curta, foram avaliados 16 vetores uniformes por função, com `Random(42)` inicializado uma vez e as funções percorridas de 1 a 6. Os melhores valores observados, na ordem do enunciado e com nove casas decimais, foram `979.403254692`, `1.404723643`, `9.147825200`, `23.358909357`, `1.539666536` e `3.692818030`. A segunda execução com a mesma semente reproduziu os resultados. A suíte integrada passou nos 55 testes.
