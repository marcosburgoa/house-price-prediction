"""Critérios de aceite sobre os resultados dos notebooks e o relatório."""
import json

import pytest

from src.utils import RAIZ, REPORTS, verificar_privacidade

pytestmark = pytest.mark.skipif(not (REPORTS / "incerteza.json").exists(), reason="rode python main.py antes")


def _j(n):
    return json.loads((REPORTS / f"{n}.json").read_text(encoding="utf-8"))


def test_erro_mediano_no_teste_abaixo_de_12_por_cento():
    assert _j("modelagem")["teste"]["Gradient Boosting ajustado"]["erro_pct_mediano"] < 0.12


def test_melhor_modelo_supera_a_referencia():
    t = _j("modelagem")["teste"]
    assert t["Gradient Boosting ajustado"]["erro_pct_mediano"] < t["Referência: mediana por distrito"]["erro_pct_mediano"]


def test_cobertura_das_faixas():
    i = _j("incerteza")
    assert 0.75 <= i["cobertura_80"] <= 0.85
    assert 0.85 <= i["cobertura_90"] <= 0.95


def test_estimador_do_navegador_proximo_do_modelo_completo():
    m = _j("estimador")["metricas"]
    assert m["diferenca_mediana_modelos"] < 0.08
    assert 0.74 <= m["cobertura_80_teste"] <= 0.86


def test_relatorio_sem_termos_proibidos_e_marcado_como_sintetico():
    html = (RAIZ / "reports" / "relatorio.html").read_text(encoding="utf-8")
    verificar_privacidade(html)
    assert "Dados sintéticos" in html and "não deve ser usado para precificar imóveis reais" in html
