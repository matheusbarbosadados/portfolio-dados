import json
import os
import time
from datetime import datetime

import pandas as pd

PASTA = r"C:\3. Python Matheus\Mega Projetos\12. Depressão"
COVITEL = os.path.join(PASTA, "BD_Covitel_2023imputed_com_peso.csv")
SAIDA = os.path.join(PASTA, "dados_depressao.json")

CAPITAIS = {
    1: "Aracaju", 2: "Belém", 3: "Belo Horizonte", 4: "Boa Vista",
    5: "Campo Grande", 6: "Cuiabá", 7: "Curitiba", 8: "Florianópolis",
    9: "Fortaleza", 10: "Goiânia", 11: "João Pessoa", 12: "Macapá",
    13: "Maceió", 14: "Manaus", 15: "Natal", 16: "Palmas",
    17: "Porto Alegre", 18: "Porto Velho", 19: "Recife", 20: "Rio Branco",
    21: "Rio de Janeiro", 22: "Salvador", 23: "São Luís", 24: "São Paulo",
    25: "Teresina", 26: "Vitória", 27: "Distrito Federal",
}


def taxa(base, coluna_sim, coluna_valido):
    d = base[base[coluna_valido]]
    if len(d) == 0:
        return None
    pesos = d["peso"]
    resultado = {
        "n": int(len(d)),
        "casos": int(d[coluna_sim].sum()),
        "sem_peso": round(float(d[coluna_sim].mean() * 100), 2),
        "com_peso": None,
    }
    if pesos.sum() > 0:
        resultado["com_peso"] = round(
            float((d[coluna_sim] * pesos).sum() / pesos.sum() * 100), 2
        )
    return resultado


def por_grupo(base, coluna, coluna_sim, coluna_valido, por_ano=True):
    saida = {}
    if por_ano:
        for ano, g in base.groupby("ano"):
            saida[str(int(ano))] = por_grupo(g, coluna, coluna_sim, coluna_valido, False)
        return saida
    for valor, h in base.groupby(coluna, observed=True):
        r = taxa(h, coluna_sim, coluna_valido)
        if r:
            saida[str(valor)] = r
    return saida


def achar_vigitel():
    candidatos = [
        f for f in os.listdir(PASTA)
        if f.lower().startswith("vigitel") and f.lower().endswith(".csv")
    ]
    if not candidatos:
        raise FileNotFoundError("Nenhum CSV do Vigitel encontrado na pasta.")
    maior = max(candidatos, key=lambda f: os.path.getsize(os.path.join(PASTA, f)))
    return os.path.join(PASTA, maior)


def montar_vigitel():
    caminho = achar_vigitel()
    print(f"Vigitel: lendo {os.path.basename(caminho)} ...")

    cabecalho = pd.read_csv(caminho, nrows=0, encoding="latin-1").columns
    quero = ["ano", "cidade", "q6", "q7", "fesc", "r205", "r206", "r207", "pesorake2025"]
    usar = [c for c in quero if c in cabecalho]
    df = pd.read_csv(caminho, usecols=usar, low_memory=False, encoding="latin-1")

    for c in usar:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df = df[df["ano"].notna()].copy()
    df["ano"] = df["ano"].astype(int)

    df["peso"] = df["pesorake2025"].fillna(0)
    df["dep_valido"] = df["r205"].isin([1, 2])
    df["dep"] = df["r205"] == 1
    df["rec_valido"] = df["dep"] & df["r206"].isin([1, 2])
    df["rec"] = df["dep"] & (df["r206"] == 1)
    df["tom_valido"] = df["dep"] & df["r207"].isin([1, 2])
    df["tom"] = df["dep"] & (df["r207"] == 1)

    anos = sorted(int(a) for a in df.loc[df["dep_valido"], "ano"].unique())
    df = df[df["ano"].isin(anos)].copy()

    df["sexo"] = df["q7"].map({1: "Masculino", 2: "Feminino"})
    df["faixa_idade"] = pd.cut(
        df["q6"],
        bins=[17, 24, 34, 44, 54, 64, 150],
        labels=["18 a 24", "25 a 34", "35 a 44", "45 a 54", "55 a 64", "65 ou mais"],
    )
    df["capital"] = df["cidade"].map(CAPITAIS)
    if "fesc" in df.columns:
        df["escolaridade"] = df["fesc"].map(
            {1: "0 a 8 anos", 2: "9 a 11 anos", 3: "12 anos ou mais"}
        )

    total = {}
    for ano, g in df.groupby("ano"):
        total[str(int(ano))] = {
            "depressao": taxa(g, "dep", "dep_valido"),
            "receita": taxa(g, "rec", "rec_valido"),
            "tomando": taxa(g, "tom", "tom_valido"),
        }

    resultado = {
        "arquivo": os.path.basename(caminho),
        "anos": anos,
        "total": total,
        "por_sexo": por_grupo(df, "sexo", "dep", "dep_valido"),
        "por_idade": por_grupo(df, "faixa_idade", "dep", "dep_valido"),
        "por_capital": por_grupo(df, "capital", "dep", "dep_valido"),
    }
    if "escolaridade" in df.columns:
        resultado["por_escolaridade"] = por_grupo(df, "escolaridade", "dep", "dep_valido")
    return resultado


