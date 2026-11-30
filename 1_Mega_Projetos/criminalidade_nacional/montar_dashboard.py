import json
import webbrowser
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog

import pandas as pd

from consolidar import nome_livre

PASTA_SCRIPT = Path(__file__).resolve().parent
PASTA_DASHBOARD = PASTA_SCRIPT / "dashboard"


def escolher(titulo, tipo):
    janela = tk.Tk()
    janela.withdraw()
    janela.attributes("-topmost", True)
    caminho = filedialog.askopenfilename(
        title=titulo,
        initialdir=Path(__file__).resolve().parent,
        filetypes=[tipo],
    )
    janela.destroy()
    return caminho


def numero_ou_none(valor, converter):
    return None if pd.isna(valor) else converter(valor)


def main():
    arquivos = {nome: PASTA_DASHBOARD / nome for nome in ("modelo.html", "estilo.css", "app.js")}
    faltando = [nome for nome, caminho in arquivos.items() if not caminho.exists()]
    if faltando:
        print(f"Faltam arquivos na pasta dashboard: {', '.join(faltando)}")
        return

    csv = escolher("Escolha o CSV dashboard_dados", ("CSV", "*.csv"))
    if not csv:
        print("Nenhum CSV escolhido.")
        return
    geo = escolher("Escolha o arquivo do mapa (mapa_uf)", ("GeoJSON", "*.geojson"))
    if not geo:
        print("Nenhum mapa escolhido.")
        return

    df = pd.read_csv(csv, encoding="utf-8-sig")
    linhas = []
    for r in df.itertuples(index=False):
        linhas.append({
            "i": r.indicador,
            "u": r.sigla_uf,
            "a": int(r.ano),
            "v": numero_ou_none(r.valor_absoluto, int),
            "t": numero_ou_none(r.taxa_100mil, float),
            "al": int(r.alerta),
            "n": "" if pd.isna(r.nota_alerta) else str(r.nota_alerta),
        })

    with open(geo, encoding="utf-8") as entrada:
        mapa = json.load(entrada)

    separadores = (",", ":")
    dados = (
        f"const DADOS = {json.dumps(linhas, ensure_ascii=False, separators=separadores)};\n"
        f"const MAPA = {json.dumps(mapa, ensure_ascii=False, separators=separadores)};"
    )

    modelo = arquivos["modelo.html"].read_text(encoding="utf-8")
    estilo = arquivos["estilo.css"].read_text(encoding="utf-8")
    script = arquivos["app.js"].read_text(encoding="utf-8")
    html = modelo.replace("/*ESTILO*/", estilo).replace("/*DADOS*/", dados).replace("/*SCRIPT*/", script)

    agora = f"{datetime.now():%Y%m%d_%H%M%S}"
    destino = nome_livre(PASTA_DASHBOARD, f"dashboard_{agora}", ".html")
    destino.write_text(html, encoding="utf-8")

    print(f"Pronto! Dashboard: {destino.name}")
    print(f"Registros: {len(linhas)}")
    webbrowser.open(destino.as_uri())


if __name__ == "__main__":
    main()