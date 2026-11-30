from pathlib import Path
import tkinter as tk
from tkinter import filedialog

import pandas as pd

ANO = 2025
UFS = ["SP", "RJ", "BR"]


def escolher_csv():
    janela = tk.Tk()
    janela.withdraw()
    janela.attributes("-topmost", True)
    caminho = filedialog.askopenfilename(
        title="Escolha o CSV dashboard_dados",
        initialdir=Path(__file__).resolve().parent,
        filetypes=[("CSV", "*.csv")],
    )
    janela.destroy()
    return caminho


def main():
    caminho = escolher_csv()
    if not caminho:
        print("Nenhum arquivo escolhido.")
        return

    df = pd.read_csv(caminho, encoding="utf-8-sig")
    df = df[(df["ano"] == ANO) & df["sigla_uf"].isin(UFS)]
    df = df[(df["taxa_100mil"] > 0) & (df["valor_absoluto"] > 0)].copy()
    df["base_milhoes"] = df["valor_absoluto"] / df["taxa_100mil"] * 100000 / 1000000

    tabela = df.pivot_table(index="indicador", columns="sigla_uf", values="base_milhoes", aggfunc="first")
    tabela = tabela[[uf for uf in UFS if uf in tabela.columns]]

    print(f"POPULACAO IMPLICITA EM CADA TAXA, ANO {ANO} (em milhoes)")
    print("Se uma linha for diferente das outras, a taxa usa outro denominador.\n")
    print(tabela.to_string(float_format=lambda v: f"{v:,.2f}"))


if __name__ == "__main__":
    main()