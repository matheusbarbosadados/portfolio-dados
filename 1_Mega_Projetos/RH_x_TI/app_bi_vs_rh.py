import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# ============================================================
# CONFIGURAÇÕES
# ============================================================
PASTA_RAIZ = Path(__file__).resolve().parent  # pasta "10. RH vs TI"
ARQUIVO_DADOS = PASTA_RAIZ / "saidas" / "dados_bi_vs_rh.csv"
sys.path.insert(0, str(PASTA_RAIZ))  # permite importar o app_v2.py

from app_Humanas_vs_Tecnologia import (  # noqa: E402  (estilo do painel principal)
    COR_RH, COR_TI, NOME_TEMAS, aplicar_tema, barras_agrupadas,
    barras_ocupacoes, estilizar, formatar_numero, mostrar,
)

ORDEM_GRUPOS = ["Dados e BI", "Desenvolvimento", "RH"]
COR_NEGOCIOS = {"escuro": "#FFB74D", "claro": "#F57C00"}
COR_DESENVOLVIMENTO = {"escuro": "#90A4AE", "claro": "#607D8B"}
NOTA_CAGED = (
    "Fonte: Novo CAGED (emprego formal). Dados e BI = CBO 212305, 211220 e 142330; "
    "Desenvolvimento = 212405; RH = 252405, 411030 e 413105."
)


# ============================================================
# CARGA DE DADOS
# ============================================================
@st.cache_data
def carregar_dados(versao):
    """Lê o arquivo gerado na etapa 07 (só anos completos, 2023 a 2025)."""
    df = pd.read_csv(ARQUIVO_DADOS, dtype={"cbo_2002": str})
    df = df[df["ano"] <= 2025]
    df["area"] = df["grupo"].replace(
    {"Dados técnico": "Dados e BI", "Negócios": "Dados e BI"}
    )
    return df


# ============================================================
# CÁLCULOS
# ============================================================
def cores_dos_grupos(tema):
    """Cores de cada grupo, no tema escolhido."""
    return {
        "Dados e BI": COR_TI[tema],
        "Desenvolvimento": COR_DESENVOLVIMENTO[tema],
        "RH": COR_RH[tema],
    }

def resumir(df):
    """Soma por ano e grupo e calcula média mensal e saldo em %."""
    resumo = df.groupby(["ano", "area"], as_index=False)[
        ["admissoes", "desligamentos", "saldo"]
    ].sum()
    meses = df.groupby("ano")["mes"].nunique().rename("meses").reset_index()
    resumo = resumo.merge(meses, on="ano")
    resumo["media_mensal"] = resumo["admissoes"] / resumo["meses"]
    resumo["saldo_pct"] = resumo["saldo"] / resumo["admissoes"] * 100
    return resumo


def formatar_percentual(valor):
    """Formata como +8,1%."""
    return f"{valor:+.1f}%".replace(".", ",")


# ============================================================
# ABAS
# ============================================================
def aba_mercado(df, tema):
    cores = cores_dos_grupos(tema)
    resumo = resumir(df)
    if resumo.empty:
        st.warning("Nenhum dado para os filtros escolhidos.")
        return

    completos = resumo[resumo["meses"] == 12]
    parciais = resumo[resumo["meses"] < 12]
    if not parciais.empty:
        anos_parciais = ", ".join(str(int(a)) for a in sorted(parciais["ano"].unique()))
        meses = int(parciais["meses"].iloc[0])
        st.info(
            f"{anos_parciais} tem só {meses} meses de dados. Por isso o gráfico de "
            "saldo em % usa só anos completos, e o de admissões usa a média mensal."
        )

    if not completos.empty:
        ultimo = int(completos["ano"].max())
        atual = completos[completos["ano"] == ultimo].set_index("area")
        st.subheader(f"Saldo em % das admissões em {ultimo}")
        colunas = st.columns(4)
        for coluna, grupo in zip(colunas, ORDEM_GRUPOS):
            if grupo in atual.index:
                coluna.metric(
                    grupo, formatar_percentual(atual.loc[grupo, "saldo_pct"]),
                    help="Saldo (admissões menos desligamentos) dividido pelas admissões. "
                         "Positivo = a área contratou mais do que desligou.",
                )

    esquerda, direita = st.columns(2)
    with esquerda:
        if completos.empty:
            st.info("Sem ano completo nos filtros escolhidos.")
        else:
            mostrar(barras_agrupadas(
                completos, "ano", "saldo_pct", tema,
                "Saldo em % das admissões (anos completos)", cores, ".1f",
            ))
            st.caption(
                "**Saldo em % das admissões:** permite comparar grupos de tamanhos muito "
                "diferentes. Acima de zero, a área cresceu no mercado formal. " + NOTA_CAGED
            )
    with direita:
        mostrar(barras_agrupadas(
            resumo, "ano", "media_mensal", tema, "Média mensal de admissões", cores,
        ))
        st.caption(
            "**Média mensal de admissões:** admissões do ano divididas pelos meses com dados. "
            "Mostra o tamanho de cada grupo."
        )

    mostrar(barras_agrupadas(resumo, "ano", "saldo", tema, "Saldo de empregos no ano", cores))
    st.caption(
        "**Saldo de empregos:** admissões menos desligamentos. Os grupos têm tamanhos muito "
        "diferentes, então compare também o saldo em %. O saldo de anos parciais é parcial."
    )


