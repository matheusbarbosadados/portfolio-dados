import numbers
import re
import unicodedata
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog

import pandas as pd

PASTA_SCRIPT = Path(__file__).resolve().parent
PASTA_DADOS = PASTA_SCRIPT / "dados_tratados"
PASTA_RELATORIOS = PASTA_SCRIPT / "relatorios"
EXTENSOES = (".xlsx", ".xlsm", ".xls")

SIGLAS = {
    "brasil": "BR", "acre": "AC", "alagoas": "AL", "amapa": "AP",
    "amazonas": "AM", "bahia": "BA", "ceara": "CE", "distrito federal": "DF",
    "espirito santo": "ES", "goias": "GO", "maranhao": "MA",
    "mato grosso": "MT", "mato grosso do sul": "MS", "minas gerais": "MG",
    "para": "PA", "paraiba": "PB", "parana": "PR", "pernambuco": "PE",
    "piaui": "PI", "rio de janeiro": "RJ", "rio grande do norte": "RN",
    "rio grande do sul": "RS", "rondonia": "RO", "roraima": "RR",
    "santa catarina": "SC", "sao paulo": "SP", "sergipe": "SE",
    "tocantins": "TO",
}

RECONHECIDOS = dict(SIGLAS)
for _nome, _sigla in SIGLAS.items():
    RECONHECIDOS[_sigla.lower()] = _sigla

PROIBIDAS_GERAIS = ["capitais", "semestre"]

ALVOS = [
    ("mortes_violentas", ["mortes violentas intencionais"],
     ["serie historica", "qualidade", "cidades", "crianc", "comparacao", "proporcao"]),
    ("serie_historica_mvi", ["serie historica das mortes violentas"], []),
    ("homicidio_doloso", ["homicidios dolosos"], ["mulheres", "multiplos"]),
    ("latrocinio", ["latrocinio"], []),
    ("letalidade_policial", ["mortes decorrentes de intervencoes policiais"], ["proporcao"]),
    ("feminicidio", ["homicidios de mulheres e feminicidios"], []),
    ("roubo_furto_veiculos", ["roubo e furto de veiculos"], ["por tipo"]),
    ("roubo_furto_celular", ["roubo e furto de celulares"], ["quantidade"]),
    ("roubo_comercio_residencia_transeunte", ["roubo a estabelecimento comercial"], []),
    ("roubo_financeira_carga_total", ["roubo a instituicao financeira"], []),
    ("outros_roubos", ["outros roubos"], []),
    ("estelionato", ["estelionato"], []),
    ("estupro", ["estupro"],
     ["tentativa de estupro e tentativa", "vitimas mulheres", "crianc",
      "divulgacao", "assedio", "delegacia"]),
]


def escolher_pasta():
    janela = tk.Tk()
    janela.withdraw()
    janela.attributes("-topmost", True)
    pasta = filedialog.askdirectory(
        title="Escolha a pasta com os anuários",
        initialdir=PASTA_SCRIPT,
    )
    janela.destroy()
    return pasta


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


def limpar_notas(texto):
    texto = re.sub(r"\(\s*\d+\s*\)", "", str(texto))
    return re.sub(r"\s+", " ", texto).strip()


def limpar_nome_uf(valor):
    if pd.isna(valor):
        return ""
    texto = re.sub(r"\(.*?\)", "", str(valor)).replace("*", "")
    return normalizar(texto)


def rotulo_edicao(arquivo):
    achado = re.search(r"(20\d{2})\D{1,3}(20\d{2})", arquivo.stem)
    if achado:
        return f"{achado.group(1)}-{achado.group(2)}"
    return arquivo.stem


def celulas_preenchidas(tabela, i):
    resultado = []
    for j, valor in enumerate(tabela.iloc[i].tolist()):
        if pd.notna(valor):
            texto = str(valor).strip()
            if texto and "voltar ao" not in texto.lower():
                resultado.append((j, texto))
    return resultado


