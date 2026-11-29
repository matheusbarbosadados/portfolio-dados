import re
import tkinter as tk
from tkinter import filedialog, messagebox

import pandas as pd
from openpyxl.styles import Font, PatternFill

ESTILOS = {
    "Válido": ("C6EFCE", "006100"),
    "Duplicado": ("FFF2CC", "A67C00"),
    "Inválido": ("FFC7CE", "9C0006"),
    "Vazio": ("E7E6E6", "595959"),
}


def estilo_do_status(texto):
    if texto.startswith("Válido"):
        return ESTILOS["Válido"]
    if texto.startswith("Inválido"):
        return ESTILOS["Inválido"]
    return ESTILOS.get(texto)


def notacao_cientifica(valor):
    if pd.isna(valor):
        return False
    return re.fullmatch(r"\s*\d+([.,]\d+)?[eE]\+?\d+\s*", str(valor)) is not None


def somente_digitos(valor):
    if pd.isna(valor):
        return ""
    texto = str(valor).strip()
    if texto.endswith(".0"):
        texto = texto[:-2]
    return re.sub(r"\D", "", texto)


def cpf_valido(c):
    if len(c) != 11 or c == c[0] * 11:
        return False
    for tam in (9, 10):
        soma = sum(int(c[i]) * (tam + 1 - i) for i in range(tam))
        if (soma * 10) % 11 % 10 != int(c[tam]):
            return False
    return True


def cnpj_valido(c):
    if len(c) != 14 or c == c[0] * 14:
        return False
    pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    pesos2 = [6] + pesos1
    for pesos, pos in ((pesos1, 12), (pesos2, 13)):
        soma = sum(int(c[i]) * pesos[i] for i in range(pos))
        resto = soma % 11
        digito = 0 if resto < 2 else 11 - resto
        if digito != int(c[pos]):
            return False
    return True


def formatar_cpf(c):
    return f"{c[:3]}.{c[3:6]}.{c[6:9]}-{c[9:]}"


def formatar_cnpj(c):
    return f"{c[:2]}.{c[2:5]}.{c[5:8]}/{c[8:12]}-{c[12:]}"


def motivo_invalido(numeros, tamanho):
    if len(numeros) > tamanho:
        return f"Inválido (tem {len(numeros)} dígitos, o correto são {tamanho})"
    if numeros == numeros[0] * tamanho:
        return "Inválido (todos os dígitos iguais)"
    return "Inválido (número não existe, provável erro de digitação)"

def tratar(valor, tamanho, validador, formatador):
    if notacao_cientifica(valor):
        return "", "Perdido (notação científica)"
    numeros = somente_digitos(valor)
    if numeros == "":
        return "", "Vazio"
    corrigido = False
    if len(numeros) < tamanho:
        numeros = numeros.zfill(tamanho)
        corrigido = True
    if not validador(numeros):
        return "", motivo_invalido(numeros, tamanho)
    status = "Válido (zeros corrigidos)" if corrigido else "Válido"
    return formatador(numeros), status


def marcar_duplicados(resultados):
    vistos = set()
    for i, (formatado, status) in enumerate(resultados):
        if status.startswith("Válido"):
            if formatado in vistos:
                resultados[i] = (formatado, "Duplicado")
            vistos.add(formatado)
    return resultados


def ler_arquivo(caminho):
    if caminho.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(caminho, dtype=str)
    for codificacao in ("utf-8-sig", "latin-1"):
        try:
            return pd.read_csv(caminho, sep=None, engine="python",
                               dtype=str, encoding=codificacao)
        except UnicodeDecodeError:
            continue
    raise ValueError("Não foi possível ler o arquivo.")


def main():
    janela = tk.Tk()
    janela.withdraw()
    janela.attributes("-topmost", True)

    caminho = filedialog.askopenfilename(
        title="Escolha a planilha",
        filetypes=[("Planilhas", "*.csv *.txt *.xlsx *.xls")],
    )
    if not caminho:
        return

    df = ler_arquivo(caminho)
    vazias = [c for c in df.columns
              if str(c).startswith("Unnamed") and df[c].isna().all()]
    df = df.drop(columns=vazias)

    tipos = [
        ("cpf", 11, cpf_valido, formatar_cpf),
        ("cnpj", 14, cnpj_valido, formatar_cnpj),
    ]

    resumo = []
    for nome_tipo, tamanho, validador, formatador in tipos:
        colunas = [c for c in df.columns if nome_tipo in str(c).lower()]
        for col in colunas:
            resultados = [tratar(v, tamanho, validador, formatador)
                          for v in df[col]]
            resultados = marcar_duplicados(resultados)
            pos = df.columns.get_loc(col)
            df.insert(pos + 1, f"{col} corrigido", [r[0] for r in resultados])
            df.insert(pos + 2, f"{col} status", [r[1] for r in resultados])

            status = [r[1] for r in resultados]
            validos = sum(s.startswith("Válido") for s in status)
            resumo.append(
                f"{col}: {validos} válidos, "
                f"{status.count('Duplicado')} duplicados, "
                f"{sum(s.startswith('Inválido') for s in status)} inválidos, "
                f"{status.count('Vazio')} vazios, "
                f"{status.count('Perdido (notação científica)')} perdidos"
            )

    if not resumo:
        messagebox.showerror("Aviso", "Não encontrei coluna com CPF ou CNPJ.")
        return

    base, extensao = caminho.rsplit(".", 1)
    saida = f"{base}_{extensao.lower()}_corrigido.xlsx"
    with pd.ExcelWriter(saida, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)
        aba = writer.sheets["Sheet1"]
        cabecalho = [str(c.value) for c in aba[1]]
        for linha in aba.iter_rows(min_row=2):
            for celula in linha:
                if not cabecalho[celula.column - 1].endswith(" status"):
                    continue
                estilo = estilo_do_status(str(celula.value or ""))
                if estilo:
                    celula.fill = PatternFill("solid", fgColor=estilo[0])
                    celula.font = Font(color=estilo[1])
        for coluna in aba.columns:
            maior = max(len(str(c.value or "")) for c in coluna)
            aba.column_dimensions[coluna[0].column_letter].width = maior + 3

    messagebox.showinfo(
        "Concluído",
        "\n".join(resumo) + f"\n\nArquivo salvo em:\n{saida}",
    )


if __name__ == "__main__":
    main()