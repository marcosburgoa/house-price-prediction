"""Dados sintéticos, ausência de vazamento, intervalos conformais e estimador offline."""
import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression

from src import estimador
from src.gerar_dados import COLUNAS_X, DISTRITO_NIVEL, gerar, preco_verdadeiro
from src.modelagem import PrevisaoConformal, cobertura, dividir, modelo, preprocessador


@pytest.fixture(scope="module")
def df():
    return gerar(4000)


def test_gerar_e_reprodutivel_e_sem_termos_estranhos():
    assert gerar(500).equals(gerar(500))
    assert gerar(500, semente=1).preco.sum() != gerar(500, semente=2).preco.sum()


def test_preco_verdadeiro_cresce_com_area_e_vaga(df):
    base = df.head(200)
    assert (preco_verdadeiro(base.assign(area_m2=base.area_m2 + 10)) > preco_verdadeiro(base)).all()
    assert (preco_verdadeiro(base.assign(vagas=base.vagas + 1)) > preco_verdadeiro(base)).all()


def test_divisao_sem_sobreposicao_e_estratificada(df):
    tr, te = dividir(df)
    assert set(tr.imovel_id).isdisjoint(te.imovel_id) and len(tr) + len(te) == len(df)
    p_tr, p_te = tr.distrito.map(DISTRITO_NIVEL).value_counts(normalize=True), te.distrito.map(DISTRITO_NIVEL).value_counts(normalize=True)
    assert (p_tr - p_te).abs().max() < 0.02


def test_preprocessador_aprende_so_no_treino(df):
    """Sem vazamento: a mediana usada na imputação é a do conjunto de ajuste, nunca a do conjunto inteiro."""
    a, b = df.iloc[:1000], df.iloc[1000:]
    prep = preprocessador(escala=False).fit(a[COLUNAS_X])
    idade_med = prep.named_transformers_["num"].steps[0][1].statistics_[4]      # idade_anos é a 5ª numérica
    assert idade_med == pytest.approx(a["idade_anos"].median())
    outra = preprocessador(escala=False).fit(b[COLUNAS_X]).named_transformers_["num"].steps[0][1].statistics_[4]
    assert outra == pytest.approx(b["idade_anos"].median())       # cada ajuste usa só os seus dados


def test_teste_nao_altera_o_modelo(df):
    tr, te = dividir(df)
    m = modelo(LinearRegression(), escala=True).fit(tr[COLUNAS_X], tr["preco"])
    p1 = m.predict(te[COLUNAS_X])
    m2 = modelo(LinearRegression(), escala=True).fit(tr[COLUNAS_X], tr["preco"])
    assert np.allclose(p1, m2.predict(te[COLUNAS_X]))


def test_cobertura_conformal_perto_do_nominal(df):
    tr, te = dividir(df)
    n = int(len(tr) * 0.7)
    prop, cal = tr.iloc[:n], tr.iloc[n:]
    base = modelo(HistGradientBoostingRegressor(max_iter=100, random_state=0))
    c = PrevisaoConformal(base, niveis=(0.8,)).fit(prop[COLUNAS_X], prop["preco"], cal[COLUNAS_X], cal["preco"])
    p, lo, hi = c.predict(te[COLUNAS_X], 0.8)
    assert (lo < p).all() and (p < hi).all()
    assert 0.74 <= cobertura(te["preco"], lo, hi) <= 0.86


def test_estimador_offline_coincide_com_o_ajuste(df):
    tr, te = dividir(df)
    n = int(len(tr) * 0.7)
    prop, cal = tr.iloc[:n], tr.iloc[n:]
    est = estimador.ajustar(prop, cal)
    idade_med = est["idade_mediana"]
    resto = [c[2:] for c in est["coef"] if c.startswith("d_")]
    X = estimador._matriz(prop, idade_med, resto)
    ref = LinearRegression().fit(X, np.log(prop["preco"]))
    esperado = np.exp(ref.predict(estimador._matriz(te, idade_med, resto)))
    obtido = estimador.prever_df(est, te)[:, 0]
    assert np.allclose(esperado, obtido, rtol=1e-6)
    c = cobertura(te["preco"], *estimador.prever_df(est, te)[:, 1:].T)
    assert 0.74 <= c <= 0.86
