"""Build dashboard/dashboard.html (Plotly, self-contained), dashboard/tableau_extract.csv and images/*.png.

Reads data/clean/customers_clean.csv and outputs/*.csv produced by scripts 02, 03 and the notebook.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def add_mobile(html):
    """Insert the shared mobile CSS/JS (scripts/mobile_snippet.html) before the closing </body>."""
    snip = (Path(__file__).resolve().parent / "mobile_snippet.html").read_text(encoding="utf-8")
    i = html.rfind("</body>")
    return html[:i] + snip + html[i:]

ROOT = Path(__file__).resolve().parents[1]
OUT, DASH, IMG = ROOT / "outputs", ROOT / "dashboard", ROOT / "images"
DASH.mkdir(exist_ok=True); IMG.mkdir(exist_ok=True)
COST, REV = 3, 11
BLUE, ORANGE, AQUA, YELLOW, GREY, INK, SUB = "#257de0", "#f47230", "#00b894", "#f2a600", "#c2c2c2", "#191919", "#666666"
FONT = dict(family="Inter, Segoe UI, Arial, sans-serif", color=INK, size=12)

acc = pd.read_csv(OUT / "01_campaign_acceptance.csv")
roi = pd.read_csv(OUT / "02_campaign_roi.csv")
tar = pd.read_csv(OUT / "07_targeted_roi.csv")
rfm_prof = pd.read_csv(OUT / "04_segment_profile.csv")
kprof = pd.read_csv(OUT / "kmeans_profile.csv")
kch = pd.read_csv(OUT / "kmeans_channel_mix.csv")
lift = pd.read_csv(OUT / "lift_oof.csv")
scen = pd.read_csv(OUT / "targeting_scenarios.csv").set_index("scenario")
ms = json.load(open(OUT / "model_summary.json"))
st = json.load(open(OUT / "stats_tests.json"))

# ---------- Tableau extract ----------
c = pd.read_csv(ROOT / "data" / "clean" / "customers_clean.csv")
seg = pd.read_csv(OUT / "customers_segmented.csv")
t = c.merge(seg, on="ID", how="left")
camp = ["AcceptedCmp1", "AcceptedCmp2", "AcceptedCmp3", "AcceptedCmp4", "AcceptedCmp5", "Response"]
t["Campaigns_Accepted"] = t[camp].sum(axis=1)
t["Accepted_Any"] = (t.Campaigns_Accepted > 0).astype(int)
t["Age_Band"] = pd.cut(t.Age, [0, 34, 44, 54, 64, 120], labels=["<35", "35-44", "45-54", "55-64", "65+"]).astype(str)
t["Income_Band"] = pd.cut(t.Income, [0, 35000, 50000, 70000, 1e9], labels=["<35k", "35-50k", "50-70k", "70k+"]).astype(str)
for ch, col in [("Web", "NumWebPurchases"), ("Catalog", "NumCatalogPurchases"), ("Store", "NumStorePurchases")]:
    t[f"{ch}_Share"] = np.where(t.TotalPurchases > 0, t[col] / t.TotalPurchases, np.nan).round(4)
t["Primary_Channel"] = t[["NumWebPurchases", "NumCatalogPurchases", "NumStorePurchases"]].idxmax(axis=1).str.replace("Num", "").str.replace("Purchases", "")
t.loc[t.TotalPurchases == 0, "Primary_Channel"] = "None"
t["Cost_Per_Contact"] = t.Z_CostContact
t["Revenue_Last_Campaign"] = t.Response * t.Z_Revenue
t["Net_Last_Campaign"] = t.Revenue_Last_Campaign - t.Cost_Per_Contact
t["Target_Flag"] = np.where(t.score_decile <= 2, "Contact (top 2 deciles)", "Do not contact")
t = t.rename(columns={"cluster_name": "KMeans_Segment", "rfm_segment": "RFM_Segment"})
t.to_csv(DASH / "tableau_extract.csv", index=False)
print("tableau_extract.csv", t.shape)

# ---------- charts ----------
def style(fig, h=340, title=None):
    fig.update_layout(template="simple_white", font=FONT, height=h, margin=dict(l=50, r=20, t=50, b=45),
                      title=dict(text=title, x=0, font=dict(size=14)), paper_bgcolor="white", plot_bgcolor="white",
                      legend=dict(orientation="h", y=-0.2, x=0, font=dict(color=SUB)))
    fig.update_yaxes(gridcolor="#e7e7e7", zerolinecolor="#c2c2c2"); fig.update_xaxes(linecolor="#c2c2c2")
    return fig

lab = ["Cmp1", "Cmp2", "Cmp3", "Cmp4", "Cmp5", "Last"]
f1 = go.Figure(go.Bar(x=lab, y=acc.acceptance_rate_pct, marker_color=BLUE, text=acc.acceptance_rate_pct.round(1).astype(str) + "%",
                      textposition="outside", cliponaxis=False, hovertemplate="%{x}: %{y:.2f}% (%{customdata} accepted)<extra></extra>",
                      customdata=acc.acceptances.astype(int), showlegend=False))
f1.add_shape(type="line", xref="paper", x0=0, x1=1, yref="y", y0=COST/REV*100, y1=COST/REV*100, line=dict(dash="dash", color=SUB, width=1.5))
f1.add_annotation(xref="paper", x=0.01, yref="y", y=COST/REV*100+1.2, text="break-even 27.3%", showarrow=False, font=dict(color=SUB))
f1.update_yaxes(title="Acceptance rate (%)", range=[0, 32]); style(f1, title="Only the last campaign passed 10% acceptance")

champ = tar[tar.rfm_segment == "Champions"].sort_values("campaign_no")
f2 = go.Figure()
f2.add_bar(x=lab, y=roi.roi_pct, name="Contact all customers", marker_color=BLUE, hovertemplate="%{x}: %{y:.1f}%<extra>All customers</extra>")
f2.add_bar(x=lab, y=champ.roi_pct, name="Champions only", marker_color=ORANGE, hovertemplate="%{x}: %{y:.1f}%<extra>Champions only</extra>")
f2.add_annotation(x="Last", y=3, text="+0.1%", showarrow=False, xshift=22, font=dict(color=ORANGE))
f2.update_layout(barmode="group", bargap=0.35); f2.update_yaxes(title="ROI (%)", range=[-105, 10])
style(f2, title="Every blanket campaign lost money; Champions broke even only on the last")

kp = kprof.sort_values("response_rate_pct")
f3 = go.Figure(go.Bar(y=kp.cluster_name, x=kp.response_rate_pct, orientation="h", marker_color=BLUE,
                      text=kp.response_rate_pct.round(1).astype(str) + "%", textposition="outside", cliponaxis=False, showlegend=False,
                      customdata=np.c_[kp.customers, kp.spend.round(0), kp.income.round(0)],
                      hovertemplate="%{y}<br>Response %{x:.1f}%<br>%{customdata[0]} customers<br>avg spend %{customdata[1]}<br>avg income %{customdata[2]}<extra></extra>"))
f3.add_shape(type="line", yref="paper", y0=0, y1=1, xref="x", x0=COST/REV*100, x1=COST/REV*100, line=dict(dash="dash", color=SUB, width=1.5))
f3.add_annotation(yref="paper", y=1.02, xref="x", x=COST/REV*100, text="break-even 27.3%", showarrow=False, font=dict(color=SUB))
f3.update_xaxes(title="Last-campaign response rate (%)", range=[0, 36]); style(f3, title="Affluent Big Spenders respond at 30%, Budget Families at 8%")

rf = rfm_prof.sort_values("response_rate_pct")
f4 = go.Figure(go.Bar(y=rf.rfm_segment, x=rf.response_rate_pct, orientation="h", marker_color=AQUA,
                      text=rf.response_rate_pct.round(1).astype(str) + "%", textposition="outside", cliponaxis=False, showlegend=False,
                      customdata=rf.customers, hovertemplate="%{y}<br>Response %{x:.1f}%<br>%{customdata} customers<extra></extra>"))
f4.update_xaxes(title="Last-campaign response rate (%)", range=[0, 33]); style(f4, title="RFM view: Champions respond at 27%")

kc = kch.set_index("cluster_name").loc[kp.cluster_name[::-1]]
f5 = go.Figure()
for name, col, color in [("Store", "store_share_pct", AQUA), ("Web", "web_share_pct", BLUE), ("Catalog", "catalog_share_pct", YELLOW)]:
    f5.add_bar(y=kc.index, x=kc[col], name=name, orientation="h", marker_color=color, marker_line=dict(color="white", width=2),
               text=kc[col].round(0).astype(int).astype(str) + "%", textposition="inside", insidetextfont=dict(color="#0b0b0b" if name == "Catalog" else "white"),
               hovertemplate="%{y}<br>" + name + " %{x:.1f}% of purchases<extra></extra>")
f5.update_layout(barmode="stack"); f5.update_xaxes(title="Share of purchases (%)", range=[0, 100])
f5.update_yaxes(autorange="reversed"); style(f5, title="Catalog is a big-spender channel; budget families buy in store")

f6 = make_subplots(specs=[[{"secondary_y": False}]])
f6.add_bar(x=lift.decile, y=lift.response_rate_pct, marker_color=BLUE, name="Response rate (%)",
           hovertemplate="Decile %{x}: %{y:.1f}% response<extra></extra>")
f6.add_shape(type="line", xref="paper", x0=0, x1=1, yref="y", y0=COST/REV*100, y1=COST/REV*100, line=dict(dash="dash", color=SUB, width=1.5))
f6.add_annotation(xref="paper", x=0.99, xanchor="right", yref="y", y=COST/REV*100+3, text="break-even 27.3%", showarrow=False, font=dict(color=SUB))
f6.update_xaxes(title="Score decile (1 = most likely to respond)", dtick=1); f6.update_yaxes(title="Response rate (%)")
style(f6, title=f"Top decile responds at {lift.response_rate_pct.iloc[0]:.0f}% (AUC {ms['auc_holdout']:.2f} on holdout)")

f7 = go.Figure(go.Scatter(x=lift.decile, y=lift.cum_roi_pct, mode="lines+markers", line=dict(color=AQUA, width=2), marker=dict(size=8, line=dict(color="white", width=2)),
                          hovertemplate="Contact top %{x} decile(s): ROI %{y:.0f}%<extra></extra>", showlegend=False))
f7.add_shape(type="line", xref="paper", x0=0, x1=1, yref="y", y0=0, y1=0, line=dict(color=SUB, width=1)); f7.update_xaxes(title="Deciles contacted (top n)", dtick=1); f7.update_yaxes(title="ROI (%)")
style(f7, title="ROI peaks when only the top decile is contacted")

# ---------- HTML ----------
def kpi(label, value, note):
    return f'<div class="kpi"><div class="kl">{label}</div><div class="kv">{value}</div><div class="kn">{note}</div></div>'
t2 = scen.loc["Top 2 deciles by model score"]; ev = scen.loc["Contact everyone"]
kpis = "".join([
    kpi("Customers (clean)", f"{len(c):,}", "4 rows dropped, 24 incomes imputed"),
    kpi("Last campaign response", f"{acc.acceptance_rate_pct.iloc[-1]:.1f}%", f"{int(acc.acceptances.iloc[-1])} of {len(c):,} accepted"),
    kpi("ROI, contact everyone", f"{roi.roi_pct.iloc[-1]:.0f}%", "last campaign, dataset convention"),
    kpi("Break-even response", f"{COST / REV * 100:.1f}%", "cost 3 / revenue 11 per acceptance"),
    kpi("ROI, top 2 deciles", f"+{t2.roi_pct:.0f}%", f"{t2.response_rate_pct:.0f}% response, {int(t2.contacted)} customers"),
    kpi("Model AUC (holdout)", f"{ms['auc_holdout']:.2f}", f"n = {ms['holdout_n']}, logistic regression"),
])
rows = "".join(f"<tr><td>{r.cluster_name}</td><td>{int(r.customers)} ({r.pct_of_customers:.0f}%)</td><td>{r.income:,.0f}</td><td>{r.spend:,.0f}</td><td>{r.purchases:.1f}</td><td>{r.children:.1f}</td><td>{r.deals:.1f}</td><td>{r.response_rate_pct:.1f}%</td></tr>" for r in kprof.itertuples())
table = f'<table><thead><tr><th>Segment</th><th>Customers</th><th>Avg income</th><th>Avg spend</th><th>Purchases</th><th>Children</th><th>Deal purchases</th><th>Response</th></tr></thead><tbody>{rows}</tbody></table>'
figs = [f1, f2, f3, f4, f5, f6, f7]
div = [f.to_html(full_html=False, include_plotlyjs=("inline" if i == 0 else False), config={"displayModeBar": False, "responsive": True, "scrollZoom": False}) for i, f in enumerate(figs)]
z = st["ztest_cluster_name"]; cs = st["chi2_cluster_name"]
html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Marketing Campaign ROI and Segmentation</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{{margin:0;background:#f9f9f9;color:#191919;font-family:Inter,'Segoe UI',Arial,sans-serif}}
header{{padding:22px 32px 8px}} h1{{margin:0;font-size:22px}} .sub{{color:#666;font-size:13px;margin-top:4px;max-width:900px}}
.kpis{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;padding:12px 32px}}
.kpi{{background:#fff;border:1px solid #e7e7e7;border-radius:8px;padding:12px 14px}} .kl{{font-size:12px;color:#666}} .kv{{font-size:26px;font-weight:600;margin:2px 0}} .kn{{font-size:11px;color:#666}}
.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;padding:0 32px 12px}} .card{{background:#fff;border:1px solid #e7e7e7;border-radius:8px;padding:8px 10px}}
.wide{{grid-column:1/-1}} table{{border-collapse:collapse;width:100%;font-size:13px}} th,td{{text-align:right;padding:6px 8px;border-bottom:1px solid #e7e7e7}} th:first-child,td:first-child{{text-align:left}} th{{color:#666;font-weight:500}}
.note{{padding:6px 32px 28px;color:#666;font-size:12px;max-width:1000px;line-height:1.5}} h3{{font-size:14px;margin:8px 4px}}
@media(max-width:900px){{.kpis{{grid-template-columns:repeat(2,1fr)}}.grid{{grid-template-columns:1fr}}}}
</style></head><body>
<header><h1>Marketing campaign ROI and customer segmentation</h1>
<div class="sub">Personal portfolio project using public data (Kaggle, Customer Personality Analysis, 2,240 customers, 6 campaigns). ROI uses the dataset's own constants: cost 3 per contact, revenue 11 per acceptance. These are not real business figures.</div></header>
<div class="kpis">{kpis}</div>
<div class="grid">
<div class="card">{div[0]}</div><div class="card">{div[1]}</div>
<div class="card">{div[2]}</div><div class="card">{div[3]}</div>
<div class="card wide"><h3>Segment profiles (K-means, k = 4)</h3>{table}</div>
<div class="card">{div[4]}</div><div class="card">{div[5]}</div>
<div class="card wide">{div[6]}</div>
</div>
<div class="note">Association, not an A/B test: chi-square of last-campaign response vs K-means segment gives chi2 = {cs['chi2']:.0f}, p = {cs['p_value']:.1e}, Cramer's V = {cs['cramers_v']:.2f}. Top segment vs rest: {z['rate_top_pct']:.1f}% vs {z['rate_rest_pct']:.1f}%, difference {z['diff_pp']:.1f} pp (95% CI {z['diff_ci95_low_pp']:.1f} to {z['diff_ci95_high_pp']:.1f}). Decile scores are 5-fold cross-validated. Spend and purchase features may include purchases triggered by the last campaign, so treat the projected ROI as an upper bound. Data licence: CC0 as listed on Kaggle (verify).</div>
</body></html>"""
(DASH / "dashboard.html").write_text(add_mobile(html))
print("dashboard.html", round(len(html) / 1e6, 1), "MB")

# ---------- PNGs ----------
for name, f, w, h in [("campaign_acceptance", f1, 760, 420), ("roi_by_campaign", f2, 760, 420), ("segment_response", f3, 760, 380),
                      ("channel_mix", f5, 760, 380), ("lift_deciles", f6, 760, 420), ("roi_by_decile", f7, 760, 420)]:
    f.write_image(IMG / f"{name}.png", width=w, height=h, scale=2)
from PIL import Image
order = ["campaign_acceptance", "roi_by_campaign", "segment_response", "channel_mix", "lift_deciles", "roi_by_decile"]
ims = [Image.open(IMG / f"{n}.png").convert("RGB") for n in order]
w, h = max(i.width for i in ims), max(i.height for i in ims)
sheet = Image.new("RGB", (2 * w, 3 * h), "white")
for k, im in enumerate(ims):
    sheet.paste(im, ((k % 2) * w, (k // 2) * h))
sheet.save(IMG / "dashboard_overview.png")
print("images:", sorted(p.name for p in IMG.glob("*.png")))
