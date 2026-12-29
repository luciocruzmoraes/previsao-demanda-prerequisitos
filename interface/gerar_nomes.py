"""Gera interface/nomes.csv (id, código e nome) a partir dos catálogos da UFRN.

O arquivo já está no repositório; só rode de novo se as previsões mudarem.
Uso: python interface/gerar_nomes.py [pasta dos catálogos]
"""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
pasta = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "dados" / "catalogo"

partes = [
    pd.read_csv(pasta / f"componentes-curriculares-{tipo}.csv", sep=";", dtype=str,
                usecols=["id_componente", "codigo", "nome"])
    for tipo in ["presenciais", "semi-presenciais", "ead"]
]
catalogo = pd.concat(partes, ignore_index=True).drop_duplicates("id_componente")
usados = pd.read_csv(RAIZ / "resultados" / "previsoes.csv", dtype={"comp": str}, usecols=["comp"])["comp"].unique()
nomes = catalogo[catalogo["id_componente"].isin(usados)].rename(columns={"id_componente": "comp"})
nomes.sort_values("comp").to_csv(RAIZ / "interface" / "nomes.csv", index=False, lineterminator="\n")
print(f"{len(nomes)} de {len(usados)} disciplinas com nome")
