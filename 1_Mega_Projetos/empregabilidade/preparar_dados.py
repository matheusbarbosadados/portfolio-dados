# ---------------- IMPORTS ----------------
import json
import os
import numpy as np
import pandas as pd

# ---------------- CONFIGURAÇÕES ----------------
PASTA_CODIGO = os.path.dirname(os.path.abspath(__file__))
ARQ_ANUAL = "bq-results-20261213-224358-1797201847389.csv"    # consulta anual
ARQ_MENSAL = "bq-results-20261213-224419-1797201864481.csv"   # consulta mensal
ARQ_CONFERENCIA = "bq-results-20261213-202151-1797193330695.csv"  # arquivo 2
ARQ_SAIDA_JSON = "dados_dashboard.json"
ANO_MIN = 2023
ANO_MAX = 2026
AREAS = ["Financeiro", "Qualidade", "Recursos Humanos", "Compliance"]
NIVEIS = ["Auxiliar/Operacional", "Analista/Técnico"]

COLS_SOMA = [
    "admissoes", "desligamentos", "saldo", "admissoes_primeiro_emprego",
    "deslig_sem_justa_causa", "deslig_pedido_demissao",
    "deslig_termino_contrato", "deslig_acordo",
    "admissoes_homens", "admissoes_mulheres", "deslig_homens", "deslig_mulheres",
    "admissoes_ate_24", "admissoes_25_a_29", "admissoes_30_a_39", "admissoes_40_mais",
    "admissoes_medio_completo", "admissoes_superior_incompleto",
    "admissoes_superior_completo_ou_mais", "vinculos_ativos_31_12",
]
COLS_MEDIANA = [
    "idade_mediana_admissao", "salario_p25_admissao", "salario_mediano_admissao",
    "salario_p75_admissao", "salario_medio_admissao",
    "salario_mediano_homens", "salario_mediano_mulheres",
    "tempo_medio_emprego_meses", "tempo_mediano_emprego_meses",
]
COLS_NUM = COLS_SOMA + COLS_MEDIANA + ["ano", "ultimo_mes_disponivel"]


# ---------------- FUNÇÕES ----------------
def corrigir_acentos(txt):
    """Corrige acentos estragados (UTF-8 lido como latin-1)."""
    if not isinstance(txt, str):
        return txt
    try:
        return txt.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return txt


def ler_csv(caminho):
    """Lê CSV detectando separador e limpando nomes de colunas."""
    ultimo_erro = None
    for enc in ["utf-8-sig", "latin-1"]:
        for sep in [",", ";", None]:
            try:
                df = pd.read_csv(caminho, sep=sep, engine="python", dtype=str, encoding=enc)
                df.columns = [str(c).strip() for c in df.columns]
                if "ano" in df.columns:
                    return df
            except Exception as e:
                ultimo_erro = e
    raise ValueError(f"Não foi possível ler {caminho}. Erro: {ultimo_erro}")


def para_numero(serie):
    return pd.to_numeric(serie.astype(str).str.replace(",", ".", regex=False), errors="coerce")


def media_ponderada(valores, pesos):
    v = valores.astype(float).values
    p = pesos.astype(float).values
    mask = ~np.isnan(v) & ~np.isnan(p) & (p > 0)
    if mask.sum() == 0:
        return np.nan
    return float((v[mask] * p[mask]).sum() / p[mask].sum())


def inteiro(v, padrao=None):
    return int(v) if pd.notna(v) else padrao


def decimal(v):
    return float(v) if pd.notna(v) else None


def preparar_texto(df):
    for c in ["area", "nivel_cargo", "localidade", "cobertura"]:
        if c in df.columns:
            df[c] = df[c].apply(corrigir_acentos)
    return df


def carregar_anual():
    df = ler_csv(os.path.join(PASTA_CODIGO, ARQ_ANUAL))
    df = preparar_texto(df)
    for c in COLS_NUM:
        if c in df.columns:
            df[c] = para_numero(df[c])
    df = df[(df["ano"] >= ANO_MIN) & (df["ano"] <= ANO_MAX)].copy()
    return df


def criar_todos(df):
    """Cria o nível 'Todos' somando os níveis, se o arquivo não trouxer."""
    linhas = []
    for (area, local, ano), g in df.groupby(["area", "localidade", "ano"]):
        r = g.iloc[0].copy()
        r["nivel_cargo"] = "Todos"
        for c in COLS_SOMA:
            r[c] = g[c].sum(min_count=1)
        for c in COLS_MEDIANA:
            r[c] = media_ponderada(g[c], g["admissoes"])
        r["ultimo_mes_disponivel"] = g["ultimo_mes_disponivel"].max()
        r["cbos_incluidos"] = " ".join(sorted(set(g["cbos_incluidos"].astype(str))))
        linhas.append(r)
    return pd.concat([df, pd.DataFrame(linhas)], ignore_index=True)


