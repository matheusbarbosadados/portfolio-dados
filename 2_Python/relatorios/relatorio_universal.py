import base64
import json
import re
import time
from datetime import datetime
from io import StringIO
from pathlib import Path
from tkinter import Tk, filedialog

import numpy as np
import pandas as pd

try:
    import sons
except ImportError:
    sons = None

# ---------------- CONFIGURAÇÕES ----------------
PASTA_DO_CODIGO = Path(__file__).resolve().parent
PASTA_SAIDA = PASTA_DO_CODIGO / "relatorios"  # onde os relatórios são salvos
MAX_COLUNAS_NUMERICAS = 15  # colunas numéricas resumidas
MAX_COLUNAS_TEXTO = 10  # colunas de texto resumidas
TOP_CATEGORIAS = 5  # categorias mais comuns mostradas
MAX_PONTOS_LISTADOS = 12  # gráficos com até N pontos listam todos os valores
MAX_TABELAS = 15  # máximo de tabelas resumidas por arquivo (JSON, Excel, HTML)
MAX_NIVEL_JSON = 4  # profundidade máxima ao procurar tabelas no JSON
LINHAS_TXT_EXEMPLO = 15  # linhas mostradas de um TXT que não é tabela
MAX_SCRIPT = 300_000  # scripts maiores que isso são ignorados (provável biblioteca)
MAX_BLOCOS_JS = 60  # máximo de blocos de dados lidos dos scripts de um HTML
MAX_ITENS_ROTULO = 8  # rótulos mostrados por lista
LARGURA = 70  # largura das linhas de título
NOMES_ANO = {"ano", "anos", "year"}
NOMES_MES = {"mes", "mês", "month"}
TIPOS_ARQUIVO = [
    ("Dados e dashboards", "*.csv *.xlsx *.xls *.json *.html *.htm *.txt"),
    ("CSV ou TXT", "*.csv *.txt"),
    ("Excel", "*.xlsx *.xls"),
    ("JSON", "*.json"),
    ("HTML", "*.html *.htm"),
]
BIBLIOTECAS = {
    "Chart.js": ["chart.js", "new chart("],
    "ECharts": ["echarts"],
    "D3": ["d3.v", "d3.min", "d3.select", "d3js.org"],
    "Leaflet": ["leaflet"],
    "Highcharts": ["highcharts"],
    "Vega": ["vega"],
    "ApexCharts": ["apexcharts"],
    "Plotly": ["plotly"],
}
PADRAO_LITERAL = re.compile(
    r"(?:(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*([\[{]))"
    r"|(?:([A-Za-z_$][\w$]*)\s*:\s*(\[))"
)


# ---------------- FORMATAÇÃO ----------------
def formatar_numero(valor):
    """Formata número com ponto de milhar e vírgula decimal."""
    try:
        valor = float(valor)
    except (TypeError, ValueError):
        return str(valor)
    if np.isnan(valor):
        return "vazio"
    if not np.isfinite(valor):
        return str(valor)
    casas = 0 if abs(valor) >= 1000 or valor == round(valor) else 2
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_percentual(valor):
    """Formata variação percentual com sinal."""
    return f"{valor:+.1f}%".replace(".", ",")


def formatar_categoria(valor):
    """Mostra categorias de forma curta e sem .0 desnecessário."""
    if isinstance(valor, (int, float, np.integer, np.floating)) and float(valor).is_integer():
        return str(int(valor))
    return str(valor)[:40]


def cabecalho(texto):
    """Cria um título destacado."""
    return ["", "=" * LARGURA, texto, "=" * LARGURA]


