import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "serif", "font.serif": ["TeX Gyre Termes", "Liberation Serif"],
                     "font.size": 7.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#8a8984", "axes.linewidth": 0.6, "xtick.color": "#3d3d3a",
                     "ytick.color": "#3d3d3a", "pdf.fonttype": 42})
from caminhos import RESULTADOS, ARTIGO
R = str(RESULTADOS) + "/"
t = pd.read_csv(R + "tabela_metodos.csv", index_col=0)
mech = pd.read_csv(R + "mecanismo.csv")
AZ, LA, CI, TX = "#2a78d6", "#eb6834", "#a3a29c", "#3d3d3a"

fig, (a, b) = plt.subplots(1, 2, figsize=(3.5, 1.75), gridspec_kw={"width_ratios": [1.35, 1], "wspace": 0.55})
# (a) MAE por metodo - grafico de pontos (eixo nao parte de zero)
base = [("Naïve", "naive"), ("Naïve saz.", "naive_saz"), ("Média móvel", "media_movel")]
mod = [("RL", "RL"), ("RF bruto", "RF_bruto"), ("RF", "RF"), ("GB", "GB")]
ticks = []
for i, (lab, k) in enumerate(base):
    a.plot(t.loc[k, "MAE"], i, "o", ms=4.5, color=CI, mec="white", mew=0.6); ticks.append((i, lab))
for j, (lab, k) in enumerate(mod):
    yy = len(base) + 0.4 + j
    v0, v1 = t.loc[f"{k}_proprio", "MAE"], t.loc[f"{k}_pre", "MAE"]
    a.plot([v0, v1], [yy, yy], color="#c9c8c2", lw=1.2, zorder=1)
    a.plot(v0, yy, "o", ms=4.5, color=LA, mec="white", mew=0.6, zorder=2)
    a.plot(v1, yy, "o", ms=4.5, color=AZ, mec="white", mew=0.6, zorder=3)
    ticks.append((yy, lab))
a.set_yticks([p for p, _ in ticks]); a.set_yticklabels([l for _, l in ticks]); a.invert_yaxis()
a.set_xlim(8.8, 12.8); a.set_ylim(len(base) + len(mod) - 0.1, -0.7); a.set_xlabel("MAE (matrículas)")
a.xaxis.grid(True, color="#e6e5e0", linewidth=0.5); a.yaxis.grid(True, color="#f0efea", linewidth=0.5); a.set_axisbelow(True)
a.tick_params(axis="y", length=0)
from matplotlib.lines import Line2D
fig.legend(handles=[Line2D([], [], marker="o", ls="", color=CI, label="referência"),
                    Line2D([], [], marker="o", ls="", color=LA, label="só histórico"),
                    Line2D([], [], marker="o", ls="", color=AZ, label="+ pré-requisito")],
           loc="upper center", ncol=3, frameon=False, fontsize=6.8, bbox_to_anchor=(0.5, 1.08), handletextpad=0.2, columnspacing=1.0)
a.set_title("(a) erro por método", fontsize=7.5, color=TX, pad=3)
# (b) ganho por quintil
x = np.arange(5)
b.bar(x, mech.ganho_pct, color=AZ, width=0.7)
for i, v in enumerate(mech.ganho_pct):
    b.text(i, v + 0.3, f"{v:.1f}".replace(".", ","), ha="center", va="bottom", fontsize=6.5, color=TX)
b.set_xticks(x); b.set_xticklabels(["Q1", "Q2", "Q3", "Q4", "Q5"])
b.set_ylabel("redução do MAE do RF (%)"); b.set_xlabel("|variação do fluxo de pré-req.|")
b.set_ylim(0, 13.5); b.yaxis.grid(True, color="#e6e5e0", linewidth=0.5); b.set_axisbelow(True)
b.set_title("(b) ganho do atributo", fontsize=7.5, color=TX, pad=3)
import matplotlib.ticker as mt
b.yaxis.set_major_formatter(mt.FuncFormatter(lambda v,_: f"{v:.1f}".replace(".", ",")))
fig.savefig(ARTIGO / "fig_resultados.pdf", bbox_inches="tight", pad_inches=0.02)
fig.savefig(R + "fig_resultados.png", dpi=220, bbox_inches="tight")
