import inspect
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# CONFIGURAÇÕES
# ============================================================
PASTA_RAIZ = Path(__file__).resolve().parent
ARQUIVO_CURSOS = PASTA_RAIZ / "saidas" / "cursos_consolidado.csv"
ARQUIVO_CAGED = PASTA_RAIZ / "saidas" / "caged_completo_limpo.csv"

COR_TI = {"escuro": "#00E5FF", "claro": "#00ACC1"}
COR_RH = {"escuro": "#B388FF", "claro": "#7C4DFF"}
TEMAS = {
    "escuro": {
        "fundo": "#0E1117", "texto": "#FAFAFA", "painel": "#1A1F2B", "campo": "#262C3A",
        "destaque": "#B388FF", "texto_destaque": "#0E1117",
        "linha_2026": "#3A4152", "texto_2026": "#FAFAFA",
        "linha_2027": "#11141B", "texto_2027": "#FAFAFA",
    },
    "claro": {
        "fundo": "#FFFFFF", "texto": "#1F2430", "painel": "#F3F4F8", "campo": "#FFFFFF",
        "destaque": "#7C4DFF", "texto_destaque": "#FFFFFF",
        "linha_2026": "#C9CDD8", "texto_2026": "#1F2430",
        "linha_2027": "#1F2430", "texto_2027": "#FFFFFF",
    },
}
NOME_TEMAS = {"Escuro": "escuro", "Claro": "claro"}
NAO_INFORMADO = "Não informado"
ROTULOS = {
    "area": "Área", "ano": "Ano", "QT_MAT": "Matrículas", "QT_ING": "Ingressantes",
    "SG_UF": "Estado", "admissoes": "Admissões", "desligamentos": "Desligamentos",
    "saldo": "Saldo", "media_mensal": "Admissões por mês (média)",
    "inscricoes_por_vaga": "Inscrições por vaga", "data": "Mês", "ocupacao": "Ocupação",
}
CONFIG_GRAFICO = {
    "displaylogo": False,
    "scrollZoom": False,
    "modeBarButtonsToRemove": [
        "zoom2d", "pan2d", "select2d", "lasso2d", "zoomIn2d", "zoomOut2d",
        "autoScale2d", "resetScale2d",
    ],
}
MODALIDADES = {1: "Presencial", 2: "A distância"}
ANOS_PROJECAO = [2026, 2027]

COLUNAS_CURSOS = [
    "SG_UF", "TP_MODALIDADE_ENSINO", "QT_VG_TOTAL", "QT_INSCRITO_TOTAL",
    "QT_ING", "QT_MAT", "QT_CONC", "area", "ano",
]
COLUNAS_SOMA_CURSOS = ["QT_VG_TOTAL", "QT_INSCRITO_TOTAL", "QT_ING", "QT_MAT", "QT_CONC"]

NOTA_CURSOS = (
    "Fonte: INEP, Censo da Educação Superior. Área definida pelo código CINE "
    "(RH = 0413G07; TI = códigos de computação e tecnologia)."
)
NOTA_CAGED = (
    "Fonte: Novo CAGED (emprego formal). Área definida pelo código CBO "
    "(TI = famílias 2122, 2123, 2124, 3171; RH = Analista de RH 252405, "
    "Auxiliar de Pessoal 411030 e Analista de Folha de Pagamento 413105)."
)



# ============================================================
# CARGA DE DADOS
# ============================================================
@st.cache_data
def carregar_cursos(versao):
    df = pd.read_csv(ARQUIVO_CURSOS, usecols=COLUNAS_CURSOS)
    df["modalidade"] = df["TP_MODALIDADE_ENSINO"].map(MODALIDADES).fillna("Outra")
    df["SG_UF"] = df["SG_UF"].fillna(NAO_INFORMADO)
    return df


@st.cache_data
def carregar_caged(versao):
    df = pd.read_csv(ARQUIVO_CAGED, dtype={"cbo_2002": str})
    df["data"] = pd.to_datetime(
        dict(year=df["ano"], month=df["mes"], day=1)
    )
    return df


