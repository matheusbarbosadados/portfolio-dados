# ---------------- IMPORTS ----------------
import json
import os

# ---------------- CONFIGURAÇÕES ----------------
PASTA_CODIGO = os.path.dirname(os.path.abspath(__file__))
ARQ_JSON = "dados_dashboard.json"
ARQ_HTML = "index.html"

# ---------------- TEMPLATE HTML ----------------
HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Comparativo de Carreiras - Dados 2023 a 2026</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
:root {
  --bg: #0a1628; --card: #132238; --border: #1e3a5f;
  --text: #e2e8f0; --muted: #94a3b8; --accent: #00E5FF;
  --verde: #10B981; --vermelho: #EF4444; --laranja: #F59E0B;
  --azul: #3B82F6; --rosa: #EC4899;
}
html[data-tema="claro"] {
  --bg: #f8fafc; --card: #ffffff; --border: #e2e8f0;
  --text: #0f172a; --muted: #1e293b; --accent: #0891b2;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: -apple-system, 'Segoe UI', Roboto, sans-serif;
  background: var(--bg); color: var(--text);
  transition: background 0.3s, color 0.3s;
  padding: 20px; line-height: 1.5;
}
.header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; flex-wrap: wrap; gap: 12px; }
.header h1 { font-size: 1.6em; margin-bottom: 4px; }
.header p { color: var(--muted); font-size: 0.9em; }
.btn-tema { background: var(--card); border: 1px solid var(--border); color: var(--text); padding: 8px 16px; border-radius: 6px; cursor: pointer; font-size: 0.9em; }
.btn-tema:hover { border-color: var(--accent); }
.aviso { background: rgba(245, 158, 11, 0.1); border-left: 3px solid var(--laranja); padding: 8px 12px; border-radius: 4px; margin-bottom: 20px; font-size: 0.85em; color: var(--muted); }
.filtros { display: flex; gap: 16px; margin-bottom: 20px; flex-wrap: wrap; align-items: flex-end; }
.filtros label { display: flex; flex-direction: column; gap: 4px; font-size: 0.85em; color: var(--muted); }
.filtros select { background: var(--card); border: 1px solid var(--border); color: var(--text); padding: 8px 12px; border-radius: 6px; font-size: 1em; min-width: 200px; cursor: pointer; }
.toggle-log { display: flex; align-items: center; gap: 8px; padding: 8px 0; font-size: 0.85em; color: var(--muted); cursor: pointer; }
.toggle-log input { cursor: pointer; }
.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-bottom: 24px; }
.card { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 16px; border-top: 3px solid; }
.card h3 { font-size: 0.9em; color: var(--muted); font-weight: 500; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.5px; }
.card .big { font-size: 2em; font-weight: 700; margin-bottom: 4px; }
.card .big-label { font-size: 0.8em; color: var(--muted); margin-bottom: 12px; }
.card .sub { font-size: 0.85em; color: var(--muted); display: flex; flex-direction: column; gap: 6px; }
.card .sub strong { color: var(--text); }
.card .saldo-pos { color: var(--verde); }
.card .saldo-neg { color: var(--vermelho); }
.grid { display: grid; grid-template-columns: repeat(6, 1fr); gap: 16px; margin-bottom: 24px; }
.chart-box { grid-column: span 2; min-width: 0; background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 16px; }
.chart-box.meio { grid-column: span 3; }
.chart-box h3 { font-size: 1em; margin-bottom: 4px; }
.chart-box p.desc { font-size: 0.8em; color: var(--muted); margin-bottom: 12px; }
.chart-wrap { position: relative; height: 280px; }
.qualitativa { grid-column: 1 / -1; width: 100%; background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 16px; margin-bottom: 24px; overflow-x: auto; }
.qualitativa h2 { font-size: 1.1em; margin-bottom: 12px; }
.qualitativa table { width: 100%; min-width: 760px; border-collapse: collapse; font-size: 0.85em; }
.qualitativa th { text-align: left; padding: 8px 6px; border-bottom: 2px solid var(--border); color: var(--muted); font-weight: 600; font-size: 0.9em; vertical-align: bottom; }
.qualitativa td { padding: 8px 6px; border-bottom: 1px solid var(--border); vertical-align: top; }
.qualitativa tr:last-child td { border-bottom: none; }
.tag { display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 0.75em; font-weight: 600; }
.tag.bom { background: rgba(16, 185, 129, 0.15); color: var(--verde); }
.tag.ruim { background: rgba(239, 68, 68, 0.15); color: var(--vermelho); }
.tag.medio { background: rgba(245, 158, 11, 0.15); color: var(--laranja); }
.tag.neutro { background: rgba(148, 163, 184, 0.15); color: var(--muted); }
footer { grid-column: 1 / -1; width: 100%; text-align: center; font-size: 0.95em; padding: 20px 0; border-top: 1px solid var(--border); margin-top: 20px; color: var(--text); }
footer .nota { max-width: 800px; margin: 8px auto 0; font-size: 0.85em; text-align: left; color: var(--text); }
footer a { color: var(--accent); }
@media (max-width: 900px) { .grid { grid-template-columns: 1fr; } .chart-box, .chart-box.meio { grid-column: span 1; } }
@media (max-width: 600px) { .header h1 { font-size: 1.2em; } }
</style>
</head>
<body>
<header class="header">
  <div>
    <h1>Comparativo de Carreiras</h1>
    <p>Base: Novo CAGED + RAIS (Base dos Dados) &middot; Dados até o mês 4 de 2026</p>
  </div>
  <button class="btn-tema" id="btn-tema">Tema claro</button>
