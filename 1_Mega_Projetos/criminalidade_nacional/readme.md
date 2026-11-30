## 🔎 Painel da Criminalidade Nacional por Estado (2015 a 2025)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)

Projeto de Análise de Dados e visualização interativa da criminalidade por estado (UF) do Brasil, desenvolvido a partir de 10 edições do Anuário Brasileiro de Segurança Pública, do Fórum Brasileiro de Segurança Pública (FBSP).

---

## 📸 Visual do Painel

[![Painel da Criminalidade Nacional](./Dashboard.png)](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/criminalidade_nacional/dashboard/index.html)

## Visual do Painel (Interativo) - HTML/CSS/JS

- **Versão interativa no navegador (via GitHub Pages):** [Abrir Painel Interativo](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/criminalidade_nacional/dashboard/index.html)
- **Código do arquivo no repositório:** [Ver index.html](https://github.com/matheusbarbosadados/portfolio-dados/blob/main/1_Mega_Projetos/criminalidade_nacional/dashboard/index.html)

---

## 🔗 Fonte dos Dados

Os dados são públicos e foram obtidos no portal de publicações do Fórum Brasileiro de Segurança Pública (FBSP):

- **Portal:** [Publicações do FBSP](https://publicacoes.forumseguranca.org.br/collections/96b66173-f38f-4f87-a724-17fa6d61ae33/search)
- **Base utilizada:** as 10 planilhas do Anuário Brasileiro de Segurança Pública, das edições 2015-2016 a 2024-2025, guardadas na pasta `anuarios`.

---

## 🧩 O que o Painel Mostra

- Indicadores de criminalidade por estado (UF), com mapa interativo do Brasil.
- Taxas por 100 mil habitantes, por 100 mil mulheres (feminicídio) e por 100 mil veículos (indicadores de veículos).
- Coluna de alerta para valores que merecem atenção na leitura.
- Rodapé "Metodologia e limitações", com os cuidados para interpretar os números.

---

## ✅ Validação dos Dados

- Os valores absolutos foram conferidos com fontes oficiais e com outra ferramenta de IA.
- Scripts de conferência: `conferir_roubo_total.py` e `conferir_denominadores.py`.
- Relatórios de conferência e consolidação na pasta `relatorios`.

---

## 📂 Estrutura do Repositório

```text
1_Mega_Projetos/criminalidade_nacional/
├── anuarios/                  # 10 planilhas do Anuário (FBSP), 2015-2016 a 2024-2025
├── dados_tratados/            # CSV longo com os dados consolidados
├── relatorios/                # Relatórios de conferência e consolidação
├── dashboard/                 # Código-fonte (modelo.html, estilo.css, app.js), CSV, mapa e index.html
├── juntar_anuarios.py         # Lê os 10 anuários e gera o CSV longo
├── consolidar.py              # Padroniza e compara as edições
├── gerar_final.py             # Gera o CSV do dashboard com taxa por 100 mil e alerta
├── baixar_mapa.py             # Baixa o mapa dos estados (IBGE)
├── montar_dashboard.py        # Junta modelo, estilo, script, dados e mapa em um HTML único
├── conferir_roubo_total.py    # Conferência do total de roubos
├── conferir_denominadores.py  # Conferência dos denominadores das taxas
├── Dashboard.png              # Imagem do painel
└── README.md                  # Documentação do projeto
```

---

## 🤖 Transparência e Uso de IA Generativa

Este projeto utilizou IA generativa como apoio:

**Scripts em Python:** o Claude apoiou a escrita dos scripts de leitura, consolidação, cálculo das taxas e montagem do painel.

**Painel Interativo em HTML/CSS/JS:** o Claude também apoiou a montagem do dashboard com mapa e filtros.

**Conferência dos dados:** os valores foram comparados com fontes oficiais e com outra IA, e a decisão final sobre os dados foi minha.
