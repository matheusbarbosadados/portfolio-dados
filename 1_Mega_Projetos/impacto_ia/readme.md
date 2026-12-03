## 🤖 IA, Trabalho e Juventude — Projeto Python + IA

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)

Este projeto reúne pesquisas internacionais e brasileiras para responder a uma pergunta: **a inteligência artificial está fechando vagas e causando demissões?** Os dados foram tratados em Python (pandas) e transformados em **dois dashboards interativos** em HTML, CSS e JavaScript, com Chart.js e Dark Mode.

---

## 📸 Visual dos Painéis

Clique nas imagens para abrir cada painel no navegador.

### Dashboard 1 — Exposição das profissões à IA e uso entre os jovens

[![Dashboard 1](./Dashboard1.png)](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/impacto_ia/index1.html)

- **Versão interativa (GitHub Pages):** [Abrir Dashboard 1](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/impacto_ia/index1.html)
- **Código no repositório:** [Ver index1.html](https://github.com/matheusbarbosadados/portfolio-dados/blob/main/1_Mega_Projetos/impacto_ia/index1.html)

### Dashboard 2 — A IA está fechando vagas e causando demissões?

[![Dashboard 2](./Dashboard2.png)](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/impacto_ia/index2.html)

- **Versão interativa (GitHub Pages):** [Abrir Dashboard 2](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/impacto_ia/index2.html)
- **Código no repositório:** [Ver index2.html](https://github.com/matheusbarbosadados/portfolio-dados/blob/main/1_Mega_Projetos/impacto_ia/index2.html)

---

## 🎯 A Proposta: Como este projeto foi feito?

O projeto combina **Python para o tratamento dos dados** e **IA generativa como apoio** na estrutura dos painéis. O fluxo foi o seguinte:

1. **Coleta das fontes:** leitura de relatórios, estudos e microdados da OIT, OCDE, FGV, Banco Mundial, FMI, Stanford, Challenger, Cetic.br e Mobile Time.
2. **ETL em Python (`01_etl_ia.py`):** lê a planilha da OIT (`Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx`), remove ocupações irrelevantes, traduz os títulos para o português, classifica cada profissão em 4 níveis de exposição e gera o arquivo `dados_ia.json`.
3. **Conferência dos números:** os dados de pesquisas (OCDE, FGV, Challenger, Cetic.br, Mobile Time) foram conferidos nas próprias fontes antes de entrar nos painéis.
4. **Geração dos dashboards:** scripts Python leem o JSON e escrevem os arquivos `index1.html` (Dashboard 1) e `index2.html` (Dashboard 2), cada um em um único arquivo, responsivo e com Dark Mode.

> 🤝 **Desenvolvimento com IA:** este projeto foi construído em parceria com IA generativa. O **Claude** (Anthropic) e o **DeepSeek** ajudaram na estrutura dos painéis, na tradução das ocupações e na redação dos textos. A escolha das fontes, a conferência dos números nos documentos originais, as correções e a análise final foram feitas por mim.

---

## 🧩 O que os Painéis Mostram

### Dashboard 1 — Exposição por profissão e comportamento dos jovens

* **3 KPIs:** profissão mais exposta (Digitadores de Dados, score 0,70), menos exposta (Pedreiros, score 0,09) e a pergunta "A IA está demitindo?" (cerca de 1% das empresas que usam IA, segundo a OCDE).
* **Top 15 mais expostas e Top 15 menos expostas:** barras horizontais com o score de exposição (escala de 0 a 1), segundo a OIT (2025).
* **Distribuição por nível de exposição:** 423 profissões divididas em Não Exposto (227), Exposição Mínima (84), Exposição Média (61) e Exposição Alta (51). Ao **clicar na barra**, aparece a lista de profissões daquele nível (drill-down).
* **O Impacto Real no Emprego:** 39% das empresas que usam IA aumentaram o quadro e 11% reduziram (OCDE), além do alerta da FGV para jovens de 18 a 29 anos.
* **Ferramentas de IA por faixa etária:** ChatGPT, Meta AI (WhatsApp), Gemini e Copilot entre 16 e 44 anos (Cetic.br, Painel TIC 2025).
* **Evolução do uso do ChatGPT:** de 34% (jan/2024) para 56% (jan/2025), segundo Mobile Time/Opinion Box.

### Dashboard 2 — A IA está fechando vagas e causando demissões?

* **Resposta curta:** a IA já aparece como motivo de cortes anunciados nos EUA, o efeito mais claro é nas vagas de entrada e para jovens, e não há prova de demissão em massa generalizada.
* **Demissões anunciadas com a IA como motivo (EUA):** 16.989 em 2023 e 2024 juntos, 54.836 em 2025 e 121.401 de janeiro a outubro de 2026 (Challenger, Gray & Christmas).
* **Vagas e empregos que deixam de existir:** queda relativa em ocupações mais expostas (Banco Mundial, FMI e Stanford).
* **O papel da IA nos cortes, segundo as empresas:** 9% dizem que a IA teve papel principal, 24% papel pequeno e 64% nenhum papel (OCDE).
* **Quem é mais afetado:** iniciantes e trabalhadores de baixa qualificação aparecem como os mais atingidos quando a IA contribui (OCDE).
* **E no Brasil?** 29,6% dos ocupados (quase 30 milhões) estavam em ocupações com algum grau de exposição, e 5,2 milhões no grau mais alto (FGV, com base na PNAD Contínua).
* **Recomendações da OCDE e conclusão:** o que os dados permitem afirmar e o que ainda não.

---

## 🔗 Fontes dos Dados

Todas as fontes são públicas e oficiais.

**OIT (Organização Internacional do Trabalho)**
- [Estudo original — 2025 (PDF)](https://www.ilo.org/sites/default/files/2025-05/WP140_web.pdf)
- [Publicação oficial](https://www.ilo.org/publications/generative-ai-and-jobs-refined-global-index-occupational-exposure)

**OCDE**
- [Relatório sobre o impacto da IA no emprego — 2026 (PDF)](https://www.oecd.org/content/dam/oecd/en/publications/reports/2026/12/the-employment-impact-of-ai_9bf41d88/2d7de510-en.pdf)
- [Relatório completo](https://www.oecd.org/en/publications/the-employment-impact-of-ai_2d7de510-en/full-report.html)
- [IA e força de trabalho das pequenas e médias empresas — 2025](https://www.oecd.org/en/publications/generative-ai-and-the-sme-workforce_2d08b99d-en/full-report.html)

**Banco Mundial**
- [Estudo sobre demanda por trabalho e IA — 2025 (PDF)](https://documents1.worldbank.org/curated/en/099827011182513988/pdf/IDU-1300d27a-b3d3-43d9-8a52-047f784776c0.pdf)

**Stanford**
- [Canaries in the Coal Mine — 2026](https://digitaleconomy.stanford.edu/publication/canaries-in-the-coal-mine-six-facts-about-the-recent-employment-effects-of-artificial-intelligence/)
- [How Does AI Change Labor Demand? — 2026 (PDF)](https://digitaleconomy.stanford.edu/app/uploads/2026/11/Does-AI-Change-Labor-Demand.pdf)

**FMI**
- [How is Labor Demand Changing as AI Improves? — 2026 (PDF)](https://www.elibrary.imf.org/downloadpdf/view/journals/001/2026/220/001.2026.issue-220-en.pdf)

**FGV**
- [Inteligência artificial e mercado de trabalho — 2026](https://blogdoibre.fgv.br/posts/inteligencia-artificial-e-mercado-de-trabalho-0)
- [Impacto da IA sobre ocupação e renda no Brasil — 2026](https://blogdoibre.fgv.br/posts/inteligencia-artificial-generativa-e-mercado-de-trabalho-no-brasil-evidencias-iniciais-sobre)
- [Estudo de Daniel Duque (PDF)](https://blogdoibre.fgv.br/sites/default/files/migracao-d7/inteligencia_artificial_generativa_e_mercado_de_trabalho_no_brasil_0.pdf)

**Challenger, Gray & Christmas**
- [Relatório de dezembro de 2025 (PDF)](https://www.challengergray.com/wp-content/uploads/2026/01/Challenger-Report-December-2025.pdf)
- [Relatório de outubro de 2026 (PDF)](https://www.challengergray.com/wp-content/uploads/2026/11/Challenger-Report-October-2026.pdf)

**Cetic.br — TIC Domicílios 2025**
- [Página oficial dos microdados](https://www.cetic.br/pt/arquivos/domicilios/2025/individuos/)
- [Dicionário de variáveis (XLSX)](https://cetic.br/media/microdados/984/tic_domicilios_2025_individuos_dicionario_de_variaveis_v1.0.xlsx)
- [Questionário (PDF)](https://cetic.br/media/microdados/985/tic_domicilios_2025_questionario_v1.0.pdf)
- [Resumo executivo (PDF)](https://cetic.br/media/docs/publicacoes/2/pt-br/20260511173151/tic_domicilios_2025_resumoexecutivo%20pt.pdf)

**Mobile Time / Opinion Box**
- [Pesquisa sobre assistentes de IA no Brasil — 2025 (PDF)](https://pesquisas.mobiletime.com.br/wp-content/uploads/dlm_uploads/2025/02/Panorama_Mensageria-FEV25.pdf)
- [Página oficial da pesquisa](https://www.mobiletime.com.br/assistentes-de-ia-e-mensageria-movel-no-brasil-fevereiro-de-2025/)

**Outras pesquisas consultadas**
- [OIT — revisão de evidências empíricas sobre IA e empregos — 2026 (PDF)](https://www.ilo.org/sites/default/files/2026-06/Research%20Brief_The%20impact%20of%20GenAi%20on%20jobs%20and%20work%20organization%20a%20review%20of%20empirical%20evidence.pdf)
- [Scintilla — IA e mercado de trabalho brasileiro — 2026 (PDF)](https://www.scintilla.org.br/casos/pesquisa_ia_mercado_trabalho.pdf)
- [NBER — Large Language Models, Small Labor Market Effects — 2025 (PDF)](https://www.nber.org/system/files/working_papers/w33777/revisions/w33777.rev0.pdf)

---

## 📁 Estrutura do Projeto

```
impacto_ia/
├── 01_etl_ia.py                                  # Lê a planilha da OIT, traduz e gera o JSON
├── 02_gerar_dashboard.py                         # Gera o index1.html (Dashboard 1)
├── 03_gerar_dashboard_emprego.py                 # Gera o index2.html (Dashboard 2)
├── Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx    # Planilha da OIT (entrada do ETL)
├── uso_ia_por_faixa_etaria_alafia_2025.csv       # Dados de apoio sobre uso de IA por idade
├── dados_ia.json                                 # Dados tratados (saída do ETL)
├── index1.html                                   # Dashboard 1
├── index2.html                                   # Dashboard 2
├── Dashboard1.png                                # Print do Dashboard 1
└── Dashboard2.png                                # Print do Dashboard 2
```

Os PDFs e planilhas originais das pesquisas ficam nos links da seção de fontes. O microdado do Cetic.br (CSV com mais de 70 MB) não está no repositório.

---

## 🚀 Como Executar

**Só para ver os painéis:**
1. Faça o download ou clone este repositório.
2. Navegue até a pasta do projeto.
3. Dê **dois cliques** em `index1.html` (Dashboard 1) ou `index2.html` (Dashboard 2).
4. Os painéis abrem no navegador, sem instalar nada. É preciso internet para carregar o Tailwind e o Chart.js.

**Para refazer os dados e os painéis:**
1. Instale as dependências: `pip install pandas openpyxl`
2. Rode `01_etl_ia.py` e escolha `Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx` quando a janela abrir. Isso gera o `dados_ia.json`.
3. Rode `02_gerar_dashboard.py` para gerar o `index1.html`.
4. Rode `03_gerar_dashboard_emprego.py` para gerar o `index2.html`.

---

## ⚠️ Limitações Metodológicas

* **Exposição não é demissão:** o índice da OIT (2025) mede o potencial de automação das tarefas, não a substituição integral da profissão.
* **OCDE sem o Brasil:** a pesquisa ouviu 8 mil empresas e 22 mil trabalhadores em 13 países da OCDE, e o Brasil não está entre eles.
* **Challenger conta anúncios:** são cortes anunciados por empresas dos EUA que citam a IA como motivo. Não são demissões confirmadas e não incluem vagas que deixaram de ser abertas.
* **FGV mostra associação, não causa:** o autor afirma que não há colapso generalizado do emprego, e a janela de tempo analisada é curta.
* **Estudos de vagas e jovens são descritivos:** Banco Mundial, FMI e Stanford usam medidas diferentes, então as barras do Dashboard 2 não são comparáveis entre si.
* **Uso de ferramentas varia por pesquisa:** Cetic.br e Mobile Time usam recortes diferentes.

---

## 👨‍💻 Autor

**Matheus Barbosa**
* Estudante de Banco de Dados focado em Engenharia de Dados e BI.
* Este projeto faz parte do portfólio de dashboards executivos, explorando a combinação entre Python, Análise de Dados e Inteligência Artificial Generativa.