# ============================================================
# TEMA E GRÁFICOS
# ============================================================
def cores_do_tema(tema):
    return {"TI": COR_TI[tema], "RH": COR_RH[tema]}


def aplicar_tema(tema):
    cores = TEMAS[tema]
    css = """
    <style>
    .stApp, header[data-testid="stHeader"] { background-color: FUNDO; color: TEXTO; }
    [data-testid="stDecoration"], [data-testid="stElementToolbar"] { display: none; }
    [data-testid="stSidebar"], [data-testid="stSidebar"] > div { background-color: PAINEL; }
    .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp li,
    .stApp span, .stApp label *, [data-testid="stToolbar"] * { color: TEXTO; }
    [data-testid="stMetric"] {
        background-color: PAINEL; padding: 12px 16px; border-radius: 10px;
    }
    [data-testid="stMetricValue"], [data-testid="stMetricValue"] *,
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * { color: TEXTO !important; }
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
        color: TEXTO !important; opacity: 0.85;
    }
    [data-testid="stAlert"] { background-color: PAINEL; }
    [data-testid="stAlert"] * { color: TEXTO !important; }
    div[data-baseweb="select"] > div { background-color: CAMPO; color: TEXTO; }
    div[data-baseweb="select"] input { color: TEXTO; }
    div[data-baseweb="popover"], div[data-baseweb="popover"] ul,
    div[data-baseweb="popover"] li { background-color: CAMPO !important; color: TEXTO !important; }
    [data-testid="stMultiSelectTagsContainer"] span { background-color: DESTAQUE !important; color: TEXTODESTAQUE !important; }
    [data-testid="stMultiSelectTagsContainer"] svg { fill: TEXTODESTAQUE !important; }
    button[data-baseweb="tab"] p { color: TEXTO; }
    .tabela-proj { width: 100%; border-collapse: collapse; margin-top: 8px; }
    .tabela-proj th { background-color: DESTAQUE; color: TEXTODESTAQUE;
        text-align: left; padding: 8px 12px; }
    .tabela-proj td { padding: 8px 12px; }
    .tabela-proj tr.ano2026 td { background-color: LINHA2026; color: TEXTO2026; }
    .tabela-proj tr.ano2027 td { background-color: LINHA2027; color: TEXTO2027; }
    </style>
    """
    trocas = {
        "TEXTODESTAQUE": cores["texto_destaque"], "DESTAQUE": cores["destaque"],
        "LINHA2026": cores["linha_2026"], "TEXTO2026": cores["texto_2026"],
        "LINHA2027": cores["linha_2027"], "TEXTO2027": cores["texto_2027"],
        "FUNDO": cores["fundo"], "TEXTO": cores["texto"],
        "PAINEL": cores["painel"], "CAMPO": cores["campo"],
    }
    for chave, valor in trocas.items():
        css = css.replace(chave, valor)
    st.markdown(css, unsafe_allow_html=True)


def estilizar(fig, tema, titulo):
    cores = TEMAS[tema]
    fig.update_layout(
        title=titulo,
        template="plotly_dark" if tema == "escuro" else "plotly_white",
        paper_bgcolor=cores["fundo"],
        plot_bgcolor=cores["fundo"],
        font_color=cores["texto"],
        legend_title_text="",
        margin=dict(l=10, r=10, t=60, b=10),
        dragmode=False,
    )
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def rotular_acima(fig, tema):
    fig.update_traces(
        textposition="outside", cliponaxis=False, constraintext="none",
        textfont=dict(color=TEMAS[tema]["texto"]),
    )
    return fig


def mostrar(fig):
    parametros = inspect.signature(st.plotly_chart).parameters
    if "width" in parametros:
        st.plotly_chart(fig, width="stretch", theme=None, config=CONFIG_GRAFICO)
    else:
        st.plotly_chart(fig, use_container_width=True, theme=None, config=CONFIG_GRAFICO)


