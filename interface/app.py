"""Interface da previsão de demanda de turmas. Rodar na raiz: streamlit run interface/app.py"""
import altair as alt
import streamlit as st

import calculos as c


st.set_page_config(page_title="Previsão de demanda de turmas", page_icon="📚", layout="wide")
# Cores do site do portfólio (site-portfolio/src/constants/theme.ts)
SUPERFICIE, LINHA, TEXTO, SUAVE = "#161b22", "#2c3541", "#eef2f6", "#a6b1bf"
AZUL, VERDE, NEUTRO = "#78aefc", "#3fa877", "#6b788a"

st.markdown(f"""<style>
.block-container {{max-width: 1120px; padding-top: 3rem}}
h1 {{font-size: clamp(2.2rem, 5vw, 3.4rem) !important; line-height: 1.1 !important; letter-spacing: -0.02em}}
[data-testid="stMetric"], [class*="st-key-quadro"], [data-testid="stExpander"] details {{
  background: {SUPERFICIE}; border: 1.5px solid {LINHA}; border-radius: 12px}}
[data-testid="stMetric"] {{padding: 16px 20px}}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {{white-space: normal !important; overflow: visible !important}}
[class*="st-key-quadro"] {{padding: 18px}}
[data-testid="stAlertContainer"] {{background: {SUPERFICIE}; border: 1.5px solid {LINHA}; border-radius: 12px; color: {TEXTO}}}
[data-testid="stCaptionContainer"] {{color: {SUAVE}; opacity: 1}}
</style>""", unsafe_allow_html=True)


def mostrar(nome, grafico):
    """Desenha o gráfico com as cores e a fonte do site, sem depender do tema escolhido no menu."""
    fonte = "Instrument Sans, sans-serif"
    grafico = grafico.configure(background=SUPERFICIE, font=fonte).configure_view(stroke=None).configure_axis(
        labelColor=SUAVE, titleColor=SUAVE, gridColor=LINHA, domainColor=LINHA, tickColor=LINHA,
        labelFontSize=13, labelPadding=6, titleFontSize=13, titleFontWeight="normal").configure_legend(
        labelColor=TEXTO, labelFontSize=13, symbolSize=110)
    with st.container(key=f"quadro_{nome}"):
        st.altair_chart(grafico, width="stretch", theme=None)


@st.cache_data
def carregar():
    return c.carregar()


def br(coluna, casas=0):
    """Expressão do Vega que escreve o número com vírgula decimal e ponto de milhar."""
    texto = f"format({coluna}, ',.{casas}f')"
    return f"replace(replace(replace({texto}, /,/g, '#'), '.', ','), /#/g, '.')"


def barras(tabela, valor, categoria, cor, casas, titulo, altura=34):
    """Barras horizontais com o valor escrito ao lado."""
    base = alt.Chart(tabela).transform_calculate(rotulo=br(f"datum['{valor}']", casas)).encode(
        y=alt.Y(f"{categoria}:N", sort=None, title=None, axis=alt.Axis(labelLimit=260, ticks=False, domain=False)),
        x=alt.X(f"{valor}:Q", title=titulo, scale=alt.Scale(domain=[0, tabela[valor].max() * 1.2], nice=False),
                axis=alt.Axis(grid=True, tickCount=5, labelExpr=br("datum.value"))),
        tooltip=[alt.Tooltip(f"{categoria}:N"), alt.Tooltip("rotulo:N", title=titulo)],
    )
    marcas = base.mark_bar(size=18, cornerRadiusEnd=4).encode(color=cor)
    rotulos = base.mark_text(align="left", dx=5, fontSize=13, color=TEXTO).encode(text="rotulo:N")
    return (marcas + rotulos).properties(height=alt.Step(altura))


dados = carregar()
lista = c.disciplinas(dados)

st.title("Quantos alunos cada disciplina vai ter?")
st.write(
    "Previsão de matrículas em disciplinas de graduação, com dados abertos da UFRN. "
    "A ideia testada: a procura pelos **pré-requisitos** ajuda a prever a procura pela disciplina."
)

geral, disciplina, efeito, vagas = st.tabs(["Visão geral", "Por disciplina", "Efeito do pré-requisito", "Vagas"])

