"""Grava os números da tela em React. Uso, na raiz: python interface-web/preparar_dados.py

Todas as contas são feitas aqui, com as mesmas funções da tela em Streamlit (interface/calculos.py).
A tela em React só mostra o que está gravado.
"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "interface"))
import calculos as c  # noqa: E402

RESUMO = AQUI / "src" / "resumo.json"
DISCIPLINAS = AQUI / "public" / "disciplinas.json"


def montar_resumo(dados):
    periodos = []
    for nome in c.PERIODOS:
        recorte = c.filtrar_periodo(dados, nome)
        erros = c.erro_por_metodo(recorte)
        periodos.append({"nome": nome, "previsoes": len(recorte), "disciplinas": int(recorte["comp"].nunique()),
                         "erros": {m: [round(e["MAE"], 4), round(e["WAPE"], 4)] for m, e in erros.iterrows()}})
    faixas = c.ganho_por_faixa(dados)
    planos = c.planos_de_vagas(dados)
    return {
        "metodos": {m: {"nome": nome, "grupo": grupo} for m, (nome, grupo) in c.METODOS.items()},
        "periodos": periodos,
        "faixas": [{"n": int(f["n"]), "sem": round(f["sem_atributo"], 4), "com": round(f["com_atributo"], 4),
                    "ganho": round(f["ganho_pct"], 4)} for _, f in faixas.iterrows()],
        "planos": [{"metodo": m, "nome": p["Plano"], "faltantes": int(p["Vagas faltantes"]),
                    "ociosas": int(p["Vagas ociosas"]), "estouro": round(p["Estouro (%)"], 4)} for m, p in planos.iterrows()],
        "semVagas": len(dados) - len(c.com_vagas_informadas(dados)),
    }


def montar_disciplinas(dados):
    """Uma entrada por disciplina, na ordem da lista: semestres, matrículas, previsões e erro médio de cada método."""
    metodos = list(c.METODOS)
    lista = c.disciplinas(dados)
    eixo = c.eixo_semestres(dados)
    posicao = {s: i for i, s in enumerate(eixo)}
    unidades = sorted(lista["unidade"].unique())
    erros = dados[metodos].sub(dados["y"], axis=0).abs().groupby(dados["comp"]).mean()
    grupos = dict(tuple(dados.sort_values("sem").groupby("comp")))
    saida = []
    for comp, d in lista.iterrows():
        g = grupos[comp]
        saida.append([d["codigo"], d["nome"], unidades.index(d["unidade"]), [posicao[s] for s in g["sem"]],
                      [int(v) for v in g["y"]], [[round(v, 1) for v in g[m]] for m in metodos],
                      [round(erros.loc[comp, m], 3) for m in metodos]])
    return {"eixo": eixo, "metodos": metodos, "unidades": unidades, "disciplinas": saida}


def gravar(arquivo, conteudo):
    arquivo.write_text(json.dumps(conteudo, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    dados = c.carregar()
    gravar(RESUMO, montar_resumo(dados))
    gravar(DISCIPLINAS, montar_disciplinas(dados))
    print(f"{RESUMO.stat().st_size / 1024:.0f} KB e {DISCIPLINAS.stat().st_size / 1024:.0f} KB")