def para_bool(serie):
    t = serie.astype(str).str.strip().str.lower().str.replace("ã", "a", regex=False)
    sim = t.isin(["sim", "1", "1.0"])
    valido = sim | t.isin(["nao", "2", "2.0"])
    return valido, sim


def montar_covitel():
    print("Covitel: lendo CSV ...")
    quero = [
        "mm04", "mm04a", "mm04b", "mm04c", "mm05", "mm05a", "mm05b", "mm05c",
        "sexo", "idade3gr", "educnivel", "regional", "pesoamostral",
    ]
    try:
        cov = pd.read_csv(COVITEL, usecols=lambda c: c in quero, low_memory=False)
    except UnicodeDecodeError:
        cov = pd.read_csv(
            COVITEL, usecols=lambda c: c in quero, low_memory=False, encoding="latin-1"
        )

    print("Conferência dos valores (para checar se 'sim' e 'não' foram entendidos):")
    for c in ["mm04", "mm04a", "mm04b", "mm04c", "mm05", "sexo", "idade3gr", "educnivel", "regional"]:
        if c in cov.columns:
            print(f"  {c}: {cov[c].value_counts(dropna=False).head(8).to_dict()}")

    cov["peso"] = pd.to_numeric(cov["pesoamostral"], errors="coerce").fillna(0)

    for nome, prefixo in [("dep", "mm04"), ("ans", "mm05")]:
        cov[nome + "_valido"], cov[nome] = para_bool(cov[prefixo])
        for sufixo, chave in [("a", "novo12m"), ("b", "receita"), ("c", "tomando")]:
            v, s = para_bool(cov[prefixo + sufixo])
            cov[f"{nome}_{chave}_valido"] = cov[nome] & v
            cov[f"{nome}_{chave}"] = cov[nome] & s

    cov["amb_valido"] = cov["dep_valido"] & cov["ans_valido"]
    cov["amb"] = cov["dep"] & cov["ans"]
    cov["alg"] = cov["dep"] | cov["ans"]

    total = {}
    for nome in ["dep", "ans"]:
        total[nome] = {
            "diagnostico": taxa(cov, nome, nome + "_valido"),
            "novo12m": taxa(cov, nome + "_novo12m", nome + "_novo12m_valido"),
            "receita": taxa(cov, nome + "_receita", nome + "_receita_valido"),
            "tomando": taxa(cov, nome + "_tomando", nome + "_tomando_valido"),
        }
    total["ambos"] = taxa(cov, "amb", "amb_valido")
    total["pelo_menos_um"] = taxa(cov, "alg", "amb_valido")

    grupos = {}
    for coluna in ["sexo", "idade3gr", "educnivel", "regional"]:
        if coluna not in cov.columns:
            continue
        grupos[coluna] = {
            "depressao": por_grupo(cov, coluna, "dep", "dep_valido", por_ano=False),
            "ansiedade": por_grupo(cov, coluna, "ans", "ans_valido", por_ano=False),
            "ambos": por_grupo(cov, coluna, "amb", "amb_valido", por_ano=False),
        }
    return {"total": total, "grupos": grupos}


def main():
    inicio = time.time()
    vigitel = montar_vigitel()
    covitel = montar_covitel()

    resultado = {
        "gerado_em": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "avisos": [
            "Diagnóstico informado pela própria pessoa: o aumento pode refletir mais diagnósticos, não necessariamente mais doença.",
            "Vigitel cobre as capitais e o Distrito Federal, não o Brasil inteiro.",
            "O Vigitel só tem a pergunta de depressão a partir de 2020 e não tem 2022.",
            "Até 2021 o Vigitel usou só telefone fixo; de 2023 em diante inclui celular, o que pode afetar a comparação.",
            "De 2020 a 2024 o Vigitel teve cerca de 22 a 27 mil respostas válidas por ano, menos que nas edições anteriores.",
            "O Covitel é de 2023 (um ano só) e cobre o Brasil e suas cinco regiões.",
        ],
        "vigitel": vigitel,
        "covitel_2023": covitel,
    }

    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=1)

    print("")
    print("VIGITEL - depressão por ano (% com peso | % sem peso | receita | tomando):")
    for ano, d in vigitel["total"].items():
        dep, rec, tom = d["depressao"], d["receita"], d["tomando"]
        print(
            f"  {ano}: {dep['com_peso']}% | {dep['sem_peso']}% | "
            f"receita {rec['com_peso']}% | tomando {tom['com_peso']}%"
        )

    print("")
    print("COVITEL 2023 (% com peso):")
    t = covitel["total"]
    print(f"  depressão: {t['dep']['diagnostico']['com_peso']}%")
    print(f"  ansiedade: {t['ans']['diagnostico']['com_peso']}%")
    print(f"  as duas: {t['ambos']['com_peso']}%")
    print(f"  pelo menos uma: {t['pelo_menos_um']['com_peso']}%")

    print("")
    print(f"Arquivo gerado: {SAIDA}")
    print(f"Tempo: {time.time() - inicio:.0f} s")


main()