with geral:
    periodo = st.segmented_control("Período de teste", list(c.PERIODOS), default="Todos", key="periodo") or "Todos"
    recorte = c.filtrar_periodo(dados, periodo)
    erros = c.erro_por_metodo(recorte)
    com, sem, mm = (erros.loc[m, "MAE"] for m in ["RF_pre", "RF_proprio", "media_movel"])

    a, b, d, e = st.columns(4)
    a.metric("Previsões avaliadas", c.numero(len(recorte)))
    b.metric("Disciplinas", c.numero(recorte["comp"].nunique()))
    d.metric("Erro médio, em matrículas", c.numero(com, 2), help="Random Forest + pré-requisito")
    e.metric("Redução do erro", f"{c.numero((1 - com / mm) * 100, 1)}%", help="Random Forest + pré-requisito, comparado com a média móvel")

    st.caption("Os dois últimos números são do Random Forest + pré-requisito; a redução é em relação à média móvel.")

    st.subheader("Erro médio de cada método")
    st.caption("Em matrículas por disciplina e semestre (MAE). Quanto menor, melhor.")
    cor = alt.Color("Grupo:N", title=None, legend=alt.Legend(orient="top"),
                    scale=alt.Scale(domain=["Referência", "Só histórico", "Com pré-requisito"], range=[NEUTRO, VERDE, AZUL]))
    mostrar("erros", barras(erros.sort_values("MAE"), "MAE", "Método", cor, 2, "Erro médio (matrículas)"))
    st.write(f"Com os pré-requisitos, o erro do Random Forest cai **{c.numero((1 - com / sem) * 100, 1)}%** neste período.")
    with st.expander("Ver tabela"):
        st.dataframe(erros[["Método", "Grupo", "MAE", "WAPE"]].sort_values("MAE").style.format(
            {"MAE": lambda v: c.numero(v, 2), "WAPE": lambda v: c.numero(v, 1) + "%"}), hide_index=True, width="stretch")

with disciplina:
    x, y = st.columns([3, 2])
    comp = x.selectbox("Disciplina (digite o código ou o nome)", lista.index, key="disciplina",
                       format_func=lambda i: lista.loc[i, "rotulo"])
    opcoes = [m for m in c.METODOS if m != "RF_pre"]
    rival = y.selectbox("Comparar com", opcoes, index=opcoes.index("media_movel"), key="rival",
                        format_func=lambda m: c.METODOS[m][0])
    info = lista.loc[comp]
    st.caption(f"{info['unidade']} · {info['semestres']} semestres avaliados, de 16 no teste. "
               "A lista começa pelas disciplinas com mais semestres de teste e, entre elas, pelas maiores.")

    so_ela = dados[dados["comp"] == comp]
    erros_ela = c.erro_por_metodo(so_ela)["MAE"]
    nome_rival = c.METODOS[rival][0]
    a, b, d = st.columns(3)
    a.metric("Matrículas por semestre (média)", c.numero(so_ela["y"].mean(), 1))
    b.metric("Erro médio: Random Forest + pré-req.", c.numero(erros_ela["RF_pre"], 1))
    d.metric(f"Erro médio: {nome_rival}", c.numero(erros_ela[rival], 1))

    nomes_series = ["Matrículas reais", c.METODOS["RF_pre"][0], nome_rival]
    base = alt.Chart(c.serie(dados, comp, ["RF_pre", rival])).transform_calculate(
        rotulo=br("datum['Matrículas']", 1)).encode(
        x=alt.X("Semestre:O", sort=c.eixo_semestres(dados), title=None, axis=alt.Axis(labelAngle=-45)),
        y=alt.Y("Matrículas:Q", title="Matrículas", scale=alt.Scale(zero=True), axis=alt.Axis(tickCount=5, labelExpr=br("datum.value"))),
        color=alt.Color("Série:N", title=None, sort=nomes_series, legend=alt.Legend(orient="top", labelLimit=260),
                        scale=alt.Scale(domain=nomes_series, range=[TEXTO, AZUL, VERDE])),
        tooltip=["Série:N", "Semestre:O", alt.Tooltip("rotulo:N", title="Matrículas")],
    )
    # A comparação é tracejada, para não depender só da cor
    linhas = base.mark_line(strokeWidth=2.5).encode(strokeDash=alt.condition(
        alt.datum["Série"] == nome_rival, alt.value([6, 4]), alt.value([1, 0])))
    pontos = base.transform_filter("isValid(datum['Matrículas'])").mark_point(size=65, filled=True, opacity=1)
    mostrar("serie", (linhas + pontos).properties(height=360))

    if abs(erros_ela["RF_pre"] - erros_ela[rival]) < 0.05:
        st.info("Nesta disciplina, os dois métodos praticamente empatam.")
    elif erros_ela["RF_pre"] < erros_ela[rival]:
        st.info(f"Nesta disciplina, o Random Forest + pré-req. errou menos que o método **{nome_rival}**.")
    else:
        st.info(f"Nesta disciplina, o método **{nome_rival}** errou menos que o Random Forest + pré-req.")
    st.caption("Não há teste entre 2020 e 2023, por falhas na coleta e pela suspensão das aulas. "
               "Um semestre também fica vazio se a disciplina não foi ofertada ou não tinha histórico suficiente para a previsão.")