</header>

<div class="aviso">
  <strong>Atenção:</strong> os dados de 2026 são parciais (janeiro a abril). Não compare diretamente com os anos completos.
</div>

<section class="filtros">
  <label>Local
    <select id="filtro-local">
      <option value="Brasil">Brasil</option>
      <option value="Estado do RJ">Estado do RJ</option>
      <option value="Município do Rio de Janeiro">Município do Rio de Janeiro</option>
    </select>
  </label>
  <label>Nível
    <select id="filtro-nivel">
      <option value="Todos">Todos os níveis</option>
      <option value="Auxiliar/Operacional">Auxiliar / Operacional (porta de entrada)</option>
      <option value="Analista/Técnico">Analista / Técnico</option>
    </select>
  </label>
  <label class="toggle-log">
    <input type="checkbox" id="log-adm">
    Escala logarítmica (útil para comparar áreas pequenas, como Compliance)
  </label>
</section>

<section class="kpis" id="kpis"></section>

<section class="grid">
  <div class="chart-box">
    <h3>Admissões por área</h3>
    <p class="desc">Quantas pessoas entraram no mercado formal em cada ano</p>
    <div class="chart-wrap"><canvas id="chart-adm"></canvas></div>
  </div>
  <div class="chart-box">
    <h3>Saldo (admissões menos desligamentos)</h3>
    <p class="desc">Positivo = mais vagas criadas que fechadas. A linha de 2026 é parcial</p>
    <div class="chart-wrap"><canvas id="chart-saldo"></canvas></div>
  </div>
  <div class="chart-box">
    <h3>Vínculos ativos em 31/12 (RAIS)</h3>
    <p class="desc">Estoque total de empregos formais no fim de cada ano. RAIS não tem 2026</p>
    <div class="chart-wrap"><canvas id="chart-vinc"></canvas></div>
  </div>
  <div class="chart-box meio">
    <h3>Salário mediano de admissão</h3>
    <p class="desc">Valor mediano pago a quem entrou no ano</p>
    <div class="chart-wrap"><canvas id="chart-sal"></canvas></div>
  </div>
  <div class="chart-box meio">
    <h3>Perfil de idade das admissões (2025)</h3>
    <p class="desc">Quantas pessoas admitidas em cada faixa etária</p>
    <div class="chart-wrap"><canvas id="chart-idade"></canvas></div>
  </div>
  <div class="chart-box meio">
    <h3>Distribuição por sexo (admissões 2025)</h3>
    <p class="desc">Barras em % de cada área. Abaixo do nome: admissões de homens (H) e mulheres (M)</p>
    <div class="chart-wrap"><canvas id="chart-sexo"></canvas></div>
  </div>
  <div class="chart-box meio">
    <h3>Auxiliar vs Analista (2025)</h3>
    <p class="desc">Admissões e desligamentos de cada nível, na área escolhida. Abaixo do nível: saldo</p>
    <select id="sel-area-nivel" style="background:var(--card);border:1px solid var(--border);color:var(--text);padding:6px 10px;border-radius:6px;margin-bottom:10px;cursor:pointer;">
      <option value="Financeiro">Financeiro</option>
      <option value="Qualidade">Qualidade</option>
      <option value="Recursos Humanos">Recursos Humanos</option>
      <option value="Compliance">Compliance</option>
    </select>
    <div class="chart-wrap" style="height:230px;"><canvas id="chart-nivel"></canvas></div>
  </div>