def aba_ocupacoes(df, tema):
    cores = cores_dos_grupos(tema)
    grupos = [g for g in ORDEM_GRUPOS if g in df["area"].unique()]
    if not grupos:
        st.warning("Nenhum dado para os filtros escolhidos.")
        return

    grupo = st.radio("Grupo", grupos, horizontal=True, key="grupo_ocupacoes")
    fig = barras_ocupacoes(df, "admissoes", grupo, tema, cores)
    mostrar(estilizar(fig, tema, f"Ocupações de {grupo} com mais admissões"))

    tabela = (
        df[df["area"] == grupo]
        .groupby(["cbo_2002", "ocupacao"], as_index=False)[["admissoes", "desligamentos", "saldo"]]
        .sum()
        .sort_values("admissoes", ascending=False)
        .rename(columns={
            "cbo_2002": "Código", "ocupacao": "Ocupação", "admissoes": "Admissões",
            "desligamentos": "Desligamentos", "saldo": "Saldo",
        })
    )
    st.dataframe(
        tabela, hide_index=True,
        column_config={
            "Admissões": st.column_config.NumberColumn(format="localized"),
            "Desligamentos": st.column_config.NumberColumn(format="localized"),
            "Saldo": st.column_config.NumberColumn(format="localized"),
        },
    )
    st.caption("**Ocupações:** soma nos anos selecionados. " + NOTA_CAGED)


def aba_metodologia():
    st.subheader("Como ler esta página")
    st.markdown(
        """
**Os grupos**
- **Dados e BI:** Administrador de Banco de Dados (212305), Cientista de Dados (211220) e Analista de Negócios (142330). A CBO não tem um código só de BI, e portais e órgãos públicos costumam listar o Analista de BI no 142330. O grupo mistura analistas de dados com analistas de negócios em geral.
- **Desenvolvimento:** Analista de Desenvolvimento de Sistemas (212405), que mistura programadores e analistas de dados.
- **RH:** Analista de RH (252405), Auxiliar de Pessoal (411030) e Analista de Folha de Pagamento (413105). Inclui Departamento Pessoal. Não há auxiliar de BI na CBO, então o RH tem um nível de entrada que os outros grupos não têm.

**O que esta página não mede**
- **O número exato de vagas de BI.** A CBO não tem um código só de BI. Os grupos são aproximações.
- **Vagas de nível júnior.** O CAGED não separa o nível do cargo.
- **Contratos PJ, autônomos e vagas abertas.** O CAGED só registra contratos formais (CLT) já realizados.
- **Profissionais de BI em outras áreas.** Muita gente de BI atua em finanças, controladoria e administração, onde não dá para separar.

**Cuidados com os dados**
- O código 211220 (Cientista de Dados) existe só a partir de 2023, e 2023 tem 9 meses de registro nele. O crescimento em % parece grande porque o grupo é pequeno e novo.
- O Analista de Negócios inclui analistas comerciais, de estratégia e Product Owners, não só BI.
- Esta página usa só os anos completos, de 2023 a 2025.
- O CAGED não traz estado, então esta página não tem filtro por estado.
        """
    )


# ============================================================
# PRINCIPAL
# ============================================================
def main():
    st.set_page_config(page_title="Dados BI vs RH", layout="wide")

    if not ARQUIVO_DADOS.exists():
        st.error("Arquivo não encontrado na pasta saidas. Rode a etapa 07 antes.")
        st.stop()

    dados = carregar_dados(ARQUIVO_DADOS.stat().st_mtime)

    st.sidebar.title("Filtros")
    nome_tema = st.sidebar.radio("Tema", list(NOME_TEMAS), horizontal=True, key="tema_pagina")
    tema = NOME_TEMAS[nome_tema]
    aplicar_tema(tema)

    anos = st.sidebar.multiselect(
        "Anos", sorted(dados["ano"].unique()), default=sorted(dados["ano"].unique()),
        key="anos_pagina",
    )
    grupos = st.sidebar.multiselect(
        "Grupos", ORDEM_GRUPOS, default=ORDEM_GRUPOS, key="grupos_pagina",
    )

    st.title("Dados e BI vs RH: mercado de trabalho formal")
    st.caption("Comparação entre áreas ligadas a dados e BI e a área de Recursos Humanos, 2023 a 2025.")

    filtrado = dados[dados["ano"].isin(anos) & dados["area"].isin(grupos)]

    abas = st.tabs(["Mercado (CAGED)", "Ocupações", "Metodologia"])
    with abas[0]:
        aba_mercado(filtrado, tema)
    with abas[1]:
        aba_ocupacoes(filtrado, tema)
    with abas[2]:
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

main()

# streamlit run app_bi_vs_rh.py