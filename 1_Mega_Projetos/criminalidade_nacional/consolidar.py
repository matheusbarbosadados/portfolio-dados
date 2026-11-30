import re
import unicodedata
from datetime import datetime
from itertools import combinations
from pathlib import Path
import tkinter as tk
from tkinter import filedialog

import pandas as pd

PASTA_SCRIPT = Path(__file__).resolve().parent
PASTA_DADOS = PASTA_SCRIPT / "dados_tratados"
PASTA_RELATORIOS = PASTA_SCRIPT / "relatorios"

AGRUPAR = {
    "outros_roubos": "roubos",
    "roubo_comercio_residencia_transeunte": "roubos",
    "roubo_financeira_carga_total": "roubos",
}

PREFIXOS_REDUNDANTES = {
    "homicidio_doloso": ["homicidios dolosos"],
    "latrocinio": ["latrocinio"],
}

TRACOS_ZERO = ["-", "–", "—"]
TOLERANCIA_ABSOLUTO = 0.5
CHAVE = ["indicador", "sigla_uf", "medida", "tipo", "ano"]


def escolher_csv():
    janela = tk.Tk()
    janela.withdraw()
    janela.attributes("-topmost", True)
    caminho = filedialog.askopenfilename(
        title="Escolha o CSV criminalidade_longo",
        initialdir=PASTA_SCRIPT,
        filetypes=[("CSV", "*.csv")],
    )
    janela.destroy()
    return caminho


def nome_livre(pasta, base, extensao):
    caminho = pasta / f"{base}{extensao}"
    contador = 2
    while caminho.exists():
        caminho = pasta / f"{base}_{contador}{extensao}"
        contador += 1
    return caminho


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = texto.lower().replace("–", "-")
    return re.sub(r"\s+", " ", texto).strip()


def ordem_edicao(edicao):
    achado = re.match(r"(\d{4})", str(edicao))
    return int(achado.group(1)) if achado else 0


def separar_tipo(partes):
    if not partes:
        return partes, "outro"
    ultimo = partes[-1]
    if "taxa" in ultimo:
        return partes[:-1], "taxa"
    if "abs" in ultimo:
        return partes[:-1], "absoluto"
    if "percentual" in ultimo or "%" in ultimo:
        return partes[:-1], "percentual"
    return partes, "outro"


def padronizar(indicador, medida):
    texto = "" if pd.isna(medida) else str(medida)
    partes = [normalizar(p) for p in texto.split(" | ")]
    partes = [p.replace("(incluindo feminicidios)", "") for p in partes]
    partes = [re.sub(r"\s+", " ", p).strip() for p in partes]
    partes = [p for p in partes if p]
    partes, tipo = separar_tipo(partes)
    partes = [p.replace("vitimas sexo feminino", "vitimas mulheres") for p in partes]
    partes = [re.sub(r"^no de ", "", p) for p in partes]
    redundantes = PREFIXOS_REDUNDANTES.get(indicador, [])
    partes = [p for p in partes if p not in redundantes]
    if not partes:
        partes = ["total"]
    return " | ".join(partes), tipo


