import os
import time

import pandas as pd

# ---------------- CONFIGURAÇÕES ----------------
PASTA_DO_CODIGO = os.path.dirname(os.path.abspath(__file__))
PASTA_RAIZ = os.path.dirname(PASTA_DO_CODIGO)  # pasta "10. RH vs TI"
ARQUIVO_CAGED = os.path.join(
    PASTA_RAIZ, "dados", "caged_bigquery.csv"
)
ARQUIVO_SAIDA = os.path.join(PASTA_RAIZ, "saidas", "relatorio_dados_bi_completo.txt")
ANOS = [2023, 2024, 2025]  # 2026 fica de fora (só tem 4 meses)

FAMILIAS_RH = ["1232", "1422", "2524"]  # filtro de RH já aprovado
CODIGOS = {
    "212305": "Administrador de Banco de Dados",
    "211220": "Cientista de Dados (código criado em 2023)",
    "142330": "Analista de Negócios (onde portais listam Analista de BI)",
    "212405": "Analista de Desenvolvimento de Sistemas (mistura dev e dados)",
}
GRUPO_TECNICO = ["212305", "211220"]  # Dados técnico
GRUPO_TECNICO_NEGOCIOS = ["212305", "211220", "142330"]  # técnico + negócios

# Conferência com números já vistos em RH, 2023: (admissões, saldo)
CONFERENCIA_RH_2023 = (55579, -3286)