def montar_registros(df):
    registros = []
    for _, r in df.iterrows():
        registros.append({
            "area": r["area"],
            "nivel": r["nivel_cargo"],
            "local": r["localidade"],
            "ano": int(r["ano"]),
            "cbos": r.get("cbos_incluidos"),
            "adm": inteiro(r["admissoes"], 0),
            "des": inteiro(r["desligamentos"], 0),
            "saldo": inteiro(r["saldo"], 0),
            "primeiro_emprego": inteiro(r["admissoes_primeiro_emprego"]),
            "deslig_motivo": {
                "sem_justa_causa": inteiro(r["deslig_sem_justa_causa"]),
                "pedido": inteiro(r["deslig_pedido_demissao"]),
                "termino_contrato": inteiro(r["deslig_termino_contrato"]),
                "acordo": inteiro(r["deslig_acordo"]),
            },
            "faixas": {
                "ate_24": inteiro(r["admissoes_ate_24"], 0),
                "25_29": inteiro(r["admissoes_25_a_29"], 0),
                "30_39": inteiro(r["admissoes_30_a_39"], 0),
                "40_mais": inteiro(r["admissoes_40_mais"], 0),
            },
            "escolaridade": {
                "medio": inteiro(r["admissoes_medio_completo"]),
                "sup_incompleto": inteiro(r["admissoes_superior_incompleto"]),
                "sup_completo": inteiro(r["admissoes_superior_completo_ou_mais"]),
            },
            "idade_mediana": decimal(r["idade_mediana_admissao"]),
            "salario_p25": decimal(r["salario_p25_admissao"]),
            "salario_mediano": decimal(r["salario_mediano_admissao"]),
            "salario_p75": decimal(r["salario_p75_admissao"]),
            "salario_medio": decimal(r["salario_medio_admissao"]),
            "vinculos": inteiro(r["vinculos_ativos_31_12"]),
            "tempo_medio": decimal(r["tempo_medio_emprego_meses"]),
            "tempo_mediano": decimal(r["tempo_mediano_emprego_meses"]),
            "ultimo_mes": inteiro(r["ultimo_mes_disponivel"]),
            "cobertura": r["cobertura"],
        })
    return registros


def montar_sexo(df):
    """Gera registros de sexo no mesmo formato que o HTML já usa."""
    registros = []
    for _, r in df.iterrows():
        if r["nivel_cargo"] == "Todos":
            continue
        for sexo, a, d, s in [
            ("Homem", "admissoes_homens", "deslig_homens", "salario_mediano_homens"),
            ("Mulher", "admissoes_mulheres", "deslig_mulheres", "salario_mediano_mulheres"),
        ]:
            adm = inteiro(r[a], 0)
            des = inteiro(r[d], 0)
            registros.append({
                "area": r["area"], "nivel": r["nivel_cargo"], "local": r["localidade"],
                "ano": int(r["ano"]), "sexo": sexo,
                "adm": adm, "des": des, "saldo": adm - des,
                "salario_mediano": decimal(r[s]),
            })
    return registros


def carregar_mensal():
    df = ler_csv(os.path.join(PASTA_CODIGO, ARQ_MENSAL))
    df = preparar_texto(df)
    for c in ["ano", "mes", "admissoes", "desligamentos", "saldo"]:
        df[c] = para_numero(df[c])
    df = df[(df["ano"] >= ANO_MIN) & (df["ano"] <= ANO_MAX)].copy()
    return df


def montar_mensal(df):
    registros = []
    for _, r in df.iterrows():
        registros.append({
            "area": r["area"], "nivel": r["nivel_cargo"], "local": r["localidade"],
            "ano": int(r["ano"]), "mes": int(r["mes"]),
            "adm": inteiro(r["admissoes"], 0),
            "des": inteiro(r["desligamentos"], 0),
            "saldo": inteiro(r["saldo"], 0),
        })
    return registros


def conferir_arquivo2():
    df = ler_csv(os.path.join(PASTA_CODIGO, ARQ_CONFERENCIA))
    df = preparar_texto(df)
    df["ano"] = para_numero(df["ano"])
    df = df[(df["ano"] >= ANO_MIN) & (df["ano"] <= ANO_MAX)]
    df = df[df["localidade"] == "Brasil"]
    df["saldo"] = para_numero(df["saldo"])
    return df.groupby(["area", "ano"])["saldo"].sum().reset_index()