def tabela_html(df):
    linhas = ["<table class='tabela-proj'><thead><tr>"]
    linhas += [f"<th>{coluna}</th>" for coluna in df.columns]
    linhas.append("</tr></thead><tbody>")
    for _, linha in df.iterrows():
        linhas.append(f"<tr class='ano{int(linha['Ano'])}'>")
        linhas.append(f"<td>{linha['Indicador']}</td><td>{linha['Área']}</td>")
        linhas.append(f"<td>{int(linha['Ano'])}</td><td>{formatar_numero(linha['Valor projetado'])}</td>")
        linhas.append("</tr>")
    linhas.append("</tbody></table>")
    return "".join(linhas)


def formatar_numero(valor):
    return f"{valor:,.0f}".replace(",", ".")


def formatar_decimal(valor):
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ============================================================
# CÁLCULOS
# ============================================================
def filtrar_cursos(df, ufs, modalidades, anos=None):
    df = df[df["SG_UF"].isin(ufs) & df["modalidade"].isin(modalidades)]
    if anos is not None:
        df = df[df["ano"].isin(anos)]
    return df


def resumir_cursos(df):
    resumo = df.groupby(["ano", "area"], as_index=False)[COLUNAS_SOMA_CURSOS].sum()
    resumo["inscricoes_por_vaga"] = resumo["QT_INSCRITO_TOTAL"] / resumo["QT_VG_TOTAL"]
    return resumo


def resumir_caged(df):
    resumo = df.groupby(["ano", "area"], as_index=False)[
        ["admissoes", "desligamentos", "saldo"]
    ].sum()
    meses = df.groupby("ano")["mes"].nunique().rename("meses").reset_index()
    resumo = resumo.merge(meses, on="ano")
    resumo["media_mensal"] = resumo["admissoes"] / resumo["meses"]
    resumo["admissoes_por_desligamento"] = resumo["admissoes"] / resumo["desligamentos"]
    return resumo


def projetar(anos, valores, alvos):
    coeficientes = np.polyfit(anos, valores, 1)
    return [max(0, float(np.polyval(coeficientes, alvo))) for alvo in alvos]


def montar_projecao(resumo, coluna_ano, coluna_valor):
    linhas = []
    for area, grupo in resumo.groupby("area"):
        grupo = grupo.sort_values(coluna_ano)
        if len(grupo) < 3:
            continue
        previsto = projetar(grupo[coluna_ano], grupo[coluna_valor], ANOS_PROJECAO)
        for ano, valor in zip(ANOS_PROJECAO, previsto):
            linhas.append({"ano": ano, "area": area, "valor": valor, "tipo": "Projeção"})
        for ano, valor in zip(grupo[coluna_ano], grupo[coluna_valor]):
            linhas.append({"ano": int(ano), "area": area, "valor": float(valor), "tipo": "Real"})
    return pd.DataFrame(linhas)


def grafico_projecao(tabela, tema, titulo):
    cores = cores_do_tema(tema)
    fig = go.Figure()
    for area in ["TI", "RH"]:
        dados = tabela[tabela["area"] == area].sort_values("ano")
        reais = dados[dados["tipo"] == "Real"]
        previstos = dados[dados["tipo"] == "Projeção"]
        fig.add_trace(go.Scatter(
            x=reais["ano"], y=reais["valor"], mode="lines+markers",
            name=f"{area} (real)", line=dict(color=cores[area]),
        ))
        ligacao_x = [reais["ano"].max()] + list(previstos["ano"])
        ligacao_y = [reais.loc[reais["ano"].idxmax(), "valor"]] + list(previstos["valor"])
        fig.add_trace(go.Scatter(
            x=ligacao_x, y=ligacao_y, mode="lines+markers",
            name=f"{area} (projeção)", line=dict(color=cores[area], dash="dash"),
        ))
    fig.update_xaxes(dtick=1)
    return estilizar(fig, tema, titulo)


# ============================================================
# ABAS
# ============================================================
def barras_agrupadas(dados, x, y, tema, titulo, cores, formato=".3s"):
    fig = px.bar(
        dados, x=x, y=y, color="area", barmode="group",
        color_discrete_map=cores, text_auto=formato, labels=ROTULOS,
    )
    if x == "ano":
        fig.update_xaxes(dtick=1)
    rotular_acima(fig, tema)
    maximo = max(0, dados[y].max())
    minimo = min(0, dados[y].min())
    fig.update_yaxes(range=[minimo * 1.3, maximo * 1.18])
    if minimo < 0:
        fig.update_xaxes(anchor="free", position=0)
    return estilizar(fig, tema, titulo)


