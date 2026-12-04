## 📊 RH versus TI — Interesse e Oportunidades — Projeto Python + IA

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![BigQuery](https://img.shields.io/badge/BigQuery-4285F4?style=for-the-badge&logo=googlecloud&logoColor=white)

Este projeto investiga duas perguntas em paralelo:

- **O que as pessoas procuram?** Matrículas, ingressantes e inscrições por vaga nos cursos superiores de **TI** e de **RH**, usando o Censo da Educação Superior (INEP).
- **Onde há oportunidades?** Admissões, desligamentos e saldo de empregos formais em ocupações de **TI** e **RH**, usando o Novo CAGED.

Os dados são tratados em Python (pandas) e transformados em **dois dashboards interativos** feitos em Streamlit com Plotly, com tema escuro e claro.

---

## 📸 Visual dos Painéis

Clique nas imagens para abrir em tamanho real.

### Painel 1 — RH versus TI: interesse e oportunidades

[![Painel 1](./docs/screenshots/DashboardTI_1.png)](./docs/screenshots/DashboardTI_1.png)

**RH versus TI — Interesse (Cursos):** matrículas e ingressantes por ano em cursos de TI e RH, inscrições por vaga e os 8 estados com mais matrículas.

[![Painel 1](./docs/screenshots/DashboardTI_2.png)](./docs/screenshots/DashboardTI_2.png)

**RH versus TI — Mercado (CAGED):** média mensal de admissões, saldo anual, admissões mês a mês e as 10 ocupações de cada área com mais admissões e mais desligamentos.

[![Painel 1](./docs/screenshots/DashboardTI_3.png)](./docs/screenshots/DashboardTI_3.png)

**RH versus TI — Projeção:** tendência linear simples para 2026 e 2027, com base nos anos completos de cada série.

[![Painel 1](./docs/screenshots/DashboardTI_4.png)](./docs/screenshots/DashboardTI_4.png)

**RH versus TI — Metodologia:** notas de leitura, fontes, e o que o painel não mede.

### Painel 2 — Dados e BI versus RH

[![Painel 2](./docs/screenshots/DashboardBI_1.png)](./docs/screenshots/DashboardBI_1.png)

**Dados e BI versus RH — Mercado (CAGED):** saldo em % das admissões (anos completos), média mensal de admissões e saldo anual, divididos em 4 grupos: Dados técnico, Negócios, Desenvolvimento e RH.

[![Painel 2](./docs/screenshots/DashboardBI_2.png)](./docs/screenshots/DashboardBI_2.png)

**Dados e BI versus RH — Ocupações:** top ocupações por admissões em cada grupo, com tabela detalhada (admissões, desligamentos e saldo por CBO).

[![Painel 2](./docs/screenshots/DashboardBI_3.png)](./docs/screenshots/DashboardBI_3.png)

**Dados e BI versus RH — Metodologia:** os grupos, o que a página não mede e os cuidados com os dados.

---

## 🎯 Como este projeto foi feito?

O projeto combina **Python para o tratamento dos dados** e **IA generativa como apoio** na estrutura dos painéis. O fluxo foi:

1. **Coleta das fontes:** Censo da Educação Superior (INEP) e Novo CAGED via [Base dos Dados](https://basedosdados.org/dataset/562b56a3-0b01-4735-a049-eeac5681f056?table=2245875f-d1ef-490d-be29-4f8fb2191335). A consulta ao CAGED foi feita no BigQuery e exportada para CSV.
2. **ETL em Python:** 7 scripts numerados na pasta `etapas/`, cada um com uma responsabilidade clara (filtrar, limpar, empilhar, conferir, gerar relatórios e dataset final).
3. **Conferência dos números:** os totais de matrículas de cada ano foram conferidos contra os valores esperados (por exemplo, 2023 TI = 681.368 e 2023 RH = 223.936) e as admissões do CAGED foram conferidas contra o relatório de referência. A etapa `07` compara com a etapa `06` antes de gerar o dataset do segundo painel.
4. **Geração dos painéis:** os dois apps Streamlit leem os CSVs gerados e montam os gráficos. O segundo app reaproveita funções do primeiro (import compartilhado).

> 🤝 **Desenvolvimento com IA:** este projeto foi construído em parceria com IA generativa. O **Claude** (Anthropic) e o **DeepSeek** ajudaram na estrutura dos painéis, na revisão dos códigos e na redação dos textos. A escolha das fontes, a conferência dos números nos documentos originais, as correções e a análise final foram feitas por mim.

---

## 🧩 O que os Painéis Mostram

### Painel 1 — RH versus TI: interesse e oportunidades

**Aba Interesse (Cursos)**
- KPIs: matrículas de TI e RH no último ano completo, variação em relação ao ano anterior, razão TI ÷ RH e inscrições por vaga em cada área.
- Gráficos de barras agrupadas: matrículas por ano e ingressantes por ano, comparando TI e RH.
- Linha: inscrições por vaga ao longo dos anos.
- Ranking dos 8 estados com mais matrículas no último ano.

**Aba Mercado (CAGED)**
- KPIs: admissões e saldo do ano mais recente para cada área.
- Gráfico de média mensal de admissões (para comparar anos completos com anos parciais).
- Gráfico de saldo anual de empregos.
- Linha de admissões mês a mês.
- Top 10 ocupações de cada área em admissões e em desligamentos.

**Aba Projeção**
- Tendência linear simples para 2026 e 2027, a partir dos 3 anos completos (2023 a 2025).
- Deve ser lida como **direção**, não como previsão exata.

**Aba Metodologia**
- Explicação das duas fontes, o que o painel mede e o que não mede.

### Painel 2 — Dados e BI versus RH

Divide a área de TI em 4 grupos, para isolar o que é especificamente de dados e BI:

- **Dados técnico:** Administrador de Banco de Dados (CBO 212305) e Cientista de Dados (CBO 211220).
- **Negócios:** Analista de Negócios (CBO 142330), o código onde os portais costumam listar o Analista de BI.
- **Desenvolvimento:** Analista de Desenvolvimento de Sistemas (CBO 212405), que mistura programadores e analistas de dados.
- **RH:** famílias 1232, 1422 e 2524, as mesmas do Painel 1.

**Aba Mercado (CAGED)**
- KPIs: saldo em % das admissões de cada grupo no último ano completo.
- Gráfico de saldo em % por ano (só anos completos).
- Gráfico de média mensal de admissões.
- Gráfico de saldo anual absoluto.

**Aba Ocupações**
- Top ocupações de cada grupo em admissões.
- Tabela detalhada com CBO, ocupação, admissões, desligamentos e saldo.

**Aba Metodologia**
- Definição dos grupos, limitações e cuidados.

---

## 🔗 Fontes dos Dados

**Censo da Educação Superior — INEP**
- [Microdados e dicionários](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/censo-da-educacao-superior)
- Arquivos anuais `cursos_2023.csv`, `cursos_2024.csv` e `cursos_2025.csv` (não estão no repositório por causa do tamanho).

**Novo CAGED — via Base dos Dados**
- [Base dos Dados — CAGED](https://basedosdados.org/dataset/562b56a3-0b01-4735-a049-eeac5681f056?table=2245875f-d1ef-490d-be29-4f8fb2191335)
- O arquivo `dados/caged_bigquery.csv` no repositório é o resultado de uma consulta SQL no BigQuery, filtrada para os CBOs e famílias usados no projeto.

---

## 📁 Estrutura do Projeto

```
rh-vs-ti/
├── app_rh_vs_ti.py # Painel 1 (RH versus TI)
├── app_dados_bi_vs_rh.py # Painel 2 (Dados e BI versus RH)
├── etapas/
│ ├── 01_filtrar_cursos_e_caged.py # Filtra cursos por CINE e CAGED por família CBO
│ ├── 02_caged_completo.py # Limpa e prepara o arquivo do BigQuery
│ ├── 03_empilhar_cursos.py # Junta os 3 anos de cursos limpos
│ ├── 04_listar_ocupacoes_ti.py # Lista ocupações de TI no CAGED
│ ├── 05_relatorio_dados_vs_rh.py # Relatório comparativo (núcleo Dados vs RH)
│ ├── 06_relatorio_dados_bi.py # Relatório com códigos específicos de Dados/BI
│ └── 07_gerar_dados_bi_vs_rh.py # Gera o dataset do Painel 2
├── dados/
│ ├── caged_bigquery.csv # Extração do BigQuery (~10 MB)
│ ├── caged_com_nomes.csv # CAGED com nomes de ocupação (~8 MB)
│ └── dicionario_2023/24/25.xlsx # Dicionários do Censo INEP
├── saidas/ # CSVs e relatórios gerados pelas etapas
├── docs/
│ ├── comparativo_caged.docx # Comparativo de referência
│ └── screenshots/ # Prints dos dois painéis
└── .gitignore
```


Os CSVs grandes do Censo (`cursos_2023.csv`, `cursos_2024.csv` e `cursos_2025.csv`, ~850 MB no total) **não estão no repositório**. Baixe direto do INEP.

---

## 🚀 Como Executar

**Para ver os painéis:**

1. Clone o repositório.
2. Instale as dependências:
   
```
**pip install pandas numpy plotly streamlit**
```

3. Rode os scripts na ordem para gerar os CSVs de `saidas/`:
```
python etapas/01_filtrar_cursos_e_caged.py
python etapas/02_caged_completo.py
python etapas/03_empilhar_cursos.py
python etapas/04_listar_ocupacoes_ti.py
python etapas/05_relatorio_dados_vs_rh.py
python etapas/06_relatorio_dados_bi.py
python etapas/07_gerar_dados_bi_vs_rh.py
```

⚠️ A etapa `01` precisa dos CSVs do INEP em `dados/`. Se você não baixou, pule ela e use um `saidas/` já pronto.
4. Abra os painéis:

```
streamlit run app_rh_vs_ti.py
streamlit run app_dados_bi_vs_rh.py
```
---

## ⚠️ Limitações Metodológicas

- **Exposição não é demissão:** admissões e saldo indicam oportunidade, não facilidade de entrar na área.
- **CAGED cobre só contratos formais (CLT):** não inclui PJ, autônomos nem vagas abertas.
- **CAGED não separa nível:** júnior, pleno e sênior ficam no mesmo código.
- **CAGED não tem estado:** o filtro por estado vale só para os cursos.
- **2026 é parcial:** o CAGED do ano corrente tem só 4 meses. Por isso os gráficos de comparação usam a média mensal.
- **A CBO não tem código específico de BI:** o grupo "Negócios" (CBO 142330) mistura analistas comerciais, de estratégia e Product Owners. É aproximação, não o número exato de vagas de BI.
- **Cientista de Dados (211220) só existe a partir de 2023:** o ano pode estar incompleto.
- **Projeção usa só 3 pontos por área:** deve ser lida como direção, não como previsão.
- **O Censo 2025 vem com menos linhas** por ser mais agregado, mas os totais conferem.

---

## 👨‍💻 Autor

**Matheus Barbosa**
- Estudante de Banco de Dados, focado em Engenharia de Dados e BI.
- Este projeto faz parte do portfólio de dashboards executivos, explorando a combinação entre Python, Análise de Dados e Inteligência Artificial Generativa.
- GitHub: [@matheusbarbosadados](https://github.com/matheusbarbosadados)
