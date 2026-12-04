## 📑 Relatório Universal de Dados e Dashboards — Python + Tkinter

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Tkinter](https://img.shields.io/badge/Tkinter-306998?style=for-the-badge&logo=python&logoColor=white)

Este projeto é um **gerador automático de resumos em TXT**. Você escolhe um ou vários arquivos (CSV, Excel, JSON, TXT ou HTML) e o script escreve um relatório com os principais números de cada um. A ideia é guardar a leitura de um dashboard em texto, para consultar depois sem abrir o painel nem reler os dados.

---

## 🎯 A Proposta: Por que este projeto existe?

Depois de montar vários dashboards (Streamlit, Plotly, HTML com JavaScript), surgiu uma necessidade: registrar de forma simples **o que cada painel mostra**, sem refazer as contas toda vez. Como cada projeto guarda os dados de um jeito, o script foi feito para ser **universal**: ele não depende de uma pasta ou de uma estrutura fixa. Quem escolhe o arquivo é o usuário, e o script se adapta ao tipo.

> 🤝 **Desenvolvimento com IA:** este projeto foi construído em parceria com IA generativa (Claude). A ideia, os testes nos meus próprios dashboards, as correções pedidas e a decisão do que o relatório deve mostrar foram feitos por mim.

---

## 🧩 O que o Script Faz

* **Escolha de arquivos:** janela do Windows (tkinter) que mostra só os tipos aceitos e permite selecionar **vários arquivos de uma vez** com a tecla CTRL.
* **CSV, TXT e Excel:** número de linhas e colunas, células vazias, linhas duplicadas, soma, média, mínimo e máximo das colunas numéricas, categorias mais frequentes das colunas de texto e soma por ano com a variação sobre o ano anterior. No Excel, cada aba é resumida.
* **JSON:** localiza as tabelas e as listas dentro do arquivo e resume cada uma como se fosse um CSV. Os valores soltos aparecem em uma lista.
* **HTML com Plotly:** lê o título de cada gráfico e os valores exatamente como aparecem no painel (maior, menor, soma e variação).
* **HTML com outras bibliotecas (Chart.js, por exemplo):** tenta achar os dados dentro dos scripts da página, informa a biblioteca detectada e os arquivos de dados que o HTML cita.
* **Páginas Streamlit:** o script avisa que a página não guarda os gráficos e orienta a usar os dados do projeto.
* **Nome do relatório:** `R_nome-da-pasta_nome-do-arquivo_extensão.txt`. Se o nome já existir, o script cria `_2`, `_3` e assim por diante, **sem sobrescrever** relatórios anteriores.
* **Resumo no terminal:** mostra o status (OK ou ERRO) de cada arquivo. Um erro em um arquivo não interrompe os demais.

---

## 📦 Arquivos

* `relatorio_universal.py` — script principal.
* `relatorios/` — pasta criada automaticamente, onde ficam os relatórios em TXT.

---

## 🚀 Como Executar

1. Faça o download ou clone este repositório.
2. Instale as bibliotecas necessárias (uma única vez): `python -m pip install pandas numpy openpyxl lxml`
3. Abra o arquivo `relatorio_universal.py` no VS Code e clique em **Executar**.
4. Na janela que abrir, escolha um ou mais arquivos (use **CTRL** para escolher vários).
5. Ao terminar, abra a pasta `relatorios` e leia o TXT gerado.

**Requisitos:** Python 3 (o tkinter já vem com ele), `pandas`, `numpy`, `openpyxl` (para Excel) e `lxml` (para tabelas em HTML).

---

## ⚙️ Como Funciona

1. O script identifica o tipo do arquivo pela extensão e chama a função de leitura correspondente.
2. Tabelas (CSV, TXT, Excel e JSON) passam pelo mesmo resumo estatístico, o que mantém todos os relatórios no mesmo formato.
3. No HTML, o script procura primeiro gráficos Plotly. Se não achar, procura listas de rótulos e de números dentro dos scripts da página e junta os rótulos com os valores quando têm o mesmo tamanho.
4. O texto final é salvo em UTF-8 na pasta `relatorios`, com o nome no padrão descrito acima.

---

## ⚠️ Limitações

* **Resumo automático:** o relatório descreve os dados do arquivo. Ele não sabe quais são os cartões ou as conclusões de cada dashboard.
* **HTML:** a leitura depende de como a página foi feita. Dados montados por código ou carregados de arquivos externos podem não aparecer. Scripts muito grandes (acima de 300 KB) são ignorados por serem provavelmente bibliotecas.
* **Números no padrão brasileiro:** valores como `1.234,56` dentro de um CSV podem ser lidos como texto e ficar fora do resumo numérico.
* **Arquivos muito grandes:** Excel e CSV pesados podem demorar para serem lidos.

---

## 👨‍💻 Autor

**Matheus Barbosa**
* Estudante de Banco de Dados focado em Engenharia de Dados e BI.
* Este projeto faz parte do portfólio de dados, ligando os dashboards ao registro automático dos seus resultados.