with efeito:
    faixas = c.ganho_por_faixa(dados)
    faixas["Faixa"] = ["1 (quase não mudou)", "2", "3", "4", "5 (mudou muito)"]
    st.subheader("Quanto o erro cai quando o modelo conhece os pré-requisitos")
    st.caption("Previsões divididas em 5 grupos de tamanho parecido, conforme a mudança no número de alunos "
               "nos pré-requisitos desde a última oferta. Redução do erro do Random Forest, em %.")
    mostrar("faixas", barras(faixas, "ganho_pct", "Faixa", alt.value(AZUL), 1, "Redução do erro (%)", 40))
    st.write(f"Quando os pré-requisitos quase não mudam, o ganho é de só **{c.numero(faixas['ganho_pct'].iloc[0], 1)}%**. "
             f"Nos outros grupos, fica entre **{c.numero(faixas['ganho_pct'].iloc[1:].min(), 1)}%** e "
             f"**{c.numero(faixas['ganho_pct'].iloc[1:].max(), 1)}%**.")
    with st.expander("Ver tabela"):
        st.dataframe(faixas.rename(columns={"n": "Previsões", "sem_atributo": "Erro sem pré-req.",
                                            "com_atributo": "Erro com pré-req.", "ganho_pct": "Redução (%)"})
                     [["Faixa", "Previsões", "Erro sem pré-req.", "Erro com pré-req.", "Redução (%)"]]
                     .style.format({"Previsões": c.numero, "Erro sem pré-req.": lambda v: c.numero(v, 2),
                                    "Erro com pré-req.": lambda v: c.numero(v, 2), "Redução (%)": lambda v: c.numero(v, 1)}),
                     hide_index=True, width="stretch")

with vagas:
    planos = c.planos_de_vagas(dados)
    ufrn, modelo = planos.loc["cap"], planos.loc["RF_pre"]
    st.subheader("E se as vagas fossem divididas pela previsão?")
    st.caption("Simulação com o mesmo total de vagas da UFRN em cada semestre. Só muda a divisão entre as disciplinas. "
               f"Ficaram fora {len(dados) - len(c.com_vagas_informadas(dados))} casos em que o portal não informou as vagas.")
    a, b = st.columns(2)
    a.metric("Vagas faltantes: modelo", c.numero(modelo["Vagas faltantes"]),
             f"{c.numero((modelo['Vagas faltantes'] / ufrn['Vagas faltantes'] - 1) * 100, 1)}% que no plano da UFRN",
             delta_color="inverse")
    b.metric("Casos em que faltou vaga: modelo", f"{c.numero(modelo['Estouro (%)'], 1)}%",
             f"+{c.numero(modelo['Estouro (%)'] - ufrn['Estouro (%)'], 1)} pontos que no plano da UFRN",
             delta_color="inverse")
    destaque = alt.condition("datum.Plano == 'Random Forest + pré-req.'", alt.value(AZUL), alt.value(NEUTRO))
    a, b = st.columns(2)
    with a:
        st.markdown("**Total de vagas faltantes**")
        mostrar("faltantes", barras(planos, "Vagas faltantes", "Plano", destaque, 0, "Vagas"))
    with b:
        st.markdown("**Casos em que faltou vaga (%)**")
        mostrar("estouro", barras(planos, "Estouro (%)", "Plano", destaque, 1, "% das previsões"))
    st.warning("O modelo deixa menos vagas faltando no total, mas falta vaga em mais casos. "
               "A comparação também favorece a UFRN: a matrícula real já foi limitada pelas vagas que ela abriu.")
    with st.expander("Ver tabela"):
        st.dataframe(planos.style.format({"Vagas faltantes": c.numero, "Vagas ociosas": c.numero,
                                          "Estouro (%)": lambda v: c.numero(v, 1)}), hide_index=True, width="stretch")

st.divider()
st.caption("Estudo retrospectivo, com dados de dados.ufrn.br. Nenhuma previsão foi usada pela universidade.")