<section class="qualitativa">
  <h2>Análise qualitativa (critérios subjetivos)</h2>
  <table>
    <thead>
      <tr>
        <th>Área</th>
        <th>Back office</th>
        <th>Leitura técnica</th>
        <th>Cálculo mental</th>
        <th>Risco de IA</th>
        <th>Reaproveita dados/BI</th>
        <th>Ambiente</th>
        <th>Veredito</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Gestão Financeira</strong></td>
        <td><span class="tag bom">Alto</span></td>
        <td><span class="tag bom">Baixa</span></td>
        <td><span class="tag bom">Baixo</span></td>
        <td><span class="tag medio">Médio</span></td>
        <td><span class="tag bom">Alto</span></td>
        <td><span class="tag bom">Baixo risco</span></td>
        <td><span class="tag bom">Favorita</span></td>
      </tr>
      <tr>
        <td><strong>Gestão da Qualidade</strong></td>
        <td><span class="tag medio">Médio</span></td>
        <td><span class="tag ruim">Média/Alta</span></td>
        <td><span class="tag bom">Baixo</span></td>
        <td><span class="tag bom">Baixo</span></td>
        <td><span class="tag medio">Médio</span></td>
        <td><span class="tag medio">Médio</span></td>
        <td><span class="tag medio">Segunda opção</span></td>
      </tr>
      <tr>
        <td><strong>Compliance</strong></td>
        <td><span class="tag medio">Médio</span></td>
        <td><span class="tag ruim">Alta</span></td>
        <td><span class="tag medio">Médio</span></td>
        <td><span class="tag bom">Baixo</span></td>
        <td><span class="tag medio">Médio</span></td>
        <td><span class="tag medio">Médio/Alto</span></td>
        <td><span class="tag neutro">Terceira opção</span></td>
      </tr>
      <tr>
        <td><strong>RH</strong></td>
        <td><span class="tag ruim">Baixo</span></td>
        <td><span class="tag bom">Baixa</span></td>
        <td><span class="tag bom">Baixo</span></td>
        <td><span class="tag ruim">Médio/Alto</span></td>
        <td><span class="tag medio">Médio</span></td>
        <td><span class="tag ruim">Alto risco</span></td>
        <td><span class="tag neutro">Não priorizada</span></td>
      </tr>
    </tbody>
  </table>
</section>

<footer>
  Desenvolvido por Matheus Barbosa | Projeto No-Code com IA &middot; <a href="https://github.com/matheusbarbosadados" target="_blank">GitHub</a>
  <p class="nota"><strong>Nota metodológica:</strong> dados do Novo CAGED (admissões e desligamentos) e RAIS (estoque de vínculos), via Base dos Dados.<br>A agregação por CBO aproxima as áreas, não mede vagas abertas. <br>Compliance tem mercado muito menor que o Financeiro, por isso use a escala logarítmica para comparar.</br> As colunas de leitura, cálculo, risco de IA e ambiente são avaliações qualitativas baseadas na sua experiência, não em dados.</p>
</footer>

<script>
const DADOS = __DADOS_JSON__;
const SEXO = DADOS.sexo || [];

const AREAS = ["Financeiro", "Qualidade", "Recursos Humanos", "Compliance"];
const CORES = {
  "Financeiro": "#10B981",
  "Qualidade": "#3B82F6",
  "Recursos Humanos": "#EC4899",
  "Compliance": "#F59E0B"
};

let filtro = { local: "Brasil", nivel: "Todos", logAdm: false };
let graficos = {};

function getDado(area, ano, nivel) {
  const n = nivel || filtro.nivel;
  return DADOS.dados.find(d =>
    d.area === area && d.ano === ano &&
    d.local === filtro.local && d.nivel === n
  ) || {};
}

function getSexo(area, ano, sexo) {
  if (filtro.nivel === "Todos") {
    const soma = { adm: 0, saldo: 0 };
    ["Auxiliar/Operacional", "Analista/Técnico"].forEach(nivel => {
      const item = SEXO.find(d =>
        d.area === area && d.ano === ano && d.sexo === sexo &&
        d.local === filtro.local && d.nivel === nivel
      );
      if (item) {
        soma.adm += item.adm || 0;
        soma.saldo += item.saldo || 0;
      }
    });
    return soma;
  }
  return SEXO.find(d =>
    d.area === area && d.ano === ano && d.sexo === sexo &&
    d.local === filtro.local && d.nivel === filtro.nivel
  ) || {};
}

