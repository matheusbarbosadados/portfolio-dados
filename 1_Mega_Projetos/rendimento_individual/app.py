from pathlib import Path
import json
import urllib.request
import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------- CONFIGURAÇÕES ----------------
PASTA = Path(__file__).resolve().parent  # pasta do script
ARQ_NACIONAL = PASTA / "02_rendimento_por_faixa.csv"  # visão nacional
ARQ_UF = PASTA / "03_rendimento_por_uf_trimestre.csv"  # visão por UF/trimestre
ARQ_GEOJSON = PASTA / "brasil_estados.geojson"  # malha dos estados (baixada uma vez)
URL_GEOJSON = (
    "https://raw.githubusercontent.com/codeforamerica/click_that_hood/"
    "master/public/data/brazil-states.geojson"
)
FAIXAS = [1600, 2000, 3000, 5000, 8000, 10000, 15000, 30000, 100000]  # faixas

COR_GRAFICO_1 = "#B388FF"   # lilás neon (distribuição por faixa)
COR_GRAFICO_2 = "#00E5FF"   # ciano neon (linhas por UF)
LIMITE_MAPA = 7_000_000     # corta o topo da escala do mapa em 7 milhões

NOMES_VISAO = {
    "renda_trabalho": "Rendimento do trabalho",
    "renda_aposentadoria": "Aposentadoria ou pensão",
    "renda_consolidada": "Ambos",
}

HELP_VISAO = {
    "renda_trabalho": "Apenas rendimento do trabalho (VD4019).",
    "renda_aposentadoria": "Apenas aposentadoria ou pensão (V5004A2).",
    "renda_consolidada": "Trabalho (VD4019) + aposentadoria/pensão (V5004A2). "
    "A PNAD não separa aposentadoria de pensão.",
}

SIGLAS_UF = {
    "Rondônia": "RO", "Acre": "AC", "Amazonas": "AM", "Roraima": "RR",
    "Pará": "PA", "Amapá": "AP", "Tocantins": "TO", "Maranhão": "MA",
    "Piauí": "PI", "Ceará": "CE", "Rio Grande do Norte": "RN",
    "Paraíba": "PB", "Pernambuco": "PE", "Alagoas": "AL", "Sergipe": "SE",
    "Bahia": "BA", "Minas Gerais": "MG", "Espírito Santo": "ES",
    "Rio de Janeiro": "RJ", "São Paulo": "SP", "Paraná": "PR",
    "Santa Catarina": "SC", "Rio Grande do Sul": "RS",
    "Mato Grosso do Sul": "MS", "Mato Grosso": "MT", "Goiás": "GO",
    "Distrito Federal": "DF",
}

st.set_page_config(page_title="Rendimento individual no Brasil — PNAD Contínua 2025", layout="wide")


def fmt(n):
    """Formata número inteiro com ponto de milhar."""
    return f"{int(n):,}".replace(",", ".")


def fmt_reais(n):
    """Formata valor em reais."""
    return f"R$ {fmt(n)}"


@st.cache_data
def carregar_nacional():
    """Carrega o CSV nacional."""
    return pd.read_csv(ARQ_NACIONAL, encoding="utf-8-sig")


@st.cache_data
def carregar_uf():
    """Carrega o CSV por UF e trimestre."""
    return pd.read_csv(ARQ_UF, encoding="utf-8-sig")


@st.cache_data
def carregar_geojson():
    """Baixa (uma vez) e carrega o GeoJSON dos estados brasileiros."""
    if not ARQ_GEOJSON.exists():
        urllib.request.urlretrieve(URL_GEOJSON, ARQ_GEOJSON)
    with open(ARQ_GEOJSON, "r", encoding="utf-8") as f:
        return json.load(f)


