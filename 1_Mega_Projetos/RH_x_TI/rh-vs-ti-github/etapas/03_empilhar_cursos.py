import time
from pathlib import Path

import pandas as pd

# ============================================================
# CONFIGURAÇÕES
# ============================================================
PASTA_SAIDAS = Path(__file__).resolve().parent.parent / "saidas"
ANOS = [2023, 2024, 2025]
ARQUIVO_SAIDA = PASTA_SAIDAS / "cursos_consolidado.csv"
COLUNAS_SOMA = ["QT_VG_TOTAL", "QT_INSCRITO_TOTAL", "QT_ING", "QT_MAT", "QT_CONC"]
MATRICULAS_ESPERADAS = {
    (2023, "TI"): 681368, (2023, "RH"): 223936,
    (2024, "TI"): 759014, (2024, "RH"): 221319,
    (2025, "TI"): 793377, (2025, "RH"): 212143,
}


# ============================================================
# FUNÇÕES
# ============================================================
def formatar_tempo(segundos):
    minutos = int(segundos // 60)
    resto = int(segundos % 60)
    return f"{minutos} min {resto} s"


def empilhar_anos():
    partes = []
    for ano in ANOS:
        caminho = PASTA_SAIDAS / f"cursos_{ano}_limpo.csv"
        partes.append(pd.read_csv(caminho))
    return pd.concat(partes, ignore_index=True)


def conferir_matriculas(df):
    print("\n--- CONFERÊNCIA DE MATRÍCULAS (calculado x esperado) ---")
    totais = df.groupby(["ano", "area"])["QT_MAT"].sum()
    for (ano, area), esperado in MATRICULAS_ESPERADAS.items():
        calculado = int(totais[(ano, area)])
        situacao = "OK" if calculado == esperado else "DIFERENTE"
        print(f"{ano} {area}: {calculado} x {esperado} -> {situacao}")


def mostrar_totais(df):
    print("\n--- TOTAIS POR ANO E ÁREA ---")
    print(df.groupby(["ano", "area"])[COLUNAS_SOMA].sum())


# ============================================================
# PRINCIPAL
# ============================================================
def main():
    inicio = time.perf_counter()

    df = empilhar_anos()
    print(f"Linhas no total: {len(df)}")

    conferir_matriculas(df)
    mostrar_totais(df)

    df.to_csv(ARQUIVO_SAIDA, index=False, encoding="utf-8-sig")
    print(f"\nSalvo em: {ARQUIVO_SAIDA}")
    print(f"Tempo: {formatar_tempo(time.perf_counter() - inicio)}")


if __name__ == "__main__":
    main()