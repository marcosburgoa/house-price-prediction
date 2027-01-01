"""Gera imóveis SINTÉTICOS inspirados na cidade de São Paulo (semente fixa).

Os nomes de distritos são apenas rótulos. Preços por m², pesos de cada característica e proporções
são PREMISSAS de ordem de grandeza, não dados de mercado. A regra de preço é conhecida
(`preco_verdadeiro`), o que permite conferir se o modelo a recupera.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.utils import N_IMOVEIS, SEMENTE

# distrito -> nível de preço (1 = mais barato, 5 = mais caro). Rótulos; premissa.
NIVEIS = {
    1: ["Cidade Tiradentes", "Guaianases", "Itaim Paulista", "Parelheiros", "Grajaú", "Capão Redondo"],
    2: ["Brasilândia", "Jaraguá", "Sapopemba", "São Mateus", "Campo Limpo", "Itaquera"],
    3: ["Penha", "Vila Maria", "Santo Amaro", "Freguesia do Ó", "Ipiranga", "Butantã"],
    4: ["Tatuapé", "Santana", "Lapa", "Vila Mariana", "Saúde", "Mooca"],
    5: ["Pinheiros", "Itaim Bibi", "Moema", "Jardim Paulista", "Vila Olímpia", "Perdizes"],
}
DISTRITO_NIVEL = {d: n for n, ds in NIVEIS.items() for d in ds}
PRECO_M2_NIVEL = {1: 6_000, 2: 9_000, 3: 12_000, 4: 15_000, 5: 18_000}   # R$/m² a 70 m² (premissa)

# efeitos multiplicativos verdadeiros (premissas)
EFEITO_VAGA = 0.04          # +4% por vaga
EFEITO_BANHEIRO = 0.03      # +3% por banheiro além do primeiro
DECAIMENTO_IDADE = 0.008    # -0,8% ao ano de idade (aprox.)
BONUS_REFORMA = 1.06
EFEITO_ANDAR = 0.004        # +0,4% por andar
DECAIMENTO_METRO = 0.05     # -5% por km até o metrô (limitado a 5 km)
FATOR_CASA = 0.95
SIGMA_RUIDO = 0.12
PESO_TIER_CASAS = {1: 0.45, 2: 0.40, 3: 0.30, 4: 0.20, 5: 0.15}   # fração de casas por nível

COLUNAS_X = ["distrito", "tipo", "area_m2", "quartos", "banheiros", "vagas", "idade_anos", "andar",
             "condominio_rs", "metro_km", "reformado"]

DICIONARIO = {
    "distrito": "Distrito (30 rótulos, agrupados em 5 níveis de preço)",
    "tipo": "apartamento ou casa",
    "area_m2": "Área útil em m²",
    "quartos": "Número de quartos",
    "banheiros": "Número de banheiros",
    "vagas": "Vagas de garagem",
    "idade_anos": "Idade do imóvel em anos (~5% ausente)",
    "andar": "Andar (só apartamentos; ausente em casas)",
    "condominio_rs": "Condomínio mensal em R$ (só apartamentos; ausente em casas)",
    "metro_km": "Distância ao metrô em km",
    "reformado": "1 se foi reformado (só imóveis com mais de 15 anos)",
    "preco": "Preço de venda em R$ (alvo)",
}


def _multiplicadores(df: pd.DataFrame) -> np.ndarray:
    idade = df["idade_anos"].fillna(df["idade_anos"].median() if df["idade_anos"].notna().any() else 20)
    andar = df["andar"].fillna(0)
    m = (1 + EFEITO_VAGA * df["vagas"]) * (1 + EFEITO_BANHEIRO * (df["banheiros"] - 1).clip(lower=0))
    m = m * np.exp(-DECAIMENTO_IDADE * idade) * np.where(df["reformado"] == 1, BONUS_REFORMA, 1.0)
    m = m * (1 + EFEITO_ANDAR * andar) * np.exp(-DECAIMENTO_METRO * df["metro_km"].clip(upper=5))
    return np.asarray(m * np.where(df["tipo"] == "casa", FATOR_CASA, 1.0), dtype=float)


def preco_verdadeiro(df: pd.DataFrame, idade_fixa: float | None = None) -> np.ndarray:
    """Preço esperado pela regra verdadeira (sem ruído nem luxo). Usa `fator_distrito` se a coluna existir."""
    base = df["distrito"].map(DISTRITO_NIVEL).map(PRECO_M2_NIVEL).to_numpy(dtype=float)
    base = base * (df["fator_distrito"].to_numpy() if "fator_distrito" in df else 1.0)
    d = df if idade_fixa is None else df.assign(idade_anos=idade_fixa)
    return base * df["area_m2"].to_numpy() ** 0.9 * 70 ** 0.1 * _multiplicadores(d)


def gerar(n: int = N_IMOVEIS, semente: int = SEMENTE) -> pd.DataFrame:
    rng = np.random.default_rng(semente)
    distritos = list(DISTRITO_NIVEL)
    # mais imóveis nos níveis intermediários
    peso_nivel = np.array([0.18, 0.24, 0.24, 0.20, 0.14])
    pesos = np.array([peso_nivel[DISTRITO_NIVEL[d] - 1] / 6 for d in distritos])
    distrito = rng.choice(distritos, size=n, p=pesos / pesos.sum())
    nivel = np.array([DISTRITO_NIVEL[d] for d in distrito])
    fator_dist = dict(zip(distritos, np.exp(rng.normal(0, 0.08, len(distritos)))))

    casa = rng.random(n) < np.array([PESO_TIER_CASAS[k] for k in nivel])
    tipo = np.where(casa, "casa", "apartamento")
    area = np.clip(rng.lognormal(np.where(casa, np.log(140), np.log(70)), np.where(casa, 0.35, 0.40)), 25, 600)
    quartos = np.clip(np.rint(area / 38 + rng.normal(0, 0.6, n)), 1, 6).astype(int)
    banheiros = np.clip(np.rint(quartos * 0.7 + rng.normal(0.4, 0.6, n)), 1, 7).astype(int)
    vagas = np.clip(rng.poisson(np.where(casa, 1.8, 0.7 + 0.3 * nivel)), 0, 6).astype(int)
    idade = np.clip(rng.gamma(2.0, 10.0, n), 0, 70).round(0)
    andar = np.where(casa, np.nan, np.clip(rng.integers(1, 26, n), 1, 25).astype(float))
    cond = np.where(casa, np.nan, area * (5 + 1.5 * nivel) * rng.lognormal(0, 0.15, n)).round(0)
    metro = np.clip(rng.lognormal(np.log(1.2), 0.8, n), 0.1, 15).round(2)
    reformado = ((idade > 15) & (rng.random(n) < 0.25)).astype(int)

    df = pd.DataFrame({"distrito": distrito, "tipo": tipo, "area_m2": area.round(1), "quartos": quartos,
                       "banheiros": banheiros, "vagas": vagas, "idade_anos": idade, "andar": andar,
                       "condominio_rs": cond, "metro_km": metro, "reformado": reformado})
    df["fator_distrito"] = df["distrito"].map(fator_dist)
    esperado = preco_verdadeiro(df)
    ruido = np.exp(rng.normal(-SIGMA_RUIDO**2 / 2, SIGMA_RUIDO, n))
    luxo = np.where(rng.random(n) < 0.03, np.exp(rng.normal(0.45, 0.2, n)), 1.0)   # 3% de imóveis de luxo
    df["preco"] = (esperado * ruido * luxo).round(-3)
    df["luxo"] = (luxo > 1).astype(int)   # só para diagnóstico; NÃO é usado como variável do modelo
    df = df.drop(columns=[])
    # imperfeição: ~5% de idade ausente
    df.loc[rng.random(n) < 0.05, "idade_anos"] = np.nan
    df.insert(0, "imovel_id", [f"I{i:05d}" for i in range(1, n + 1)])
    return df