def limpar_html(texto):
    """Remove tags HTML e espaços repetidos."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", texto)).strip()


# ---------------- ESCOLHA DOS ARQUIVOS ----------------
def escolher_arquivos():
    """Abre a janela do Windows para escolher um ou vários arquivos (CTRL)."""
    janela = Tk()
    janela.withdraw()
    janela.attributes("-topmost", True)
    caminhos = filedialog.askopenfilenames(
        title="Escolha um ou mais arquivos (CTRL para vários): CSV, Excel, JSON, TXT ou HTML",
        initialdir=PASTA_DO_CODIGO,
        filetypes=TIPOS_ARQUIVO,
    )
    janela.destroy()
    return [Path(c) for c in caminhos]


# ---------------- RESUMO DE TABELAS ----------------
def resumir_tabela(df, nome):
    """Resume uma tabela: tamanho, vazios, números, categorias e soma por ano."""
    df = df.loc[:, ~(df.columns.astype(str).str.startswith("Unnamed") & df.isna().all())]
    vazios = int(df.isna().sum().sum())
    try:
        duplicadas = int(df.duplicated().sum())
    except TypeError:
        duplicadas = 0
    nomes_colunas = ", ".join(str(c) for c in list(df.columns)[:30])
    linhas = [
        f"Tabela: {nome}",
        f"  Linhas: {formatar_numero(len(df))} | Colunas: {len(df.columns)}",
        f"  Nomes das colunas: {nomes_colunas}",
        f"  Células vazias: {formatar_numero(vazios)} | Linhas duplicadas: {formatar_numero(duplicadas)}",
    ]

    numericas = df.select_dtypes(include="number")
    if not numericas.empty:
        linhas += ["", "  Colunas numéricas (soma | média | mínimo | máximo):"]
        for coluna in list(numericas.columns)[:MAX_COLUNAS_NUMERICAS]:
            serie = numericas[coluna].dropna()
            if serie.empty:
                continue
            if str(coluna).lower() in NOMES_ANO | NOMES_MES:
                linhas.append(
                    f"    {coluna}: valores de {formatar_numero(serie.min())} a {formatar_numero(serie.max())}"
                )
            else:
                linhas.append(
                    f"    {coluna}: {formatar_numero(serie.sum())} | {formatar_numero(serie.mean())}"
                    f" | {formatar_numero(serie.min())} | {formatar_numero(serie.max())}"
                )

    textuais = df.select_dtypes(exclude="number")
    colunas_texto = []
    for coluna in list(textuais.columns)[:MAX_COLUNAS_TEXTO]:
        serie = textuais[coluna].dropna().astype(str)
        if serie.empty:
            continue
        top = serie.value_counts().head(TOP_CATEGORIAS)
        comuns = ", ".join(f"{str(valor)[:40]} ({quantidade})" for valor, quantidade in top.items())
        colunas_texto.append(f"    {coluna}: {serie.nunique()} valores distintos; mais comuns: {comuns}")
    if colunas_texto:
        linhas += ["", "  Colunas de texto:"] + colunas_texto

    coluna_ano = next((c for c in df.columns if str(c).lower() in NOMES_ANO), None)
    if coluna_ano is not None and not numericas.empty:
        outras = [
            c for c in numericas.columns
            if c != coluna_ano and str(c).lower() not in NOMES_MES
        ][:5]
        if outras:
            por_ano = df.groupby(coluna_ano)[outras].sum()
            variacoes = por_ano.pct_change() * 100
            linhas += ["", f"  Soma por {coluna_ano} (com variação sobre o ano anterior):"]
            for ano, linha in por_ano.iterrows():
                partes = []
                for coluna in outras:
                    texto = f"{coluna} {formatar_numero(linha[coluna])}"
                    variacao = variacoes.loc[ano, coluna]
                    if np.isfinite(variacao):
                        texto += f" ({formatar_percentual(variacao)})"
                    partes.append(texto)
                linhas.append(f"    {formatar_categoria(ano)}: " + " | ".join(partes))
    return linhas


def resumir_varias_tabelas(tabelas):
    """Resume uma lista de (nome, tabela), limitando a quantidade."""
    linhas = []
    for nome, tabela in tabelas[:MAX_TABELAS]:
        linhas += [""] + resumir_tabela(tabela, nome)
    if len(tabelas) > MAX_TABELAS:
        linhas.append(f"\n(Mais {len(tabelas) - MAX_TABELAS} tabelas não foram resumidas.)")
    return linhas


# ---------------- LEITURA POR TIPO ----------------
def ler_tabela_texto(caminho):
    """Tenta ler CSV ou TXT como tabela; devolve None se não der."""
    for codificacao in ("utf-8-sig", "latin-1"):
        try:
            return pd.read_csv(caminho, sep=None, engine="python", encoding=codificacao)
        except UnicodeDecodeError:
            continue
        except Exception:
            return None
    return None


def resumir_csv_txt(caminho):
    """Resume CSV ou TXT; se o TXT não for tabela, mostra o começo do texto."""
    tabela = ler_tabela_texto(caminho)
    if tabela is not None and len(tabela.columns) >= 2 and len(tabela) > 1:
        return [""] + resumir_tabela(tabela, caminho.name)
    texto = caminho.read_text(encoding="utf-8", errors="ignore")
    linhas_texto = texto.splitlines()
    linhas = [
        "",
        "Arquivo de texto (não parece uma tabela).",
        f"  Linhas: {formatar_numero(len(linhas_texto))} | Palavras: {formatar_numero(len(texto.split()))}",
        f"  Primeiras {LINHAS_TXT_EXEMPLO} linhas:",
    ]
    linhas += [f"    {linha[:120]}" for linha in linhas_texto[:LINHAS_TXT_EXEMPLO]]
    return linhas


def resumir_excel(caminho):
    """Resume cada aba de um arquivo Excel."""
    abas = pd.read_excel(caminho, sheet_name=None)
    linhas = [f"Abas encontradas: {len(abas)}"]
    return linhas + resumir_varias_tabelas([(f"aba {nome}", tabela) for nome, tabela in abas.items()])


def coletar_tabelas_json(objeto, nome, tabelas, soltos, nivel=0):
    """Procura tabelas e valores soltos dentro de um JSON."""
    if nivel > MAX_NIVEL_JSON:
        return
    if isinstance(objeto, list):
        if not objeto:
            return
        if all(isinstance(item, dict) for item in objeto):
            tabelas.append((nome or "raiz", pd.json_normalize(objeto)))
        elif all(isinstance(item, (int, float)) and not isinstance(item, bool) for item in objeto):
            tabelas.append((nome or "raiz", pd.DataFrame({"valor": objeto})))
        else:
            soltos.append((nome or "raiz", f"lista com {len(objeto)} itens"))
    elif isinstance(objeto, dict):
        valores = list(objeto.values())
        colunar = (
            len(valores) >= 2
            and all(isinstance(v, list) for v in valores)
            and len({len(v) for v in valores}) == 1
            and all(not isinstance(i, (dict, list)) for v in valores for i in v)
        )
        if colunar:
            tabelas.append((nome or "raiz", pd.DataFrame(objeto)))
            return
        for chave, valor in objeto.items():
            coletar_tabelas_json(valor, f"{nome}.{chave}" if nome else str(chave), tabelas, soltos, nivel + 1)
    else:
        soltos.append((nome or "raiz", objeto))


def linhas_de_json_python(objeto, nome_base):
    """Resume um objeto Python vindo de JSON: tabelas e valores soltos."""
    tabelas, soltos = [], []
    coletar_tabelas_json(objeto, nome_base, tabelas, soltos)
    linhas = []
    if tabelas:
        linhas += resumir_varias_tabelas(tabelas)
    if soltos:
        linhas += ["", "Valores soltos (nome: valor):"]
        for nome, valor in soltos[:30]:
            linhas.append(f"  {nome}: {str(valor)[:100]}")
        if len(soltos) > 30:
            linhas.append(f"  (Mais {len(soltos) - 30} valores não mostrados.)")
    return linhas, len(tabelas) + len(soltos)


def resumir_json(caminho):
    """Resume um arquivo JSON: tabelas encontradas e valores soltos."""
    try:
        objeto = json.loads(caminho.read_text(encoding="utf-8-sig"))
    except UnicodeDecodeError:
        objeto = json.loads(caminho.read_text(encoding="latin-1"))
    linhas, quantidade = linhas_de_json_python(objeto, "")
    return [f"Itens encontrados dentro do JSON: {quantidade}"] + linhas


# ---------------- GRÁFICOS (PLOTLY E JAVASCRIPT) ----------------
def decodificar_valores(valores):
    """Converte listas ou arrays binários do Plotly em lista comum."""
    if isinstance(valores, dict) and "bdata" in valores:
        try:
            bruto = base64.b64decode(valores["bdata"])
            return list(np.frombuffer(bruto, dtype=np.dtype(valores["dtype"])))
        except Exception:
            return []
    if isinstance(valores, list):
        return valores
    return []


def resumir_pontos(nome, tipo, categorias, valores):
    """Resume uma série de pontos (categoria e valor)."""
    numeros = pd.to_numeric(pd.Series(valores, dtype="object"), errors="coerce")
    if numeros.notna().sum() == 0:
        return [f"  Série {nome} ({tipo}): sem valores numéricos para resumir."]
    if len(categorias) != len(numeros):
        categorias = list(range(1, len(numeros) + 1))

    linhas = [f"  Série {nome} ({tipo}), {len(numeros)} pontos:"]
    if len(numeros) <= MAX_PONTOS_LISTADOS:
        pares = [f"{formatar_categoria(c)}: {formatar_numero(v)}" for c, v in zip(categorias, numeros)]
        linhas.append("    " + " | ".join(pares))
    else:
        valores_float = numeros.to_numpy(dtype=float)
        pos_max = int(np.nanargmax(valores_float))
        pos_min = int(np.nanargmin(valores_float))
        linhas.append(f"    Soma {formatar_numero(numeros.sum())} | média {formatar_numero(numeros.mean())}")
        linhas.append(f"    Maior: {formatar_numero(valores_float[pos_max])} em {formatar_categoria(categorias[pos_max])}")
        linhas.append(f"    Menor: {formatar_numero(valores_float[pos_min])} em {formatar_categoria(categorias[pos_min])}")

    validos = numeros.dropna()
    categorias_numericas = len(categorias) > 0 and pd.to_numeric(
        pd.Series(categorias, dtype="object"), errors="coerce"
    ).notna().all()
    if (str(tipo).startswith("scatter") or categorias_numericas) and len(validos) >= 2 and validos.iloc[0] != 0:
        variacao = (validos.iloc[-1] / validos.iloc[0] - 1) * 100
        linhas.append(f"    Variação do primeiro ao último ponto: {formatar_percentual(variacao)}")
    return linhas


def resumir_serie(serie):
    """Resume uma série (linha, barra, pizza etc.) de um gráfico Plotly."""
    tipo = serie.get("type", "scatter")
    nome = serie.get("name") or "sem nome"
    if tipo in ("pie", "funnelarea"):
        categorias = decodificar_valores(serie.get("labels"))
        valores = decodificar_valores(serie.get("values"))
    elif serie.get("orientation") == "h":
        categorias = decodificar_valores(serie.get("y"))
        valores = decodificar_valores(serie.get("x"))
    else:
        categorias = decodificar_valores(serie.get("x"))
        valores = decodificar_valores(serie.get("y"))
    return resumir_pontos(nome, tipo, categorias, valores)


def extrair_figuras_plotly(texto):
    """Acha os gráficos Plotly (dados e layout) dentro do HTML."""
    decodificador = json.JSONDecoder()
    figuras = []
    for achado in re.finditer(r"Plotly\.newPlot\(\s*[\"'][^\"']+[\"']\s*,\s*", texto):
        try:
            dados, fim = decodificador.raw_decode(texto, achado.end())
            layout = {}
            virgula = re.match(r"\s*,\s*", texto[fim:])
            if virgula:
                layout, _ = decodificador.raw_decode(texto, fim + virgula.end())
        except ValueError:
            continue
        figuras.append((dados, layout if isinstance(layout, dict) else {}))
    return figuras


def titulo_do_grafico(layout, indice):
    """Devolve o título do gráfico ou um nome padrão."""
    titulo = layout.get("title")
    if isinstance(titulo, dict):
        titulo = titulo.get("text")
    return limpar_html(str(titulo)) if titulo else f"(sem título {indice})"


def extrair_literal(texto, inicio):
    """Devolve o trecho [..] ou {..} que começa em inicio, respeitando aspas."""
    abre = texto[inicio]
    if abre not in "[{":
        return None
    profundidade = 0
    aspas = None
    escapado = False
    limite = min(len(texto), inicio + 500_000)
    for posicao in range(inicio, limite):
        caractere = texto[posicao]
        if aspas:
            if escapado:
                escapado = False
            elif caractere == "\\":
                escapado = True
            elif caractere == aspas:
                aspas = None
        elif caractere in "'\"`":
            aspas = caractere
        elif caractere in "[{":
            profundidade += 1
        elif caractere in "]}":
            profundidade -= 1
            if profundidade == 0:
                return texto[inicio:posicao + 1]
    return None


def literal_js_para_python(texto):
    """Tenta converter um literal JavaScript simples em objeto Python."""
    try:
        return json.loads(texto)
    except ValueError:
        pass
    ajustado = re.sub(r"([{,]\s*)([A-Za-z_$][\w$]*)\s*:", r'\1"\2":', texto)
    ajustado = ajustado.replace("'", '"')
    ajustado = re.sub(r",\s*([\]}])", r"\1", ajustado)
    try:
        return json.loads(ajustado)
    except ValueError:
        return None


def eh_lista_numerica(valor):
    """Confere se a lista tem só números (e vazios), com pelo menos um número."""
    numeros = [i for i in valor if i is not None]
    return bool(numeros) and all(
        isinstance(i, (int, float)) and not isinstance(i, bool) for i in numeros
    )


def resumir_dados_javascript(texto):
    """Procura listas e tabelas de dados dentro dos scripts de um HTML."""
    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", texto, flags=re.S | re.I)
    linhas = []
    rotulos = []
    blocos = 0
    for script in scripts:
        if len(script) > MAX_SCRIPT:
            linhas.append(f"(Um script de {formatar_numero(len(script) / 1024)} KB foi ignorado: provável biblioteca.)")
            continue
        ocupado_ate = 0
        for achado in PADRAO_LITERAL.finditer(script):
            if blocos >= MAX_BLOCOS_JS:
                break
            posicao = achado.start(2) if achado.group(2) else achado.start(4)
            if posicao < ocupado_ate:
                continue
            nome = achado.group(1) or achado.group(3)
            literal = extrair_literal(script, posicao)
            if literal is None:
                continue
            valor = literal_js_para_python(literal)
            if valor is None:
                continue

            if isinstance(valor, dict):
                resumo, quantidade = linhas_de_json_python(valor, nome)
                if quantidade:
                    linhas += ["", f"Objeto de dados: {nome}"] + resumo
                    blocos += 1
                    ocupado_ate = posicao + len(literal)
            elif isinstance(valor, list) and len(valor) >= 2:
                if all(isinstance(i, str) for i in valor):
                    rotulos.append(valor)
                    exemplo = ", ".join(valor[:MAX_ITENS_ROTULO])
                    linhas += ["", f"Rótulos ({nome}): {len(valor)} itens: {exemplo}"]
                    blocos += 1
                elif eh_lista_numerica(valor):
                    antes = script[max(0, posicao - 250):posicao]
                    nomes = re.findall(r"(?:label|name)\s*:\s*['\"]([^'\"]+)['\"]", antes)
                    nome_serie = nomes[-1] if nomes else nome
                    categorias = next((r for r in reversed(rotulos) if len(r) == len(valor)), [])
                    linhas += [""] + resumir_pontos(nome_serie, "dados", categorias, valor)
                    blocos += 1
                elif all(isinstance(i, dict) for i in valor) and all(
                    not isinstance(v, (list, dict)) for i in valor for v in i.values()
                ):
                    linhas += [""] + resumir_tabela(pd.DataFrame(valor), nome)
                    blocos += 1
                    ocupado_ate = posicao + len(literal)
    return linhas, blocos


def resumir_html(caminho):
    """Resume um HTML: gráficos Plotly, dados em scripts, títulos e tabelas."""
    texto = caminho.read_text(encoding="utf-8", errors="ignore")
    linhas = []
    titulo_pagina = re.search(r"<title>(.*?)</title>", texto, flags=re.S | re.I)
    if titulo_pagina:
        linhas.append(f"Título da página: {limpar_html(titulo_pagina.group(1))}")

    figuras = extrair_figuras_plotly(texto)
    if figuras:
        linhas.append(f"Gráficos Plotly encontrados: {len(figuras)}")
        for indice, (dados, layout) in enumerate(figuras, start=1):
            linhas += ["", f"Gráfico {indice}: {titulo_do_grafico(layout, indice)}"]
            series = [s for s in dados if isinstance(s, dict)] if isinstance(dados, list) else []
            for serie in series:
                linhas += resumir_serie(serie)
    elif "streamlit" in texto.lower():
        linhas.append(
            "Parece uma página do Streamlit: os gráficos são montados na hora e não ficam "
            "no arquivo. Use os dados do projeto (CSV, Excel ou JSON)."
        )
    else:
        bibliotecas = [nome for nome, chaves in BIBLIOTECAS.items() if any(c in texto.lower() for c in chaves)]
        linhas.append("Nenhum gráfico Plotly encontrado. Procurando dados dentro dos scripts...")
        linhas.append("Bibliotecas detectadas: " + (", ".join(bibliotecas) if bibliotecas else "nenhuma conhecida"))
        externos = re.findall(r"<script[^>]*\bsrc=[\"']([^\"']+)[\"']", texto, flags=re.I)
        dados_citados = sorted(set(re.findall(
            r"[\"']([^\"'\s]+\.(?:json|csv|xlsx|geojson|topojson))[\"']", texto, flags=re.I
        )))
        if externos:
            linhas.append("Scripts externos: " + ", ".join(externos[:10]))
        if dados_citados:
            linhas.append("Arquivos de dados citados no HTML: " + ", ".join(dados_citados[:10]))
        resumo_js, blocos = resumir_dados_javascript(texto)
        linhas += resumo_js
        if blocos == 0:
            linhas.append(
                "Não encontrei dados dentro dos scripts. Os valores podem vir de arquivos "
                "externos (veja acima) ou ser montados por código."
            )

    titulos = [limpar_html(t) for t in re.findall(r"<h[1-3][^>]*>(.*?)</h[1-3]>", texto, flags=re.S | re.I)]
    titulos = [t for t in titulos if t]
    if titulos:
        linhas += ["", "Títulos e seções da página:"] + [f"  - {t[:100]}" for t in titulos[:20]]

    try:
        tabelas = pd.read_html(StringIO(texto))
    except Exception:
        tabelas = []
    linhas += resumir_varias_tabelas([(f"tabela HTML {i}", t) for i, t in enumerate(tabelas, start=1)])
    return linhas


# ---------------- PRINCIPAL ----------------
RESUMIDORES = {
    ".csv": resumir_csv_txt,
    ".txt": resumir_csv_txt,
    ".xlsx": resumir_excel,
    ".xls": resumir_excel,
    ".json": resumir_json,
    ".html": resumir_html,
    ".htm": resumir_html,
}


def formatar_tempo(segundos):
    """Mostra o tempo como X min Y s."""
    return f"{int(segundos // 60)} min {int(segundos % 60)} s"


def nome_relatorio(caminho):
    """Monta o nome R_pasta_arquivo_extensão.txt."""
    pasta = caminho.parent.name or "raiz"
    texto = f"R_{pasta}_{caminho.stem}_{caminho.suffix.lstrip('.').lower()}"
    return re.sub(r'[<>:"/\\|?*]', "_", texto) + ".txt"


def caminho_livre(caminho):
    """Evita sobrescrever: se o nome existir, acrescenta _2, _3 e assim por diante."""
    if not caminho.exists():
        return caminho
    numero = 2
    while True:
        novo = caminho.with_name(f"{caminho.stem}_{numero}{caminho.suffix}")
        if not novo.exists():
            return novo
        numero += 1


def gerar_relatorio(caminho):
    """Gera e salva o relatório de um arquivo; devolve o caminho do TXT."""
    resumidor = RESUMIDORES.get(caminho.suffix.lower())
    if resumidor is None:
        raise ValueError(f"tipo {caminho.suffix} não é aceito")
    agora = datetime.now()
    linhas = cabecalho("RELATÓRIO UNIVERSAL")
    linhas += [
        f"Arquivo: {caminho.name}",
        f"Pasta: {caminho.parent}",
        f"Tamanho: {formatar_numero(caminho.stat().st_size / 1024)} KB",
        f"Gerado em: {agora:%d/%m/%Y %H:%M}",
    ]
    linhas += resumidor(caminho)
    linhas += [
        "",
        "Como ler: este resumo é automático e descreve os dados do arquivo. "
        "Ele não sabe quais são os cartões do dashboard.",
    ]
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    saida = caminho_livre(PASTA_SAIDA / nome_relatorio(caminho))
    saida.write_text("\n".join(linhas).strip() + "\n", encoding="utf-8")
    return saida


def main():
    """Escolhe arquivos e gera um relatório universal em TXT para cada um."""
    inicio = time.perf_counter()
    try:
        print("Dica: escolha arquivos de DADOS (CSV, Excel, JSON) ou o HTML do dashboard.")
        print("      Use CTRL para escolher vários de uma vez.")
        caminhos = escolher_arquivos()
        if not caminhos:
            print("Nenhum arquivo escolhido. Encerrando.")
            return

        resultados = []
        for numero, caminho in enumerate(caminhos, start=1):
            print(f"[{numero}/{len(caminhos)}] Lendo {caminho.name}...")
            try:
                saida = gerar_relatorio(caminho)
                print(f"OK: {saida.name}")
                resultados.append(f"OK: {caminho.name} -> {saida.name}")
            except Exception as erro:
                print(f"ERRO em {caminho.name}: {erro}")
                resultados.append(f"ERRO: {caminho.name} ({erro})")

        print("\nResumo final:")
        for linha in resultados:
            print(f"  {linha}")
        print(f"Relatórios salvos em: {PASTA_SAIDA}")
    finally:
        print(f"Tempo total de execução: {formatar_tempo(time.perf_counter() - inicio)}")
        if sons is not None:
            try:
                sons.avisar()
            except Exception:
                pass


if __name__ == "__main__":
    main()