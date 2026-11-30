import os
import pandas as pd
from tkinter import Tk, filedialog

# ---------------- CONFIGURAÇÕES ----------------
PASTA_DO_CODIGO = os.path.dirname(os.path.abspath(__file__))  # pasta do script
ARQUIVO_SAIDA = os.path.join(PASTA_DO_CODIGO, "01_resumo_exploratorio.txt")  # saída
ENCODING = "latin-1"  # encoding do TXT do IBGE

# Layout oficial (posição inicial 1-based, tamanho) — extraído do arquivo de instruções
COLUNAS = {
    "Ano":        (1, 4),
    "Trimestre":  (5, 1),
    "UF":         (6, 2),
    "V1032":      (58, 15),   # peso com calibração
    "V2009":      (103, 3),   # idade
    "V4010":      (142, 4),   # ocupação principal
    "VD4019":     (567, 8),   # rendimento habitual de qualquer trabalho
    "V5001A2":    (389, 8),   # BPC
    "V5002A2":    (398, 8),   # Bolsa Família
    "V5003A2":    (407, 8),   # outros programas sociais
    "V5004A2":    (416, 8),   # aposentadoria ou pensão
}


def escolher_arquivo():
    """Abre janela para o usuário escolher o TXT da PNAD."""
    raiz = Tk()
    raiz.withdraw()
    raiz.attributes("-topmost", True)
    caminho = filedialog.askopenfilename(filetypes=[("TXT", "*.txt")])
    raiz.destroy()
    if not caminho:
        raise SystemExit("Nenhum arquivo escolhido. Encerrando.")
    return caminho


def ler_colunas(caminho):
    """Lê apenas as colunas do layout, direto do TXT de largura fixa."""
    colspecs = [(pos - 1, pos - 1 + tam) for pos, tam in COLUNAS.values()]
    nomes = list(COLUNAS.keys())
    df = pd.read_fwf(
        caminho,
        colspecs=colspecs,
        names=nomes,
        dtype=str,
        encoding=ENCODING,
        header=None,
    )
    return df


def converter_numericos(df):
    """Converte colunas numéricas para float, preservando o texto original em caso de erro."""
    for col in df.columns:
        if col in ("Ano", "Trimestre", "UF", "V4010"):
            continue
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def gerar_resumo(df, caminho_saida):
    """Gera um TXT com o resumo exploratório da base."""
    linhas = []
    linhas.append(f"Arquivo analisado: {os.path.basename(caminho_saida)}")
    linhas.append(f"Total de linhas: {len(df):,}".replace(",", "."))
    linhas.append("")

    linhas.append("=== ANOS PRESENTES ===")
    for ano in sorted(df["Ano"].dropna().unique()):
        qtd = (df["Ano"] == ano).sum()
        linhas.append(f"{ano}: {qtd:,} linhas".replace(",", "."))
    linhas.append("")

    linhas.append("=== TRIMESTRES PRESENTES ===")
    for tri in sorted(df["Trimestre"].dropna().unique()):
        qtd = (df["Trimestre"] == tri).sum()
        linhas.append(f"Trimestre {tri}: {qtd:,} linhas".replace(",", "."))
    linhas.append("")

    linhas.append("=== UFs PRESENTES ===")
    ufs = sorted(df["UF"].dropna().unique())
    linhas.append(f"Total de UFs: {len(ufs)}")
    linhas.append(f"Lista: {', '.join(ufs)}")
    linhas.append("")

    linhas.append("=== ESTATÍSTICAS DAS COLUNAS NUMÉRICAS ===")
    for col in df.columns:
        if col in ("Ano", "Trimestre", "UF", "V4010"):
            continue
        serie = df[col].dropna()
        if serie.empty:
            linhas.append(f"{col}: SEM DADOS")
            continue
        linhas.append(
            f"{col}: "
            f"min={serie.min():.2f}, "
            f"max={serie.max():.2f}, "
            f"media={serie.mean():.2f}, "
            f"zeros={(serie == 0).sum():,}".replace(",", ".")
        )
    linhas.append("")

    linhas.append("=== CONTAGEM DE ZEROS E NULOS POR COLUNA ===")
    for col in df.columns:
        zeros = (df[col] == 0).sum()
        nulos = df[col].isna().sum()
        linhas.append(
            f"{col}: zeros={zeros:,}, nulos={nulos:,}".replace(",", ".")
        )
    linhas.append("")

    linhas.append("=== PESO V1032 — VERIFICAÇÃO ===")
    peso = df["V1032"].dropna()
    if peso.empty:
        linhas.append("V1032: SEM DADOS — verificar layout")
    else:
        linhas.append(f"Soma dos pesos: {peso.sum():,.0f}".replace(",", "."))
        linhas.append(
            f"População estimada (soma dos pesos): {peso.sum():,.0f}".replace(",", ".")
        )

    with open(caminho_saida, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))


def main():
    """Fluxo principal: escolhe TXT, lê colunas, converte e gera resumo."""
    print("Etapa 1: escolhendo arquivo...")
    caminho = escolher_arquivo()

    print("Etapa 2: lendo colunas do TXT (pode demorar alguns minutos)...")
    df = ler_colunas(caminho)

    print("Etapa 3: convertendo colunas numéricas...")
    df = converter_numericos(df)

    print("Etapa 4: gerando resumo exploratório...")
    gerar_resumo(df, ARQUIVO_SAIDA)

    print(f"OK: resumo salvo em {ARQUIVO_SAIDA}")


if __name__ == "__main__":
    main()