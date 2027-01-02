# house-price-prediction

Modelo de regressão que estima o preço de imóveis a partir das suas características, **com uma faixa provável de preço** (não só um número) e com a explicação do que pesa no valor.

> **Dados sintéticos.** Os 12.000 imóveis são **gerados por código**, com semente fixa, simulando a cidade de São Paulo. Os nomes de distritos são rótulos; preços por m², pesos de cada característica e proporções são **premissas de ordem de grandeza**, não dados de mercado. O modelo **não deve ser usado para precificar imóveis reais**. Como a regra de preço é conhecida, dá para conferir se o modelo a recupera e se as faixas têm a cobertura prometida.

## Por onde começar

1. Leia [`docs/RESUMO.md`](docs/RESUMO.md): meia página com a pergunta, o método e o resultado.
2. Abra `reports/relatorio.html` (tem um estimador interativo) no navegador (não abra no editor de texto).
3. Leia `notebooks/` na ordem 00, 01, 02, 03, 04. Eles são o caminho de aprendizado: mostram o raciocínio passo a passo.
4. Ficou em dúvida com um termo? Procure em [`docs/GLOSSARIO.md`](docs/GLOSSARIO.md).
5. Só depois, se quiser ver como foi feito por dentro, abra `src/` e `main.py`.

## O que o projeto mostra

1. **Dados:** gerador com regra de preço documentada, ausentes, ruído e imóveis de alto padrão (`notebooks/00`, `01`).
2. **Modelagem sem vazamento:** teste separado antes de tudo, pré-processamento dentro do pipeline, comparação por validação cruzada, ajuste de hiperparâmetros e avaliação única no teste (`notebooks/02`).
3. **Explicabilidade:** importância por grupo de características e efeito de cada uma no preço, **conferidos com o efeito verdadeiro** (`notebooks/03`).
4. **Incerteza:** previsão conformal com cobertura verificada, comparada à regressão quantílica, e diagnóstico de erro por segmento (`notebooks/04`).
5. **Relatório para executivos** com **estimador interativo**: [`reports/relatorio.html`](reports/relatorio.html), arquivo único e offline.

## Resultados (teste, 2.400 imóveis nunca vistos)

| Modelo | Erro percentual mediano | Erro em 9 de cada 10 imóveis |
|---|---|---|
| Referência: mediana por distrito × área | 12,6% | 33,8% |
| Regressão linear | 11,0% | 29,0% |
| **Gradient Boosting ajustado** | **9,5%** | **24,4%** |

Como ler: o erro percentual mediano é o erro típico, e quanto menor, melhor. "Erro em 9 de cada 10 imóveis" é o limite que 90% das previsões não ultrapassam. Termos explicados em [`docs/GLOSSARIO.md`](docs/GLOSSARIO.md).

- O modelo final reduz em **25%** o erro da referência. Como o ruído simulado no preço é de 12%, o erro típico de 9,5% está perto do piso possível.
- **Faixa de 80%:** contém o preço real em **82,9%** dos imóveis (faixa de 90%: 91,4%). A regressão quantílica, testada para comparação, cobre só 74%.
- **O que pesa:** localização (42%) e tamanho (41%) respondem por cerca de 83% da importância; conforto, 11%; estado do imóvel, 6%.
- **Onde erra mais:** imóveis de alto padrão (3% dos dados): erro mediano de 37%, subestimados em 36%, e a faixa cobre só 22% deles. O erro é parecido entre níveis de distrito (9% a 10%) e entre casas e apartamentos.
- **Achado honesto:** o estimador simples do navegador (log-linear, com `log(área)`) errou **menos** (8,3%) que o Gradient Boosting. Isso vem da regra simulada ser multiplicativa; não é evidência de que um modelo linear vença com dados reais.

## Como reproduzir

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py        # executa os 5 notebooks (leva alguns minutos) e gera reports/relatorio.html
python -m pytest      # dados, ausência de vazamento, cobertura das faixas, estimador e critérios de aceite
```

Tudo usa semente fixa (`src/utils.py`), então o resultado é o mesmo a cada execução. Dados e modelo treinado ficam em `data/` (ignorado pelo Git) e são recriados por `main.py`.

## Estrutura

```
notebooks/  00 dados sintéticos · 01 exploração · 02 modelagem · 03 explicabilidade · 04 incerteza e diagnóstico
src/        gerar_dados.py · modelagem.py · explicar.py · estimador.py · gerar_relatorio.py · utils.py
tests/      testes automatizados
reports/    relatorio.html e data/*.json (números que alimentam o relatório)
docs/specs/ requisitos, design, tarefas e decisões
main.py
```

## Desenvolvimento orientado a especificação

Requisitos, design e tarefas em `docs/specs/` foram escritos e aprovados antes do código; as decisões tomadas durante a execução estão em `docs/specs/decisoes.md`.

## Para fixar

- Cinco lições do projeto: [`docs/APRENDIZADOS.md`](docs/APRENDIZADOS.md).
- Testes para ler como exemplo (os nomes são frases): `tests/test_modelagem.py::test_preprocessador_aprende_so_no_treino` e `tests/test_modelagem.py::test_teste_nao_altera_o_modelo`.

## Privacidade

- A base bruta nunca entra no repositório; os dados são gerados por código ou ficam fora do Git.
- Regra de rotina nos cinco projetos: dados brutos e arquivos tratados nunca vão para o Git (o `.gitignore` é o mesmo em todos), e só tabelas agregadas, sem grupos pequenos, são publicadas.

## Limitações

- Dados simulados: o erro medido vale para este mundo simulado. Com dados reais haverá fatores não medidos (vista, conservação, negociação) e o erro será maior.
- Modelo sem tempo: preços de um único momento, sem tendência nem sazonalidade.
- Subestima imóveis de alto padrão; a estimativa para eles é um piso.
- Sem localização geográfica refinada, deep learning ou implantação em produção (ficam como evolução).
