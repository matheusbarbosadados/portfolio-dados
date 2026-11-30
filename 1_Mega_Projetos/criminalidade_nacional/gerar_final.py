from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog

import pandas as pd

from consolidar import AGRUPAR, TOLERANCIA_ABSOLUTO, TRACOS_ZERO, nome_livre, ordem_edicao, padronizar

PASTA_SCRIPT = Path(__file__).resolve().parent
PASTA_DADOS = PASTA_SCRIPT / "dados_tratados"

ANO_INICIAL = 2018
ANO_INICIAL_MVI = 2011
LIMITE_ALERTA = 0.50
CHAVE = ["indicador_dash", "sigla_uf", "ano"]

# (indicador, medida padronizada) -> nome no dashboard
MAPA = {
    ("roubos", "roubo (total)"): "roubo_total",
    ("roubos", "roubo a transeunte"): "roubo_transeunte",
    ("roubos", "roubo a residencia"): "roubo_residencia",
    ("roubos", "roubo a estabelecimento comercial"): "roubo_comercio",
    ("roubo_furto_celular", "roubo e furto de celulares"): "celular_roubo_furto",
    ("roubo_furto_celular", "roubo de celulares"): "celular_roubo",
    ("roubo_furto_celular", "furto de celulares"): "celular_furto",
    ("roubo_furto_veiculos", "roubo e furto de veiculo"): "veiculo_roubo_furto",
    ("roubo_furto_veiculos", "roubo de veiculo"): "veiculo_roubo",
    ("roubo_furto_veiculos", "furto de veiculo"): "veiculo_furto",
    ("serie_historica_mvi", "mortes violentas intencionais - mvi"): "mortes_violentas",
    ("homicidio_doloso", "vitimas"): "homicidio_doloso",
    ("latrocinio", "vitimas"): "latrocinio",
    ("feminicidio", "feminicidios"): "feminicidio",
    ("estupro", "estupro e estupro de vulneravel | estupro e estupro de vulneravel"): "estupro",
    ("estupro", "estupro e estupro de vulneravel | total de estupros"): "estupro",
    ("estupro", "estupro e estupro de vulneravel | total de vitimas"): "estupro",
    ("letalidade_policial", "total"): "letalidade_policial",
    ("estelionato", "estelionato"): "estelionato",
}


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

    # "-" na planilha significa zero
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

    # Mantém só os indicadores do dashboard e o período escolhido
    df["indicador_dash"] = [MAPA.get((i, m)) for i, m in zip(df["indicador"], df["medida"])]
    df = df[df["indicador_dash"].notna() & df["valor"].notna()].copy()
    ano_minimo = df["indicador_dash"].map(
        lambda nome: ANO_INICIAL_MVI if nome == "mortes_violentas" else ANO_INICIAL
    )
    df = df[df["ano"] >= ano_minimo].copy()

    # Alerta: valores absolutos que divergem mais de 50% entre edições
    abs_df = df[df["tipo"] == "absoluto"]
    resumo = (
        abs_df.groupby(CHAVE)
        .agg(n=("edicao", "nunique"), vmin=("valor", "min"), vmax=("valor", "max"))
        .reset_index()
    )
    dif = resumo["vmax"] - resumo["vmin"]
    relativa = dif / resumo["vmax"].abs().clip(lower=1)
    com_alerta = resumo[(resumo["n"] >= 2) & (dif > TOLERANCIA_ABSOLUTO) & (relativa > LIMITE_ALERTA)]

    candidatos = abs_df.merge(com_alerta[CHAVE], on=CHAVE).sort_values("ordem")
    notas = {}
    for chave, grupo in candidatos.groupby(CHAVE):
        notas[chave] = " | ".join(f"{e}={v:g}" for e, v in zip(grupo["edicao"], grupo["valor"]))

    # A edição mais recente vence
    df = df.sort_values("ordem", ascending=False)
    df = df.drop_duplicates(CHAVE + ["tipo"], keep="first")

    absoluto = df[df["tipo"] == "absoluto"][CHAVE + ["valor", "edicao"]]
    absoluto = absoluto.rename(columns={"valor": "valor_absoluto", "edicao": "edicao_fonte"})
    taxa = df[df["tipo"] == "taxa"][CHAVE + ["valor"]].rename(columns={"valor": "taxa_100mil"})
    final = absoluto.merge(taxa, on=CHAVE, how="left")

    final["valor_absoluto"] = final["valor_absoluto"].round(0).astype("int64")
    final["taxa_100mil"] = final["taxa_100mil"].round(2)
    final["nota_alerta"] = [
        notas.get((i, u, a), "")
        for i, u, a in zip(final["indicador_dash"], final["sigla_uf"], final["ano"])
    ]
    final["alerta"] = (final["nota_alerta"] != "").astype(int)
    final = final.rename(columns={"indicador_dash": "indicador"})
    final = final[
        ["indicador", "sigla_uf", "ano", "valor_absoluto", "taxa_100mil", "alerta", "nota_alerta", "edicao_fonte"]
    ].sort_values(["indicador", "sigla_uf", "ano"])

    PASTA_DADOS.mkdir(exist_ok=True)
    agora = f"{datetime.now():%Y%m%d_%H%M%S}"
    destino = nome_livre(PASTA_DADOS, f"dashboard_dados_{agora}", ".csv")
    final.to_csv(destino, index=False, encoding="utf-8-sig")

    print(f"Pronto! CSV: {destino.name}")
    print(f"Linhas: {len(final)} | alertas: {int(final['alerta'].sum())}\n")
    quadro = final.groupby("indicador").agg(
        ano_inicial=("ano", "min"),
        ano_final=("ano", "max"),
        unidades=("sigla_uf", "nunique"),
        sem_taxa=("taxa_100mil", lambda s: int(s.isna().sum())),
        alertas=("alerta", "sum"),
    )
    print(quadro.to_string())


if __name__ == "__main__":
    main()