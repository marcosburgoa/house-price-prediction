"""Explicabilidade: importância por permutação (agrupada por conceito) e efeitos contrafactuais."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.gerar_dados import preco_verdadeiro

CONCEITOS = {
    "Localização": ["distrito", "metro_km"],
    "Tamanho": ["area_m2", "quartos"],
    "Conforto": ["banheiros", "vagas", "andar", "condominio_rs"],
    "Estado do imóvel": ["idade_anos", "reformado"],
    "Tipo (casa ou apartamento)": ["tipo"],
}


def importancia_permutacao(modelo, X: pd.DataFrame, y, repeticoes: int = 5, semente: int = 42) -> pd.DataFrame:
    """Perda de acerto (aumento do erro percentual mediano em log) ao embaralhar cada grupo de variáveis."""
    rng = np.random.default_rng(semente)
    y = np.asarray(y, float)

    def erro(Xp):
        return float(np.median(np.abs(np.log(modelo.predict(Xp)) - np.log(y))))

    base = erro(X)
    linhas = []
    for nome, cols in CONCEITOS.items():
        perdas = []
        for _ in range(repeticoes):
            Xp = X.copy()
            idx = rng.permutation(len(X))
            Xp[cols] = X[cols].to_numpy()[idx]      # embaralha o grupo junto, preservando suas relações internas
            perdas.append(erro(Xp) - base)
        linhas.append({"conceito": nome, "perda_media": float(np.mean(perdas)), "perda_dp": float(np.std(perdas))})
    out = pd.DataFrame(linhas)
    out["parcela"] = out["perda_media"].clip(lower=0) / out["perda_media"].clip(lower=0).sum()
    return out.sort_values("perda_media", ascending=False).reset_index(drop=True)


def efeito_relativo(modelo, X: pd.DataFrame, coluna: str, delta: float, verdadeiro: bool = False, fator_distrito=None) -> float:
    """Variação relativa média do preço ao somar `delta` em `coluna` (com o restante fixo)."""
    X2 = X.copy()
    X2[coluna] = X2[coluna] + delta
    if verdadeiro:
        a, b = X.assign(fator_distrito=fator_distrito), X2.assign(fator_distrito=fator_distrito)
        return float(np.mean(preco_verdadeiro(b) / preco_verdadeiro(a) - 1))
    return float(np.mean(modelo.predict(X2) / modelo.predict(X) - 1))


def dependencia_parcial(modelo, X: pd.DataFrame, coluna: str, grade) -> pd.DataFrame:
    linhas = []
    for v in grade:
        X2 = X.copy()
        X2[coluna] = v
        linhas.append({coluna: v, "preco_medio": float(np.mean(modelo.predict(X2)))})
    return pd.DataFrame(linhas)
