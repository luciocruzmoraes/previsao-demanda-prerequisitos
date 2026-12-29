"""Confere se a interface mostra os mesmos números dos arquivos de resultados/."""
import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "interface"))
import calculos as c  # noqa: E402

R = RAIZ / "resultados"


@pytest.fixture(scope="module")
def dados():
    return c.carregar()


@pytest.fixture(scope="module")
def app():
    return AppTest.from_file(str(RAIZ / "interface" / "app.py"), default_timeout=60).run()


@pytest.mark.parametrize("periodo, coluna", [("Todos", "MAE"), ("2014–2019", "MAE_2014-2019"), ("2024–2025", "MAE_2024-2025")])
def test_mae_igual_ao_arquivo(dados, periodo, coluna):
    oficial = pd.read_csv(R / "tabela_metodos.csv", index_col=0)
    tela = c.erro_por_metodo(c.filtrar_periodo(dados, periodo))
    assert set(tela.index) == set(oficial.index)
    assert tela["MAE"].to_dict() == pytest.approx(oficial[coluna].to_dict())


def test_wape_igual_ao_arquivo(dados):
    oficial = pd.read_csv(R / "tabela_metodos.csv", index_col=0)
    assert c.erro_por_metodo(dados)["WAPE"].to_dict() == pytest.approx(oficial["WAPE"].to_dict())


def test_ganho_por_faixa_igual_ao_arquivo(dados):
    oficial = pd.read_csv(R / "mecanismo.csv")
    tela = c.ganho_por_faixa(dados)
    assert tela["n"].tolist() == oficial["n"].tolist()
    assert tela["ganho_pct"].tolist() == pytest.approx(oficial["ganho_pct"].tolist())


def test_planos_de_vagas_iguais_ao_arquivo(dados):
    oficial = pd.read_csv(R / "capacidade.csv", index_col=0)
    tela = c.planos_de_vagas(dados)
    assert set(tela.index) == set(oficial.index)
    for na_tela, no_arquivo in [("Vagas faltantes", "vagas_faltantes"), ("Vagas ociosas", "vagas_ociosas"), ("Estouro (%)", "estouro_pct")]:
        assert tela[na_tela].to_dict() == pytest.approx(oficial[no_arquivo].to_dict())


def test_vaga_nao_informada_fica_fora_da_simulacao(dados):
    usados = c.com_vagas_informadas(dados)
    assert len(dados) - len(usados) == 145
    assert not ((usados["cap"] == 0) & (usados["y"] > 0)).any()


def test_tela_nao_chama_semestre_avaliado_de_oferta(app):
    app.selectbox(key="disciplina").set_value("57603").run()  # avaliada em 7 semestres, ofertada em 10
    assert any("7 semestres avaliados" in t.value for t in app.caption)


def test_toda_disciplina_tem_nome(dados):
    assert dados["nome"].notna().all()
    assert len(c.disciplinas(dados)) == 3308


def test_serie_deixa_vazio_onde_nao_ha_dado(dados):
    poucos = c.disciplinas(dados).query("semestres == 3").index[0]
    s = c.serie(dados, poucos, ["RF_pre"])
    reais = s[s["Série"] == "Matrículas reais"].set_index("Semestre")["Matrículas"]
    assert len(reais) == 17 and reais.notna().sum() == 3
    assert pd.isna(reais[c.LACUNA])


def test_numero_em_formato_brasileiro():
    assert c.numero(21815) == "21.815"
    assert c.numero(1234.56, 1) == "1.234,6"


def test_tela_abre_com_os_numeros_do_readme(app):
    assert not app.exception
    valores = [m.value for m in app.metric]
    assert valores[:4] == ["21.815", "3.308", "9,20", "16,4%"]


def test_filtros_da_tela(app):
    app.segmented_control(key="periodo").set_value("2024–2025").run()
    assert not app.exception and app.metric[0].value == "5.172"
    app.selectbox(key="disciplina").set_value("21088").run()
    app.selectbox(key="rival").set_value("naive").run()
    assert not app.exception
    assert any("Naïve" in m.label for m in app.metric)
