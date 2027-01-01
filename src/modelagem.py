"""Pipeline, modelos, métricas e intervalos de previsão."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.gerar_dados import COLUNAS_X, DISTRITO_NIVEL
from src.utils import SEMENTE

NUMERICAS = ["area_m2", "quartos", "banheiros", "vagas", "idade_anos", "andar", "condominio_rs", "metro_km", "reformado"]
CATEGORICAS = ["distrito", "tipo"]


# ---------- divisão ----------
def dividir(df: pd.DataFrame, semente: int = SEMENTE):
    """80% treino e 20% teste, estratificado pelo nível do distrito. O teste só é aberto no fim."""
    nivel = df["distrito"].map(DISTRITO_NIVEL)
    return train_test_split(df, test_size=0.2, random_state=semente, stratify=nivel)


# ---------- pré-processamento (tudo aprendido só no treino, dentro do Pipeline) ----------
def preprocessador(escala: bool) -> ColumnTransformer:
    num = [SimpleImputer(strategy="median", add_indicator=True)]
    if escala:
        num.append(StandardScaler())
    return ColumnTransformer([
        ("num", make_pipeline(*num), NUMERICAS),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAS),
    ])


def modelo(regressor, escala: bool = False, log_alvo: bool = True) -> Pipeline:
    reg = TransformedTargetRegressor(regressor=regressor, func=np.log, inverse_func=np.exp) if log_alvo else regressor
    return Pipeline([("prep", preprocessador(escala)), ("reg", reg)])


class BaselineMedianaPorDistrito(BaseEstimator, RegressorMixin):
    """Referência: mediana de preço por m² do distrito (treino) × área. Sem outras características."""

    def fit(self, X, y):
        ppm2 = y / X["area_m2"]
        self.medianas_ = ppm2.groupby(X["distrito"]).median()
        self.global_ = float(ppm2.median())
        return self

    def predict(self, X):
        return (X["distrito"].map(self.medianas_).fillna(self.global_) * X["area_m2"]).to_numpy()


def candidatos(semente: int = SEMENTE) -> dict:
    return {
        "Referência: mediana por distrito": BaselineMedianaPorDistrito(),
        "Regressão linear": modelo(LinearRegression(), escala=True),
        "Ridge": modelo(Ridge(alpha=1.0), escala=True),
        "Lasso": modelo(Lasso(alpha=0.0005, max_iter=20000), escala=True),
        "Random Forest": modelo(RandomForestRegressor(n_estimators=200, min_samples_leaf=3, n_jobs=1, random_state=semente)),
        "Gradient Boosting": modelo(HistGradientBoostingRegressor(random_state=semente)),
    }


# ---------- métricas ----------
def metricas(y, pred) -> dict:
    y, pred = np.asarray(y, float), np.asarray(pred, float)
    erro_pct = np.abs(pred - y) / y
    ss_res, ss_tot = np.sum((y - pred) ** 2), np.sum((y - y.mean()) ** 2)
    return {"erro_pct_mediano": float(np.median(erro_pct)), "erro_pct_p90": float(np.quantile(erro_pct, 0.9)),
            "erro_abs_mediano": float(np.median(np.abs(pred - y))), "r2": float(1 - ss_res / ss_tot),
            "vies_pct_mediano": float(np.median((pred - y) / y))}


# ---------- intervalos de previsão (conformal por divisão, em escala log) ----------
class PrevisaoConformal:
    """Faixa multiplicativa: [ŷ / k, ŷ · k], com k = exp(quantil dos |log y − log ŷ| na calibração).

    A calibração usa imóveis que o modelo NÃO viu no ajuste. `por_faixa=True` calibra separadamente por
    terços do preço previsto (Mondrian), para que a faixa se adapte a imóveis baratos e caros.
    """

    def __init__(self, modelo_base, niveis=(0.8, 0.9), por_faixa: bool = False):
        self.modelo_base, self.niveis, self.por_faixa = modelo_base, niveis, por_faixa

    def fit(self, X_prop, y_prop, X_cal, y_cal):
        self.modelo_ = clone(self.modelo_base).fit(X_prop, y_prop)
        pred = self.modelo_.predict(X_cal)
        r = np.abs(np.log(np.asarray(y_cal, float)) - np.log(pred))
        self.cortes_ = np.quantile(pred, [1 / 3, 2 / 3]) if self.por_faixa else np.array([])
        faixa = np.searchsorted(self.cortes_, pred) if self.por_faixa else np.zeros(len(pred), int)
        self.q_ = {}
        for nv in self.niveis:
            self.q_[nv] = []
            for f in range(len(self.cortes_) + 1):
                rr = np.sort(r[faixa == f])
                k = int(np.ceil((len(rr) + 1) * nv)) - 1            # correção de amostra finita
                self.q_[nv].append(float(rr[min(k, len(rr) - 1)]))
        return self

    def predict(self, X, nivel: float = 0.8):
        pred = self.modelo_.predict(X)
        faixa = np.searchsorted(self.cortes_, pred) if self.por_faixa else np.zeros(len(pred), int)
        q = np.array(self.q_[nivel])[faixa]
        return pred, pred * np.exp(-q), pred * np.exp(q)


def cobertura(y, inf, sup) -> float:
    y = np.asarray(y, float)
    return float(np.mean((y >= inf) & (y <= sup)))
