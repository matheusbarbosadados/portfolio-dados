from pathlib import Path
import tkinter as tk
from tkinter import filedialog

import pandas as pd

from consolidar import AGRUPAR, TRACOS_ZERO, ordem_edicao, padronizar

ANOS = [2018, 2022, 2024, 2025]
UFS_EXEMPLO = ["BR", "RJ", "SP", "GO", "AM", "BA"]
INDICADORES = ["roubos", "roubo_furto_veiculos", "roubo_furto_celular"]
COLUNAS_SOMA = ["soma3", "soma5", "soma_veic", "soma_veic_cel"]


def escolher_csv():
    janela = tk.Tk()
    janela.withdraw()
    janela.attributes("-topmost", True)
    caminho = filedialog.askopenfilename(
        title="Escolha o CSV criminalidade_longo",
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
    df["obs"] = df["obs"].fillna("").astype(str)
    zeros = df["valor"].isna() & df["obs"].str.strip().isin(TRACOS_ZERO)
    df.loc[zeros, "valor"] = 0.0
    df["indicador"] = df["indicador"].replace(AGRUPAR)
    df["ordem"] = df["edicao"].map(ordem_edicao)

    pares = df[["indicador", "medida"]].drop_duplicates().copy()
    resultado = [padronizar(i, m) for i, m in zip(pares["indicador"], pares["medida"])]
    pares["medida_nova"] = [r[0] for r in resultado]
    pares["tipo"] = [r[1] for r in resultado]
    df = df.merge(pares, on=["indicador", "medida"], how="left")
    df["medida"] = df["medida_nova"]

    df = df[(df["tipo"] == "absoluto") & df["valor"].notna() & df["indicador"].isin(INDICADORES)]
    df = df.sort_values("ordem", ascending=False)
    df = df.drop_duplicates(["sigla_uf", "medida", "ano"], keep="first")

    tabela = df.pivot_table(index=["sigla_uf", "ano"], columns="medida", values="valor", aggfunc="first")

    def parte(nome):
        if nome in tabela.columns:
            return tabela[nome].fillna(0)
        print(f"Medida não encontrada: {nome}")
        return pd.Series(0.0, index=tabela.index)

    soma3 = parte("roubo a transeunte") + parte("roubo a residencia") + parte("roubo a estabelecimento comercial")
    soma5 = soma3 + parte("roubo a instituicao financeira") + parte("roubo de carga")
    soma_veic = soma5 + parte("roubo de veiculo")
    soma_veic_cel = soma_veic + parte("roubo de celulares")

    resumo = pd.DataFrame({
        "total": tabela["roubo (total)"],
        "soma3": soma3,
        "soma5": soma5,
        "soma_veic": soma_veic,
        "soma_veic_cel": soma_veic_cel,
    }).dropna(subset=["total"]).reset_index()

    print("Unidades em que o total é igual à soma (diferença de até 1):")
    print("soma3 = transeunte + residência + comércio")
    print("soma5 = soma3 + instituição financeira + carga")
    print("soma_veic = soma5 + roubo de veículo | soma_veic_cel = soma_veic + roubo de celular\n")
    for ano in ANOS:
        sub = resumo[resumo["ano"] == ano]
        partes = [
            f"{nome}: {int(((sub['total'] - sub[nome]).abs() <= 1).sum())}/{len(sub)}"
            for nome in COLUNAS_SOMA
        ]
        print(f"  {ano} | " + " | ".join(partes))

    exemplo = resumo[resumo["sigla_uf"].isin(UFS_EXEMPLO) & resumo["ano"].isin(ANOS)]
    exemplo = exemplo.sort_values(["ano", "sigla_uf"])
    print("\nExemplos:")
    print(exemplo.to_string(index=False, float_format=lambda v: f"{v:,.0f}"))


if __name__ == "__main__":
    main()