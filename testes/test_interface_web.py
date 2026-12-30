"""A tela em React mostra os mesmos números de resultados/ e da tela em Streamlit."""
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / "interface"), str(RAIZ / "interface-web")]
import calculos as c  # noqa: E402
import preparar_dados as p  # noqa: E402


@pytest.fixture(scope="module")
def dados():
    return c.carregar()


@pytest.fixture(scope="module")
def resumo():
    return json.loads(p.RESUMO.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def web():
    return json.loads(p.DISCIPLINAS.read_text(encoding="utf-8"))


def test_arquivos_gravados_estao_atualizados(dados, resumo, web):
    assert json.loads(json.dumps(p.montar_resumo(dados))) == resumo
    assert json.loads(json.dumps(p.montar_disciplinas(dados))) == web


def test_erros_sao_os_publicados(resumo):
    tabela = pd.read_csv(RAIZ / "resultados" / "tabela_metodos.csv", index_col=0)
    colunas = ["MAE", "MAE_2014-2019", "MAE_2024-2025"]
    for periodo, coluna in zip(resumo["periodos"], colunas, strict=True):
        assert set(periodo["erros"]) == set(tabela.index)
        for metodo, (mae, _) in periodo["erros"].items():
            assert mae == pytest.approx(tabela.loc[metodo, coluna], abs=1e-4)


def test_vagas_e_faixas_sao_as_publicadas(resumo):
    vagas = pd.read_csv(RAIZ / "resultados" / "capacidade.csv", index_col=0)
    for plano in resumo["planos"]:
        linha = vagas.loc[plano["metodo"]]
        assert plano["faltantes"] == linha["vagas_faltantes"]
        assert plano["estouro"] == pytest.approx(linha["estouro_pct"], abs=1e-4)
    faixas = pd.read_csv(RAIZ / "resultados" / "mecanismo.csv")
    assert [f["ganho"] for f in resumo["faixas"]] == pytest.approx(faixas["ganho_pct"].tolist(), abs=1e-4)


def test_disciplinas_cobrem_todas_as_previsoes(dados, web):
    assert len(web["disciplinas"]) == dados["comp"].nunique() == 3308
    assert sum(len(d[3]) for d in web["disciplinas"]) == len(dados) == 21815
    assert sum(sum(d[4]) for d in web["disciplinas"]) == dados["y"].sum()


def test_erro_de_uma_disciplina_confere_com_as_previsoes(web):
    d = next(d for d in web["disciplinas"] if d[0] == "FIS0312")
    i = web["metodos"].index("RF_pre")
    erro = sum(abs(a - b) for a, b in zip(d[4], d[5][i], strict=True)) / len(d[4])
    assert erro == pytest.approx(d[6][i], abs=0.06)
