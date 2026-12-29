"""Cálculos da interface. Não depende do Streamlit, para poder ser testado sozinho.

Tudo sai de resultados/previsoes.csv e previsoes_bruto.csv, com as mesmas regras de codigo/analise.py.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "resultados"

# coluna: (nome na tela, grupo)
METODOS = {
    "naive": ("Naïve", "Referência"),
    "naive_saz": ("Naïve sazonal", "Referência"),
    "media_movel": ("Média móvel (3)", "Referência"),
    "RL_proprio": ("Regressão linear", "Só histórico"),
    "RL_pre": ("Regressão linear + pré-req.", "Com pré-requisito"),
    "RF_bruto_proprio": ("Random Forest bruto", "Só histórico"),
    "RF_bruto_pre": ("Random Forest bruto + pré-req.", "Com pré-requisito"),
    "RF_proprio": ("Random Forest", "Só histórico"),
    "RF_pre": ("Random Forest + pré-req.", "Com pré-requisito"),
    "GB_proprio": ("Gradient boosting", "Só histórico"),
    "GB_pre": ("Gradient boosting + pré-req.", "Com pré-requisito"),
}
PERIODOS = {"Todos": None, "2014–2019": ("2014.1", "2019.2"), "2024–2025": ("2024.1", "2025.2")}
PLANOS = {
    "cap": "Plano da UFRN",
    "naive": "Naïve",
    "media_movel": "Média móvel (3)",
    "RF_proprio": "Random Forest",
    "RF_pre": "Random Forest + pré-req.",
    "GB_pre": "Gradient boosting + pré-req.",
}
LACUNA = "2020–2023"  # semestres sem teste: aparecem como um espaço no gráfico


def carregar():
    tipos = {"comp": str, "sem": str}
    prev = pd.read_csv(RESULTADOS / "previsoes.csv", dtype=tipos)
    bruto = pd.read_csv(RESULTADOS / "previsoes_bruto.csv", dtype=tipos)
    nomes = pd.read_csv(RAIZ / "interface" / "nomes.csv", dtype=str)[["comp", "nome"]]
    dados = prev.merge(bruto, on=["comp", "sem"], validate="1:1")
    return dados.merge(nomes, on="comp", how="left", validate="m:1")


def filtrar_periodo(dados, periodo):
    limites = PERIODOS[periodo]
    return dados if limites is None else dados[dados["sem"].between(*limites)]


def erro_por_metodo(dados):
    """MAE (erro médio, em matrículas) e WAPE (erro total sobre o total de matrículas, em %)."""
    linhas = []
    for metodo, (nome, grupo) in METODOS.items():
        erro = (dados[metodo] - dados["y"]).abs()
        linhas.append({"metodo": metodo, "Método": nome, "Grupo": grupo,
                       "MAE": erro.mean(), "WAPE": erro.sum() / dados["y"].sum() * 100})
    return pd.DataFrame(linhas).set_index("metodo")


def disciplinas(dados):
    """Uma linha por disciplina: primeiro as com mais semestres de teste e, entre elas, as maiores."""
    d = dados.groupby("comp").agg(codigo=("codigo", "first"), nome=("nome", "first"),
                                  unidade=("unidade", "first"), semestres=("sem", "size"),
                                  matriculas=("y", "sum"))
    d["rotulo"] = d["codigo"] + " · " + d["nome"]
    return d.sort_values(["semestres", "matriculas", "codigo"], ascending=[False, False, True])


def eixo_semestres(dados):
    semestres = sorted(dados["sem"].unique())
    return [s for s in semestres if s < "2020"] + [LACUNA] + [s for s in semestres if s >= "2020"]


def serie(dados, comp, metodos):
    """Valores reais e previstos em formato longo. Semestre não avaliado fica vazio, para a linha quebrar."""
    d = dados[dados["comp"] == comp].set_index("sem")[["y", *metodos]].reindex(eixo_semestres(dados))
    d = d.rename(columns={"y": "Matrículas reais", **{m: METODOS[m][0] for m in metodos}})
    return d.rename_axis("Semestre").reset_index().melt("Semestre", var_name="Série", value_name="Matrículas")


def ganho_por_faixa(dados):
    """Redução do MAE do Random Forest com o atributo, em 5 faixas de variação dos pré-requisitos."""
    d = dados.assign(variacao=(np.log1p(dados["P1"]) - np.log1p(dados["Pref"])).abs())
    d["faixa"] = pd.qcut(d["variacao"], 5, labels=False)
    for m in ["RF_proprio", "RF_pre"]:
        d[f"erro_{m}"] = (d[m] - d["y"]).abs()
    g = d.groupby("faixa").agg(n=("y", "size"), limite=("variacao", "max"),
                               sem_atributo=("erro_RF_proprio", "mean"), com_atributo=("erro_RF_pre", "mean"))
    g["ganho_pct"] = (1 - g["com_atributo"] / g["sem_atributo"]) * 100
    return g


def com_vagas_informadas(dados):
    """Tira os casos com zero vagas e alunos matriculados: ali o portal não informou a capacidade."""
    return dados[~((dados["cap"] == 0) & (dados["y"] > 0))]


def planos_de_vagas(dados):
    """Divide o total de vagas da UFRN em cada semestre conforme a previsão de cada método."""
    dados = com_vagas_informadas(dados)
    linhas = []
    for metodo, nome in PLANOS.items():
        if metodo == "cap":
            vagas = dados["cap"]
        else:
            por_semestre = dados.groupby("sem")
            fator = por_semestre["cap"].transform("sum") / por_semestre[metodo].transform("sum")
            vagas = (dados[metodo] * fator).round()
        saldo = vagas - dados["y"]
        linhas.append({"metodo": metodo, "Plano": nome,
                       "Vagas faltantes": saldo.clip(upper=0).abs().sum(),
                       "Vagas ociosas": saldo.clip(lower=0).sum(),
                       "Estouro (%)": (saldo < 0).mean() * 100})
    return pd.DataFrame(linhas).set_index("metodo")


def numero(valor, casas=0):
    """1234.5 -> 1.234,5"""
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))
