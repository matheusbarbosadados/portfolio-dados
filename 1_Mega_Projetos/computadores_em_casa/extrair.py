from pathlib import Path
import pandas as pd

PASTA = Path(r"C:\3. Python Matheus\Mega Projetos\11. Computadores em Casa")
ABAS = ["A1", "A2"]
saida = []

for ano in range(2020, 2026):
    pasta_ano = PASTA / str(ano)
    arquivos = {
        "PROPORCAO": list(pasta_ano.glob("*tabela_proporcao_v1.0.xlsx")),
        "MARGEM DE ERRO": list(pasta_ano.glob("*tabela_margem_de_erro_v1.0.xlsx")),
    }
    for tipo, lista in arquivos.items():
        if not lista:
            saida.append(f"### {ano} | {tipo} | ARQUIVO NAO ENCONTRADO\n")
            continue
        planilhas = pd.read_excel(lista[0], sheet_name=None, header=None)
        for aba in ABAS:
            if aba not in planilhas:
                saida.append(f"### {ano} | {tipo} | ABA {aba} NAO EXISTE\n")
                continue
            df = planilhas[aba].dropna(how="all").dropna(axis=1, how="all")
            saida.append(f"### {ano} | {tipo} | ABA {aba}")
            saida.append(df.to_csv(sep=";", index=False, header=False))

destino = PASTA / "dados_computadores.txt"
destino.write_text("\n".join(saida), encoding="utf-8")
print(f"Pronto: {destino}")