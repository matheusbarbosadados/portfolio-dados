
## 🔎 Rendimento Individual no Brasil — PNAD Contínua 2025

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)

Projeto de Análise de Dados e visualização interativa da distribuição de rendimento individual no Brasil em 2025, com base nos microdados da PNAD Contínua (IBGE). O painel permite filtrar por visão de rendimento e por faixa mínima, e comparar estados em gráfico de linhas e mapa coroplético.
### Autor: Matheus Barbosa de Aquino
---

## 📸 Visual do Painel

![Painel de Rendimento Individual](./_Dashboard.png)

---

## 🔗 Fonte dos Dados

Os dados são públicos e oficiais, obtidos diretamente no FTP do IBGE.

* **Portal:** [IBGE — PNAD Contínua, Microdados Anual, Visita 1](https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Dados/)
* **Documentação:** [Dicionário e instruções de leitura](https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Documentacao_Geral/)

> O arquivo de microdados (`PNADC_2025_visita1.txt`, ~1,4 GB) **não está neste repositório** por exceder o limite do GitHub. Para reproduzir o projeto, baixe-o diretamente no link acima e rode os scripts `01`, `02` e `03` na ordem.

---

## 🧩 O que o Painel Mostra

* Métricas de pessoas estimadas e linhas na amostra, conforme visão e faixa escolhidas
* Distribuição de pessoas por faixa mínima de renda (R$ 1.600 a R$ 100.000)
* Comparação entre estados em gráfico de linhas
* Ranking Top 10 estados com mais pessoas recebendo acima da faixa
* Mapa coroplético do Brasil com gradiente azul tecnológico, escala cortada em R$ 7 milhões
* Consulta por estado, com tabela de faixas ao lado do mapa
* Filtros de visão de rendimento (trabalho / aposentadoria / ambos) e faixa mínima
* Tema claro ou escuro, escolhido pelo menu do Streamlit (canto superior direito)

> 🤝 **Desenvolvimento com IA:** este projeto foi construído em parceria com IA generativa. O **DeepSeek** me auxilou na estrutura dos painéis, na tradução das ocupações e na redação dos textos. A escolha das fontes, a conferência dos números nos documentos originais, as correções e a análise final foram feitas por mim.

---

## 📂 Estrutura do Repositório

```text
.
├── 01_explorar_pnadc.py             # Exploração inicial: anos, UFs, estatísticas e nulos
├── 01_resumo_exploratorio.txt        # Saída da exploração (diagnóstico da base)
├── 02_calcular_rendimento.py         # Tratamento, cálculo das visões e contagem por faixa
├── 02_rendimento_por_faixa.csv       # Resultado: pessoas por faixa em cada visão
├── 03_rendimento_por_uf.py           # Contagem por UF e trimestre
├── 03_rendimento_por_uf_trimestre.csv# Resultado: pessoas por UF, trimestre e faixa
├── app.py                            # Painel em Streamlit
├── brasil_estados.geojson            # Malha dos estados (baixada na 1ª execução)
├── rodar_app.bat                     # Atalho para abrir o painel no Windows
├── Dashboard.png                     # Print do painel
└── README.md                         # Documentação do projeto
```
---

## ▶️ Como Executar

1. Instale as bibliotecas:

```text
python -m pip install streamlit plotly pandas numpy
```

2. Baixe o arquivo `PNADC_2025_visita1.txt` no FTP do IBGE e coloque na pasta do projeto
3. Rode os scripts na ordem, para gerar os CSVs processados:

```text
python 01_explorar_pnadc.py
python 02_calcular_rendimento.py
python 03_rendimento_por_uf.py
```

4. Rode o painel:

```text
python -m streamlit run app.py
```

5. Ou, no Windows, dê duplo clique em `rodar_app.bat`

O painel abre no navegador. Para trocar o tema, use o menu no canto superior direito, em **Settings > Theme**.

---

## ⚠️ Limitações

* A PNAD Contínua 2025 **não separa aposentadoria de pensão** — ambas estão na mesma variável (`V5004A2`). O projeto trata as duas juntas na visão "Ambos", e essa limitação está documentada no painel.
* Os valores são estimativas populacionais obtidas pela aplicação do **peso amostral V1032** (peso com calibração). Não são contagens diretas de linhas.
* **Não foram incluídos** Bolsa Família (`V5002A2`), BPC (`V5001A2`) e outros programas assistenciais (`V5003A2`), conforme o escopo definido para o projeto.
* O período analisado é **apenas 2025**. A série histórica 2014–2024 exigiria baixar e tratar os microdados de cada ano separadamente (~14 GB), o que está fora do escopo desta versão.
* Os dados refletem o que é declarado na pesquisa. Há subnotificação e diferenças de rendimento entre áreas urbanas e rurais que não são capturadas no painel.
* O mapa usa escala de cor cortada em **R$ 7 milhões** para melhorar o gradiente visual entre os estados (São Paulo domina a escala absoluta).

---

## 🚀 Possíveis Melhorias

* Ampliar a série para 2014–2024, tratando as quebras metodológicas entre anos
* Adicionar recorte por sexo, cor/raça e faixa etária
* Cruzar rendimento com escolaridade e ocupação
* Adicionar comparativo com o IPCA para trazer valores para reais de 2025
* Incluir uma visão por município (hoje só há UF)

---
