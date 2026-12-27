"""Ablação: RF com alvo bruto (matrículas) e defasagens cruas. Gera resultados/previsoes_bruto.csv."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from caminhos import RESULTADOS
from rodar import carregar, TESTE, SEMENTE

BRUTO = ["lag1", "lag2", "lag3", "lag_saz", "gap", "paridade", "mesma_par", "n_ofertas", "emerg_lag"]
BRUTO_PRE = BRUTO + ["P1", "P2", "Pref", "n_pre"]


def main():
    d, ordem = carregar()
    saida = []
    for T in TESTE:
        tr = d[d.o < ordem[T]]
        teste = d[d["sem"] == T]
        te = teste[["comp", "sem"]].copy()
        for conjunto, cols in (("bruto_proprio", BRUTO), ("bruto_pre", BRUTO_PRE)):
            m = RandomForestRegressor(n_estimators=300, min_samples_leaf=5, max_features=0.5,
                                      n_jobs=-1, random_state=SEMENTE).fit(tr[cols], tr.y)
            te[f"RF_{conjunto}"] = np.clip(m.predict(teste[cols]), 0, None)
        saida.append(te)
        print(T, flush=True)
    pd.concat(saida).to_csv(RESULTADOS / "previsoes_bruto.csv", index=False)


if __name__ == "__main__":
    main()
