import os
import pandas as pd
from tkinter import Tk, filedialog

# ---------------- CONFIGURAÇÕES ----------------
PASTA_DO_CODIGO = os.path.dirname(os.path.abspath(__file__))  # pasta do script
ARQUIVO_SAIDA = os.path.join(PASTA_DO_CODIGO, "03_rendimento_por_uf_trimestre.csv")  # saída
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

NOMES_UF = {
    "11": "Rondônia", "12": "Acre", "13": "Amazonas", "14": "Roraima",
    "15": "Pará", "16": "Amapá", "17": "Tocantins", "21": "Maranhão",
    "22": "Piauí", "23": "Ceará", "24": "Rio Grande do Norte",
    "25": "Paraíba", "26": "Pernambuco", "27": "Alagoas", "28": "Sergipe",
    "29": "Bahia", "31": "Minas Gerais", "32": "Espírito Santo",
    "33": "Rio de Janeiro", "35": "São Paulo", "41": "Paraná",
    "42": "Santa Catarina", "43": "Rio Grande do Sul",
    "50": "Mato Grosso do Sul", "51": "Mato Grosso", "52": "Goiás",
    "53": "Distrito Federal",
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
    return pd.read_fwf(
        caminho,
        colspecs=colspecs,
        names=nomes,
        dtype=str,
        encoding=ENCODING,
        header=None,
    )


def tratar(df):
    """Converte colunas, trata NaN como 0 e calcula a renda consolidada."""
    for col in df.columns:
        if col in ("Ano", "Trimestre", "UF"):
            continue
        df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in BENEFICIOS:
        df[col] = df[col].fillna(0)

    df["VD4019"] = df["VD4019"].fillna(0)
    df["renda_consolidada"] = df["VD4019"] + df["V5004A2"]
    df["uf_nome"] = df["UF"].map(NOMES_UF)
    return df


def contar_por_uf_trimestre(df):
    """Conta pessoas por faixa, agrupando por UF e trimestre."""
    resultados = []
    grupos = df.groupby(["uf_nome", "Trimestre"], dropna=False)
    for (uf_nome, trimestre), grupo in grupos:
        for faixa in FAIXAS:
            mascara = grupo["renda_consolidada"] >= faixa
            qtd_ponderada = grupo.loc[mascara, "V1032"].sum()
            resultados.append({
                "uf": uf_nome,
                "trimestre": int(trimestre) if pd.notna(trimestre) else None,
                "faixa_minima": faixa,
                "pessoas_estimadas": int(qtd_ponderada),
            })
    return pd.DataFrame(resultados)


def main():
    """Fluxo principal: lê o TXT, trata e exporta por UF e trimestre."""
    print("Etapa 1: escolhendo arquivo...")
    caminho = escolher_arquivo()

    print("Etapa 2: lendo colunas do TXT (pode demorar alguns minutos)...")
    df = ler_colunas(caminho)

    print("Etapa 3: tratando NaN e calculando renda consolidada...")
    df = tratar(df)

    print("Etapa 4: contando por UF e trimestre...")
    resumo = contar_por_uf_trimestre(df)

    print("Etapa 5: exportando CSV...")
    resumo.to_csv(ARQUIVO_SAIDA, index=False, encoding="utf-8-sig")

    print(f"OK: CSV salvo em {ARQUIVO_SAIDA}")
    print(f"Total de linhas no CSV: {len(resumo):,}".replace(",", "."))


if __name__ == "__main__":
    main()