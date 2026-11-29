import nbformat

for i in range(1, 31):
    nome_arquivo = f"{i}.ipynb"

    notebook = nbformat.v4.new_notebook()
    notebook.cells.append(
        nbformat.v4.new_markdown_cell(f"# Arquivo {i}")
    )

    nbformat.write(notebook, nome_arquivo)

print("30 arquivos .ipynb criados com sucesso!")