function fmt(v) {
  return (v == null) ? "—" : Math.round(v).toLocaleString("pt-BR");
}
function fmtR(v) {
  return (v == null) ? "—" : "R$ " + Math.round(v).toLocaleString("pt-BR");
}
function fmtS(v) {
  return (v == null) ? "s/d" : (v > 0 ? "+" : "") + fmt(v);
}
function corTema() {
  const escuro = (document.documentElement.getAttribute("data-tema") || "escuro") === "escuro";
  return {
    text: escuro ? "#e2e8f0" : "#0f172a",
    muted: escuro ? "#94a3b8" : "#1e293b",
    grid: escuro ? "rgba(148,163,184,0.1)" : "rgba(100,116,139,0.15)"
  };
}

function atualizarKPIs() {
  const kpis = document.getElementById("kpis");
  kpis.innerHTML = "";
  AREAS.forEach(area => {
    const d2025 = getDado(area, 2025);
    const d2026 = getDado(area, 2026);
    const saldo = d2025.saldo != null ? d2025.saldo : 0;
    const cls = saldo >= 0 ? "saldo-pos" : "saldo-neg";
    const card = document.createElement("div");
    card.className = "card";
    card.style.borderTopColor = CORES[area];
    card.innerHTML =
      '<h3>' + area + '</h3>' +
      '<div class="big ' + cls + '">' + fmt(saldo) + '</div>' +
      '<div class="big-label">Saldo: Admissões - Demissões (2025)</div>' +
      '<div class="sub">' +
        '<div>Vínculos em 31/12/2025: <strong>' + fmt(d2025.vinculos) + '</strong></div>' +
        '<div>Salário mediano: <strong>' + fmtR(d2025.salario_mediano) + '</strong></div>' +
        '<div>Idade mediana: <strong>' + (d2025.idade_mediana != null ? Math.round(d2025.idade_mediana) + ' anos' : '—') + '</strong></div>' +
        '<div>Saldo 2026 (parcial, jan-abr): <strong>' + fmt(d2026.saldo) + '</strong></div>' +
      '</div>';
    kpis.appendChild(card);
  });
}

function destruir(nome) {
  if (graficos[nome]) { graficos[nome].destroy(); graficos[nome] = null; }
}

