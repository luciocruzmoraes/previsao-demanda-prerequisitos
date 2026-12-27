"""Validação temporal com origem expansível: métodos de referência x modelos de AM,
com e sem o atributo de pré-requisito. Gera resultados/previsoes.csv."""
import time
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from caminhos import RESULTADOS

PROPRIO = ["l1", "d2", "d3", "dsaz", "gap", "paridade", "mesma_par", "lofertas", "emerg_lag"]
PRE = PROPRIO + ["pool", "pool_cresc", "pool_desde", "lnpre"]
TESTE = [f"{a}.{s}" for a in range(2014, 2020) for s in (1, 2)] + ["2024.1", "2024.2", "2025.1", "2025.2"]
SEMENTE = 42


def carregar():
    """Lê a base supervisionada e calcula os atributos relativos (log)."""
    d = pd.read_csv(RESULTADOS / "base_supervisionada.csv", dtype={"comp": str, "sem": str})
    lg = np.log1p
    d["l1"] = lg(d.lag1); d["d2"] = lg(d.lag2) - d.l1; d["d3"] = lg(d.lag3) - d.l1
    d["dsaz"] = lg(d.lag_saz) - d.l1; d["lofertas"] = np.log(d.n_ofertas)
    d["pool"] = lg(d.P1) - d.l1             # fluxo de elegíveis frente à demanda própria
    d["pool_cresc"] = lg(d.P1) - lg(d.P2)   # crescimento do fluxo no último semestre
    d["pool_desde"] = lg(d.P1) - lg(d.Pref)  # variação do fluxo desde a última oferta
    d["lnpre"] = np.log(d.n_pre)
    d["z"] = lg(d.y) - d.l1                 # alvo: variação relativa sobre a última oferta
    ordem = {s: i for i, s in enumerate(sorted(d["sem"].unique(), key=lambda x: (int(x[:4]), int(x[5:]))))}
    d["o"] = d["sem"].map(ordem)
    return d, ordem


MODELOS = {
    "RL": lambda: make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
    "RF": lambda: RandomForestRegressor(n_estimators=300, min_samples_leaf=5, max_features=0.5,
                                        n_jobs=-1, random_state=SEMENTE),
    "GB": lambda: HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, min_samples_leaf=20,
                                                random_state=SEMENTE),
}


def main():
    d, ordem = carregar()
    saida, t0 = [], time.time()
    for T in TESTE:
        tr = d[d.o < ordem[T]]           # treino: só semestres anteriores ao previsto
        te = d[d["sem"] == T].copy()
        te["naive"] = te.lag1
        te["naive_saz"] = te.lag_saz
        te["media_movel"] = (te.lag1 + te.lag2 + te.lag3) / 3
        for nome, fabrica in MODELOS.items():
            for conjunto, cols in (("proprio", PROPRIO), ("pre", PRE)):
                m = fabrica().fit(tr[cols], tr.z)
                te[f"{nome}_{conjunto}"] = np.clip(np.expm1(te.l1 + m.predict(te[cols])), 0, None)
        saida.append(te)
        print(T, len(tr), len(te), f"{time.time() - t0:.0f}s", flush=True)
    pd.concat(saida).to_csv(RESULTADOS / "previsoes.csv", index=False)


if __name__ == "__main__":
    main()
