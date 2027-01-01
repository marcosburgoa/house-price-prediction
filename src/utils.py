"""Utilitários: caminhos, semente e verificação de termos proibidos."""
from __future__ import annotations

import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DATA = RAIZ / "data"
REPORTS = RAIZ / "reports" / "data"
SEMENTE = 42
N_IMOVEIS = 12_000

PALETA = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#F0E442", "#555555"]


def verificar_privacidade(texto) -> None:
    """Falha se o texto contiver algum termo de TERMOS_PROIBIDOS (separados por vírgula)."""
    termos = [t.strip().lower() for t in os.environ.get("TERMOS_PROIBIDOS", "").split(",") if t.strip()]
    t = str(texto).lower()
    for termo in termos:
        if termo in t:
            raise AssertionError("Termo proibido encontrado no conteúdo (ver TERMOS_PROIBIDOS).")
