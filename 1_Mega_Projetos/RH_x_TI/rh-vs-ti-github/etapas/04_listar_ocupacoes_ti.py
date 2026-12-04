import os
import time
import unicodedata

import pandas as pd

# ---------------- CONFIGURAÇÕES ----------------
PASTA_DO_CODIGO = os.path.dirname(os.path.abspath(__file__))
PASTA_RAIZ = os.path.dirname(PASTA_DO_CODIGO)  # pasta "10. RH vs TI"
ARQUIVO_CAGED = os.path.join(PASTA_RAIZ, "saidas", "caged_completo_limpo.csv")
ARQUIVO_SAIDA = os.path.join(PASTA_RAIZ, "saidas", "lista_ocupacoes_ti.txt")
ANOS = [2023, 2024, 2025]  # 2026 fica de fora (só tem 4 meses)

# Palavras que sugerem Dados/BI no nome da ocupação (sem acento, minúsculas)
PALAVRAS_DADOS = ["dados", "banco de", "bi ", "inteligencia", "analista de sistemas"]  # só uma sugestão, você confirma


# ---------------- FUNÇÕES ----------------
def formatar_tempo(segundos):
    """Formata o tempo como 'X min Y s'."""
    minutos = int(segundos // 60)
    resto = int(segundos % 60)
    return f"{minutos} min {resto} s"


def tirar_acentos(texto):
    """Remove acentos e deixa o texto em minúsculas."""
    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.lower()


def parece_dados(nome_ocupacao):
    """Diz se o nome da ocupação sugere Dados/BI."""
    nome = tirar_acentos(nome_ocupacao) + " "
    return any(palavra in nome for palavra in PALAVRAS_DADOS)


def ler_caged():
    """Lê o CAGED limpo e filtra só TI nos anos escolhidos."""
    tabela = pd.read_csv(ARQUIVO_CAGED, dtype={"cbo_2002": str, "familia": str})
    tabela = tabela[(tabela["area"] == "TI") & (tabela["ano"].isin(ANOS))]
    return tabela


def montar_lista(tabela):
    """Soma admissões, desligamentos e saldo por ocupação e por ano."""
    soma = tabela.groupby(["cbo_2002", "ocupacao", "ano"])[
        ["admissoes", "desligamentos", "saldo"]
    ].sum().reset_index()
    return soma


def gravar_lista(soma):
    """Grava o arquivo .txt com uma ocupação por bloco."""
    linhas = ["OCUPAÇÕES DE TI NO CAGED (* = parece Dados/BI pelo nome)", ""]
    codigos = soma[["cbo_2002", "ocupacao"]].drop_duplicates().sort_values("cbo_2002")
    for _, item in codigos.iterrows():
        marca = "*" if parece_dados(item["ocupacao"]) else " "
        linhas.append(f"[{marca}] {item['cbo_2002']} - {item['ocupacao']}")
        parte = soma[soma["cbo_2002"] == item["cbo_2002"]].sort_values("ano")
        for _, l in parte.iterrows():
            linhas.append(
                f"      {int(l['ano'])}: admissões {int(l['admissoes']):,} | "
                f"desligamentos {int(l['desligamentos']):,} | saldo {int(l['saldo']):+,}".replace(",", ".")
            )
        linhas.append("")
    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(linhas))


# ---------------- FLUXO PRINCIPAL ----------------
def main():
    inicio = time.perf_counter()
    try:
        print("Etapa 1: lendo o CAGED...")
        tabela = ler_caged()
        print("Etapa 2: somando por ocupação...")
        soma = montar_lista(tabela)
        print("Etapa 3: gravando a lista...")
        gravar_lista(soma)
        total = soma["cbo_2002"].nunique()
        print(f"OK: {total} ocupações de TI. Arquivo: {ARQUIVO_SAIDA}")
    except Exception as erro:
        print(f"ERRO: {erro}")
    finally:
        print(f"Tempo total de execução: {formatar_tempo(time.perf_counter() - inicio)}")


if __name__ == "__main__":
    main()