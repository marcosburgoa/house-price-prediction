"""Gera reports/relatorio.html: relatório para executivos com estimador interativo (arquivo único, offline).

Entrada: reports/data/*.json (produzidos pelos notebooks). Saída: reports/relatorio.html
"""
from __future__ import annotations

import json

from plotly.offline import get_plotlyjs

from src.utils import RAIZ, REPORTS, verificar_privacidade


def _ler(nome):
    return json.loads((REPORTS / f"{nome}.json").read_text(encoding="utf-8"))


def _pt(x, casas=0):
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _pct(x, casas=1):
    return _pt(x * 100, casas) + "%"


MODELO = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Estimativa de preço de imóveis, com faixa provável</title>
<style>
:root{--bg:#f6f7f9;--card:#fff;--texto:#1d2330;--suave:#5d6677;--linha:#e3e6ec;--azul:#0072B2;--laranja:#E69F00;--vermelho:#D55E00;--verde:#009E73}
@media (prefers-color-scheme: dark){:root{--bg:#12151c;--card:#1b202b;--texto:#e8ebf1;--suave:#a2aab9;--linha:#2b3242}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--texto);font:16px/1.55 "Segoe UI",Arial,sans-serif}
header,main,footer{max-width:1040px;margin:0 auto;padding:0 18px}
header{padding-top:26px}
h1{font-size:1.65rem;line-height:1.2;margin:.3rem 0}
h2{font-size:1.2rem;margin:2.1rem 0 .3rem}
.sub{color:var(--suave);margin:0}
.tag{display:inline-block;font-size:.78rem;padding:2px 12px;border-radius:999px;background:var(--azul);color:#fff}
.aviso{background:#fff4d6;color:#4a3800;border:1px solid #e6c65c;border-radius:10px;padding:10px 14px;margin:1rem 0;font-size:.92rem}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:1rem 0}
.kpi,.card{background:var(--card);border:1px solid var(--linha);border-radius:12px;padding:14px 16px}
.kpi span{display:block;font-size:.82rem;color:var(--suave)}
.kpi strong{display:block;font-size:1.55rem;line-height:1.2;margin-top:2px}
.kpi small{color:var(--suave)}
.est{display:grid;grid-template-columns:minmax(260px,1fr) minmax(260px,1fr);gap:16px}
.campos{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.campos label{font-size:.8rem;color:var(--suave);display:block}
.campos input,.campos select{width:100%;padding:7px 8px;border:1px solid var(--linha);border-radius:8px;background:var(--bg);color:var(--texto);font:inherit}
.campos .larga{grid-column:1/3}
.saida{text-align:center;display:flex;flex-direction:column;justify-content:center}
.saida .preco{font-size:2.3rem;font-weight:700;color:var(--azul);line-height:1.1}
.saida .faixa{font-size:1.05rem;margin:.4rem 0}
.barra{position:relative;height:14px;background:var(--linha);border-radius:7px;margin:14px 6px}
.barra i{position:absolute;top:0;height:14px;background:var(--azul);opacity:.35;border-radius:7px}
.barra b{position:absolute;top:-3px;width:4px;height:20px;background:var(--azul);border-radius:2px}
.grafico{width:100%;height:330px}
table{border-collapse:collapse;width:100%;font-size:.9rem;background:var(--card);border-radius:12px;overflow:hidden}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--linha);vertical-align:top}
th{font-size:.78rem;color:var(--suave);text-transform:uppercase;letter-spacing:.04em}
.nota{font-size:.84rem;color:var(--suave)}
.rolagem{overflow-x:auto}
ul{padding-left:1.2rem}li{margin:.3rem 0}
footer{padding-bottom:40px;color:var(--suave);font-size:.85rem}
@media (max-width:700px){.est{grid-template-columns:1fr}.grafico{height:290px}h1{font-size:1.4rem}}
</style></head>
<body>
<header>
<span class="tag">Modelo de preço de imóveis</span>
<h1>Quanto vale este imóvel? Uma estimativa com faixa provável</h1>
<p class="sub">Modelo treinado com __N__ imóveis simulados da cidade de São Paulo e avaliado em __NTESTE__ imóveis que ele nunca viu.</p>
<div class="aviso"><strong>Dados sintéticos.</strong> Os imóveis, os preços e os distritos foram gerados por código, com premissas de ordem de grandeza. Não são dados de mercado, e este modelo <strong>não deve ser usado para precificar imóveis reais</strong>. O objetivo é mostrar o método e o cuidado com a incerteza.</div>
</header>
<main>

<div class="kpis">
<div class="kpi"><span>Erro típico da estimativa</span><strong>__ERRO__</strong><small>metade dos imóveis tem erro menor que isso</small></div>
<div class="kpi"><span>Erro no pior caso comum</span><strong>__P90__</strong><small>9 em cada 10 imóveis erram menos que isso</small></div>
<div class="kpi"><span>Faixa de 80% acerta</span><strong>__COB__</strong><small>dos preços reais caem dentro da faixa (meta: 80%)</small></div>
<div class="kpi"><span>Melhora sobre a regra simples</span><strong>__MELHORA__</strong><small>menos erro que “preço médio do distrito × área”</small></div>
</div>

<h2>Experimente o estimador</h2>
<div class="est">
<div class="card"><div class="campos">
<div class="larga"><label>Distrito</label><select id="f_distrito"></select></div>
<div><label>Tipo</label><select id="f_tipo"><option value="apartamento">Apartamento</option><option value="casa">Casa</option></select></div>
<div><label>Área (m²)</label><input id="f_area" type="number" min="25" max="600" value="70"></div>
<div><label>Quartos</label><input id="f_quartos" type="number" min="1" max="6" value="2"></div>
<div><label>Banheiros</label><input id="f_banheiros" type="number" min="1" max="7" value="2"></div>
<div><label>Vagas</label><input id="f_vagas" type="number" min="0" max="6" value="1"></div>
<div><label>Idade (anos)</label><input id="f_idade" type="number" min="0" max="70" value="15"></div>
<div><label>Andar (apartamento)</label><input id="f_andar" type="number" min="1" max="25" value="8"></div>
<div><label>Distância ao metrô (km)</label><input id="f_metro" type="number" min="0.1" max="15" step="0.1" value="1"></div>
<div><label>Reformado</label><select id="f_reformado"><option value="0">Não</option><option value="1">Sim</option></select></div>
<div class="larga"><label>Confiança da faixa</label><select id="f_nivel"><option value="0.8">80% (faixa mais estreita)</option><option value="0.9">90% (faixa mais larga)</option></select></div>
</div></div>
<div class="card saida">
<span class="nota">Preço estimado</span>
<div class="preco" id="o_preco">-</div>
<div class="faixa" id="o_faixa">-</div>
<div class="barra"><i id="o_i"></i><b id="o_b"></b></div>
<p class="nota">Faixa provável: em __NIVEIS_TXT__ dos casos parecidos, o preço real fica dentro dela. Este estimador é uma versão simplificada (log-linear) do modelo completo: sua estimativa difere da dele em mediana __DIFMOD__, e o erro típico é de __ERRO_EST__. Ele erra menos que o modelo completo porque os dados simulados seguem uma regra multiplicativa que ele representa bem; com dados reais isso não deve se repetir.</p>
</div>
</div>

<h2>O que pesa no preço</h2>
<div id="g_imp" class="grafico"></div>
<p class="nota">Parcela da capacidade de acerto do modelo que vem de cada grupo de características (importância por permutação, medida nos imóveis de teste). Descreve o que o <em>modelo</em> usa, não necessariamente a causa no mercado.</p>
<div class="rolagem"><table>
<tr><th>Ao somar…</th><th>Efeito real nos dados simulados</th><th>Modelo completo</th><th>Regressão linear</th></tr>
__TAB_EFEITOS__
</table></div>
<p class="nota">Como os dados são simulados, conhecemos o efeito verdadeiro e podemos conferir a explicação do modelo. Características que andam juntas (área, quartos e banheiros) são atribuídas com menos precisão.</p>

<h2>Quanto confiar</h2>
<div id="g_mod" class="grafico"></div>
<p class="nota">Erro percentual mediano na validação cruzada (treino). O modelo final, Gradient Boosting ajustado, foi avaliado uma única vez no teste: erro mediano de __ERRO__.</p>
<div class="rolagem"><table>
<tr><th>Grupo de imóveis</th><th>Imóveis no teste</th><th>Erro típico</th><th>Faixa de 80% acerta</th></tr>
__TAB_SEG__
</table></div>
<p class="nota">__NOTA_LUXO__</p>

<h2>Limites e próximos passos</h2>
<ul>
<li><strong>Dados simulados:</strong> o erro medido vale para este mundo simulado. Com dados reais o erro será maior (há características que não medimos, como vista, estado de conservação e negociação).</li>
<li><strong>Imóveis de alto padrão:</strong> o modelo tende a subestimar; trate a estimativa como piso.</li>
<li><strong>Sem tempo:</strong> os preços são de um único momento; não há tendência nem sazonalidade.</li>
<li><strong>Para usar dados reais:</strong> substituir o gerador por uma base de vendas reais (mesmas colunas), rodar <code>python main.py</code> e rever as metas de erro e cobertura.</li>
</ul>
</main>
<footer>Projeto house-price-prediction. Dados sintéticos com semente fixa. Código, notebooks e especificações no repositório.</footer>
<script>__PLOTLY__</script>
<script>
var D = __DADOS__;
var E = D.est, C = {azul:"#0072B2", laranja:"#E69F00", vermelho:"#D55E00", verde:"#009E73", cinza:"#888"};
var L = {margin:{l:60,r:20,t:20,b:50}, paper_bgcolor:"rgba(0,0,0,0)", plot_bgcolor:"rgba(0,0,0,0)", font:{size:13}};
function lay(o){return Object.assign({}, L, o);}
function brl(x){return x>=1e6 ? "R$ " + (x/1e6).toLocaleString("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2}) + " mi" : "R$ " + Math.round(x/1000).toLocaleString("pt-BR") + " mil";}
var sel = document.getElementById("f_distrito");
var porNivel = {};
Object.keys(E.niveis).forEach(function(d){(porNivel[E.niveis[d]] = porNivel[E.niveis[d]] || []).push(d);});
Object.keys(porNivel).sort().forEach(function(n){
  var g = document.createElement("optgroup"); g.label = "Nível " + n + (n==1?" (mais barato)":(n==5?" (mais caro)":""));
  porNivel[n].sort().forEach(function(d){var o=document.createElement("option"); o.value=d; o.textContent=d; if(d==="Vila Mariana") o.selected=true; g.appendChild(o);});
  sel.appendChild(g);
});
function v(id){return document.getElementById(id).value;}
function estimar(){
  var c = E.coef, area = Math.max(25, parseFloat(v("f_area"))||70), casa = v("f_tipo")==="casa";
  var idade = v("f_idade")===""? E.idade_mediana : parseFloat(v("f_idade"));
  var andar = casa ? 0 : (parseFloat(v("f_andar"))||0), metro = Math.min(parseFloat(v("f_metro"))||1, 5);
  var z = E.intercepto + c.tipo_casa*(casa?1:0) + c.log_area*Math.log(area) + c.quartos*(parseFloat(v("f_quartos"))||0)
        + c.banheiros*(parseFloat(v("f_banheiros"))||0) + c.vagas*(parseFloat(v("f_vagas"))||0) + c.idade*idade
        + c.reformado*parseFloat(v("f_reformado")) + c.metro5*metro + c.andar*andar + (c["d_"+v("f_distrito")]||0);
  var q = E.q[v("f_nivel")][String(E.niveis[v("f_distrito")])], p = Math.exp(z);
  var lo = p*Math.exp(-q), hi = p*Math.exp(q);
  document.getElementById("o_preco").textContent = brl(p);
  document.getElementById("o_faixa").textContent = "entre " + brl(lo) + " e " + brl(hi);
  var escala = hi*1.15, i = document.getElementById("o_i"), b = document.getElementById("o_b");
  i.style.left = (lo/escala*100)+"%"; i.style.width = ((hi-lo)/escala*100)+"%"; b.style.left = (p/escala*100)+"%";
  window.__ultimo = {p:p, lo:lo, hi:hi};
}
document.querySelectorAll(".campos input,.campos select").forEach(function(e){e.addEventListener("input",estimar);e.addEventListener("change",estimar);});
estimar();

var imp = D.exp.importancia.slice().sort(function(a,b){return a.parcela-b.parcela;});
Plotly.newPlot("g_imp", [{type:"bar", orientation:"h", y:imp.map(function(r){return r.conceito;}), x:imp.map(function(r){return r.parcela*100;}),
  marker:{color:C.azul}, text:imp.map(function(r){return Math.round(r.parcela*100)+"%";}), textposition:"outside", hovertemplate:"%{x:.0f}%<extra></extra>"}],
  lay({margin:{l:190,r:40,t:10,b:45}, xaxis:{title:"% da importância", range:[0,100]}}), {displayModeBar:false, responsive:true});
var cv = D.mod.cv.slice().sort(function(a,b){return b.erro_pct_mediano-a.erro_pct_mediano;});
Plotly.newPlot("g_mod", [{type:"bar", orientation:"h", y:cv.map(function(r){return r.modelo;}), x:cv.map(function(r){return r.erro_pct_mediano*100;}),
  marker:{color:cv.map(function(r){return r.modelo==="Gradient Boosting"?C.verde:C.cinza;})}, text:cv.map(function(r){return (r.erro_pct_mediano*100).toFixed(1).replace(".",",")+"%";}), textposition:"outside", hovertemplate:"%{x:.1f}%<extra></extra>"}],
  lay({margin:{l:220,r:50,t:10,b:45}, xaxis:{title:"Erro percentual mediano (%)", rangemode:"tozero"}}), {displayModeBar:false, responsive:true});
</script>
</body></html>"""


def gerar() -> str:
    dados, mod, exp, inc, est = _ler("dados"), _ler("modelagem"), _ler("explicar"), _ler("incerteza"), _ler("estimador")
    t = mod["teste"]["Gradient Boosting ajustado"]

    linhas_ef = "".join(
        f"<tr><td>{r['efeito']}</td><td>{'+' if r['verdadeiro']>=0 else '−'}{_pt(abs(r['verdadeiro'])*100,1)}%</td>"
        f"<td>{'+' if r['gradient_boosting']>=0 else '−'}{_pt(abs(r['gradient_boosting'])*100,1)}%</td>"
        f"<td>{'+' if r['regressao_linear']>=0 else '−'}{_pt(abs(r['regressao_linear'])*100,1)}%</td></tr>" for r in exp["efeitos"])

    def seg(nome, lista, chave, fmt=lambda x: str(x)):
        return "".join(f"<tr><td>{nome} {fmt(r[chave])}</td><td>{_pt(r['imoveis'])}</td><td>{_pct(r['erro_mediano'])}</td><td>{_pct(r['cobertura'],0)}</td></tr>" for r in lista)

    s = inc["segmentos"]
    tab_seg = (seg("Distritos de nível", s["nivel"], "nivel") + seg("", s["tipo"], "tipo", lambda x: x.capitalize() + "s") +
               seg("Preço: ", s["faixa_preco"], "faixa_preco") +
               seg("", s["luxo"], "luxo", lambda x: "Alto padrão (3%)" if x == 1 else "Demais imóveis"))
    luxo = {r["luxo"]: r for r in s["luxo"]}
    nota = (f"Nos imóveis de alto padrão o erro típico sobe para {_pct(luxo[1]['erro_mediano'])} e a faixa acerta {_pct(luxo[1]['cobertura'],0)} das vezes, "
            f"contra {_pct(luxo[0]['erro_mediano'])} e {_pct(luxo[0]['cobertura'],0)} nos demais: o modelo não tem variável que capte o luxo.")

    rep = {
        "__N__": _pt(dados["n"]), "__NTESTE__": _pt(mod["n_teste"]),
        "__ERRO__": _pct(t["erro_pct_mediano"]), "__P90__": _pct(t["erro_pct_p90"]),
        "__COB__": _pct(inc["cobertura_80"], 0), "__MELHORA__": _pct(mod["melhoria_sobre_referencia"], 0),
        "__NIVEIS_TXT__": "80% (ou 90%, conforme a escolha)", "__DIFMOD__": _pct(est["metricas"]["diferenca_mediana_modelos"]),
        "__ERRO_EST__": _pct(est["metricas"]["erro_pct_mediano_simples"]),
        "__TAB_EFEITOS__": linhas_ef, "__TAB_SEG__": tab_seg, "__NOTA_LUXO__": nota,
    }
    html = MODELO
    for k, v in rep.items():
        html = html.replace(k, v)
    dados_js = {"est": est, "exp": exp, "mod": mod}
    html = html.replace("__DADOS__", json.dumps(dados_js, ensure_ascii=False, default=float)).replace("__PLOTLY__", get_plotlyjs())
    verificar_privacidade(html)
    return html


if __name__ == "__main__":
    destino = RAIZ / "reports" / "relatorio.html"
    destino.write_text(gerar(), encoding="utf-8")
    print(f"{destino} ({destino.stat().st_size/1e6:.1f} MB)")
