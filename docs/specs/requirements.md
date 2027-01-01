# Requisitos: house-price-prediction

## 1. Contexto e objetivo

Construir e explicar um **modelo de regressão supervisionada** que estima o preço de venda de imóveis a partir de suas características, com foco em **quanto confiar na estimativa**.

- **Caso de negócio:** uma imobiliária quer uma estimativa inicial de preço para anúncios novos, com uma **faixa provável** (não só um número), para orientar corretores e proprietários.
- **Pergunta:** dadas as características de um apartamento ou casa na cidade de São Paulo, quanto deve custar, com que margem de erro, e o que mais pesa no preço?
- **Público:** quem decide (diretoria/corretores), com pouca profundidade em estatística, e quem avalia o portfólio, que deve encontrar método correto e código claro.
- Nenhum nome de empresa real aparece no projeto.

## 2. Dados: sintéticos, inspirados em São Paulo

- Os dados são **gerados por código**, com semente fixa, simulando o mercado de imóveis da cidade de São Paulo: distritos com níveis de preço diferentes, área, quartos, banheiros, vagas, idade, andar, condomínio, proximidade do metrô, tipo (apartamento, casa).
- **Não são dados reais de mercado.** A regra de formação do preço é conhecida (criada por nós), o que permite conferir se o modelo a recupera. Os parâmetros (preço por m² por região, efeito de cada característica) são **premissas de ordem de grandeza plausível**, declaradas e não calibradas com dados reais.
- Inclui imperfeições realistas: valores ausentes em algumas colunas, *outliers* (imóveis de luxo), ruído no preço e variáveis correlacionadas (área, quartos e banheiros).
- O relatório e o README dizem com clareza que os dados são sintéticos e que o modelo **não deve ser usado para precificar imóveis reais**.
- Nada de dado pessoal; nada precisa ficar fora do Git. O arquivo sintético é pequeno e pode ser versionado ou gerado na hora.

## 3. Escopo

**Dentro:** geração dos dados, análise exploratória, divisão treino/teste sem vazamento, modelo de referência, comparação de modelos, validação cruzada e ajuste de hiperparâmetros, avaliação no teste, explicabilidade, intervalos de previsão, diagnóstico de erros por segmento e estimador interativo.

**Fora:** dados reais, séries temporais (evolução de preço no tempo), dados geográficos refinados (mapas, coordenadas), *deep learning*, implantação em produção (API) e monitoramento. Ficam como evolução.

## 4. Requisitos funcionais

| ID | Requisito |
|---|---|
| RF-1 | Gerar o conjunto sintético (~12.000 imóveis) de forma reprodutível, com o dicionário de variáveis e a regra de preço documentados. |
| RF-2 | Análise exploratória: distribuição do preço (assimétrica), relação com área e distrito, valores ausentes, *outliers* e correlações. |
| RF-3 | Separar **treino e teste antes** de qualquer ajuste (imputação, escala e codificação aprendidas só no treino, via *pipeline*). |
| RF-4 | Definir métricas de erro em linguagem de negócio: erro percentual mediano (MAPE/mediana), erro absoluto mediano em R$ e R² como apoio. |
| RF-5 | Modelo de referência (mediana por distrito e regressão linear) e comparação com Ridge/Lasso, Random Forest e Gradient Boosting. |
| RF-6 | Validação cruzada (5 partições) e busca de hiperparâmetros para o melhor modelo, sem tocar no teste. |
| RF-7 | Avaliação única no conjunto de teste; decisão sobre o alvo em escala logarítmica (ou não) justificada por experimento. |
| RF-8 | Explicabilidade: importância por permutação e efeito parcial das principais variáveis, traduzidos (por ex.: "+10 m² custa em média R$ X"). Conferir com a regra verdadeira dos dados. |
| RF-9 | Incerteza: intervalos de previsão (regressão quantílica ou conformal), com **cobertura verificada no teste** (a faixa de 80% deve conter o preço real em ~80% dos casos). |
| RF-10 | Diagnóstico: erro por distrito, faixa de preço e tipo; onde o modelo falha (luxo, poucos dados). |
| RF-11 | Relatório HTML único e offline para executivos, com **estimador interativo**: informar características e ver preço estimado com faixa. |

## 5. Requisitos não funcionais

- **RNF-1 Reprodutibilidade:** semente fixa; `python main.py` gera os dados, treina, avalia, executa os notebooks e gera o relatório com o mesmo resultado.
- **RNF-2 Sem vazamento:** nenhuma informação do teste usada no treino; testes automatizados conferem isso.
- **RNF-3 Transparência:** premissas dos dados sintéticos listadas; limitações explícitas.
- **RNF-4 Linguagem:** repositório, textos e relatórios em português; explicações sem jargão.
- **RNF-5 Estimador offline:** o estimador interativo roda no navegador, sem servidor, usando um modelo simples exportado (coeficientes/tabelas) cuja diferença para o modelo completo é medida e informada.
- **RNF-6 Tamanho:** cada arquivo publicado com menos de 25 MB. Modelos treinados não são versionados (são recriados por `main.py`).

## 6. Critérios de aceite

1. `python main.py` roda do início ao fim.
2. O melhor modelo supera o modelo de referência de forma clara no teste, com erro percentual mediano abaixo de 12% (meta a confirmar com os dados).
3. A cobertura do intervalo de 80% no teste fica entre 75% e 85%.
4. Testes automatizados passam (ausência de vazamento, reprodutibilidade, cobertura dos intervalos, estimador offline próximo do modelo).
5. O relatório explica, em linguagem simples, o que pesa no preço e quanto confiar na estimativa.
6. O README permite reproduzir o projeto sem ajuda.

## 7. Decisões já tomadas

- Dados: **sintéticos, simulando a realidade de São Paulo**.
- Modelagem: modelo de referência e comparação, validação cruzada e ajuste, explicabilidade e incerteza.
- Entrega: **notebooks e relatório HTML com estimador interativo**.

## 8. Perguntas em aberto

- **Preço de referência por região:** proposta de 5 níveis de distrito (de ~R$ 6 mil/m² nas regiões mais baratas a ~R$ 18 mil/m² nas mais caras), com nomes de distritos reais de SP apenas como rótulo. São premissas, não dados de mercado.
- **Método de intervalos de previsão:** proposta de previsão conformal sobre o melhor modelo (cobertura garantida em amostras finitas), com regressão quantílica como comparação.