def texto_topo(tabela, linhas=6):
    partes = []
    contados = 0
    for i in range(min(len(tabela), 20)):
        celulas = celulas_preenchidas(tabela, i)
        if celulas:
            partes += [t for _, t in celulas]
            contados += 1
            if contados == linhas:
                break
    return normalizar(" | ".join(partes))


def amostra_coluna_a(tabela, limite=12):
    valores = []
    for v in tabela.iloc[:, 0].tolist():
        if pd.notna(v):
            t = re.sub(r"\s+", " ", str(v)).strip()
            if t and t[:20] not in valores:
                valores.append(t[:20])
        if len(valores) >= limite:
            break
    return "; ".join(valores[3:])


def nomes_nao_reconhecidos(tabela, estrutura, limite=8):
    resultado = []
    coluna = estrutura["col_uf"]
    for v in tabela.iloc[estrutura["primeira"]:, coluna].tolist():
        if pd.notna(v):
            t = limpar_nome_uf(v)
            if t and t not in RECONHECIDOS and t[:18] not in resultado:
                resultado.append(t[:18])
        if len(resultado) >= limite:
            break
    return "; ".join(resultado)


def analisar_estrutura(tabela):
    if tabela.shape[1] < 2:
        return None

    # A coluna dos estados pode ser A, B ou C (tabelas com "Grupo 1", "Grupo 2"...)
    melhor_coluna = None
    melhores_linhas = []
    for coluna in range(min(3, tabela.shape[1] - 1)):
        nomes = [limpar_nome_uf(v) for v in tabela.iloc[:, coluna].tolist()]
        linhas = [i for i, n in enumerate(nomes) if n in RECONHECIDOS]
        if len(linhas) > len(melhores_linhas):
            melhor_coluna = coluna
            melhores_linhas = linhas
    if not melhores_linhas:
        return None

    linhas_dados = sorted(set(melhores_linhas) | {
        i for i in range(len(tabela))
        for c in range(melhor_coluna)
        if limpar_nome_uf(tabela.iat[i, c]) in RECONHECIDOS
    })
    primeira = linhas_dados[0]

    inicio = primeira
    for i in range(primeira):
        celulas = celulas_preenchidas(tabela, i)
        if not celulas:
            continue
        inicial = normalizar(celulas[0][1])
        if inicial.startswith("tabela") or inicial.startswith("quadro") or len(celulas) == 1:
            continue
        inicio = i
        break

    partes = []
    for i in range(inicio):
        partes += [t for _, t in celulas_preenchidas(tabela, i)]
    if inicio < primeira:
        celulas = celulas_preenchidas(tabela, inicio)
        if celulas:
            partes.append(celulas[0][1])

    return {
        "linhas_dados": linhas_dados,
        "primeira": primeira,
        "inicio": inicio,
        "col_uf": melhor_coluna,
        "titulo_norm": normalizar(" | ".join(partes)),
    }


def motivo_exclusao(titulo, obrigatorias, proibidas):
    if not titulo.startswith("tabela"):
        return "titulo nao comeca com tabela"
    if "unidades da federacao" not in titulo:
        return "sem 'unidades da federacao' no titulo"
    for p in PROIBIDAS_GERAIS + proibidas:
        if p in titulo:
            return f"excluida por '{p}'"
    for k in obrigatorias:
        if k not in titulo:
            return f"falta '{k}'"
    return ""


def montar_niveis(tabela, estrutura):
    total = tabela.shape[1]
    primeira_coluna = estrutura["col_uf"] + 1
    linhas_cab = [
        i for i in range(estrutura["inicio"], estrutura["primeira"])
        if celulas_preenchidas(tabela, i)
    ]
    niveis = []
    inicios_acima = set()
    for i in linhas_cab:
        valores = tabela.iloc[i].tolist()
        nivel = [None] * total
        ultimo = None
        for j in range(primeira_coluna, total):
            v = valores[j]
            if pd.notna(v) and str(v).strip() != "":
                ultimo = str(v).strip()
            elif j in inicios_acima:
                ultimo = None
            nivel[j] = ultimo
        niveis.append(nivel)
        for j in range(primeira_coluna, total):
            v = valores[j]
            if pd.notna(v) and str(v).strip() != "":
                inicios_acima.add(j)
    return niveis


