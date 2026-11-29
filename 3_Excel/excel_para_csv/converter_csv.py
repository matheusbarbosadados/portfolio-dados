import os
import re
import time
from pathlib import Path
from tkinter import Tk, filedialog

import pandas as pd

# ---------------- CONFIGURAÇÕES ----------------
SEPARADOR = ","  # ";" abre certo no Excel em português; use "," para o padrão internacional
NOME_SEPARADOR = {";": "ponto_virgula", ",": "virgula"}  # entra no nome do arquivo de saída
CODIFICACAO = "utf-8-sig"  # mantém os acentos corretos ao abrir no Excel
TIPOS_ACEITOS = [("Planilhas", "*.xlsx *.xlsm *.xls *.ods"), ("Todos os arquivos", "*.*")]
PASTA_DO_CODIGO = os.path.dirname(os.path.abspath(__file__))
PASTA_SAIDA = os.path.join(PASTA_DO_CODIGO, "resultado")  # os CSVs ficam aqui


# ---------------- FUNÇÕES ----------------
def escolher_arquivo():
    """Abre a janela do Windows para escolher a planilha."""
    janela = Tk()
    janela.withdraw()
    janela.attributes("-topmost", True)
    caminho = filedialog.askopenfilename(
        title="Escolha a planilha",
        initialdir=Path(__file__).resolve().parent,
        filetypes=TIPOS_ACEITOS,
    )
    janela.destroy()
    return caminho


def formatar_tempo(segundos):
    """Devolve o tempo no formato 'X min Y s'."""
    minutos = int(segundos // 60)
    return f"{minutos} min {int(segundos % 60)} s"


def limpar_nome(texto):
    """Troca caracteres proibidos em nomes de arquivo por sublinhado."""
    return re.sub(r'[\\/:*?"<>|]', "_", str(texto)).strip()


def preparar_tabela(tabela):
    """Remove linhas e colunas vazias e tira a hora zerada das datas."""
    tabela = tabela.fillna("")
    colunas_vazias = [
        c for c in tabela.columns
        if str(c).startswith("Unnamed") and (tabela[c].astype(str).str.strip() == "").all()
    ]
    tabela = tabela.drop(columns=colunas_vazias)
    linhas_vazias = (tabela.astype(str).apply(lambda coluna: coluna.str.strip()) == "").all(axis=1)
    tabela = tabela[~linhas_vazias]
    return tabela.replace(r" 00:00:00$", "", regex=True)


def converter(caminho):
    """Converte cada aba da planilha em um arquivo CSV."""
    nome_base = Path(caminho).stem
    extensao = Path(caminho).suffix.lower().replace(".", "")
    abas = pd.read_excel(caminho, sheet_name=None, dtype=str)  # lê tudo como texto
    os.makedirs(PASTA_SAIDA, exist_ok=True)

    gerados = []
    for numero, (nome_aba, tabela) in enumerate(abas.items(), start=1):
        print(f"Convertendo aba {numero} de {len(abas)}: {nome_aba}...")
        tabela = preparar_tabela(tabela)
        sufixo = NOME_SEPARADOR.get(SEPARADOR, "outro")
        if len(abas) == 1:
            nome_saida = f"{nome_base}_{extensao}_{sufixo}.csv"
        else:
            nome_saida = f"{nome_base}_{extensao}_{sufixo}_{limpar_nome(nome_aba)}.csv"
        destino = os.path.join(PASTA_SAIDA, nome_saida)
        tabela.to_csv(destino, sep=SEPARADOR, index=False, encoding=CODIFICACAO)
        gerados.append((nome_aba, len(tabela), destino))
        print(f"OK: {nome_saida} ({len(tabela)} linhas)")
    return gerados


# ---------------- FLUXO PRINCIPAL ----------------
def main():
    inicio = time.perf_counter()
    try:
        caminho = escolher_arquivo()
        if not caminho:
            print("Nenhum arquivo escolhido. Encerrando.")
            return

        gerados = converter(caminho)

        print("\nResumo final:")
        for nome_aba, linhas, destino in gerados:
            print(f"- {nome_aba}: {linhas} linhas -> {destino}")
    except ImportError as erro:
        print(f"Falta instalar uma biblioteca: {erro}")
        print("No terminal, digite: pip install pandas openpyxl")
    except Exception as erro:
        print(f"ERRO: {erro}")
    finally:
        print(f"Tempo total de execução: {formatar_tempo(time.perf_counter() - inicio)}")
        try:
            import winsound
            winsound.Beep(880, 300)
        except Exception:
            pass


if __name__ == "__main__":
    main()