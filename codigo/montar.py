"""Monta a base supervisionada (componente, semestre) com atributos proprios e de pre-requisito."""
import numpy as np, pandas as pd
from caminhos import RESULTADOS
from dados import painel, catalogo, parse, resolve, leaves, evaluate, INVALIDOS

p, labels = painel()
L = len(labels); idx = {s: i for i, s in enumerate(labels)}
valid = np.array([s not in INVALIDOS for s in labels])
parity = np.array([int(s.split(".")[1]) for s in labels])
emerg = np.array([s in {"2020.5", "2020.6"} for s in labels])

comps = sorted(p.id_componente.unique()); cidx = {c: i for i, c in enumerate(comps)}
Y = np.full((len(comps), L), np.nan); CAP = np.full_like(Y, np.nan)
r = p.id_componente.map(cidx).to_numpy(); t = p.semestre.map(idx).to_numpy()
Y[r, t] = p.matriculas.to_numpy(float); CAP[r, t] = p.capacidade.to_numpy(float)
Y[:, ~valid] = np.nan; CAP[:, ~valid] = np.nan
# fluxo de pre-requisito: semestre valido sem oferta = 0 (ninguem cursou), semestre invalido = NaN
Y0 = np.where(np.isnan(Y), 0.0, Y); Y0[:, ~valid] = np.nan

cat = catalogo()
cat = cat[cat.id_componente.isin(cidx)]
cod2rows = {}
for cid, cod in zip(cat.id_componente, cat.codigo):
    cod2rows.setdefault(cod, []).append(cidx[cid])
info = cat.set_index("id_componente")

trees, npre = {}, {}
n_expr = 0
for cid, expr in zip(cat.id_componente, cat.pre_requisito):
    if not isinstance(expr, str) or not expr.strip():
        continue
    n_expr += 1
    node = resolve(parse(expr), cod2rows)
    if node is None:
        continue
    lv = set(leaves(node)) - {cidx[cid]}
    if not lv:
        continue
    trees[cidx[cid]] = node; npre[cidx[cid]] = len(lv)
print(f"componentes de graduacao no painel: {len(comps)}; com expressao de pre-requisito: {n_expr}; resolvidas: {len(trees)}")

P = np.full_like(Y, np.nan)
for i, node in trees.items():
    P[i] = evaluate(node, Y0)

rows = []
for i in trees:
    obs = [s for s in range(L) if not np.isnan(Y[i, s])]
    for k, s in enumerate(obs):
        if k < 3 or s < 2:
            continue
        l1s, l2s, l3s = obs[k - 1], obs[k - 2], obs[k - 3]
        p1, p2 = P[i, s - 1], P[i, s - 2]
        pref = P[i, l1s - 1] if l1s >= 1 else np.nan  # pool antes da ultima oferta
        if np.isnan(p1) or np.isnan(p2) or np.isnan(pref):
            continue
        same = [o for o in obs[:k] if parity[o] == parity[s]]
        rows.append(dict(
            comp=comps[i], sem=labels[s], t=s, y=Y[i, s], cap=CAP[i, s],
            lag1=Y[i, l1s], lag2=Y[i, l2s], lag3=Y[i, l3s],
            lag_saz=Y[i, same[-1]] if same else Y[i, l1s],
            gap=s - l1s, paridade=parity[s], mesma_par=int(parity[l1s] == parity[s]),
            n_ofertas=k, emerg_lag=int(emerg[[l1s, l2s, l3s]].any()),
            P1=p1, P2=p2, Pref=pref, n_pre=npre[i],
            unidade=info.loc[comps[i], "unidade_responsavel"], codigo=info.loc[comps[i], "codigo"]))
d = pd.DataFrame(rows)
d.to_csv(RESULTADOS / "base_supervisionada.csv", index=False)
print(d.shape, d.comp.nunique(), "componentes")
print(d.groupby("sem").size().to_string())
