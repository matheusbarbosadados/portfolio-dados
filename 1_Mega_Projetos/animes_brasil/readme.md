## 🌸 Evolução do Interesse por Animes no Brasil (2016-2025) — Projeto No-Code com IA

![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)
![DeepSeek](https://img.shields.io/badge/DeepSeek-4D6BFE?style=for-the-badge&logo=openai&logoColor=white)
![Claude](https://img.shields.io/badge/Claude-D97757?style=for-the-badge&logo=anthropic&logoColor=white)

Este projeto é um experimento de **desenvolvimento No-Code assistido por Inteligência Artificial**. O objetivo foi pegar dados do Google Trends sobre o termo "anime" no Brasil e gerar um dashboard interativo em HTML, CSS e JavaScript puro — sem Python no painel final e sem ferramentas tradicionais de BI.

---

## 📸 Visual do Painel

O dashboard é 100% interativo. Clique na imagem abaixo para abrir o painel no navegador.

[![Visual do Painel](./Dashboard.png)](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/animes_brasil/index.html)

- **Versão interativa no navegador (via GitHub Pages):** [Abrir Painel Interativo](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/animes_brasil/index.html)
- **Código do arquivo no repositório:** [Ver index.html](https://github.com/matheusbarbosadados/portfolio-dados/blob/main/1_Mega_Projetos/animes_brasil/index.html)

---

## 🎯 A Proposta: Como este projeto foi feito?

A premissa foi testar a 4ª forma de gerar dashboards (No-Code/IA) com uma fonte de dados pública e não trivial. O fluxo foi:

1. **Extração de Dados:** exportação dos quatro CSVs do Google Trends (série mensal, mapa por estado, assuntos relacionados e pesquisas relacionadas), usando o período de 01/01/2016 a 31/12/2025 — dez anos completos.
2. **Inspeção:** script `1_inspecionar.py` para entender o formato dos arquivos (linhas de cabeçalho, encoding, separadores).
3. **Análise Exploratória:** script `2_analisar.py` para conferir médias anuais, pico, mínimo e integridade dos estados.
4. **Preparação:** script `3_dados.py` que lê os CSVs com pandas e imprime as constantes JavaScript (`MENSAL` e `ESTADOS`) prontas para colar no HTML.
5. **Geração do Código:** a IA gerou um arquivo único (`index.html`) com Chart.js, tema escuro e claro alternáveis, KPIs e quatro gráficos.

> 🤝 **Desenvolvimento com IA:** este projeto foi construído em parceria com IA generativa. A IA ajudou na estrutura dos painéis, na redação dos textos e no código do dashboard. A escolha do período (2016 a 2025, dez anos completos), a conferência dos números no Google Trends, a remoção de termos inadequados e a análise final foram feitas por mim.

---

## 🔗 Fonte dos Dados

Os dados são públicos, extraídos diretamente do **Google Trends**.

* **Termo pesquisado:** "anime"
* **Região:** Brasil
* **Período:** 01/01/2016 a 31/12/2025
* **Link da consulta:** [Google Trends - anime no Brasil](https://trends.google.com/trends/explore?date=2016-01-01%202025-12-31&geo=BR&q=anime)
* **Arquivos CSV originais:** `multiTimeline.csv`, `geoMap.csv`, `relatedEntities.csv` e `relatedQueries.csv` estão neste repositório para consulta e auditoria.

---

## 🧩 O que o Painel Mostra

* **4 KPIs Principais:** média de 2017–2019 (base antes da alta), média de 2025, variação percentual entre as duas e o pico do período.
* **Gráfico 1 (Interesse Mensal):** linha do índice mês a mês de 2016 a 2025, com média móvel de 12 meses destacada em amarelo.
* **Gráfico 2 (Média por Ano):** barras com a média do índice em cada ano, de 2016 a 2025.
* **Gráfico 3 (Interesse por Região):** barras com a média simples das cinco regiões do Brasil.
* **Gráfico 4 (Interesse por Estado):** barras horizontais por estado, com filtro de região e 100 = estado de maior interesse relativo.
* **Listas em Abas:** assuntos e pesquisas relacionados, divididos em "mais buscados" e "em ascensão", com etiquetas coloridas por categoria.
* **Interatividade:** tooltips em português, alternância entre tema escuro e claro (com os gráficos se redesenhando), filtros por região e abas para trocar as listas.

---

## 🚀 Como Executar

1. Faça o download ou clone este repositório.
2. Navegue até a pasta do projeto.
3. Dê **dois cliques** no arquivo `index.html`.
4. O dashboard abrirá instantaneamente no navegador, sem instalar servidores ou bibliotecas.

---

## ⚠️ Limitações Metodológicas

* **Interesse relativo, não volume absoluto:** o Google Trends mostra o índice de 0 a 100 com base no pico do período. Não representa número de buscas nem de espectadores.
* **Estados pequenos inflam fácil:** Roraima lidera o ranking por ser o estado menos populoso. Poucas buscas a mais já mudam a proporção. O gráfico mostra fatia relativa, não quantidade de fãs.
* **"Aumento repentino" e "&lt;1":** são marcações do próprio Google, sem valor numérico informado, por isso não têm ranking.
* **Etiquetas manuais:** as categorias coloridas nas listas de pesquisas (assistir, imagem, obra, jogo) foram classificadas manualmente a partir dos nomes.
* **Pesquisas relacionadas fora do escopo:** termos ligados a jogos do Roblox (ex.: "anime fighters codes") aparecem nas listas e foram mantidos por fidelidade à fonte, mas não representam o consumo de animes.

---

## 👨‍💻 Autor

**Matheus Barbosa**
* Estudante de Banco de Dados focado em Engenharia de Dados e BI.
* Este projeto faz parte do portfólio de dashboards executivos, explorando a fronteira entre Análise de Dados e Inteligência Artificial Generativa.
