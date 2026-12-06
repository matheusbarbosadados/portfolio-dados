## 🧠 Depressão no Brasil (2020-2024) — Vigitel, Covitel e PNS

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Claude](https://img.shields.io/badge/Claude-D97757?style=for-the-badge&logo=claude&logoColor=white)

Este projeto responde a uma pergunta: **o diagnóstico de depressão está aumentando no Brasil?** Um script em Python lê as pesquisas oficiais de saúde, calcula os percentuais e gera um dashboard interativo em HTML, CSS e JavaScript, que abre direto no navegador.

---

## 📸 Visual do Painel

Clique na imagem para abrir o painel no navegador.

[![Visual do Painel](./Dashboard.png)](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/saude_mental_brasil/index.html)

- **Versão interativa no navegador (via GitHub Pages):** [Abrir Painel Interativo](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/saude_mental_brasil/index.html)
- **Código do arquivo no repositório:** [Ver index.html](https://github.com/matheusbarbosadados/portfolio-dados/blob/main/1_Mega_Projetos/saude_mental_brasil/index.html)

---


## 🎯 O que o projeto descobriu

- **Nas capitais, o diagnóstico informado de depressão subiu de 10,9% (2020) para 14,5% (2024).** Resultado do Vigitel, com peso.
- **Em 2023, no Brasil inteiro (Covitel):** 12,7% dos adultos informam diagnóstico de depressão, 26,9% de ansiedade e 9,9% dos dois. Cerca de 30% informam pelo menos um dos dois.
- **Mais diagnósticos informados não provam mais doença.** O aumento pode refletir mais pessoas procurando e recebendo diagnóstico. O painel deixa esse cuidado visível.

---

## 🛠️ Como o projeto foi feito

1. **Escolha das fontes:** reuni as pesquisas oficiais que tinham a pergunta sobre diagnóstico de depressão.
2. **Diagnóstico dos dados:** descobri que a pergunta só existe no Vigitel a partir de 2020 e que o arquivo oficial não traz entrevistas de 2022.
3. **Pipeline em Python (`01_etl_depressao.py`):** lê só as colunas necessárias do arquivo de 577 MB, calcula os percentuais com e sem peso amostral e salva tudo em `dados_depressao.json`.
4. **Gerador do painel (`02_gerar_dashboard.py`):** lê o JSON e cria o `index.html`, com gráficos desenhados em SVG, tema escuro e claro e dicas ao passar o mouse.

> 🤝 **Desenvolvimento com IA:** este projeto foi construído em parceria com IA generativa (Claude), que ajudou no código e na redação dos textos. A escolha das fontes, a conferência dos resultados e a revisão final foram feitas por mim.

---

## 🧩 O que o Painel Mostra

* **Resumo:** diagnóstico no primeiro e no último ano do Vigitel, variação em pontos percentuais e os números do Covitel 2023.
* **Linha do tempo (Vigitel):** diagnóstico de depressão por ano, com a lacuna de 2022 marcada e a mudança de método em 2023 sinalizada.
* **Homens e mulheres:** evolução por sexo.
* **Remédios:** quem recebeu receita e quem estava tomando o remédio na época da pesquisa.
* **Comparação de grupos:** sexo, faixa de idade, escolaridade e capital, por ano.
* **Retrato de 2023 (Covitel):** depressão, ansiedade e as duas juntas, remédios e grupos por sexo, idade, escolaridade e região.
* **Interatividade:** botões "Com peso / Sem peso", tema claro e escuro, tabela de números e dicas ao passar o mouse.

---

## 🔗 Fontes dos Dados

* **Vigitel 2006-2024 (Ministério da Saúde):** pesquisa por telefone com adultos das capitais e do Distrito Federal. A pergunta sobre depressão existe de 2020 em diante.
* **Covitel 2023:** pesquisa por telefone com representação do Brasil e das cinco regiões. Traz depressão, ansiedade e remédios.
* **PNS 2019 (IBGE):** usada só como referência: cerca de 7,8 milhões de adultos com diagnóstico de depressão usaram medicamento nas duas semanas anteriores.
* **Dicionário do Vigitel:** o arquivo `dicionario-vigitel-2013-2024.xlsx` está neste repositório.

> ⚠️ O arquivo original do Vigitel (577 MB) **não está neste repositório**, porque o GitHub limita cada arquivo a 100 MB. Para refazer o cálculo, baixe-o no site do Vigitel do Ministério da Saúde e coloque na pasta do projeto.

---

## 📁 Arquivos do Projeto

| Arquivo | Para que serve |
|---|---|
| `index.html` | O painel pronto |
| `01_etl_depressao.py` | Lê as pesquisas e calcula os percentuais |
| `02_gerar_dashboard.py` | Gera o `index.html` a partir do JSON |
| `dados_depressao.json` | Resultados calculados |
| `BD_Covitel_2023imputed_com_peso.csv` | Microdados do Covitel 2023 |
| `dicionario-vigitel-2013-2024.xlsx` | Dicionário das variáveis do Vigitel |
| `tabela7896.xlsx` | Tabela do IBGE (PNS 2019) |

---

## 🚀 Como Executar

**Só ver o painel:**
1. Faça o download ou clone este repositório.
2. Dê **dois cliques** no arquivo `index.html`.

**Refazer os cálculos (opcional):**
1. Instale o pandas: `pip install pandas`.
2. Coloque o CSV do Vigitel na pasta do projeto.
3. Nos dois scripts, troque o valor de `PASTA` pelo caminho da sua pasta.
4. Rode `01_etl_depressao.py` (leva alguns minutos e usa bastante memória) e depois `02_gerar_dashboard.py`.

---

## ⚠️ Limitações Metodológicas

* **Só capitais (Vigitel):** os números não representam o Brasil inteiro nem os estados.
* **Diagnóstico informado pela própria pessoa:** o aumento pode refletir mais diagnósticos, não necessariamente mais doença.
* **Sem dados de 2022:** o arquivo oficial não traz entrevistas de 2022, e a pergunta sobre depressão só existe a partir de 2020. O painel mostra o ano como uma faixa vazia, e o trecho tracejado não é medição.
* **Mudança de método em 2023:** até 2021 o Vigitel usou só telefone fixo, e de 2023 em diante inclui celulares. Isso pode afetar a comparação entre 2021 e 2023.
* **Poucas respostas:** de 2020 a 2024 foram cerca de 22 a 27 mil respostas válidas por ano, menos que nas edições anteriores.
* **Covitel é de um ano só:** serve para comparar diagnósticos e remédios em 2023, não para mostrar tendência.
* **PNS 2019 é um número único:** é referência de tamanho, não de tendência.
* **"Estavam tomando":** refere-se ao momento da pesquisa, não ao dia de hoje.

---

## 👨‍💻 Autor

**Matheus Barbosa**
* Estudante de Banco de Dados focado em Analise de Dados e BI.
* Este projeto faz parte do portfólio de dashboards, unindo Python, dados públicos de saúde e IA generativa.
