##### **PROJETO CONVERSOR DE PLANILHA PARA CSV**

Converte uma planilha do Excel em arquivo CSV com poucos cliques. Cada aba da planilha vira um CSV, com acentos corretos e sem linhas ou colunas vazias.

Exemplo: a planilha vendas.xlsx tem uma aba e 200 linhas. O script cria vendas\_xlsx.csv com as 200 linhas, pronto para ser lido em Python, Power BI ou Excel.



##### **ARQUIVOS**



converter\_csv.py - script principal
resultado - pasta criada pelo script, onde ficam os arquivos CSV





##### **COMO USAR**



1. Feche a planilha no Excel.
2. Abra converter\_csv.py no VS Code e clique no ícone de executar.
3. Na janela que abrir, escolha a planilha.
4. Abra a pasta resultado para ver o CSV.



##### **COMO FUNCIONA**



1. Abre a janela para escolher a planilha, na pasta do próprio script.
2. Lê todas as abas como texto, para não alterar números, zeros à esquerda e códigos.
3. Remove linhas totalmente vazias, colunas vazias sem título e a hora zerada das datas.
4. Salva um CSV por aba na pasta resultado, com **";"** ou **","** e acentos corretos.
5. Mostra no terminal o resumo final e o tempo total.



##### **LIMITAÇÕES**



* Não copia formatação (cores, bordas, largura de colunas), gráficos nem células mescladas.
* Fórmulas saem com o último valor calculado e salvo na planilha.
* Se o arquivo de resultado já existir, é substituído.
* Arquivos .xls antigos precisam da biblioteca xlrd, e arquivos .ods precisam da biblioteca odfpy.
* O nome do CSV inclui a extensão do original (vendas\_xlsx.csv), para arquivos de mesmo nome não se sobrescreverem.

