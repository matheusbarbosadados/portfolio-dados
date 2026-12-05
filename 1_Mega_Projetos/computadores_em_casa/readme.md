## 💻 Computadores em Casa no Brasil (2020-2025) — Projeto No-Code com IA

![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)
![Claude](https://img.shields.io/badge/Claude-D97757?style=for-the-badge&logo=anthropic&logoColor=white)

Este projeto responde a uma pergunta simples: **o percentual de domicílios brasileiros com computador diminuiu nos últimos anos?** Os dados são da pesquisa TIC Domicílios (Cetic.br/NIC.br) de 2020 a 2025, e o resultado é um dashboard interativo em HTML, CSS e JavaScript puro, gerado com apoio de Inteligência Artificial (método No-Code).

---

## 📸 Visual do Painel

O dashboard é 100% interativo. Clique na imagem abaixo para abrir o painel no navegador.

[![Visual do Painel](./Dashboard.png)](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/computadores_em_casa/index.html)

- **Versão interativa no navegador (via GitHub Pages):** [Abrir Painel Interativo](https://matheusbarbosadados.github.io/portfolio-dados/1_Mega_Projetos/computadores_em_casa/index.html)
- **Código do arquivo no repositório:** [Ver index.html](https://github.com/matheusbarbosadados/portfolio-dados/blob/main/1_Mega_Projetos/computadores_em_casa/index.html)

---

## 🎯 A Proposta: Como este projeto foi feito?

1. **Coleta dos dados:** download das tabelas oficiais do Cetic.br (2020 a 2025), nas versões de proporção e margem de erro.
2. **Extração:** um pequeno script de apoio (`extrair.py`) copiou, de cada planilha, apenas as abas relevantes (A1 e A2) para um único arquivo de texto (`dados_computadores.txt`), que está neste repositório para consulta.
3. **Validação:** conferência dos números entre as tabelas (por exemplo, proporção × total de domicílios) e leitura das notas de rodapé do Cetic.br, que mostraram que "computador" inclui tablet.
4. **Geração do dashboard:** a IA propôs as visualizações e escreveu o código HTML/CSS/JS. Eu avaliei cada gráfico, pedi ajustes e **removi um gráfico** (variação entre dois anos) que podia levar a conclusões enganosas por causa das margens de erro.
5. **Resultado:** um único arquivo (`index.html`) com Chart.js, responsivo, com tema escuro e claro, que funciona sem instalar nada.

> 🤝 **Desenvolvimento com IA:** este projeto foi construído em parceria com IA generativa. O **Claude** ajudou na estrutura dos painéis, no código do dashboard e na redação dos textos. A escolha das fontes, a coleta das tabelas, as decisões sobre o que mostrar (e o que não mostrar) e a análise final foram feitas por mim.

---

## 🔗 Fonte dos Dados

Os dados são públicos e oficiais, da pesquisa **TIC Domicílios**, realizada pelo **Cetic.br/NIC.br (CGI.br)**.

* **Edições utilizadas:** 2020 a 2025.
* **Site oficial das tabelas:** https://cetic.br/pt/arquivos/domicilios/2023/domicilios/#tabelas (para outro ano, basta trocar 2023 pelo ano desejado, de 2020 a 2025).
* **Dados extraídos:** o arquivo `dados_computadores.txt` deste repositório reúne as abas usadas (percentual e margem de erro), para quem quiser conferir os números do painel.

---

## 🧩 O que o Painel Mostra

* **5 KPIs:** percentual de domicílios com computador em 2020 e em 2025, variação 2020→2025, variação 2021→2025 (sem o ano atípico de 2020) e a região com maior queda.
* **Gráfico 1 (Brasil):** evolução do total do país, com a faixa de margem de erro.
* **Gráfico 2 (Tipo de computador):** computador de mesa, notebook e tablet, com opção de ver entre os domicílios com computador ou como estimativa sobre todos os domicílios.
* **Gráfico 3 (Território):** evolução por região ou por área (urbana x rural).
* **Gráfico 4 (Perfil socioeconômico):** evolução por faixa de renda familiar ou por classe social.
* **Interatividade:** tooltips com a margem de erro, listas suspensas e botão de tema claro/escuro.

---

## 🚀 Como Executar

1. Faça o download ou clone este repositório.
2. Navegue até a pasta do projeto.
3. Dê **dois cliques** no arquivo `index.html`.
4. O dashboard abrirá no seu navegador padrão, sem necessidade de instalar servidores, Python ou bibliotecas.

---

## ⚠️ Limitações Metodológicas

* **O que é medido:** a pesquisa mede quantos domicílios **declaram ter** computador de mesa, notebook ou tablet. Ela **não mede o uso** nem a utilidade do equipamento.
* **Definição de "computador":** inclui o tablet (nota de rodapé do Cetic.br). Uma queda no total não significa que as pessoas deixaram de usar computadores.
* **Edição de 2020:** foi a "Edição COVID-19, metodologia adaptada". Por isso o painel mostra também a variação 2021→2025, que não depende desse ano.
* **Domicílios diferentes a cada ano:** a pesquisa não acompanha as mesmas famílias. Trata-se de uma estimativa por amostra, e cada número vem com uma margem de erro.
* **Grupos pequenos:** categorias como "mais de 10 salários mínimos" e "sem renda" têm margem de erro grande (até cerca de ±10 pontos percentuais), e suas oscilações devem ser lidas com cautela.
* **Diferenças dentro da margem de erro:** por exemplo, a variação do total do Brasil entre 2024 e 2025 fica dentro da margem de erro e não permite afirmar que a queda continuou.
* **Categorias omitidas:** "não sabe" e "não respondeu" de renda não aparecem nos gráficos.

---

## 👨‍💻 Autor

**Matheus Barbosa**
* Estudante de Banco de Dados focado em Engenharia de Dados e BI.
* Este projeto faz parte do portfólio de dashboards executivos, explorando a fronteira entre Análise de Dados e Inteligência Artificial Generativa.