def descrever_coluna(niveis, j):
    textos = [n[j] for n in niveis if n[j]]
    if not textos:
        return None
    for t in textos:
        n = normalizar(t)
        if "variac" in n or "var(%)" in n:
            return None
    ano = None
    posicao_ano = None
    for pos in range(len(textos) - 1, -1, -1):
        anos = set(re.findall(r"(?<!\d)((?:19|20)\d{2})(?!\d)", textos[pos]))
        if len(anos) == 1:
            ano = int(anos.pop())
            posicao_ano = pos
            break
    if ano is None:
        return None
    partes = [limpar_notas(t) for pos, t in enumerate(textos) if pos != posicao_ano]
    medida = " | ".join(p for p in partes if p)
    return ano, medida


def converter_valor(bruto):
    if isinstance(bruto, numbers.Number):
        return float(bruto), ""
    texto = str(bruto).strip()
    try:
        return float(texto.replace(",", ".")), ""
    except ValueError:
        return None, texto


def extrair_tabela(tabela, estrutura):
    niveis = montar_niveis(tabela, estrutura)
    linhas = estrutura["linhas_dados"]
    coluna_uf = estrutura["col_uf"]
    colunas = {}
    for j in range(coluna_uf + 1, tabela.shape[1]):
        if not tabela.iloc[linhas, j].notna().any():
            continue
        descricao = descrever_coluna(niveis, j)
        if descricao:
            colunas[j] = descricao

    registros = []
    vistos = set()
    repetidas = 0
    for i in linhas:
        nome = ""
        for c in range(coluna_uf, -1, -1):
            nome = limpar_nome_uf(tabela.iat[i, c])
            if nome in RECONHECIDOS:
                break
        sigla = RECONHECIDOS[nome]
        for j, (ano, medida) in colunas.items():
            bruto = tabela.iat[i, j]
            if pd.isna(bruto):
                continue
            chave = (sigla, medida, ano)
            if chave in vistos:
                repetidas += 1
                continue
            vistos.add(chave)
            valor, obs = converter_valor(bruto)
            registros.append((sigla, medida, ano, valor, obs))
    return registros, len(colunas), repetidas


