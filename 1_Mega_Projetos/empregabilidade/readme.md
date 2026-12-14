# 💼 Comparativo de Carreiras — Projeto No-Code com IA

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)
![BigQuery](https://img.shields.io/badge/BigQuery-4285F4?style=for-the-badge&logo=googlecloud&logoColor=white)
![Claude](https://img.shields.io/badge/Claude-D97757?style=for-the-badge&logo=anthropic&logoColor=white)
![DeepSeek](https://img.shields.io/badge/DeepSeek-4D6BFE?style=for-the-badge&logo=deepseek&logoColor=white)
![ChatGPT](https://img.shields.io/badge/ChatGPT-74AA9C?style=for-the-badge&logo=openai&logoColor=white)

Este projeto compara **quatro áreas de carreira** — Financeiro, Qualidade, Recursos Humanos e Compliance — pelo mercado de trabalho formal brasileiro. A pergunta é simples: **onde há porta de entrada e onde o mercado está crescendo ou encolhendo?** Os dados vêm do Novo CAGED (admissões e desligamentos) e da RAIS (vínculos ativos), via Base dos Dados. O resultado é um dashboard interativo em HTML, CSS e JavaScript puro, gerado com apoio de Inteligência Artificial (método No-Code).

---

## 📸 Visual do Painel

[![Visual do Painel](./Dashboard.png)](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/empregabilidade/index.html)

- **Versão interativa no navegador (via GitHub Pages):** [Abrir Painel Interativo](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/empregabilidade/index.html)
- **Código do arquivo no repositório:** [Ver index.html](https://github.com/matheusbarbosadados/portfolio-dados/blob/main/1_Mega_Projetos/empregabilidade/index.html)

---

## 🎯 A Proposta: Como este projeto foi feito?

1. **Coleta dos dados:** consultas em SQL no BigQuery, sobre as tabelas públicas da Base dos Dados (`br_me_caged.microdados_movimentacao`, `_fora_prazo`, `_excluida` e `br_me_rais.microdados_vinculos`). Filtro por código CBO das quatro áreas, nos três recortes geográficos (Brasil, Estado do RJ e Município do Rio de Janeiro).
2. **Extração em CSV:** cada consulta gerou um arquivo `bq-results-*.csv`. A versão definitiva agrega por **área, ocupação, nível, CBO, ano e localidade**, com admissões, desligamentos, saldo, perfil de idade e salário mediano de admissão.
3. **ETL em Python:** o script `preparar_dados.py` lê os CSVs, filtra 2023 a 2026, agrega por nível e gera o `dados_dashboard.json`. Foi feita **conferência cruzada** entre o arquivo 2 (CAGED + RAIS sem nível) e o arquivo 3 (definitivo). Todas as 16 células bateram.
4. **Geração do dashboard:** o script `gerar_html.py` lê o JSON e escreve o `index.html`, com os dados embutidos, usando Chart.js via CDN. O painel é 100% estático: não precisa de servidor nem de Python para ser aberto.
5. **Resultado:** um único arquivo `index.html` com tema escuro e claro, filtros de local e nível, escala logarítmica opcional e sete gráficos interativos.

> 🤝 **Desenvolvimento com IA:** o **ChatGPT** ajudou no contexto inicial e na escolha dos CBOs. O **Claude** revisou e produziu o CSV definitivo (arquivo 3). O **DeepSeek** ajudou na estrutura e na geração do dashboard em HTML. A escolha das fontes, a conferência dos números nos CSVs, as decisões sobre o que mostrar e a análise final foram feitas por mim.

---

## 🔗 Fonte dos Dados

Todos os dados são públicos e oficiais.

- **Novo CAGED** (movimentações): `basedosdados.br_me_caged.microdados_movimentacao`, `microdados_movimentacao_fora_prazo` e `microdados_movimentacao_excluida`. As excluídas têm o saldo invertido, conforme a metodologia oficial da Base dos Dados.
- **RAIS** (estoque de vínculos em 31/12): `basedosdados.br_me_rais.microdados_vinculos`.
- **Base dos Dados:** https://basedosdados.org/dataset/562b56a3-0b01-4735-a049-eeac5681f056
- **CBO (Classificação Brasileira de Ocupações):** lista oficial do MTE.

**CBOs usados no dashboard:**

| Área | Códigos | Ocupações |
|---|---|---|
| Financeiro | 4131-10, 4131-15, 2525-45 | Auxiliar de contabilidade, Auxiliar de faturamento, Analista financeiro |
| Qualidade | 3912-05, 3912-10, 3912-15 | Inspetor de qualidade, Técnico de garantia da qualidade, Operador de inspeção |
| Recursos Humanos | 2524-05, 4110-30, 4131-05 | Analista de RH, Auxiliar de pessoal (DP), Analista de folha |
| Compliance | 1421-25 | Analista de compliance |

---

## 🧩 O que o Painel Mostra

- **4 KPIs (um por área):** saldo de admissões menos demissões em 2025 (valor grande), vínculos em 31/12/2025, salário mediano de admissão, idade mediana do admitido e saldo parcial de 2026.
- **Filtros:** Local (Brasil, Estado do RJ, Município do RJ) e Nível (Todos, Auxiliar/Operacional, Analista/Técnico). Todas as visualizações reagem.
- **Admissões por área:** compara o volume de entrada de cada área em 2023, 2024 e 2025. Tem uma opção de **escala logarítmica** para visualizar áreas pequenas (Compliance).
- **Saldo (admissões − desligamentos):** linha por área, com 2026 tracejado e marcado como parcial.
- **Vínculos ativos em 31/12 (RAIS):** estoque total de empregos formais no fim de cada ano. A RAIS não tem 2026.
- **Salário mediano de admissão:** valor mediano pago a quem entrou em cada ano.
- **Perfil de idade das admissões:** barras empilhadas por faixa (até 24, 25–29, 30–39, 40+), em 2025.
- **Auxiliar vs Analista:** comparação do saldo entre porta de entrada e cargos técnicos.
- **Distribuição por sexo (admissões 2025):** quantos homens e mulheres entraram em cada área, com o percentual no tooltip.
- **Tabela qualitativa:** critérios subjetivos (back office, leitura técnica, cálculo mental, risco de IA, reaproveitamento de dados/BI, ambiente) e veredito por área.
- **Tema claro/escuro:** botão no canto superior alterna as cores, incluindo as dos gráficos.

---

## 📁 Estrutura do Repositório

```
empregabilidade/
├── index.html # Dashboard final (HTML + CSS + JS + Chart.js)
├── preparar_dados.py # Lê os CSVs e gera o dados_dashboard.json
├── gerar_html.py # Lê o JSON e gera o index.html
├── dados_dashboard.json # Dados agregados (usado pelo gerar_html.py)
├── Dashboard.png # Imagem de capa
├── bq-results-*.csv # Extrações do BigQuery (histórico + definitivo)
└── readme.md
```

Os arquivos `bq-results-*.csv` contêm todas as extrações do BigQuery que alimentaram o dashboard, incluindo a extração **por sexo** usada no gráfico de distribuição.

---

## 🚀 Como Executar

**Para ver o dashboard:**

1. Faça o download ou clone este repositório.
2. Navegue até a pasta do projeto.
3. Dê **dois cliques** no arquivo `index.html`.
4. O dashboard abrirá no seu navegador padrão, sem necessidade de instalar servidores, Python ou bibliotecas.

**Para regerar o dashboard (opcional):**

Requer Python 3.x e as bibliotecas `pandas==2.3.3` e `numpy`.

```
python preparar_dados.py
python gerar_html.py
```


O `preparar_dados.py` lê o CSV definitivo (`bq-results-...-202914...csv`) e o de sexo (`bq-results-...-211238...csv`), gera o `dados_dashboard.json`. O `gerar_html.py` transforma esse JSON no `index.html`.

---

## ⚠️ Limitações Metodológicas

- **O CAGED só registra emprego formal (CLT) já realizado.** Não mostra vagas abertas nem candidatos por vaga. Não inclui PJ, autônomos nem estágio.
- **O CAGED não separa júnior, pleno e sênior.** O nível vem do cargo (CBO), por isso existe a coluna `nivel_cargo` (Auxiliar/Operacional e Analista/Técnico).
- **A agregação por CBO é uma aproximação.** O nome dos códigos 4131-xx variou entre consultas; o que vale é o número.
- **2026 é parcial.** Os dados de 2026 vão só até o **mês 4** (janeiro a abril). Não devem ser comparados diretamente com anos completos. Por isso os gráficos marcam 2026 como parcial e o saldo de 2026 aparece separado.
- **Compliance tem mercado muito menor** que o Financeiro (cerca de 20 vezes menor). Na escala linear, ele fica quase invisível. Use a **escala logarítmica** no gráfico de admissões para ver o tamanho real da diferença.
- **A RAIS não tem 2026.** O gráfico de vínculos vai só até 2025.
- **Salário mediano de admissão** é o valor pago a quem entrou no ano, não o salário médio de quem já estava.
- **Tabela qualitativa é subjetiva.** Os critérios (leitura, cálculo, risco de IA, ambiente) refletem a minha experiência, não os dados do CAGED.
- **O método soma três tabelas do CAGED** (`movimentacao`, `fora_prazo`, `excluida` com saldo invertido), conforme a metodologia oficial da Base dos Dados. Isso é diferente de pegar só a tabela `movimentacao` — e pode gerar pequenas divergências em comparações com outros projetos.

---

## 👨‍💻 Autor

**Matheus Barbosa**
- Estudante de Banco de Dados focado em Banco de Dados e BI.
- Este projeto faz parte do portfólio de dashboards executivos, explorando a fronteira entre Análise de Dados e Inteligência Artificial Generativa.
- GitHub: [@matheusbarbosadados](https://github.com/matheusbarbosadados)