def montar_mapa(mapa, geojson, coluna, legenda, vmax):
    """Monta mapa choropleth estático em verde neon, cortando o topo em vmax."""
    fig = px.choropleth(
        mapa,
        geojson=geojson,
        locations="sigla",
        featureidkey="properties.sigla",
        color=coluna,
        color_continuous_scale=[
            [0.0, "#7DF9FF"],
            [0.5, "#1E90FF"],
            [1.0, "#0D2954"],
        ],
        range_color=(0, vmax),
        labels={coluna: legenda},
    )
    fig.update_geos(
        fitbounds=False,
        center={"lat": -14.0, "lon": -52.0},
        projection_scale=4.7,
        visible=False,
        bgcolor="rgba(0,0,0,0)",
    )
    fig.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        dragmode=False,
        height=600,
    )
    fig.update_traces(
        hovertemplate="<b>%{location}</b><br>" + legenda + ": %{z:,.0f}<extra></extra>"
    )
    return fig


if not ARQ_NACIONAL.exists() or not ARQ_UF.exists():
    st.error("CSVs não encontrados. Rode antes os scripts 02 e 03.")
    st.stop()

df_nac = carregar_nacional()
df_uf = carregar_uf()
geojson = carregar_geojson()

st.title("Rendimento individual no Brasil — PNAD Contínua 2025")
st.caption(
    "Fonte: IBGE — PNAD Contínua, 1ª visita, microdados 2025. "
    "Rendimento considerado: trabalho (VD4019) + aposentadoria/pensão (V5004A2). "
    "A PNAD não separa aposentadoria de pensão."
)

st.sidebar.header("Filtros")

visao = st.sidebar.radio(
    "Visão de rendimento",
    options=list(NOMES_VISAO.keys()),
    format_func=lambda k: NOMES_VISAO[k],
    help="Cada visão é calculada separadamente. Veja abaixo:",
)
st.sidebar.caption(f"**{NOMES_VISAO[visao]}** — {HELP_VISAO[visao]}")

faixa_sel = st.sidebar.select_slider(
    "Faixa mínima de renda (R$)",
    options=FAIXAS,
    value=FAIXAS[0],
    format_func=fmt_reais,
)

st.sidebar.divider()
st.sidebar.caption(
    "Para alternar entre tema claro e escuro, use o menu ⋮ (três pontinhos) "
    "no topo direito da página > **Settings** > **Theme**."
)

# ---------------- VISÃO NACIONAL ----------------
st.subheader(f"Pessoas com renda ≥ {fmt_reais(faixa_sel)} — {NOMES_VISAO[visao]}")

filtro_nac = df_nac[(df_nac["visao"] == visao) & (df_nac["faixa_minima"] == faixa_sel)]
if not filtro_nac.empty:
    total = int(filtro_nac["pessoas_estimadas"].sum())
    c1, c2 = st.columns(2)
    c1.metric("Pessoas estimadas", fmt(total))
    c2.metric("Linhas na amostra", fmt(int(filtro_nac["linhas_na_amostra"].sum())))
else:
    st.info("Sem dados para os filtros escolhidos.")

# ---------------- GRÁFICO 1: DISTRIBUIÇÃO POR FAIXA ----------------
serie_visao = df_nac[df_nac["visao"] == visao].copy()
serie_visao["faixa_label"] = serie_visao["faixa_minima"].apply(fmt_reais)
fig1 = px.bar(
    serie_visao,
    x="faixa_label",
    y="pessoas_estimadas",
    title=f"Distribuição de pessoas por faixa mínima — {NOMES_VISAO[visao]}",
    labels={"faixa_label": "Faixa mínima", "pessoas_estimadas": "Pessoas estimadas"},
    color_discrete_sequence=[COR_GRAFICO_1],
)
fig1.update_traces(texttemplate="%{y:,.0f}", textposition="outside", cliponaxis=False)
fig1.update_layout(separators=",.")
st.plotly_chart(fig1, width="stretch")

# ---------------- GRÁFICO 2: LINHAS COMPARANDO UFs ----------------
st.subheader(f"Comparação entre estados — renda ≥ {fmt_reais(faixa_sel)}")

