# Tarefas: house-price-prediction

## Fase 0: preparação
- [x] **T0.1** Estrutura, `.gitignore`, `requirements.txt` (`numpy`, `pandas`, `scikit-learn`, `scipy`, `plotly`, `jupyter`, `pytest`).
- [x] **T0.2** `src/utils.py` (semente, caminhos, parâmetros, verificação de termos proibidos).

## Fase 1: dados
- [x] **T1.1** `src/gerar_dados.py` e dicionário de variáveis; teste de reprodutibilidade.
- [x] **T1.2** `00_dados_sinteticos.ipynb` e `01_exploracao.ipynb`.

## Fase 2: modelagem
- [x] **T2.1** `src/modelagem.py`: pipeline, divisão sem vazamento, métricas.
- [x] **T2.2** `02_modelagem.ipynb`: referências, comparação, validação cruzada, ajuste e teste final.

## Fase 3: explicabilidade e incerteza
- [x] **T3.1** `src/explicar.py` e `03_explicabilidade.ipynb` (com conferência da regra verdadeira).
- [x] **T3.2** Intervalos conformais e quantílicos; `04_incerteza_diagnostico.ipynb` (cobertura e erros por segmento).

## Fase 4: relatório e fechamento
- [x] **T4.1** `src/estimador.py`: modelo simples exportado e teste de proximidade com o modelo completo.
- [x] **T4.2** `src/gerar_relatorio.py` e `reports/relatorio.html` com estimador; conferir no navegador.
- [x] **T4.3** `main.py`, testes (vazamento, cobertura, estimador), README.
- [ ] **T4.4** Critérios de aceite; commit e PR (publicação via Chrome, com confirmação).

## Decisões
- Premissas de preço por região e método de intervalos aprovados como propostos; ver `decisoes.md`.