function atualizarGraficos() {
  const c = corTema();
  const baseOpts = {
    responsive: true, maintainAspectRatio: false,
    plugins: { legend: { labels: { color: c.text } } },
    scales: {
      x: { ticks: { color: c.muted }, grid: { color: c.grid } },
      y: { ticks: { color: c.muted }, grid: { color: c.grid } }
    }
  };

  destruir("adm");
  const yAdm = { ticks: { color: c.muted }, grid: { color: c.grid } };
  if (filtro.logAdm) { yAdm.type = "logarithmic"; yAdm.beginAtZero = false; }
  graficos.adm = new Chart(document.getElementById("chart-adm"), {
    type: "bar",
    data: {
      labels: AREAS,
      datasets: [2023, 2024, 2025].map((ano, i) => ({
        label: String(ano),
        data: AREAS.map(a => Math.max(getDado(a, ano).adm || 0, filtro.logAdm ? 1 : 0)),
        backgroundColor: ["#94a3b8", "#64748b", "#00E5FF"][i]
      }))
    },
    options: Object.assign({}, baseOpts, {
      scales: { x: baseOpts.scales.x, y: yAdm }
    })
  });

  destruir("saldo");
  graficos.saldo = new Chart(document.getElementById("chart-saldo"), {
    type: "line",
    data: {
      labels: ["2023", "2024", "2025", "2026 (parcial)"],
      datasets: AREAS.map(area => ({
        label: area,
        data: [2023, 2024, 2025, 2026].map(a => {
          const v = getDado(area, a).saldo;
          return v != null ? v : null;
        }),
        borderColor: CORES[area],
        backgroundColor: CORES[area] + "22",
        tension: 0.25,
        segment: { borderDash: ctx => (ctx.p0DataIndex === 2 && ctx.p1DataIndex === 3) ? [6, 6] : undefined }
      }))
    },
    options: baseOpts
  });

  destruir("vinc");
  const yVinc = { ticks: { color: c.muted }, grid: { color: c.grid } };
  if (filtro.logAdm) { yVinc.type = "logarithmic"; yVinc.beginAtZero = false; }
  graficos.vinc = new Chart(document.getElementById("chart-vinc"), {
    type: "line",
    data: {
      labels: ["2023", "2024", "2025"],
      datasets: AREAS.map(area => ({
        label: area,
        data: [2023, 2024, 2025].map(a => {
          const v = getDado(area, a).vinculos;
          if (v == null) return null;
          return filtro.logAdm ? Math.max(v, 1) : v;
        }),
        borderColor: CORES[area],
        backgroundColor: CORES[area] + "22",
        tension: 0.25,
        fill: false,
        pointRadius: 5,
        pointHoverRadius: 7
      }))
    },
    options: Object.assign({}, baseOpts, {
      scales: { x: baseOpts.scales.x, y: yVinc }
    })
  });

  destruir("sal");
  graficos.sal = new Chart(document.getElementById("chart-sal"), {
    type: "bar",
    data: {
      labels: AREAS,
      datasets: [2023, 2024, 2025].map((ano, i) => ({
        label: String(ano),
        data: AREAS.map(a => getDado(a, ano).salario_mediano || 0),
        backgroundColor: ["#94a3b8", "#64748b", "#00E5FF"][i]
      }))
    },
    options: Object.assign({}, baseOpts, {
      scales: {
        x: { ticks: { color: c.muted }, grid: { color: c.grid } },
        y: { ticks: { color: c.muted, callback: v => "R$ " + v.toLocaleString("pt-BR") }, grid: { color: c.grid } }
      }
    })
  });

  destruir("idade");
  const faixas = [
    { key: "ate_24", label: "Até 24", cor: "#3B82F6" },
    { key: "25_29", label: "25 a 29", cor: "#10B981" },
    { key: "30_39", label: "30 a 39", cor: "#F59E0B" },
    { key: "40_mais", label: "40+", cor: "#B388FF" }
  ];
  graficos.idade = new Chart(document.getElementById("chart-idade"), {
    type: "bar",
    data: {
      labels: AREAS,
      datasets: faixas.map(f => ({
        label: f.label,
        data: AREAS.map(a => (getDado(a, 2025).faixas || {})[f.key] || 0),
        backgroundColor: f.cor
      }))
    },
    options: Object.assign({}, baseOpts, {
      scales: {
        x: { stacked: true, ticks: { color: c.muted }, grid: { color: c.grid } },
        y: { stacked: true, ticks: { color: c.muted }, grid: { color: c.grid } }
      }
    })
  });

  destruir("nivel");
  const areaNivel = document.getElementById("sel-area-nivel").value;
  const niveisGraf = ["Auxiliar/Operacional", "Analista/Técnico"];
  const dNivel = niveisGraf.map(n => getDado(areaNivel, 2025, n));
  const rotuloValor = {
    id: "rotuloValor",
    afterDatasetsDraw(chart) {
      const ctx = chart.ctx;
      ctx.save();
      ctx.font = "bold 12px sans-serif";
      ctx.fillStyle = c.text;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      chart.data.datasets.forEach((ds, i) => {
        chart.getDatasetMeta(i).data.forEach((barra, j) => {
          const v = ds.data[j];
          if (v == null) return;
          ctx.fillText(fmt(v), barra.x + 6, barra.y);
        });
      });
      ctx.restore();
    }
  };
  graficos.nivel = new Chart(document.getElementById("chart-nivel"), {
    type: "bar",
    plugins: [rotuloValor],
    data: {
      labels: niveisGraf.map((n, i) => [
        n,
        dNivel[i].adm == null ? "sem dados" : "Saldo " + fmtS(dNivel[i].saldo)
      ]),
      datasets: [
        {
          label: "Admissões",
          data: dNivel.map(d => d.adm != null ? d.adm : null),
          backgroundColor: "#10B981"
        },
        {
          label: "Desligamentos",
          data: dNivel.map(d => d.des != null ? d.des : null),
          backgroundColor: "#EF4444"
        }
      ]
    },
    options: Object.assign({}, baseOpts, {
      indexAxis: "y",
      layout: { padding: { right: 56 } },
      scales: {
        x: { beginAtZero: true, ticks: { color: c.muted, callback: v => fmt(v) }, grid: { color: c.grid } },
        y: { ticks: { color: c.muted }, grid: { color: c.grid } }
      },
      plugins: {
        legend: { labels: { color: c.text } },
        tooltip: {
          callbacks: {
            label: ctx => ctx.dataset.label + ": " + fmt(ctx.parsed.x),
            afterBody: items => "Saldo: " + fmtS(dNivel[items[0].dataIndex].saldo)
          }
        }
      }
    })
  });

  destruir("sexo");
  const absSexo = (a, s) => getSexo(a, 2025, s).adm || 0;
  const pctSexo = (a, s) => {
    const t = absSexo(a, "Homem") + absSexo(a, "Mulher");
    return t ? 100 * absSexo(a, s) / t : 0;
  };
    const rotuloPct = {
    id: "rotuloPct",
    afterDatasetsDraw(chart) {
      const ctx = chart.ctx;
      ctx.save();
      ctx.font = "bold 12px sans-serif";
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      chart.data.datasets.forEach((ds, i) => {
        chart.getDatasetMeta(i).data.forEach((barra, j) => {
          const v = ds.data[j];
          if (!v || Math.abs(barra.base - barra.y) < 16) return;
          ctx.fillText(v.toFixed(1).replace(".", ",") + "%", barra.x, (barra.y + barra.base) / 2);
        });
      });
      ctx.restore();
    }
  };
  graficos.sexo = new Chart(document.getElementById("chart-sexo"), {
    type: "bar",
    plugins: [rotuloPct],
    data: {
      labels: AREAS.map(a => [
        a,
        "H " + fmt(absSexo(a, "Homem")),
        "M " + fmt(absSexo(a, "Mulher"))
      ]),
      datasets: [
        {
          label: "Homem",
          data: AREAS.map(a => pctSexo(a, "Homem")),
          backgroundColor: "#3B82F6"
        },
        {
          label: "Mulher",
          data: AREAS.map(a => pctSexo(a, "Mulher")),
          backgroundColor: "#EC4899"
        }
      ]
    },
    options: Object.assign({}, baseOpts, {
      scales: {
        x: { stacked: true, ticks: { color: c.muted }, grid: { color: c.grid } },
        y: {
          stacked: true, min: 0, max: 100,
          ticks: { color: c.muted, callback: v => v + "%" },
          grid: { color: c.grid }
        }
      },
      plugins: {
        legend: { labels: { color: c.text } },
        tooltip: {
          callbacks: {
            label: ctx => {
              const area = AREAS[ctx.dataIndex];
              return ctx.dataset.label + ": " +
                ctx.parsed.y.toFixed(1).replace(".", ",") + "% (" +
                fmt(absSexo(area, ctx.dataset.label)) + " admissões)";
            }
          }
        }
      }
    })
  });
}

