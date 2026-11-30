import os
import pandas as pd
from tkinter import Tk, filedialog

# ---------------- CONFIGURAÇÕES ----------------
PASTA_DO_CODIGO = os.path.dirname(os.path.abspath(__file__))  # pasta do script
ARQUIVO_SAIDA = os.path.join(PASTA_DO_CODIGO, "02_rendimento_por_faixa.csv")  # saída
ENCODING = "latin-1"  # encoding do TXT do IBGE
FAIXAS = [1600, 2000, 3000, 5000, 8000, 10000, 15000, 30000, 100000]  # faixas de renda

COLUNAS = {
    "Ano":        (1, 4),
    "Trimestre":  (5, 1),
    "UF":         (6, 2),
    "V1032":      (58, 15),
    "V2009":      (103, 3),
    "VD4019":     (567, 8),
    "V5001A2":    (389, 8),
    "V5002A2":    (398, 8),
    "V5003A2":    (407, 8),
    "V5004A2":    (416, 8),
}

BENEFICIOS = ["V5001A2", "V5002A2", "V5003A2", "V5004A2"]  # viram 0 quando NaN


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
    return pd.read_fwf(
        caminho,
        colspecs=colspecs,
        names=nomes,
        dtype=str,
        encoding=ENCODING,
        header=None,
    )


def tratar(df):
    """Converte colunas, trata NaN como 0 e calcula as três visões de rendimento."""
    for col in df.columns:
        if col in ("Ano", "Trimestre", "UF"):
            continue
        df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in BENEFICIOS:
        df[col] = df[col].fillna(0)

    df["VD4019"] = df["VD4019"].fillna(0)
    df["renda_trabalho"] = df["VD4019"]
    df["renda_aposentadoria"] = df["V5004A2"]
    df["renda_consolidada"] = df["renda_trabalho"] + df["renda_aposentadoria"]

    return df


def contar_faixas(df):
    """Conta pessoas por faixa de renda em cada visão, ponderando pelo peso V1032."""
    resultados = []
    for visao in ["renda_trabalho", "renda_aposentadoria", "renda_consolidada"]:
        for faixa in FAIXAS:
            mascara = df[visao] >= faixa
            qtd_ponderada = df.loc[mascara, "V1032"].sum()
            qtd_bruta = mascara.sum()
            resultados.append({
                "visao": visao,
                "faixa_minima": faixa,
                "pessoas_estimadas": int(qtd_ponderada),
                "linhas_na_amostra": int(qtd_bruta),
            })
    return pd.DataFrame(resultados)


def main():
    """Fluxo principal: lê o TXT, trata e exporta contagens por faixa."""
    print("Etapa 1: escolhendo arquivo...")
    caminho = escolher_arquivo()

    print("Etapa 2: lendo colunas do TXT (pode demorar alguns minutos)...")
    df = ler_colunas(caminho)

    print("Etapa 3: tratando NaN e calculando rendimentos...")
    df = tratar(df)

    print("Etapa 4: contando pessoas por faixa em cada visão...")
    resumo = contar_faixas(df)

    print("Etapa 5: exportando CSV...")
    resumo.to_csv(ARQUIVO_SAIDA, index=False, encoding="utf-8-sig")

    print(f"OK: CSV salvo em {ARQUIVO_SAIDA}")
    print("\nResumo:")
    print(resumo.to_string(index=False))


if __name__ == "__main__":
    main()