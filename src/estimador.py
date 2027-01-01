"""Estimador simples (log-linear) que roda no navegador, sem servidor.

Exporta intercepto, coeficientes e faixas de previsão por nível de distrito. A mesma fórmula é
implementada em JavaScript no relatório e em `prever()` aqui, e os testes conferem que coincidem.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from src.gerar_dados import DISTRITO_NIVEL

NUM = ["tipo_casa", "log_area", "quartos", "banheiros", "vagas", "idade", "reformado", "metro5", "andar"]


def _linhas(df: pd.DataFrame, idade_mediana: float) -> pd.DataFrame:
    return pd.DataFrame({
        "tipo_casa": (df["tipo"] == "casa").astype(float), "log_area": np.log(df["area_m2"]),
        "quartos": df["quartos"].astype(float), "banheiros": df["banheiros"].astype(float),
        "vagas": df["vagas"].astype(float), "idade": df["idade_anos"].fillna(idade_mediana),
        "reformado": df["reformado"].astype(float), "metro5": df["metro_km"].clip(upper=5),
        "andar": df["andar"].fillna(0.0),
    }, index=df.index)


def _matriz(df, idade_mediana, distritos_sem_ref):
    X = _linhas(df, idade_mediana)
    for d in distritos_sem_ref:
        X["d_" + d] = (df["distrito"] == d).astype(float)
    return X


def ajustar(proprio: pd.DataFrame, calibracao: pd.DataFrame, niveis=(0.8, 0.9)) -> dict:
    """Ajusta no conjunto `proprio` e calibra as faixas (por nível de distrito) em `calibracao`."""
    distritos = sorted(DISTRITO_NIVEL)
    ref, resto = distritos[0], distritos[1:]
    idade_med = float(proprio["idade_anos"].median())
    m = LinearRegression().fit(_matriz(proprio, idade_med, resto), np.log(proprio["preco"]))
    res = np.abs(np.log(calibracao["preco"]) - m.predict(_matriz(calibracao, idade_med, resto)))
    nivel_cal = calibracao["distrito"].map(DISTRITO_NIVEL)
    q = {}
    for nv in niveis:
        q[str(nv)] = {}
        for n in sorted(set(DISTRITO_NIVEL.values())):
            r = np.sort(res[nivel_cal == n].to_numpy())
            k = int(np.ceil((len(r) + 1) * nv)) - 1
            q[str(nv)][str(n)] = float(r[min(k, len(r) - 1)])
    coefs = dict(zip(_matriz(proprio.head(1), idade_med, resto).columns, map(float, m.coef_)))
    return {"intercepto": float(m.intercept_), "coef": coefs, "referencia": ref, "idade_mediana": idade_med,
            "q": q, "niveis": {d: int(n) for d, n in DISTRITO_NIVEL.items()}}


def prever(est: dict, linha: dict, nivel: float = 0.8) -> tuple[float, float, float]:
    """Mesma conta do JavaScript: retorna (preço, limite inferior, limite superior)."""
    c = est["coef"]
    idade = linha.get("idade_anos")
    idade = est["idade_mediana"] if idade is None or (isinstance(idade, float) and np.isnan(idade)) else idade
    andar = linha.get("andar")
    andar = 0.0 if andar is None or (isinstance(andar, float) and np.isnan(andar)) else andar
    z = est["intercepto"]
    z += c["tipo_casa"] * (linha["tipo"] == "casa") + c["log_area"] * np.log(linha["area_m2"])
    z += c["quartos"] * linha["quartos"] + c["banheiros"] * linha["banheiros"] + c["vagas"] * linha["vagas"]
    z += c["idade"] * idade + c["reformado"] * linha["reformado"] + c["metro5"] * min(linha["metro_km"], 5) + c["andar"] * andar
    z += c.get("d_" + linha["distrito"], 0.0)
    q = est["q"][str(nivel)][str(est["niveis"][linha["distrito"]])]
    p = float(np.exp(z))
    return p, p * float(np.exp(-q)), p * float(np.exp(q))


def prever_df(est: dict, df: pd.DataFrame, nivel: float = 0.8) -> np.ndarray:
    return np.array([prever(est, r, nivel) for r in df.to_dict("records")])
