import os
import time

import pandas as pd

# ---------------- CONFIGURAÇÕES ----------------
PASTA_DO_CODIGO = os.path.dirname(os.path.abspath(__file__))
PASTA_RAIZ = os.path.dirname(PASTA_DO_CODIGO)  # pasta "10. RH vs TI"
ARQUIVO_CAGED = os.path.join(PASTA_RAIZ, "saidas", "caged_completo_limpo.csv")
ARQUIVO_SAIDA = os.path.join(PASTA_RAIZ, "saidas", "relatorio_dados_vs_rh.txt")
ANOS = [2023, 2024, 2025]  # 2026 fica de fora (só tem 4 meses)

CODIGOS_NUCLEO = ["212305"]  # Administrador de Banco de Dados
CODIGOS_AMPLIADO = ["212305", "212405"]  # núcleo + Analista de Desenvolvimento de Sistemas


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
    """Lê o CAGED limpo e mantém só os anos escolhidos."""
    tabela = pd.read_csv(ARQUIVO_CAGED, dtype={"cbo_2002": str, "familia": str})
    tabela["cbo_2002"] = tabela["cbo_2002"].str.strip()
    return tabela[tabela["ano"].isin(ANOS)]


def filtrar(tabela, area, codigos=None, excluir=None):
    """Filtra por área (TI ou RH) e, se informado, por códigos CBO."""
    parte = tabela[tabela["area"] == area]
    if codigos is not None:
        parte = parte[parte["cbo_2002"].isin(codigos)]
    if excluir is not None:
        parte = parte[~parte["cbo_2002"].isin(excluir)]
    return parte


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
        f"{nome:<46}{formatar_numero(admissoes):>11}"
        f"{formatar_numero(desligamentos):>14}"
        f"{formatar_numero(saldo, True):>9}{percentual_texto:>11}"
    )


def montar_bloco(tabela, titulo, anos):
    """Monta o bloco de um período com os quatro grupos."""
    base = tabela[tabela["ano"].isin(anos)]
    grupos = [
        ("Dados núcleo (212305)", filtrar(base, "TI", CODIGOS_NUCLEO)),
        ("Dados ampliado (212305 + 212405)", filtrar(base, "TI", CODIGOS_AMPLIADO)),
        ("Restante de TI (sem Dados ampliado)", filtrar(base, "TI", excluir=CODIGOS_AMPLIADO)),
        ("RH (famílias 1232, 1422, 2524)", filtrar(base, "RH")),
    ]
    linhas = [f"PERÍODO: {titulo}"]
    linhas.append(f"{'Grupo':<46}{'Admissões':>11}{'Desligamentos':>14}{'Saldo':>9}{'Saldo/Adm.':>11}")
    linhas.append("-" * 91)
    for nome, parte in grupos:
        linhas.append(montar_linha(nome, somar(parte)))
    linhas.append("")
    return linhas


def montar_ocupacoes_rh(tabela):
    """Lista as ocupações de RH somadas no período todo."""
    parte = filtrar(tabela, "RH")
    soma = parte.groupby(["cbo_2002", "ocupacao"])[["admissoes", "desligamentos", "saldo"]].sum().reset_index()
    linhas = ["OCUPAÇÕES DE RH (soma 2023 a 2025)"]
    for _, l in soma.sort_values("admissoes", ascending=False).iterrows():
        nome = f"{l['cbo_2002']} - {l['ocupacao']}"
        linhas.append(montar_linha(nome[:45], (int(l["admissoes"]), int(l["desligamentos"]), int(l["saldo"]))))
    linhas.append("")
    return linhas


def montar_como_ler():
    """Texto de explicação e limites do relatório."""
    return [
        "COMO LER:",
        "- Saldo = admissões menos desligamentos. Saldo/Adm. mostra o saldo em % das admissões.",
        "- Dados núcleo é o único grupo claramente de dados, mas é pequeno.",
        "- Dados ampliado inclui o 212405, que mistura programadores, analistas de dados e BI.",
        "  Ele mostra a tendência da área, não o número real de vagas de BI.",
        "- O CAGED não tem nomes como 'Analista de BI' ou 'Cientista de Dados'. Essa é a principal limitação.",
        "- O CAGED também não separa nível júnior de sênior.",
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
        print("Etapa 1: lendo o CAGED...")
        tabela = ler_caged()
        print("Etapa 2: montando os blocos por ano...")
        linhas = ["RELATÓRIO: DADOS/BI vs RESTANTE DE TI vs RH (CAGED)", ""]
        for ano in ANOS:
            linhas += montar_bloco(tabela, str(ano), [ano])
        linhas += montar_bloco(tabela, "2023 a 2025 (soma)", ANOS)
        linhas += montar_ocupacoes_rh(tabela)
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