def diagnostico(base):
    """Retorna linhas de texto explicando de onde vêm as divergências."""
    linhas = []
    absb = base[base["tipo"] == "absoluto"]

    # 1) Valores diferentes dentro da MESMA edição (linhas repetidas com números distintos)
    dup = absb.groupby(CHAVE + ["edicao"])["valor"].nunique()
    dup = dup[dup > 1].reset_index()
    linhas.append("1) VALORES DIFERENTES DENTRO DA MESMA EDICAO (mesma UF, medida e ano)")
    linhas.append(f"Total: {len(dup)}")
    if len(dup):
        por_ed = dup.groupby(["edicao", "indicador"]).size()
        for (edicao, indicador), n in por_ed.items():
            linhas.append(f"  {edicao} | {indicador}: {n}")

    piv = absb.pivot_table(index=CHAVE, columns="edicao", values="valor", aggfunc="first")
    edicoes = sorted(piv.columns, key=ordem_edicao)
    piv = piv[edicoes]
    n_ed = piv.notna().sum(axis=1)
    vmax = piv.max(axis=1)
    vmin = piv.min(axis=1)
    dif = vmax - vmin

    # 2) Tamanho das divergências
    div = (n_ed >= 2) & (dif > TOLERANCIA_ABSOLUTO)
    rel = dif[div] / vmax[div].abs().clip(lower=1)
    linhas.append("")
    linhas.append("2) TAMANHO DAS DIVERGENCIAS (diferenca em relacao ao maior valor)")
    linhas.append(f"Ate 10% (revisao pequena): {int((rel <= 0.10).sum())}")
    linhas.append(f"Entre 10% e 50%: {int(((rel > 0.10) & (rel <= 0.50)).sum())}")
    linhas.append(f"Acima de 50% (provavel erro de leitura): {int((rel > 0.50).sum())}")

    # 3) Edição contra a maioria (só casos com 3 ou mais edições)
    contagem = {e: [0, 0] for e in edicoes}
    for _, linha in piv[n_ed >= 3].iterrows():
        valores = linha.dropna()
        freq = valores.round().value_counts()
        if freq.iloc[0] < 2:
            continue
        if len(freq) > 1 and freq.iloc[1] == freq.iloc[0]:
            continue
        ref = freq.index[0]
        for e, v in valores.items():
            contagem[e][1] += 1
            if abs(v - ref) > TOLERANCIA_ABSOLUTO:
                contagem[e][0] += 1
    linhas.append("")
    linhas.append("3) EDICAO CONTRA A MAIORIA (anos que aparecem em 3 ou mais edicoes)")
    linhas.append("edicao: valores que discordam da maioria / valores avaliados")
    for e in edicoes:
        discorda, total = contagem[e]
        if total:
            linhas.append(f"  {e}: {discorda} / {total} ({discorda / total:.0%})")

    # 4) Pares de edições e teste de troca de ano
    linhas.append("")
    linhas.append("4) PARES DE EDICOES (comparados | divergentes | compativeis com troca de ano)")
    for a, b in combinations(edicoes, 2):
        par = piv[[a, b]].dropna()
        if par.empty:
            continue
        diverg = par[(par[a] - par[b]).abs() > TOLERANCIA_ABSOLUTO]
        explicadas = 0
        for (ind, uf, med, tip, ano), r in diverg.iterrows():
            va, vb = r[a], r[b]
            if va <= 0 or vb <= 0:
                continue
            for d in (-1, 1):
                chave2 = (ind, uf, med, tip, ano + d)
                if chave2 in piv.index:
                    outro = piv.loc[chave2]
                    if abs(outro[b] - va) <= TOLERANCIA_ABSOLUTO or abs(outro[a] - vb) <= TOLERANCIA_ABSOLUTO:
                        explicadas += 1
                        break
        linhas.append(f"  {a} x {b}: {len(par)} | {len(diverg)} | {explicadas}")
        
    # 5) Divergências acima de 50%, uma por linha
    grandes = piv[div & ((dif / vmax.abs().clip(lower=1)) > 0.50)]
    linhas.append("")
    linhas.append(f"5) DIVERGENCIAS ACIMA DE 50% ({len(grandes)} casos)")
    for (ind, uf, med, tip, ano), r in grandes.iterrows():
        vals = ", ".join(f"{e}={v:g}" for e, v in r.dropna().items())
        linhas.append(f"  {ind} | {uf} | {med[:40]} | {ano} | {vals}")
    return linhas


