import json, numpy as np, pandas as pd
from scipy import stats
from caminhos import RESULTADOS
R = str(RESULTADOS) + "/"
r = pd.read_csv(R + "previsoes.csv", dtype={"comp": str, "sem": str})
b = pd.read_csv(R + "previsoes_bruto.csv", dtype={"comp": str, "sem": str})
r = r.merge(b, on=["comp", "sem"], validate="1:1")
M = ["naive", "naive_saz", "media_movel", "RL_proprio", "RL_pre", "RF_bruto_proprio", "RF_bruto_pre",
     "RF_proprio", "RF_pre", "GB_proprio", "GB_pre"]
r["janela"] = np.where(r["sem"] < "2020", "2014-2019", "2024-2025")
out = {}

def resumo(s):
    pc = s.groupby("comp").apply(lambda g: pd.Series({m: np.mean(np.abs(g[m] - g.y)) for m in M}))
    tab = pd.DataFrame({
        "MAE": [np.mean(np.abs(s[m] - s.y)) for m in M],
        "WAPE": [np.sum(np.abs(s[m] - s.y)) / s.y.sum() * 100 for m in M],
        "rank": pc.rank(axis=1).mean().values}, index=M)
    return pc, tab

pc, tab = resumo(r)
k, N = len(M), len(pc)
fr = stats.friedmanchisquare(*[pc[m] for m in M])
q = stats.studentized_range.ppf(0.95, k, np.inf) / np.sqrt(2)
cd = q * np.sqrt(k * (k + 1) / (6 * N))
out["n_pontos"] = len(r); out["n_comp"] = N; out["friedman"] = [fr.statistic, fr.pvalue]; out["cd"] = cd
for w, s in r.groupby("janela"):
    _, t2 = resumo(s)
    tab[f"MAE_{w}"] = t2.MAE
    out[f"n_{w}"] = [len(s), s.comp.nunique()]
print(tab.round(3).to_string()); print(out)
tab.to_csv(R + "tabela_metodos.csv")

# contrastes planejados (pareados por componente), Holm
C = [("RF_pre", "RF_proprio"), ("GB_pre", "GB_proprio"), ("RL_pre", "RL_proprio"), ("RF_bruto_pre", "RF_bruto_proprio"),
     ("RF_pre", "media_movel"), ("RF_pre", "naive"), ("RF_pre", "naive_saz"), ("RF_proprio", "media_movel"),
     ("RF_bruto_proprio", "media_movel")]
rows = []
for a, bb in C:
    diff = pc[a] - pc[bb]
    w = stats.wilcoxon(pc[a], pc[bb], zero_method="zsplit")
    nz = diff[diff != 0]
    rk = stats.rankdata(np.abs(nz))
    rbc = (rk[nz < 0].sum() - rk[nz > 0].sum()) / rk.sum()  # >0 favorece a (erro menor)
    rows.append(dict(A=a, B=bb, p=w.pvalue, vitorias_A=(diff < 0).mean() * 100, derrotas_A=(diff > 0).mean() * 100,
                     dMAE=(tab.loc[a, "MAE"] / tab.loc[bb, "MAE"] - 1) * 100, rbc=rbc))
ct = pd.DataFrame(rows)
o = np.argsort(ct.p.values); adj = np.empty(len(ct)); run = 0
for i, j in enumerate(o):
    run = max(run, min(1, ct.p.values[j] * (len(ct) - i))); adj[j] = run
ct["p_holm"] = adj
print(ct.round(4).to_string()); ct.to_csv(R + "contrastes.csv", index=False)

# mecanismo: ganho do atributo por quintil de |variacao do fluxo de pre-requisito desde a ultima oferta|
r["absdesde"] = np.abs(np.log1p(r.P1) - np.log1p(r.Pref))
r["quint"] = pd.qcut(r.absdesde, 5, labels=False)
mech = r.groupby("quint").apply(lambda g: pd.Series({
    "lim_sup": g.absdesde.max(), "n": len(g),
    "MAE_RF_proprio": np.mean(np.abs(g.RF_proprio - g.y)), "MAE_RF_pre": np.mean(np.abs(g.RF_pre - g.y)),
    "MAE_media_movel": np.mean(np.abs(g.media_movel - g.y))}))
mech["ganho_pct"] = (1 - mech.MAE_RF_pre / mech.MAE_RF_proprio) * 100
print(mech.round(3).to_string()); mech.to_csv(R + "mecanismo.csv")

# dimensionamento de capacidade com o mesmo orcamento de vagas da UFRN em cada semestre
# Capacidade 0 com alunos matriculados é vaga não informada pelo portal, e não falta de vaga: fica fora da simulação
v = r[~((r.cap == 0) & (r.y > 0))].copy()
print(f"simulação de vagas: {len(v)} previsões; {len(r) - len(v)} sem capacidade informada ficaram fora")
out["n_capacidade"] = len(v)
cap = []
P = ["cap", "media_movel", "naive", "RF_proprio", "RF_pre", "GB_pre"]
for m in P:
    if m == "cap":
        c = v.cap.values
    else:
        k_s = v.groupby("sem").cap.transform("sum") / v.groupby("sem")[m].transform("sum")
        c = np.round(v[m] * k_s).values
    v[f"capplan_{m}"] = c
    e = c - v.y.values
    pos = v.y.values > 0
    cap.append(dict(metodo=m, MAE=np.mean(np.abs(e)), erro_rel_mediano=np.median(np.abs(e[pos]) / v.y.values[pos]) * 100,
                    estouro_pct=np.mean(e < 0) * 100, estouro_10=np.mean(-e >= 10) * 100,
                    vagas_faltantes=np.sum(np.clip(-e, 0, None)), vagas_ociosas=np.sum(np.clip(e, 0, None)),
                    ocupacao=v.y.sum() / c.sum() * 100))
capt = pd.DataFrame(cap).set_index("metodo"); print(capt.round(2).to_string()); capt.to_csv(R + "capacidade.csv")
pcc = v.groupby("comp").apply(lambda g: pd.Series({m: np.mean(np.abs(g[f"capplan_{m}"] - g.y)) for m in P}))
capc = []
for a, bb in [("RF_pre", "RF_proprio"), ("RF_pre", "cap"), ("RF_pre", "media_movel")]:
    w = stats.wilcoxon(pcc[a], pcc[bb], zero_method="zsplit"); diff = pcc[a] - pcc[bb]
    capc.append(dict(A=a, B=bb, p=w.pvalue, vit=(diff < 0).mean() * 100, der=(diff > 0).mean() * 100))
capc = pd.DataFrame(capc); o = np.argsort(capc.p.values); adj = np.empty(len(capc)); run = 0
for i, j in enumerate(o):
    run = max(run, min(1, capc.p.values[j] * (len(capc) - i))); adj[j] = run
capc["p_holm"] = adj; print(capc.to_string())
capc.to_csv(R + "capacidade_contrastes.csv", index=False)
out["capacidade_contrastes"] = capc.to_dict("records")
json.dump(out, open(R + "resumo.json", "w"), indent=1, default=float)
r.to_csv(R + "dados_completos.csv", index=False)