def barras_ocupacoes(df, coluna, area, tema, cores):
    dados = (
        df[df["area"] == area]
        .groupby("ocupacao", as_index=False)[coluna]
        .sum()
        .nlargest(10, coluna)
        .sort_values(coluna)
    )
    fig = px.bar(
        dados, x=coluna, y="ocupacao", orientation="h", text_auto=".3s",
        color_discrete_sequence=[cores[area]], labels=ROTULOS,
    )
    rotular_acima(fig, tema)
    fig.update_xaxes(range=[0, dados[coluna].max() * 1.15])
    return fig


def aba_cursos(df_cursos, tema):
    cores = cores_do_tema(tema)
    resumo = resumir_cursos(df_cursos)
    if resumo.empty:
        st.warning("Nenhum dado para os filtros escolhidos.")
        return

    ultimo = int(resumo["ano"].max())
    atual = resumo[resumo["ano"] == ultimo].set_index("area")
    anterior = resumo[resumo["ano"] == ultimo - 1].set_index("area")

    def variacao(area):
        if area in anterior.index and anterior.loc[area, "QT_MAT"] > 0:
            valor = (atual.loc[area, "QT_MAT"] / anterior.loc[area, "QT_MAT"] - 1) * 100
            return f"{valor:+.1f}%".replace(".", ",")
        return None

    st.subheader(f"Interesse pelos cursos superiores em {ultimo}")
    colunas = st.columns(4)
    if "TI" in atual.index:
        colunas[0].metric(
            "Matrículas TI", formatar_numero(atual.loc["TI", "QT_MAT"]), variacao("TI"),
            help="Alunos matriculados em cursos de TI. A variação compara com o ano anterior.",
        )
    if "RH" in atual.index:
        colunas[1].metric(
            "Matrículas RH", formatar_numero(atual.loc["RH", "QT_MAT"]), variacao("RH"),
            help="Alunos matriculados em cursos de RH. A variação compara com o ano anterior.",
        )
    if {"TI", "RH"} <= set(atual.index):
        razao = atual.loc["TI", "QT_MAT"] / atual.loc["RH", "QT_MAT"]
        colunas[2].metric(
            "TI ÷ RH (matrículas)", formatar_decimal(razao) + "x",
            help="Quantas matrículas de TI existem para cada 1 matrícula de RH.",
        )
        colunas[3].metric(
            "Inscrições por vaga (TI | RH)",
            f"{formatar_decimal(atual.loc['TI', 'inscricoes_por_vaga'])} | "
            f"{formatar_decimal(atual.loc['RH', 'inscricoes_por_vaga'])}",
            help="Inscrições divididas pelas vagas oferecidas. Abaixo de 1 significa que "
                 "sobram vagas. Acima de 1, há mais inscrições do que vagas.",
        )

    esquerda, direita = st.columns(2)
    with esquerda:
        mostrar(barras_agrupadas(resumo, "ano", "QT_MAT", tema, "Matrículas por ano", cores))
        st.caption("**Matrículas por ano:** alunos matriculados no ano. " + NOTA_CURSOS)
    with direita:
        mostrar(barras_agrupadas(resumo, "ano", "QT_ING", tema, "Ingressantes por ano", cores))
        st.caption(
            "**Ingressantes por ano:** pessoas que entraram agora nos cursos. "
            "É o melhor sinal de interesse novo, porque não conta quem já estudava."
        )

    esquerda, direita = st.columns(2)
    with esquerda:
        fig = px.line(
            resumo, x="ano", y="inscricoes_por_vaga", color="area", markers=True,
            color_discrete_map=cores, text="inscricoes_por_vaga", labels=ROTULOS,
        )
        fig.update_traces(texttemplate="%{text:.2f}", textposition="top center",
                          textfont=dict(color=TEMAS[tema]["texto"]))
        fig.update_xaxes(dtick=1)
        mostrar(estilizar(fig, tema, "Inscrições por vaga"))
        st.caption(
            "**Inscrições por vaga:** inscrições divididas pelas vagas. Abaixo de 1, sobram vagas. "
            "Uma pessoa pode se inscrever em mais de um curso, então não é o número de candidatos."
        )
    with direita:
        por_uf = df_cursos[(df_cursos["ano"] == ultimo) & (df_cursos["SG_UF"] != NAO_INFORMADO)]
        por_uf = por_uf.groupby(["SG_UF", "area"], as_index=False)["QT_MAT"].sum()
        maiores = por_uf.groupby("SG_UF")["QT_MAT"].sum().nlargest(8).index
        por_uf = por_uf[por_uf["SG_UF"].isin(maiores)]
        mostrar(barras_agrupadas(
            por_uf, "SG_UF", "QT_MAT", tema, f"8 estados com mais matrículas em {ultimo}", cores,
        ))
        st.caption(
            "**Estados:** os 8 com mais matrículas, somando TI e RH. Cursos a distância podem "
            "aparecer no estado registrado no Censo, que nem sempre é onde o aluno mora."
        )