def main():
    caminho = escolher_csv()
    if not caminho:
        print("Nenhum arquivo escolhido.")
        return

    df = pd.read_csv(caminho, encoding="utf-8-sig")
    df["obs"] = df["obs"].fillna("").astype(str)
    total_inicial = len(df)

    # "-" na planilha significa zero
    zeros = df["valor"].isna() & df["obs"].str.strip().isin(TRACOS_ZERO)
    df.loc[zeros, "valor"] = 0.0
    n_zeros = int(zeros.sum())

    df["indicador"] = df["indicador"].replace(AGRUPAR)
    df["ordem"] = df["edicao"].map(ordem_edicao)

    pares = df[["indicador", "medida"]].drop_duplicates().copy()
    resultado = [padronizar(i, m) for i, m in zip(pares["indicador"], pares["medida"])]
    pares["medida_nova"] = [r[0] for r in resultado]
    pares["tipo"] = [r[1] for r in resultado]
    df = df.merge(pares, on=["indicador", "medida"], how="left")
    df["medida"] = df["medida_nova"]
    df = df.drop(columns=["medida_nova"])

    # Comparação dos anos que aparecem em mais de uma edição
    base = df[df["valor"].notna()]
    comparar = (
        base.groupby(CHAVE)
        .agg(n_edicoes=("edicao", "nunique"), vmin=("valor", "min"), vmax=("valor", "max"))
        .reset_index()
    )
    comparar = comparar[comparar["n_edicoes"] > 1].copy()
    comparar["dif"] = comparar["vmax"] - comparar["vmin"]
    absolutos = comparar[comparar["tipo"] == "absoluto"]
    divergentes = absolutos[absolutos["dif"] > TOLERANCIA_ABSOLUTO]

    linhas_diagnostico = diagnostico(base)

    # Junta: a edição mais recente vence (com valor preenchido)
    df["tem_valor"] = df["valor"].notna()
    df = df.sort_values(["tem_valor", "ordem"], ascending=[False, False])
    df = df.drop_duplicates(CHAVE, keep="first")
    df = df.rename(columns={"edicao": "edicao_fonte"})
    final = df[["indicador", "sigla_uf", "ano", "medida", "tipo", "valor", "edicao_fonte", "obs"]]
    final = final.sort_values(["indicador", "medida", "tipo", "sigla_uf", "ano"])

    PASTA_DADOS.mkdir(exist_ok=True)
    PASTA_RELATORIOS.mkdir(exist_ok=True)
    agora = f"{datetime.now():%Y%m%d_%H%M%S}"
    destino_csv = nome_livre(PASTA_DADOS, f"criminalidade_consolidado_{agora}", ".csv")
    final.to_csv(destino_csv, index=False, encoding="utf-8-sig")

    destino_rel = nome_livre(PASTA_RELATORIOS, f"consolidacao_{agora}", ".txt")
    com_valor = final[final["valor"].notna()]
    with open(destino_rel, "w", encoding="utf-8") as saida:
        saida.write(f"CSV DE ENTRADA: {Path(caminho).name}\n")
        saida.write(f"LINHAS ANTES: {total_inicial}\n")
        saida.write(f"LINHAS DEPOIS: {len(final)}\n")
        saida.write(f"TRACOS '-' CONVERTIDOS EM ZERO: {n_zeros}\n")
        saida.write(f"CSV NOVO: {destino_csv.name}\n")

        saida.write("\nANOS COM DADOS POR INDICADOR\n")
        for indicador, grupo in com_valor.groupby("indicador"):
            anos = sorted(grupo["ano"].unique())
            faltando = [a for a in range(anos[0], anos[-1] + 1) if a not in anos]
            texto = f"{indicador}: {anos[0]}-{anos[-1]}"
            if faltando:
                texto += f" | faltando: {faltando}"
            saida.write(texto + "\n")

        saida.write("\nCOMPARACAO ENTRE EDICOES (somente numeros absolutos)\n")
        saida.write(f"Valores comparados: {len(absolutos)} | divergentes: {len(divergentes)}\n")
        for indicador, grupo in absolutos.groupby("indicador"):
            n_div = int((grupo["dif"] > TOLERANCIA_ABSOLUTO).sum())
            saida.write(f"{indicador}: comparados {len(grupo)} | divergentes {n_div}\n")
        for indicador, grupo in divergentes.groupby("indicador"):
            saida.write(f"\nExemplos de divergencia em {indicador}\n")
            grupo = grupo.assign(rel=grupo["dif"] / grupo["vmax"].abs().clip(lower=1))
            for _, r in grupo.sort_values("rel", ascending=False).head(3).iterrows():
                vistos = base[
                    (base["indicador"] == r["indicador"])
                    & (base["sigla_uf"] == r["sigla_uf"])
                    & (base["medida"] == r["medida"])
                    & (base["tipo"] == r["tipo"])
                    & (base["ano"] == r["ano"])
                ]
                valores = ", ".join(f"{e}={v:g}" for e, v in zip(vistos["edicao"], vistos["valor"]))
                saida.write(f"  {r['sigla_uf']} | {r['medida'][:60]} | {int(r['ano'])} | {valores}\n")

        saida.write("\nDIAGNOSTICO DAS DIVERGENCIAS\n\n")
        for linha in linhas_diagnostico:
            saida.write(linha + "\n")

        saida.write("\nMEDIDAS PADRONIZADAS (medida | tipo | anos | UFs)\n")
        resumo = (
            com_valor.groupby(["indicador", "medida", "tipo"])
            .agg(a=("ano", "min"), b=("ano", "max"), ufs=("sigla_uf", "nunique"))
            .reset_index()
        )
        for indicador, grupo in resumo.groupby("indicador"):
            saida.write(f"\n{indicador}\n")
            for _, r in grupo.head(60).iterrows():
                saida.write(f"  - {r['medida'][:70]} | {r['tipo']} | {r['a']}-{r['b']} | {r['ufs']}\n")

    print(f"Pronto! CSV: {destino_csv.name}")
    print(f"Relatório: {destino_rel.name}")


if __name__ == "__main__":
    main()