function atualizar() {
  atualizarKPIs();
  atualizarGraficos();
}

function alternarTema() {
  const atual = document.documentElement.getAttribute("data-tema") || "escuro";
  const novo = atual === "escuro" ? "claro" : "escuro";
  document.documentElement.setAttribute("data-tema", novo);
  document.getElementById("btn-tema").textContent = novo === "escuro" ? "Tema claro" : "Tema escuro";
  atualizarGraficos();
}

document.getElementById("btn-tema").addEventListener("click", alternarTema);
document.getElementById("filtro-local").addEventListener("change", e => { filtro.local = e.target.value; atualizar(); });
document.getElementById("filtro-nivel").addEventListener("change", e => { filtro.nivel = e.target.value; atualizar(); });
document.getElementById("log-adm").addEventListener("change", e => { filtro.logAdm = e.target.checked; atualizarGraficos(); });

document.getElementById("sel-area-nivel").addEventListener("change", atualizarGraficos);
document.documentElement.setAttribute("data-tema", "escuro");
atualizar();
</script>
</body>
</html>'''

# ---------------- FLUXO PRINCIPAL ----------------
def main():
    print("=" * 60)
    print("GERAR HTML - DASHBOARD COMPARATIVO DE CARREIRAS")
    print("=" * 60)

    caminho_json = os.path.join(PASTA_CODIGO, ARQ_JSON)
    if not os.path.exists(caminho_json):
        print(f"ERRO: {ARQ_JSON} não encontrado. Rode primeiro o preparar_dados.py.")
        return

    with open(caminho_json, "r", encoding="utf-8") as f:
        dados = json.load(f)

    if not dados.get("sexo"):
        print("AVISO: o JSON não tem dados de sexo. Rode o preparar_dados.py de novo.")

    json_str = json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__DADOS_JSON__", json_str)

    caminho_html = os.path.join(PASTA_CODIGO, ARQ_HTML)
    with open(caminho_html, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\nArquivo gerado: {ARQ_HTML}")
    print(f"Tamanho: {os.path.getsize(caminho_html):,} bytes")
    print("\nAbra o index.html no navegador para ver o dashboard.")


if __name__ == "__main__":
    main()