def aba_caged(df_caged, tema):
    cores = cores_do_tema(tema)
    resumo = resumir_caged(df_caged)
    if resumo.empty:
        st.warning("Nenhum dado para os filtros escolhidos.")
        return

    ultimo = int(resumo["ano"].max())
    atual = resumo[resumo["ano"] == ultimo].set_index("area")
    meses = int(atual["meses"].iloc[0])

    st.subheader(f"Mercado de trabalho formal em {ultimo}")
    if meses < 12:
        st.info(
            f"{ultimo} tem só {meses} meses de dados. Por isso os gráficos "
            "usam a média mensal de admissões para comparar com anos completos."
        )
    colunas = st.columns(4)
    if "TI" in atual.index:
        colunas[0].metric("Admissões TI", formatar_numero(atual.loc["TI", "admissoes"]))
        colunas[1].metric("Saldo TI", formatar_numero(atual.loc["TI", "saldo"]),
                          help="Admissões menos desligamentos. Positivo = entrou mais gente do que saiu.")
    if "RH" in atual.index:
        colunas[2].metric("Admissões RH", formatar_numero(atual.loc["RH", "admissoes"]))
        colunas[3].metric("Saldo RH", formatar_numero(atual.loc["RH", "saldo"]),
                          help="Admissões menos desligamentos. Negativo = saiu mais gente do que entrou.")

    esquerda, direita = st.columns(2)
    with esquerda:
        mostrar(barras_agrupadas(resumo, "ano", "media_mensal", tema, "Média mensal de admissões", cores))
        st.caption("**Média mensal de admissões:** admissões do ano divididas pelos meses com dados. " + NOTA_CAGED)
    with direita:
        mostrar(barras_agrupadas(resumo, "ano", "saldo", tema, "Saldo de empregos no ano", cores))
        st.caption(
            "**Saldo de empregos:** admissões menos desligamentos dentro de cada área. "
            "Saldo negativo = saiu mais gente do que entrou. Em 2026 o saldo é parcial."
        )

    mensal = df_caged.groupby(["data", "area"], as_index=False)["admissoes"].sum()
    fig = px.line(
        mensal, x="data", y="admissoes", color="area", markers=True,
        color_discrete_map=cores, labels=ROTULOS,
    )
    mostrar(estilizar(fig, tema, "Admissões mês a mês"))
    st.caption("**Admissões mês a mês:** mostra a sazonalidade, isto é, como o ritmo de contratação muda ao longo do ano.")

    st.markdown("**Ocupações com mais admissões e desligamentos**")
    area_escolhida = st.radio("Área", ["TI", "RH"], horizontal=True, key="area_ocupacoes")
    fig = barras_ocupacoes(df_caged, "admissoes", area_escolhida, tema, cores)
    mostrar(estilizar(fig, tema, f"10 ocupações de {area_escolhida} com mais admissões"))
    
    # Linha separadora entre os dois gráficos de ocupações
    st.markdown(f"<hr style='border: 1px solid {TEMAS[tema]['texto']}'>", unsafe_allow_html=True)    
    
    fig = barras_ocupacoes(df_caged, "desligamentos", area_escolhida, tema, cores)
    mostrar(estilizar(fig, tema, f"10 ocupações de {area_escolhida} com mais desligamentos"))
    st.caption(
        "**Ocupações:** soma nos anos selecionados. Desligamentos incluem demissões, "
        "pedidos de demissão e fim de contrato."
    )