# ---------------- FUNÇÕES ----------------
def formatar_tempo(segundos):
    """Formata o tempo como 'X min Y s'."""
    minutos = int(segundos // 60)
    resto = int(segundos % 60)
    return f"{minutos} min {resto} s"


def formatar_numero(valor, com_sinal=False):
    """Formata número com ponto de milhar (ex.: 1.234 ou +1.234)."""
    texto = f"{valor:+,}" if com_sinal else f"{valor:,}"
    return texto.replace(",", ".")


def ler_caged():
    """Lê o arquivo do BigQuery e prepara colunas numéricas."""
    tabela = pd.read_csv(ARQUIVO_CAGED, dtype=str)
    tabela["cbo_2002"] = tabela["cbo_2002"].str.replace("-", "", regex=False).str.strip()
    for coluna in ["ano", "mes", "admissoes", "desligamentos", "saldo"]:
        tabela[coluna] = pd.to_numeric(tabela[coluna], errors="coerce").fillna(0).astype(int)
    tabela["familia_4"] = tabela["cbo_2002"].str[:4]
    return tabela[tabela["ano"].isin(ANOS)]


def somar(parte):
    """Soma admissões, desligamentos e saldo."""
    return (
        int(parte["admissoes"].sum()),
        int(parte["desligamentos"].sum()),
        int(parte["saldo"].sum()),
    )


def montar_linha(nome, valores):
    """Monta uma linha da tabela com os quatro números."""
    admissoes, desligamentos, saldo = valores
    percentual = (saldo / admissoes * 100) if admissoes else 0
    percentual_texto = f"{percentual:+.1f}%".replace(".", ",")
    return (
        f"{nome:<58}{formatar_numero(admissoes):>10}"
        f"{formatar_numero(desligamentos):>14}"
        f"{formatar_numero(saldo, True):>9}{percentual_texto:>11}"
    )


def montar_bloco(tabela, titulo, anos):
    """Monta o bloco de um período: cada código, grupos e RH."""
    base = tabela[tabela["ano"].isin(anos)]
    linhas = [f"PERÍODO: {titulo}"]
    linhas.append(f"{'Grupo':<58}{'Admissões':>10}{'Desligamentos':>14}{'Saldo':>9}{'Saldo/Adm.':>11}")
    linhas.append("-" * 102)
    for codigo, nome in CODIGOS.items():
        parte = base[base["cbo_2002"] == codigo]
        linhas.append(montar_linha(f"{codigo} - {nome}"[:57], somar(parte)))
    linhas.append("")
    tecnico = base[base["cbo_2002"].isin(GRUPO_TECNICO)]
    tecnico_negocios = base[base["cbo_2002"].isin(GRUPO_TECNICO_NEGOCIOS)]
    rh = base[base["familia_4"].isin(FAMILIAS_RH)]
    linhas.append(montar_linha("Dados técnico (212305 + 211220)", somar(tecnico)))
    linhas.append(montar_linha("Dados técnico + Negócios (212305 + 211220 + 142330)", somar(tecnico_negocios)))
    linhas.append(montar_linha("RH (famílias 1232, 1422, 2524)", somar(rh)))
    linhas.append("")
    return linhas


def montar_meses(tabela):
    """Mostra quantos meses de dados cada código tem por ano."""
    linhas = ["MESES COM REGISTRO POR CÓDIGO (máximo 12 por ano)"]
    for codigo, nome in CODIGOS.items():
        partes = []
        for ano in ANOS:
            meses = tabela[(tabela["cbo_2002"] == codigo) & (tabela["ano"] == ano)]["mes"].nunique()
            partes.append(f"{ano}: {meses}")
        linhas.append(f"  {codigo}: " + " | ".join(partes))
    linhas.append("")
    return linhas


def conferir_rh(tabela):
    """Compara o RH de 2023 com o que já foi visto antes."""
    rh = tabela[(tabela["familia_4"].isin(FAMILIAS_RH)) & (tabela["ano"] == 2023)]
    admissoes, _, saldo = somar(rh)
    esperado = CONFERENCIA_RH_2023
    if (admissoes, saldo) == esperado:
        return "Conferência: RH 2023 bate com os números já vistos (OK)."
    return (
        f"ATENÇÃO: RH 2023 neste arquivo = {admissoes} / {saldo}, "
        f"esperado {esperado[0]} / {esperado[1]}."
    )


def montar_como_ler():
    """Texto de explicação e limites do relatório."""
    return [
        "COMO LER:",
        "- Saldo = admissões menos desligamentos. Saldo/Adm. = saldo em % das admissões.",
        "- 211220 (Cientista de Dados) só existe a partir de 2023: o ano de 2023 pode estar incompleto.",
        "- 142330 (Analista de Negócios) inclui analistas comerciais, de estratégia e Product Owners,",
        "  não só BI. Ele mostra uma área próxima, não o número exato de vagas de BI.",
        "- 212405 mistura programadores e analistas de dados. Fica separado de propósito.",
        "- O CAGED só conta contratos formais (CLT). Não conta PJ nem autônomos.",
        "- O CAGED não separa nível júnior de sênior.",
        "- 2026 não entra: só tem 4 meses.",
    ]


def gravar_relatorio(linhas):
    """Grava o relatório em .txt (substitui apenas o próprio relatório)."""
    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(linhas))


# ---------------- FLUXO PRINCIPAL ----------------
def main():
    inicio = time.perf_counter()
    try:
        print("Etapa 1: lendo o arquivo do BigQuery...")
        tabela = ler_caged()
        print(conferir_rh(tabela))
        print("Etapa 2: montando os blocos por ano...")
        linhas = ["RELATÓRIO COMPLETO: DADOS/BI vs RH (CAGED, 2023 a 2025)", ""]
        linhas.append(conferir_rh(tabela))
        linhas.append("")
        for ano in ANOS:
            linhas += montar_bloco(tabela, str(ano), [ano])
        linhas += montar_bloco(tabela, "2023 a 2025 (soma)", ANOS)
        linhas += montar_meses(tabela)
        linhas += montar_como_ler()
        print("Etapa 3: gravando o relatório...")
        gravar_relatorio(linhas)
        print(f"OK: relatório salvo em {ARQUIVO_SAIDA}")
    except Exception as erro:
        print(f"ERRO: {erro}")
    finally:
        print(f"Tempo total de execução: {formatar_tempo(time.perf_counter() - inicio)}")


if __name__ == "__main__":
    main()