# ---------------- FLUXO PRINCIPAL ----------------
def main():
    print("=" * 60)
    print("PREPARAR DADOS - DASHBOARD COMPARATIVO DE CARREIRAS")
    print("=" * 60)

    df = carregar_anual()
    print(f"\nLinhas do arquivo anual (2023 a 2026): {len(df)}")
    print(f"Níveis encontrados: {sorted(df['nivel_cargo'].unique())}")
    print(f"Áreas encontradas: {sorted(df['area'].unique())}")

    if "Todos" not in set(df["nivel_cargo"]):
        print("Nível 'Todos' não veio no arquivo. Criando pela soma dos níveis.")
        df = criar_todos(df)

    registros = montar_registros(df)
    registros_sexo = montar_sexo(df)

    try:
        dfm = carregar_mensal()
        registros_mensal = montar_mensal(dfm)
    except Exception as e:
        print(f"Aviso: arquivo mensal não carregado ({e}).")
        dfm = None
        registros_mensal = []

    saida = {
        "meta": {
            "fonte": "Novo CAGED + RAIS - Base dos Dados",
            "areas": AREAS,
            "locais": ["Brasil", "Estado do RJ", "Município do Rio de Janeiro"],
            "niveis": ["Todos"] + NIVEIS,
            "anos": [2023, 2024, 2025, 2026],
            "aviso_2026": "2026 tem dados só até o mês 4. Não comparar diretamente com anos completos.",
        },
        "dados": registros,
        "sexo": registros_sexo,
        "mensal": registros_mensal,
    }

    caminho = os.path.join(PASTA_CODIGO, ARQ_SAIDA_JSON)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, separators=(",", ":"))

    print(f"\nArquivo gerado: {ARQ_SAIDA_JSON}")
    print(f"Tamanho: {os.path.getsize(caminho)} bytes")
    print(f"Registros anuais: {len(registros)} | sexo: {len(registros_sexo)} | mensal: {len(registros_mensal)}")

    print("\n" + "=" * 60)
    print("CONFERÊNCIA 1 - Saldo por área (Brasil, nível Todos)")
    print("=" * 60)
    print(f"{'Área':<20} {'2023':>9} {'2024':>9} {'2025':>9} {'2026*':>9}")
    for area in AREAS:
        linha = [area[:18].ljust(20)]
        for ano in [2023, 2024, 2025, 2026]:
            r = next((x for x in registros if x["area"] == area and x["nivel"] == "Todos"
                      and x["local"] == "Brasil" and x["ano"] == ano), None)
            linha.append(f"{r['saldo']:>9}" if r else f"{'-':>9}")
        print(" ".join(linha))
    print("* 2026 = parcial (até mês 4)")

    print("\n" + "=" * 60)
    print("CONFERÊNCIA 2 - arquivo 2 vs anual (Brasil, Todos)")
    print("=" * 60)
    try:
        conf2 = conferir_arquivo2()
        for area in AREAS:
            for ano in [2023, 2024, 2025, 2026]:
                r2 = conf2[(conf2["area"] == area) & (conf2["ano"] == ano)]
                s2 = int(r2["saldo"].sum()) if len(r2) else None
                r3 = next((x for x in registros if x["area"] == area and x["nivel"] == "Todos"
                           and x["local"] == "Brasil" and x["ano"] == ano), None)
                s3 = r3["saldo"] if r3 else None
                if s2 is not None and s3 is not None:
                    status = "OK" if s2 == s3 else f"DIFERENCA (arq2={s2}, anual={s3})"
                    print(f"{area[:15]:<15} {ano}  {status}")
    except Exception as e:
        print(f"Conferência 2 pulada ({e}).")

    print("\n" + "=" * 60)
    print("CONFERÊNCIA 3 - mensal vs anual (saldo, nível Todos, Brasil)")
    print("=" * 60)
    if dfm is not None and len(dfm):
        base = dfm[(dfm["localidade"] == "Brasil") & (dfm["nivel_cargo"] == "Todos")]
        if base.empty:
            base = dfm[dfm["localidade"] == "Brasil"]
        for area in AREAS:
            for ano in [2023, 2024, 2025, 2026]:
                sm = base[(base["area"] == area) & (base["ano"] == ano)]["saldo"].sum()
                r3 = next((x for x in registros if x["area"] == area and x["nivel"] == "Todos"
                           and x["local"] == "Brasil" and x["ano"] == ano), None)
                if r3:
                    status = "OK" if int(sm) == r3["saldo"] else f"DIFERENCA (mensal={int(sm)}, anual={r3['saldo']})"
                    print(f"{area[:15]:<15} {ano}  {status}")

    print("\n" + "=" * 60)
    print("CONFERÊNCIA 4 - totais zerados (Brasil, 2025, nível Todos)")
    print("=" * 60)
    campos = [("deslig_motivo", "sem_justa_causa"), ("deslig_motivo", "pedido"),
              ("deslig_motivo", "termino_contrato"), ("deslig_motivo", "acordo"),
              ("escolaridade", "medio"), ("escolaridade", "sup_incompleto"),
              ("escolaridade", "sup_completo")]
    for area in AREAS:
        r = next((x for x in registros if x["area"] == area and x["nivel"] == "Todos"
                  and x["local"] == "Brasil" and x["ano"] == 2025), None)
        if not r:
            continue
        valores = [r[g][k] for g, k in campos]
        print(f"{area[:15]:<15} desligamentos {valores[:4]} | escolaridade {valores[4:]}")

    print("\n" + "=" * 60)
    print("PROXIMO PASSO")
    print("=" * 60)
    print("Cole aqui o texto deste terminal. Depois rode o gerar_html.py.")


if __name__ == "__main__":
    main()