def colorir_linha(linha, tema):
    cores = TEMAS[tema]
    ano = int(linha["Ano"])
    estilo = f"background-color: {cores[f'linha_{ano}']}; color: {cores[f'texto_{ano}']}"
    return [estilo] * len(linha)

def aba_projecao(df_cursos_todos_anos, df_caged_completo, tema):
    st.subheader("Projeção simples para 2026 e 2027")
    st.warning(
        "Cada área tem só 3 anos completos (2023 a 2025). A linha tracejada é uma "
        "tendência linear simples e serve para indicar a direção. Não é uma previsão exata."
    )

    resumo_cursos = resumir_cursos(df_cursos_todos_anos)
    tabela_cursos = montar_projecao(resumo_cursos, "ano", "QT_MAT")

    resumo_caged = resumir_caged(df_caged_completo)
    resumo_caged = resumo_caged[resumo_caged["meses"] == 12]
    tabela_caged = montar_projecao(resumo_caged, "ano", "admissoes")

    esquerda, direita = st.columns(2)
    with esquerda:
        if tabela_cursos.empty:
            st.info("Dados insuficientes de cursos para projetar.")
        else:
            mostrar(grafico_projecao(tabela_cursos, tema, "Matrículas: real e projeção"))
            st.caption("**Matrículas:** usa os filtros de estado e modalidade da barra lateral. " + NOTA_CURSOS)
    with direita:
        if tabela_caged.empty:
            st.info("Dados insuficientes do CAGED para projetar.")
        else:
            mostrar(grafico_projecao(tabela_caged, tema, "Admissões: real e projeção"))
            st.caption("**Admissões:** usa só anos completos do CAGED. " + NOTA_CAGED)

    tabelas = []
    for nome, tabela in [("Matrículas", tabela_cursos), ("Admissões", tabela_caged)]:
        if not tabela.empty:
            previstos = tabela[tabela["tipo"] == "Projeção"].copy()
            previstos["indicador"] = nome
            tabelas.append(previstos)
    if tabelas:
        saida = pd.concat(tabelas)[["indicador", "area", "ano", "valor"]]
        saida = saida.sort_values(["indicador", "ano", "area"]).reset_index(drop=True)
        saida["valor"] = saida["valor"].round(0).astype(int)
        saida = saida.rename(columns={
            "indicador": "Indicador", "area": "Área", "ano": "Ano", "valor": "Valor projetado",
        })
        estilo = saida.style.apply(lambda linha: colorir_linha(linha, tema), axis=1)
        st.dataframe(
            estilo, hide_index=True,
            column_config={"Valor projetado": st.column_config.NumberColumn(format="localized")},
        )


def aba_metodologia():
    st.subheader("Como ler este painel")
    st.markdown(
        """
**Duas perguntas, duas fontes**
- **O que as pessoas procuram?** Vem do Censo da Educação Superior (INEP): matrículas, ingressantes e inscrições por vaga em cursos de TI e de RH.
- **Onde há oportunidades?** Vem do Novo CAGED: admissões, desligamentos e saldo de empregos formais em ocupações de TI e de RH.

**O que o painel não mede**
- **Facilidade de entrar na área** não é medida diretamente. Admissões e saldo são indicadores de oportunidade, e não dizem sozinhos se é fácil ou difícil conseguir a vaga.
- **Efeito da inteligência artificial** não aparece nos dados e não pode ser separado de outros fatores.
- **Empregos informais e vagas abertas** não entram: o CAGED só registra contratos formais já realizados.

**Cuidados com os dados**
- O RH inclui Departamento Pessoal (Auxiliar de Pessoal e Analista de Folha), além do Analista de RH. Não inclui diretores nem gerentes.
- Os totais de matrículas de cada ano foram conferidos com os valores calculados na limpeza. O arquivo de 2025 do INEP vem com menos linhas por ser mais agregado, mas os totais batem.
- Linhas sem estado informado entram nos totais e ficam de fora apenas do ranking de estados.
- O CAGED de 2026 vai só até abril. Para comparar com anos completos, o painel usa a média mensal.
- O CAGED não traz estado, então os filtros de estado e modalidade valem só para os cursos.
- A projeção usa 3 pontos por área e deve ser lida como direção, não como previsão.
        """
    )


