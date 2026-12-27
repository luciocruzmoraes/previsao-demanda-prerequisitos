"""Painel de demanda (graduacao UFRN) + atributo de demanda dos pre-requisitos."""
import glob, re
import numpy as np, pandas as pd

from caminhos import DEMANDA, CATALOGO
# Semestres em que a coleta gravou matriculas = 0 para todos os componentes
# (falha no join turma x matricula, preenchida com zero) ou que estao truncados.
INVALIDOS = {"2008.1", "2020.1", "2020.2", "2020.5", "2021.1", "2021.2", "2022.1", "2022.2"}


def painel():
    p = pd.concat([pd.read_csv(f, dtype={"id_componente": str, "semestre": str})
                   for f in sorted(glob.glob(str(DEMANDA / "demanda-*.csv")))], ignore_index=True)
    labels = (p[["ano", "periodo", "semestre"]].drop_duplicates()
              .sort_values(["ano", "periodo"])["semestre"].tolist())
    p = p[p.nivel_ensino == "GRADUAÇÃO"].copy()
    return p, labels


def catalogo():
    fr = []
    for f in ["presenciais", "semi-presenciais", "ead"]:
        c = pd.read_csv(CATALOGO / f"componentes-curriculares-{f}.csv", sep=";", dtype=str,
                        usecols=["id_componente", "codigo", "nome", "unidade_responsavel", "pre_requisito"])
        fr.append(c)
    return pd.concat(fr, ignore_index=True).drop_duplicates("id_componente")


TOK = re.compile(r"\(|\)|\bE\b|\bOU\b|[A-Z0-9\-\.]+")


def parse(expr):
    """Arvore booleana: ('OU', [...]) / ('E', [...]) / ('COD', codigo). E tem precedencia sobre OU."""
    toks = TOK.findall(expr.upper())
    pos = 0

    def atom():
        nonlocal pos
        if pos < len(toks) and toks[pos] == "(":
            pos += 1
            n = disj()
            if pos < len(toks) and toks[pos] == ")":
                pos += 1
            return n
        t = toks[pos]; pos += 1
        return ("COD", t)

    def conj():
        nonlocal pos
        kids = [atom()]
        while pos < len(toks) and toks[pos] == "E":
            pos += 1; kids.append(atom())
        return kids[0] if len(kids) == 1 else ("E", kids)

    def disj():
        nonlocal pos
        kids = [conj()]
        while pos < len(toks) and toks[pos] == "OU":
            pos += 1; kids.append(conj())
        return kids[0] if len(kids) == 1 else ("OU", kids)

    try:
        return disj()
    except Exception:
        return None


def resolve(node, cod2rows):
    """Remove folhas sem serie no painel; devolve None se nada sobra."""
    if node is None:
        return None
    if node[0] == "COD":
        rows = cod2rows.get(node[1])
        return ("ROW", rows) if rows else None
    kids = [k for k in (resolve(k, cod2rows) for k in node[1]) if k is not None]
    if not kids:
        return None
    return kids[0] if len(kids) == 1 else (node[0], kids)


def leaves(node):
    if node[0] == "ROW":
        return list(node[1])
    return [x for k in node[1] for x in leaves(k)]


def evaluate(node, Y0):
    """Fluxo de elegiveis por semestre: OU soma alternativas, E toma o gargalo (minimo)."""
    if node[0] == "ROW":
        return Y0[node[1]].sum(axis=0)
    vals = np.vstack([evaluate(k, Y0) for k in node[1]])
    return vals.sum(axis=0) if node[0] == "OU" else vals.min(axis=0)
