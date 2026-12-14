import os
import time

import pandas as pd

# ---------------- CONFIGURAÇÕES ----------------
PASTA_DO_CODIGO = os.path.dirname(os.path.abspath(__file__))
PASTA_RAIZ = os.path.dirname(PASTA_DO_CODIGO)  # pasta "10. RH vs TI"
ARQUIVO_CAGED = os.path.join(
    PASTA_RAIZ, "dados", "caged_bigquery.csv"
)
ARQUIVO_SAIDA = os.path.join(PASTA_RAIZ, "saidas", "dados_bi_vs_rh.csv")

FAMILIAS_RH = ["2524"]  # só a família 2524 (analista de RH)
CBO_ESPECIFICOS_RH = {"411030", "413105"}  # auxiliar de pessoal + analista de folha
GRUPOS_POR_CODIGO = {
    "212305": "Dados técnico",
    "211220": "Dados técnico",
    "142330": "Negócios",
    "212405": "Desenvolvimento",
}


ANOS_CONFERENCIA = [2023, 2024, 2025]
# Admissões 2023 a 2025 já vistas no relatório da etapa 06
ADMISSOES_ESPERADAS = {
    "Dados técnico": 11186,
    "Negócios": 147910,
    "Desenvolvimento": 202677,
    "RH": 298553,  # só movimentação (o Empregabilidade soma 3 tabelas: 301141)
}


# ---------------- FUNÇÕES ----------------
def formatar_tempo(segundos):
    """Formata o tempo como 'X min Y s'."""
    minutos = int(segundos // 60)
    resto = int(segundos % 60)
    return f"{minutos} min {resto} s"


def ler_caged():
    """Lê o arquivo do BigQuery e prepara colunas numéricas."""
    tabela = pd.read_csv(ARQUIVO_CAGED, dtype=str)
    tabela["cbo_2002"] = tabela["cbo_2002"].str.replace("-", "", regex=False).str.strip()
    for coluna in ["ano", "mes", "admissoes", "desligamentos", "saldo"]:
        tabela[coluna] = pd.to_numeric(tabela[coluna], errors="coerce").fillna(0).astype(int)
    return tabela


def definir_grupo(codigo):
    """Devolve o grupo do código CBO (ou vazio se não for usado)."""
    if codigo in GRUPOS_POR_CODIGO:
        return GRUPOS_POR_CODIGO[codigo]
    if codigo[:4] in FAMILIAS_RH or codigo in CBO_ESPECIFICOS_RH:
        return "RH"
    return None


def montar_tabela(tabela):
    """Mantém só os grupos usados e cria a coluna grupo."""
    tabela = tabela.copy()
    tabela["grupo"] = tabela["cbo_2002"].map(definir_grupo)
    tabela = tabela[tabela["grupo"].notna()]
    colunas = ["ano", "mes", "cbo_2002", "ocupacao", "grupo", "admissoes", "desligamentos", "saldo"]
    return tabela[colunas].sort_values(["grupo", "cbo_2002", "ano", "mes"])


def conferir(tabela):
    """Compara as admissões de 2023 a 2025 com o relatório da etapa 06."""
    base = tabela[tabela["ano"].isin(ANOS_CONFERENCIA)]
    soma = base.groupby("grupo")["admissoes"].sum()
    for grupo, esperado in ADMISSOES_ESPERADAS.items():
        obtido = int(soma.get(grupo, 0))
        situacao = "OK" if obtido == esperado else f"ATENÇÃO (esperado {esperado})"
        print(f"  {grupo}: {obtido} admissões em 2023-2025 -> {situacao}")


# ---------------- FLUXO PRINCIPAL ----------------
def main():
    inicio = time.perf_counter()
    try:
        print("Etapa 1: lendo o arquivo do BigQuery...")
        tabela = ler_caged()
        print("Etapa 2: separando os grupos...")
        saida = montar_tabela(tabela)
        print("Etapa 3: conferindo com a etapa 06...")
        conferir(saida)
        print("Etapa 4: gravando o arquivo...")
        saida.to_csv(ARQUIVO_SAIDA, index=False, encoding="utf-8")
        print(f"OK: {len(saida)} linhas salvas em {ARQUIVO_SAIDA}")
    except Exception as erro:
        print(f"ERRO: {erro}")
    finally:
        print(f"Tempo total de execução: {formatar_tempo(time.perf_counter() - inicio)}")


if __name__ == "__main__":
    main()