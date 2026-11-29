##### **GUIA DE USO - CONVERSOR DE PLANILHA PARA CSV**

**Passo 1:**

Abra a pasta “Conversor CSV” no VS Code.



**Passo 2:**

Só na primeira vez, abra o terminal do VS Code e digite **pip install pandas openpyxl**.



**Passo 3:**

Feche a planilha no Excel.



**Passo 4:**

Abra **converter\_csv.py** e clique no ícone de executar.



**Passo 5:**

Na janela que abrir, escolha a planilha.



**Passo 6:**

Aguarde. O terminal mostra “OK” para cada aba convertida, um som toca e o tempo total aparece no fim.



**Passo 7:**

O resultado fica na pasta **resultado**, ao lado do script.





**ATENÇÃO:**

---

* A planilha original não é alterada. O CSV é substituído a cada execução com o mesmo arquivo.
* Se a planilha tiver várias abas, sai um CSV para cada aba.
* O separador padrão é **;** (abre certo no Excel em português). Para usar vírgula, troque **SEPARADOR** no começo do código.
* Fórmulas saem com o último valor salvo na planilha.

