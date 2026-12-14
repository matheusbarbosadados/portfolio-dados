import time
from pathlib import Path

import pandas as pd

# ============================================================
# CONFIGURAÇÕES
# ============================================================
PASTA_RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_ENTRADA = PASTA_RAIZ / "dados" / "caged_bigquery.csv"
ARQUIVO_SAIDA = PASTA_RAIZ / "saidas" / "caged_completo_limpo.csv"

FAMILIAS_TI = {"2123", "2124", "2122", "3171"}
FAMILIAS_RH = {"2524"}  # só a família 2524 (analista de RH)
CBO_ESPECIFICOS_RH = {"411030", "413105"}  # auxiliar de pessoal + analista de folha
CBO_EXCLUIDO = "317115"  # Programador CNC (indústria)


# ============================================================
# FUNÇÕES
# ============================================================
def formatar_tempo(segundos):
    minutos = int(segundos // 60)
    resto = int(segundos % 60)
    return f"{minutos} min {resto} s"


def classificar_area(cbo):
    if cbo == CBO_EXCLUIDO:
        return "Excluído"
    familia = cbo[:4]
    if familia in FAMILIAS_TI:
        return "TI"
    if familia in FAMILIAS_RH or cbo in CBO_ESPECIFICOS_RH:
        return "RH"
    return "Outro"


def carregar_caged():
    df = pd.read_csv(ARQUIVO_ENTRADA, dtype={"cbo_2002": str})
    df["cbo_2002"] = df["cbo_2002"].str.zfill(6)
    return df


def mostrar_cobertura(df):
    print("\n--- COBERTURA (meses por ano) ---")
    for ano, grupo in df.groupby("ano"):
        meses = sorted(grupo["mes"].unique())
        print(f"{ano}: {len(meses)} meses (de {meses[0]} a {meses[-1]}) | {len(grupo)} linhas")


def mostrar_totais(df):
    print("\n--- TOTAIS POR ANO E ÁREA ---")
    totais = df.groupby(["ano", "area"])[["admissoes", "desligamentos", "saldo"]].sum()
    print(totais)


# ============================================================
# PRINCIPAL
# ============================================================
def main():
    inicio = time.perf_counter()

    df = carregar_caged()
    print(f"Linhas lidas: {len(df)}")
    print(f"Colunas: {list(df.columns)}")

    df["area"] = df["cbo_2002"].apply(classificar_area)
    print("\n--- LINHAS POR ÁREA ---")
    print(df["area"].value_counts())

    df = df[df["area"].isin(["TI", "RH"])]

    mostrar_cobertura(df)
    mostrar_totais(df)

    ARQUIVO_SAIDA.parent.mkdir(exist_ok=True)
    df.to_csv(ARQUIVO_SAIDA, index=False, encoding="utf-8-sig")
    print(f"\nSalvo em: {ARQUIVO_SAIDA}")
    print(f"Tempo: {formatar_tempo(time.perf_counter() - inicio)}")


if __name__ == "__main__":
    main()