# ============================================================
# PRINCIPAL
# ============================================================
def main():
    st.set_page_config(page_title="RH vs TI", layout="wide")

    if not ARQUIVO_CURSOS.exists() or not ARQUIVO_CAGED.exists():
        st.error("Arquivos de dados não encontrados na pasta saidas. Rode as etapas 02 e 03 antes.")
        st.stop()

    cursos = carregar_cursos(ARQUIVO_CURSOS.stat().st_mtime)
    caged = carregar_caged(ARQUIVO_CAGED.stat().st_mtime)
    
    st.sidebar.title("Filtros")
    nome_tema = st.sidebar.radio("Tema", list(NOME_TEMAS), horizontal=True)
    tema = NOME_TEMAS[nome_tema]
    aplicar_tema(tema)

    st.sidebar.markdown("**Cursos (INEP)**")
    anos_cursos = st.sidebar.multiselect(
        "Anos (cursos)", sorted(cursos["ano"].unique()), default=sorted(cursos["ano"].unique()), key="anos_cursos"
    )
    ufs = st.sidebar.multiselect(
        "Estados", sorted(cursos["SG_UF"].unique()),
        default=sorted(cursos["SG_UF"].unique()), key="ufs",
    )
    modalidades = st.sidebar.multiselect(
        "Modalidade", sorted(cursos["modalidade"].unique()),
        default=sorted(cursos["modalidade"].unique()), key="modalidades",
    )

    st.sidebar.markdown("**Mercado (CAGED)**")
    anos_caged = st.sidebar.multiselect(
        "Anos (CAGED)", sorted(caged["ano"].unique()), default=sorted(caged["ano"].unique()), key="anos_caged"
    )

    st.title("RH vs TI: interesse e oportunidades")
    st.caption("Comparação entre as áreas de Recursos Humanos e Tecnologia da Informação, 2023 a 2026.")

    cursos_filtrados = filtrar_cursos(cursos, ufs, modalidades, anos_cursos)
    cursos_para_projecao = filtrar_cursos(cursos, ufs, modalidades)
    caged_filtrado = caged[caged["ano"].isin(anos_caged)]

    abas = st.tabs(["Interesse (cursos)", "Mercado (CAGED)", "Projeção", "Metodologia"])
    with abas[0]:
        aba_cursos(cursos_filtrados, tema)
    with abas[1]:
        aba_caged(caged_filtrado, tema)
    with abas[2]:
        aba_projecao(cursos_para_projecao, caged, tema)
    with abas[3]:
        aba_metodologia()


    st.markdown(
        """
        <style>
        .creditos {
            text-align: center; margin-top: 48px; padding: 20px 0;
            border-top: 1px solid rgba(128,128,128,0.2);
            font-size: 14px; opacity: 0.85;
        }
        .creditos a { color: #00E5FF; text-decoration: none; font-weight: 600; }
        .creditos a:hover { text-decoration: underline; }
        </style>
        <div class="creditos">
            Desenvolvido por Matheus Barbosa | Projeto Python + IA |
            <a href="https://github.com/matheusbarbosadados" target="_blank">Acesse meu GitHub</a>
        </div>
        """,
        unsafe_allow_html=True,
    )

if __name__ == "__main__":
    main()
    
# streamlit run app_Humanas_vs_Tecnologia.py  