filtro_uf = df_uf[df_uf["faixa_minima"] == faixa_sel].copy()
filtro_uf["uf"] = filtro_uf["uf"].fillna("Não informado")

por_uf = (
    filtro_uf.groupby("uf", as_index=False)["pessoas_estimadas"]
    .sum()
    .sort_values("pessoas_estimadas", ascending=False)
)

fig2 = px.line(
    por_uf,
    x="uf",
    y="pessoas_estimadas",
    markers=True,
    title=f"Pessoas com renda ≥ {fmt_reais(faixa_sel)} por UF (total 2025)",
    labels={"uf": "UF", "pessoas_estimadas": "Pessoas estimadas"},
    color_discrete_sequence=[COR_GRAFICO_2],
)
fig2.update_traces(
    mode="lines+markers+text",
    texttemplate="%{y:,.0f}",
    textposition="top center",
)
fig2.update_layout(separators=",.")
st.plotly_chart(fig2, width="stretch")

# ---------------- GRÁFICO 3: TOP 10 ----------------
st.subheader(f"Top 10 estados com mais pessoas recebendo ≥ {fmt_reais(faixa_sel)}")
ranking = por_uf.head(10).copy()
fig3 = px.bar(
    ranking,
    x="pessoas_estimadas",
    y="uf",
    orientation="h",
    title="Top 10 estados",
    labels={"pessoas_estimadas": "Pessoas estimadas", "uf": "UF"},
)
fig3.update_traces(texttemplate="%{x:,.0f}", textposition="outside", cliponaxis=False)
fig3.update_layout(separators=",.")
st.plotly_chart(fig3, width="stretch")

# ---------------- MAPA 1 + CONSULTA POR ESTADO ----------------
st.subheader("Mapa do Brasil e consulta por estado")
st.caption(
    "O mapa e a consulta ao lado são **independentes** dos filtros do menu lateral. "
    "Mostram o total de 2025 por estado, para a visão **Ambos**."
)

mapa_base = por_uf.copy()
mapa_base["sigla"] = mapa_base["uf"].map(SIGLAS_UF)

col_mapa, col_consulta = st.columns([2, 1])

with col_mapa:
    fig4 = montar_mapa(
        mapa_base,
        geojson,
        coluna="pessoas_estimadas",
        legenda="Pessoas",
        vmax=LIMITE_MAPA,
    )
    st.plotly_chart(fig4, width="stretch", config={"scrollZoom": False, "displayModeBar": False})

with col_consulta:
    estados_disp = sorted(df_uf["uf"].dropna().unique())
    estado_sel = st.selectbox(
        "Escolha um estado",
        options=estados_disp,
        index=estados_disp.index("São Paulo") if "São Paulo" in estados_disp else 0,
    )

    dados_estado = (
        df_uf[df_uf["uf"] == estado_sel]
        .groupby("faixa_minima", as_index=False)["pessoas_estimadas"]
        .sum()
        .sort_values("faixa_minima")
    )

    st.markdown(f"**{estado_sel} — total 2025 (Ambos)**")
    tabela = dados_estado.copy()
    tabela["faixa"] = tabela["faixa_minima"].apply(fmt_reais)
    tabela["pessoas"] = tabela["pessoas_estimadas"].apply(fmt)
    tabela = tabela[["faixa", "pessoas"]].rename(
        columns={"faixa": "Faixa mínima", "pessoas": "Pessoas"}
    )
    st.dataframe(tabela, hide_index=True, width="stretch")

st.caption(
    "Nota metodológica: a PNAD Contínua 2025 não separa aposentadoria de pensão — "
    "ambas estão na mesma variável (V5004A2).\n\n"
    "Os valores são estimativas populacionais obtidas pela aplicação do peso amostral V1032. Não foram incluídos Bolsa Família, "
    "BPC e outros programas assistenciais."
)

# Para rodar no terminal:
# python -m streamlit run app.py