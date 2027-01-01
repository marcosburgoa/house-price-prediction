# Design: house-price-prediction

## 1. Visão geral

```
src/gerar_dados.py     gera imóveis sintéticos (semente fixa) e o dicionário de variáveis
src/modelagem.py       pipeline, modelos, validação cruzada, intervalos de previsão
src/explicar.py        importância por permutação e efeitos parciais
src/estimador.py       exporta o modelo simples usado no estimador do navegador
src/gerar_relatorio.py reports/relatorio.html
```

O Python faz tudo. Os números do relatório vêm dos notebooks, por JSON em `reports/data/`.

## 2. Dados sintéticos (regra de formação do preço)

~12.000 imóveis. Variáveis: `distrito` (de uma lista de ~30 distritos de SP agrupados em 5 níveis de preço), `tipo` (apartamento/casa), `area_m2`, `quartos`, `banheiros`, `vagas`, `idade_anos`, `andar` (só apartamentos), `condominio_rs` (só apartamentos), `metro_km` (distância ao metrô), `reformado`.

Preço = preço por m² do distrito × área^0,9 × multiplicadores (vagas, banheiros, idade, reforma, andar, proximidade do metrô, tipo) × ruído lognormal. Coeficientes declarados em `docs/specs/decisoes.md`.

Imperfeições: ~5% de ausentes em `idade_anos` e `andar`/`condominio_rs` (ausência estrutural em casas), cauda de luxo, quartos correlacionados com área.

## 3. Modelagem

1. **Divisão:** 80% treino, 20% teste (estratificada por nível de distrito), semente fixa. O teste só é aberto no fim.
2. **Pipeline único** (`ColumnTransformer`): imputação (mediana/indicador de ausente), codificação do distrito (one-hot ou alvo, comparadas na validação cruzada) e escala para modelos lineares.
3. **Alvo:** preço em escala logarítmica, comparado com a escala original na validação cruzada.
4. **Modelos:** referência 1 (mediana de preço/m² por distrito × área), referência 2 (regressão linear), Ridge, Lasso, Random Forest, Gradient Boosting (`HistGradientBoostingRegressor`).
5. **Validação cruzada** de 5 partições no treino; busca aleatória de hiperparâmetros para o melhor.
6. **Métricas:** mediana do erro percentual absoluto, mediana do erro absoluto (R$), R² (em log e em R$).

## 4. Incerteza

Previsão conformal (divisão: calibração separada do treino) para faixas de 80% e 90%, com comparação à regressão quantílica. Verificação de **cobertura no teste**, global e por nível de distrito e faixa de preço (a faixa costuma ser mais larga para imóveis caros, e o relatório mostra isso).

## 5. Explicabilidade

- Importância por permutação no teste, agrupada por conceito (localização, tamanho, conforto, estado).
- Dependência parcial das variáveis principais, traduzida em R$ e %.
- **Conferência com a verdade:** como a regra de preço é conhecida, compara-se o efeito estimado pelo modelo com o efeito real (por exemplo, valor de uma vaga extra). Mostra até onde a explicação é confiável.

## 6. Estimador interativo (navegador)

Um modelo **log-linear simples** (coeficientes por distrito e variáveis) é exportado para JSON e roda em JavaScript dentro do HTML. Mostra preço estimado e faixa de 80% (faixa aprendida por nível de distrito). Aviso visível: é uma aproximação do modelo completo; a diferença média entre os dois é medida e exibida (RNF-5).

## 7. Estrutura do repositório

```
notebooks/
  00_dados_sinteticos.ipynb   regra de preço, dicionário e imperfeições
  01_exploracao.ipynb         exploração e limpeza
  02_modelagem.ipynb          referência, comparação, validação cruzada e ajuste
  03_explicabilidade.ipynb    importâncias e efeitos, com conferência da verdade
  04_incerteza_diagnostico.ipynb   intervalos, cobertura e erros por segmento
src/  tests/  reports/  docs/  main.py
```

## 8. Relatório para executivos

1. **Resumo:** quão preciso é o modelo, em linguagem simples (“o preço estimado erra em mediana X%”).
2. **Estimador interativo** com faixa provável.
3. **O que pesa no preço** (localização, área, etc.).
4. **Quanto confiar:** erro por tipo de imóvel e onde o modelo falha.
5. **Aviso de dados sintéticos** e limitações.
6. **Como refazer com dados reais.**

## 9. Riscos

| Risco | Mitigação |
|---|---|
| Parecer análise de mercado real | Aviso “dados sintéticos” no topo; premissas rotuladas; nenhum número de mercado citado como fato |
| Vazamento entre treino e teste | Divisão antes de tudo, `Pipeline`, testes automatizados |
| Modelo “perfeito” demais por regra simples | Ruído, ausentes e outliers realistas; comparação com referência |
| Estimador do navegador diferir do modelo | Diferença medida e exibida; teste automatizado |
| Relatório pesado | Só o modelo simples e tabelas agregadas no HTML |
