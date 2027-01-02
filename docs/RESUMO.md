# Resumo: house-price-prediction

**Pergunta.** Dá para estimar o preço de um imóvel pelas suas características, com uma faixa provável e não só um número?

**Dados.** 12 mil imóveis sintéticos, simulando São Paulo, gerados por uma regra de preço conhecida. Não servem para precificar imóveis reais.

**Método, em três linhas.**
1. Separar o teste antes de tudo e comparar modelos simples (mediana por distrito, regressão linear) com Gradient Boosting.
2. Explicar o que pesa no preço e conferir contra a regra verdadeira.
3. Medir a incerteza com faixas conformais e diagnosticar onde o modelo erra mais.

**Resultado.**
- Erro mediano de 9,5%, contra 12,6% da referência (25% menos erro).
- A faixa de 80% acerta o preço real em 82,9% dos imóveis.
- Localização e tamanho explicam cerca de 83% do que pesa.
- Imóveis de alto padrão são subestimados em 36%.

**Limites.** O erro vale para o mundo simulado; com dados reais será maior.

**O que você aprende aqui.** Pipeline sem vazamento, validação cruzada e por que uma faixa de preço é mais honesta que um número.

**Leia primeiro:** `reports/relatorio.html` (tem um estimador interativo), depois os notebooks 00 a 04.