def main():
    pasta = escolher_pasta()
    if not pasta:
        print("Nenhuma pasta escolhida.")
        return

    arquivos = sorted(
        (p for p in Path(pasta).iterdir()
         if p.suffix.lower() in EXTENSOES and not p.name.startswith("~$")),
        key=rotulo_edicao,
    )
    if not arquivos:
        print("Nenhuma planilha encontrada nessa pasta.")
        return

    PASTA_DADOS.mkdir(exist_ok=True)
    PASTA_RELATORIOS.mkdir(exist_ok=True)
    print(f"{len(arquivos)} planilhas encontradas.")

    todos = []
    relatorio = []
    medidas_por_edicao = {}

    for arquivo in arquivos:
        edicao = rotulo_edicao(arquivo)
        print(f"Lendo: {arquivo.name} ...")
        try:
            abas = pd.read_excel(arquivo, sheet_name=None, header=None)
        except Exception as erro:
            relatorio.append(f"{edicao} | ERRO AO LER O ARQUIVO: {erro}")
            continue

        estruturas = {}
        topos = {}
        for nome, tabela in abas.items():
            try:
                topos[nome] = texto_topo(tabela)
                estrutura = analisar_estrutura(tabela)
            except Exception:
                estrutura = None
            if estrutura:
                estruturas[nome] = estrutura

        for indicador, obrigatorias, proibidas in ALVOS:
            achadas = [
                n for n, e in estruturas.items()
                if motivo_exclusao(e["titulo_norm"], obrigatorias, proibidas) == ""
            ]

            if not achadas:
                candidatas = [
                    n for n in abas
                    if topos.get(n, "").startswith("tabela")
                    and all(k in topos[n] for k in obrigatorias)
                    and not any(p in topos[n] for p in PROIBIDAS_GERAIS)
                ][:3]
                diagnosticos = []
                for n in candidatas:
                    if n not in estruturas:
                        diagnosticos.append(
                            f"{n}: sem UFs reconhecidas (coluna A: {amostra_coluna_a(abas[n])})"
                        )
                    else:
                        motivo = motivo_exclusao(estruturas[n]["titulo_norm"], obrigatorias, proibidas)
                        diagnosticos.append(f"{n}: {motivo}")
                linha = f"{edicao} | {indicador} | NAO ENCONTRADA"
                if diagnosticos:
                    linha += " | candidatas: " + " || ".join(diagnosticos)
                relatorio.append(linha)
                continue

            nome = achadas[0]
            try:
                registros, n_colunas, repetidas = extrair_tabela(abas[nome], estruturas[nome])
            except Exception as erro:
                relatorio.append(f"{edicao} | {indicador} | aba {nome} | ERRO: {erro}")
                continue

            for sigla, medida, ano, valor, obs in registros:
                todos.append((edicao, indicador, sigla, medida, ano, valor, obs))
                medidas_por_edicao.setdefault((edicao, indicador), set()).add(medida)

            ufs = {r[0] for r in registros}
            anos = sorted({r[2] for r in registros})
            faixa = f"{anos[0]}-{anos[-1]}" if anos else "sem anos"
            linha = (f"{edicao} | {indicador} | aba {nome} | UFs: {len(ufs)} | "
                     f"colunas: {n_colunas} | anos: {faixa} | linhas: {len(registros)}")
            if len(ufs) != 28:
                linha += (" | ATENCAO: esperado 28 | coluna dos estados sem reconhecer: "
                          + nomes_nao_reconhecidos(abas[nome], estruturas[nome]))
            if repetidas:
                linha += f" | repetidas ignoradas: {repetidas}"
            if len(achadas) > 1:
                linha += f" | outras abas casadas: {', '.join(achadas[1:])}"
            relatorio.append(linha)

    agora = f"{datetime.now():%Y%m%d_%H%M%S}"
    colunas_csv = ["edicao", "indicador", "sigla_uf", "medida", "ano", "valor", "obs"]
    tabela_final = pd.DataFrame(todos, columns=colunas_csv)
    destino_csv = nome_livre(PASTA_DADOS, f"criminalidade_longo_{agora}", ".csv")
    tabela_final.to_csv(destino_csv, index=False, encoding="utf-8-sig")

    destino_rel = nome_livre(PASTA_RELATORIOS, f"conferencia_{agora}", ".txt")
    ultima = rotulo_edicao(arquivos[-1])
    edicoes_mostrar = []
    for e in [ultima, "2020-2021", "2018-2019", "2016-2017"]:
        if e not in edicoes_mostrar:
            edicoes_mostrar.append(e)

    with open(destino_rel, "w", encoding="utf-8") as saida:
        saida.write(f"PLANILHAS LIDAS: {len(arquivos)}\n")
        saida.write(f"LINHAS NO CSV: {len(tabela_final)}\n")
        saida.write(f"CSV: {destino_csv.name}\n\n")
        for linha in relatorio:
            saida.write(linha + "\n")
        for e in edicoes_mostrar:
            saida.write(f"\nMEDIDAS NA EDIÇÃO {e}\n")
            for indicador, _, _ in ALVOS:
                medidas = sorted(medidas_por_edicao.get((e, indicador), []))
                if not medidas:
                    continue
                if e == ultima:
                    limite = 15
                elif indicador == "outros_roubos":
                    limite = 30
                else:
                    limite = 6
                saida.write(f"\n{indicador}\n")
                for medida in medidas[:limite]:
                    saida.write(f"  - {medida[:100]}\n")

    print(f"Pronto! CSV: {destino_csv.name}")
    print(f"Relatório: {destino_rel.name}")


if __name__ == "__main__":
    main()