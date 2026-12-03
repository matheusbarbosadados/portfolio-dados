## 🌎 Fluxo Migratório no Brasil (2010-2022) — Projeto No-Code com IA

![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)
![DeepSeek](https://img.shields.io/badge/DeepSeek-4D6BFE?style=for-the-badge&logo=openai&logoColor=white)

Este projeto é um experimento de **desenvolvimento No-Code assistido por Inteligência Artificial**. O objetivo principal foi pegar dados oficiais complexos do IBGE, realizar o tratamento via prompts de IA (DeepSeek) e gerar um dashboard totalmente interativo em HTML, CSS e JavaScript puro — sem escrever uma única linha de Python ou usar ferramentas tradicionais de BI.

---

## 📸 Visual do Painel

O dashboard é 100% interativo. Clique na imagem abaixo para abrir o painel no navegador.

[![Visual do Painel](./Dashboard.png)](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/fluxo_migratorio/index.html)

- **Versão interativa no navegador (via GitHub Pages):** [Abrir Painel Interativo](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/fluxo_migratorio/index.html)
- **Código do arquivo no repositório:** [Ver index.html](https://github.com/matheusbarbosadados/portfolio-dados/blob/main/1_Mega_Projetos/fluxo_migratorio/index.html)

---

## 🎯 A Proposta: Como este projeto foi feito?

A premissa do projeto foi testar o limite da 4ª Forma de gerar dashboards (No-Code/IA). O fluxo de trabalho foi o seguinte:

1. **Extração de Dados:** Leitura dos relatórios metodológicos oficiais em PDF (Projeções da População, Revisão 2024).
2. **Validação e Correção:** Discussão e correção de inconsistências nos dados gerados preliminarmente (como o erro de digitação do IBGE sobre o saldo negativo de 2020).
3. **Prompt Engineering:** Estruturação lógica para que a IA interpretasse os dados, sugerisse as melhores visualizações (gráficos de linha, barras e KPIs) e gerasse o código HTML/CSS/JS.
4. **Geração do Código:** A IA gerou um arquivo único (`index.html`) com Chart.js embutido, responsivo e com Dark Mode.

> 🤝 **Desenvolvimento com IA:** este projeto foi construído em parceria com IA generativa. O **DeepSeek** ajudou na estrutura dos painéis, na tradução das ocupações e na redação dos textos. A escolha das fontes, a conferência dos números nos documentos originais, as correções e a análise final foram feitas por mim.


---

## 🔗 Fonte dos Dados

Os dados utilizados são públicos e oficiais, extraídos diretamente dos relatórios do **IBGE (Instituto Brasileiro de Geografia e Estatística)**.

* **Censo Demográfico 2022:** Saldos migratórios internos por Unidade da Federação (Quinquênio 2017-2022).
* **Projeções da População (Revisão 2024):** Saldos migratórios internacionais por sexo (2010-2022).
* **Documentação:** Os arquivos PDF originais (`Serie_Relatorios_Metodologicos...pdf`) estão disponíveis neste repositório para consulta e auditoria.

---

## 🧩 O que o Painel Mostra

* **4 KPIs Principais:** Maior ganho populacional (Santa Catarina), maior perda (Rio de Janeiro), a virada histórica de São Paulo e o total de saída internacional.
* **Gráfico 1 (Saldo Interno):** Barras horizontais mostrando quem ganhou e quem perdeu população no quinquênio 2017-2022.
* **Gráfico 2 (Fluxo Internacional):** Gráfico de linha com a saída líquida de brasileiros entre 2010 e 2022, com filtro por sexo.
* **Gráfico 3 (Entradas vs. Saídas):** Gráfico de barras agrupadas para comparar o volume de imigrantes e emigrantes por estado, com filtro dinâmico de seleção múltipla.
* **Interatividade:** Tooltips (balões de informação), botões de "Top 5" e dropdowns de seleção.

---

## 🚀 Como Executar

1. Faça o download ou clone este repositório.
2. Navegue até a pasta do projeto.
3. Dê **dois cliques** no arquivo `index.html`.
4. O dashboard abrirá instantaneamente no seu navegador padrão, sem necessidade de instalar servidores, Python ou bibliotecas.

---

## ⚠️ Limitações Metodológicas

* **Migração Interna:** O Censo mede a migração pelo quesito de "data fixa" (onde a pessoa morava 5 anos antes). Portanto, os dados internos são consolidados para o quinquênio **2017-2022**, não havendo série anual disponível para este recorte.
* **Migração Internacional:** Os dados do IBGE (baseados no Sistema de Tráfego Internacional da Polícia Federal) apresentaram um erro de digitação no PDF original para o ano de 2020 (sinal negativo omitido). O dado foi corrigido neste dashboard com base no texto explicativo do próprio relatório.
* **Subnotificação:** Os dados refletem os registros oficiais e podem não capturar toda a mobilidade informal.

---

## 👨‍💻 Autor

**Matheus Barbosa**
* Estudante de Banco de Dados focado em Engenharia de Dados e BI.
* Este projeto faz parte do portfólio de dashboards executivos, explorando a fronteira entre Análise de Dados e Inteligência Artificial Generativa.
