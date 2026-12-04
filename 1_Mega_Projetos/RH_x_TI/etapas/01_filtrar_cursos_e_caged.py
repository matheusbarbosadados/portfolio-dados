import os
import time
import pandas as pd

# ---------------- CONFIGURAÇÕES ----------------
PASTA_DO_CODIGO = os.path.dirname(os.path.abspath(__file__))
PASTA_RAIZ = os.path.dirname(PASTA_DO_CODIGO)
PASTA_DADOS = os.path.join(PASTA_RAIZ, "dados")
PASTA_SAIDAS = os.path.join(PASTA_RAIZ, "saidas")
os.makedirs(PASTA_SAIDAS, exist_ok=True)

# CINE: cada ano tem nomenclatura ligeiramente diferente
CINE_TI = {
    "2023": ["0612B01", "0612G01", "0612R01", "0614C01", "0613E01",
             "0615S02", "0615S03", "0615S01", "0617C01"],
    "2024": ["0612B01", "0612G01", "0612R01", "0613C01", "0613E01",
             "0613S01", "0613S02", "0612S01", "0681C01"],
    "2025": ["0612B01", "0612G01", "0612R01", "0613C01", "0613E01",
             "0613S01", "0613S02", "0612S01", "0681C01"],
}
CINE_RH = {"2023": ["0413G07"], "2024": ["0413G07"], "2025": ["0413G07"]}

# CBO: famílias inteiras — exceto o CNC (317115)
FAMILIAS_CBO_TI = ("2123", "2124", "2122", "3171")
FAMILIAS_CBO_RH = ("1232", "1422", "2524")
EXCLUIR_CBO = {"317115"}  # Programador de Máquinas-Ferramenta CNC

# ---------------- FUNÇÕES ----------------
def tempo_em_texto(segundos):
    """Formata segundos em 'X min Y s'."""
    return f"{int(segundos // 60)} min {int(segundos % 60)} s"


def etl_cursos(ano):
    """Filtra cursos de TI e RH pelo código CINE e salva CSV limpo."""
    arquivo = os.path.join(PASTA_DADOS, f"cursos_{ano}.csv")
    enc = "utf-8-sig" if ano == "2025" else "latin-1"
    colunas = ["NU_ANO_CENSO", "NO_REGIAO", "SG_UF", "NO_UF", "NO_CURSO",
               "CO_CINE_ROTULO", "NO_CINE_ROTULO", "TP_MODALIDADE_ENSINO",
               "TP_GRAU_ACADEMICO", "TP_REDE", "TP_CATEGORIA_ADMINISTRATIVA"]
    # 2025 tem nome de coluna diferente para região/UF
    if ano == "2025":
        colunas = ["NU_ANO_CENSO", "NO_REGIAO_LO", "SG_UF_LO", "NO_UF_LO",
                   "NO_CURSO", "CO_CINE_ROTULO", "NO_CINE_ROTULO",
                   "TP_MODALIDADE_ENSINO", "TP_GRAU_ACADEMICO", "TP_REDE",
                   "TP_CATEGORIA_ADMINISTRATIVA"]
    # 2025 as colunas de contagem têm nomes diferentes
    if ano == "2025":
        cols_contagem = {
            "QT_INGRESSO_TOTAL": "QT_ING",
            "QT_MATRICULA_TOTAL": "QT_MAT",
            "QT_CONCLUINTE_TOTAL": "QT_CONC",
            "QT_VAGA_TOTAL": "QT_VG_TOTAL",
            "QT_INSCRITO_TOTAL": "QT_INSCRITO_TOTAL",
        }
        colunas += list(cols_contagem.keys())
    else:
        cols_contagem = {
            "QT_ING": "QT_ING", "QT_MAT": "QT_MAT", "QT_CONC": "QT_CONC",
            "QT_VG_TOTAL": "QT_VG_TOTAL", "QT_INSCRITO_TOTAL": "QT_INSCRITO_TOTAL",
        }
        colunas += list(cols_contagem.keys())

    print(f"\n[{ano}] lendo {arquivo} ...")
    df = pd.read_csv(arquivo, sep=";", encoding=enc, low_memory=False,
                     usecols=colunas)
    df = df.rename(columns=cols_contagem)
    df["CO_CINE_ROTULO"] = df["CO_CINE_ROTULO"].astype(str).str.strip().str.strip('"')

    # Rótulos
    df["area"] = None
    df.loc[df["CO_CINE_ROTULO"].isin(CINE_TI[ano]), "area"] = "TI"
    df.loc[df["CO_CINE_ROTULO"].isin(CINE_RH[ano]), "area"] = "RH"
    filtrado = df[df["area"].notna()].copy()

    # Padroniza nomes de colunas geográficas entre anos
    if ano == "2025":
        filtrado = filtrado.rename(columns={
            "NO_REGIAO_LO": "NO_REGIAO", "SG_UF_LO": "SG_UF", "NO_UF_LO": "NO_UF",
        })
    filtrado["ano"] = int(ano)
    saida = os.path.join(PASTA_SAIDAS, f"cursos_{ano}_limpo.csv")
    filtrado.to_csv(saida, index=False, encoding="utf-8-sig")
    print(f"  → {len(filtrado):,} linhas | TI={sum(filtrado['area']=='TI'):,} RH={sum(filtrado['area']=='RH'):,}")
    print(f"  → salvo: {saida}")


def etl_caged():
    """Filtra ocupações de TI e RH pelas famílias CBO e salva CSV limpo."""
    arquivo = os.path.join(PASTA_DADOS, "caged_com_nomes.csv")
    print(f"\n[caged] lendo {arquivo} ...")
    df = pd.read_csv(arquivo, sep=",", encoding="latin-1", low_memory=False)
    df["cbo_2002"] = df["cbo_2002"].astype(str).str.zfill(6)

    fam = df["cbo_2002"].str[:4]
    df["area"] = None
    df.loc[fam.isin(FAMILIAS_CBO_TI), "area"] = "TI"
    df.loc[fam.isin(FAMILIAS_CBO_RH), "area"] = "RH"
    df = df[df["area"].notna() & ~df["cbo_2002"].isin(EXCLUIR_CBO)].copy()

    saida = os.path.join(PASTA_SAIDAS, "caged_limpo.csv")
    df.to_csv(saida, index=False, encoding="utf-8-sig")
    print(f"  → {len(df):,} linhas | TI={sum(df['area']=='TI'):,} RH={sum(df['area']=='RH'):,}")
    print(f"  → salvo: {saida}")


# ---------------- MAIN ----------------
if __name__ == "__main__":
    inicio = time.perf_counter()
    try:
        for ano in ("2023", "2024", "2025"):
            etl_cursos(ano)
        etl_caged()
    except Exception as e:
        print(f"ERRO: {e}")
    finally:
        print(f"\nTempo total: {tempo_em_texto(time.perf_counter() - inicio)}")