import json
from pathlib import Path

# ---------------- CONFIGURAÇÕES ----------------
PASTA = Path(__file__).resolve().parent
ARQUIVO_JSON = PASTA / "dados_ia.json"
ARQUIVO_HTML = PASTA / "index.html"


def ler_dados():
    """Lê o JSON com os dados da OIT e das pesquisas extras."""
    if not ARQUIVO_JSON.exists():
        raise SystemExit(f"Arquivo não encontrado: {ARQUIVO_JSON}. Rode o 01_etl_ia.py antes.")
    with open(ARQUIVO_JSON, "r", encoding="utf-8") as f:
        return json.load(f)


def montar_html(dados):
    """Monta o HTML completo com os dados embutidos e Chart.js."""
    dados_js = json.dumps(dados, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="pt-BR" class="light">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Impacto da IA no Mercado de Trabalho</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    // O tema passa a seguir o botão da página, e não o tema do Windows
    tailwind.config = {{ darkMode: 'class' }};
  </script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.0.0"></script>
  <style>
    :root {{
      --bg: #f8fafc;
      --card: #ffffff;
      --text: #0f172a;
      --text-muted: #64748b;
      --border: #e2e8f0;
    }}
    .dark {{
      --bg: #0f172a;
      --card: #1e293b;
      --text: #f8fafc;
      --text-muted: #94a3b8;
      --border: #334155;
    }}
    body {{ background-color: var(--bg); color: var(--text); transition: background-color 0.3s, color 0.3s; font-family: 'Segoe UI', system-ui, sans-serif; }}
    .card-bg {{ background-color: var(--card); border: 1px solid var(--border); transition: background-color 0.3s; }}
    .text-muted {{ color: var(--text-muted); }}
    .lista-bg {{ background-color: var(--bg); color: var(--text); border: 1px solid var(--border); }}
    .custom-scrollbar::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    .custom-scrollbar::-webkit-scrollbar-thumb {{ background: var(--text-muted); border-radius: 3px; }}
  </style>
</head>
<body class="p-4 md:p-6 min-h-screen custom-scrollbar">

  <header class="flex flex-col lg:flex-row lg:items-center justify-between pb-6 border-b border-slate-200 dark:border-slate-800 gap-4 mb-6">
    <div>
      <div class="flex items-center gap-2">
        <span class="inline-block w-3 h-3 rounded-full bg-cyan-500 animate-pulse"></span>
        <h1 class="text-xl md:text-2xl font-bold tracking-wide">IMPACTO DA IA NO MERCADO DE TRABALHO</h1>
      </div>
      <p class="text-xs md:text-sm text-muted mt-1">Profissões expostas e o comportamento dos jovens brasileiros</p>
    </div>
    <div class="flex items-center gap-4">
      <p class="text-xs text-muted hidden md:block">OIT, FGV, OCDE, Cetic.br, Mobile Time</p>
      <button id="themeToggle" class="card-bg px-4 py-2 rounded-lg text-sm font-semibold hover:opacity-80 transition">
        Alternar Tema
      </button>
    </div>
  </header>

  <section class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
    <div class="card-bg p-4 rounded-xl border-l-4 border-red-500">
      <span class="text-xs font-semibold text-muted uppercase tracking-wider">Profissão Mais Exposta</span>
      <div class="text-lg md:text-xl font-bold text-red-500 mt-1">Digitadores de Dados</div>
      <span class="text-[10px] text-muted">Score 0,70 (escala 0-1)</span>
    </div>
    <div class="card-bg p-4 rounded-xl border-l-4 border-emerald-500">
      <span class="text-xs font-semibold text-muted uppercase tracking-wider">Profissão Menos Exposta</span>
      <div class="text-lg md:text-xl font-bold text-emerald-500 mt-1">Pedreiros</div>
      <span class="text-[10px] text-muted">Score 0,09 (escala 0-1)</span>
    </div>
    <div class="card-bg p-4 rounded-xl border-l-4 border-yellow-500">
      <span class="text-xs font-semibold text-muted uppercase tracking-wider">A IA está demitindo?</span>
      <div class="text-lg md:text-xl font-bold text-yellow-500 mt-1">Cerca de 1%</div>
      <span class="text-[10px] text-muted">das empresas que usam IA reduziram o quadro tendo a IA como motivo principal (OCDE)</span>
    </div>
  </section>

  <section class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
    <div class="card-bg p-4 rounded-xl">
      <h2 class="text-base font-bold mb-1">Profissões Mais Expostas à IA</h2>
      <p class="text-xs text-muted mb-1">Escala de 0 a 1: quanto maior, maior a exposição das tarefas à automação.</p>
      <p class="text-xs text-slate-500 mb-4">Fonte: OIT (2025).</p>
      <div class="h-[500px]">
        <canvas id="chartTop"></canvas>
      </div>
    </div>
    <div class="card-bg p-4 rounded-xl">
      <h2 class="text-base font-bold mb-1">Profissões Menos Expostas à IA</h2>
      <p class="text-xs text-muted mb-1">Escala de 0 a 1: quanto menor, menor a exposição das tarefas à automação.</p>
      <p class="text-xs text-slate-500 mb-4">Fonte: OIT (2025).</p>
      <div class="h-[500px]">
        <canvas id="chartBottom"></canvas>
      </div>
    </div>
  </section>

  <section class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
    <div class="card-bg p-4 rounded-xl flex flex-col">
      <h2 class="text-base font-bold mb-1">Distribuição por Nível de Exposição</h2>
      <p class="text-xs text-muted mb-1">Clique nas barras para ver as profissões.</p>
      <p class="text-xs text-slate-500 mb-4">Fonte: OIT (2025).</p>
      <div class="h-64">
        <canvas id="chartDistribuicao"></canvas>
      </div>
      <div id="listaProfissoes" class="lista-bg mt-4 p-3 rounded-lg text-sm max-h-64 overflow-y-auto custom-scrollbar hidden">
        <!-- Lista preenchida via JS -->
      </div>
    </div>

    <div class="card-bg p-4 rounded-xl flex flex-col">
      <h2 class="text-base font-bold mb-1">O Impacto Real no Emprego</h2>
      <p class="text-xs text-slate-500 mb-4">Fontes: OCDE (2026), FGV (2026), Challenger Gray (2026).</p>

      <div class="bg-emerald-50 dark:bg-emerald-900/20 p-4 rounded-lg mb-3 flex items-center gap-4 w-full max-w-sm mx-auto">
        <div class="text-4xl font-bold text-emerald-600 dark:text-emerald-400">39%</div>
        <div class="text-sm text-muted">das empresas que usam IA <strong>aumentaram</strong> o quadro (não necessariamente por causa da IA)</div>
      </div>

      <div class="bg-red-50 dark:bg-red-900/20 p-4 rounded-lg mb-3 flex items-center gap-4 w-full max-w-sm mx-auto">
        <div class="text-4xl font-bold text-red-600 dark:text-red-400">11%</div>
        <div class="text-sm text-muted">das empresas que usam IA <strong>reduziram</strong> o quadro. Só 9% delas apontam a IA como causa principal (cerca de 1% do total)</div>
      </div>

      <div class="mt-8 w-full bg-yellow-50 dark:bg-yellow-900/20 p-4 rounded-lg text-sm text-left  text-black dark:text-white border border-yellow-200 dark:border-yellow-800 space-y-2"> </p>
        <p><strong>Alerta FGV (2026):</strong>
        <p> No Brasil, jovens de 18 a 29 anos em ocupações mais expostas à IA tiveram queda relativa na chance de estar ocupado e na renda.</p>
        <p>Entre 30 e 59 anos, o efeito é próximo de zero.</p>
        <p>Nos EUA, a Challenger registrou 193.226 cortes anunciados citando IA como motivo desde 2023.</p>
      </div>
  </section>

  <section class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
    <div class="card-bg p-4 rounded-xl">
      <h2 class="text-base font-bold mb-1">Ferramentas de IA por Faixa Etária</h2>
      <p class="text-xs text-slate-500 mb-4">Fonte: Cetic.br - Painel TIC 2025.</p>
      <div class="h-80">
        <canvas id="chartFerramentas"></canvas>
      </div>
    </div>
    <div class="card-bg p-4 rounded-xl">
      <h2 class="text-base font-bold mb-1">Evolução do Uso do ChatGPT</h2>
      <p class="text-xs text-slate-500 mb-4">Fonte: Mobile Time/Opinion Box (2024-2025).</p>
      <div class="h-80">
        <canvas id="chartEvolucao"></canvas>
      </div>
    </div>
  </section>

  <footer class="mt-8 text-center text-muted text-xs max-w-4xl mx-auto leading-relaxed border-t border-slate-200 dark:border-slate-800 pt-6">
    <p><strong>Nota metodológica:</strong> O índice da OIT (2025) mede o potencial de automação de tarefas, não a substituição integral da profissão. A OCDE (2026) ouviu 8 mil empresas e 22 mil trabalhadores em 13 países da OCDE, sem o Brasil. O número da Challenger conta cortes anunciados por empresas dos EUA que citam a IA como motivo. Não são demissões confirmadas e não incluem vagas que deixaram de ser abertas. O estudo da FGV mostra associação, não prova causa, e o autor afirma que não há colapso generalizado do emprego. Os dados de uso de ferramentas variam conforme o recorte de cada pesquisa (Cetic.br e Mobile Time).</p>
    <p class="mt-3">Desenvolvido por Matheus Barbosa | Projeto Python + IA |
      <a href="https://github.com/matheusbarbosadados" target="_blank" class="text-cyan-600 hover:underline">Acesse meu GitHub</a>
    </p>
  </footer>

  <script>
    const dados = {dados_js};

    // Configuração para usar o plugin de rótulos
    Chart.register(ChartDataLabels);

    // Funções de tema (usadas pelos rótulos, que mudam de cor conforme o tema)
    const ehEscuro = () => document.documentElement.classList.contains('dark');
    const corRotulo = () => ehEscuro() ? '#E2E8F0' : '#0F172A';

    // Lógica do Tema
    const themeBtn = document.getElementById('themeToggle');
    themeBtn.addEventListener('click', () => {{
      document.documentElement.classList.toggle('dark');
      const textColor = ehEscuro() ? '#94A3B8' : '#64748B';

      Chart.defaults.color = textColor;
      Object.values(Chart.instances).forEach(chart => {{
        if (chart.options.scales) {{
          if (chart.options.scales.x) chart.options.scales.x.ticks.color = textColor;
          if (chart.options.scales.y) chart.options.scales.y.ticks.color = textColor;
        }}
        chart.update();
      }});
    }});

    // Cor inicial dos textos
    Chart.defaults.color = '#64748B';

    // ================= GRÁFICO TOP 15 =================
    const ctxTop = document.getElementById('chartTop').getContext('2d');
    new Chart(ctxTop, {{
      type: 'bar',
      data: {{
        labels: dados.top15.map(d => d.titulo_pt),
        datasets: [{{
          label: 'Score de Exposição',
          data: dados.top15.map(d => d.mean_score_2025),
          backgroundColor: '#EF4444',
          borderRadius: 4
        }}]
      }},
      options: {{
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        plugins: {{
          legend: {{ display: false }},
          tooltip: {{ callbacks: {{ label: (ctx) => `Score: ${{ctx.raw.toFixed(2)}}` }} }},
          datalabels: {{ display: false }}
        }},
        scales: {{
          x: {{ min: 0, max: 1, grid: {{ color: 'rgba(0,0,0,0.05)' }}, ticks: {{ color: '#64748B' }} }},
          y: {{ grid: {{ display: false }}, ticks: {{ font: {{ size: 12, weight: 'bold' }} }} }}
        }}
      }}
    }});

    // ================= GRÁFICO BOTTOM 15 =================
    const ctxBottom = document.getElementById('chartBottom').getContext('2d');
    new Chart(ctxBottom, {{
      type: 'bar',
      data: {{
        labels: dados.bottom15.map(d => d.titulo_pt),
        datasets: [{{
          label: 'Score de Exposição',
          data: dados.bottom15.map(d => d.mean_score_2025),
          backgroundColor: '#10B981',
          borderRadius: 4
        }}]
      }},
      options: {{
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        plugins: {{
          legend: {{ display: false }},
          tooltip: {{ callbacks: {{ label: (ctx) => `Score: ${{ctx.raw.toFixed(2)}}` }} }},
          datalabels: {{ display: false }}
        }},
        scales: {{
          x: {{ min: 0, max: 1, grid: {{ color: 'rgba(0,0,0,0.05)' }}, ticks: {{ color: '#64748B' }} }},
          y: {{ grid: {{ display: false }}, ticks: {{ font: {{ size: 12, weight: 'bold' }} }} }}
        }}
      }}
    }});

    // ================= GRÁFICO DISTRIBUIÇÃO COM DRILL-DOWN =================
    const ctxDist = document.getElementById('chartDistribuicao').getContext('2d');
    const labelsDist = Object.keys(dados.distribuicao);
    const valoresDist = Object.values(dados.distribuicao);

    new Chart(ctxDist, {{
      type: 'bar',
      data: {{
        labels: labelsDist,
        datasets: [{{
          data: valoresDist,
          backgroundColor: ['#10B981', '#FACC15', '#F97316', '#EF4444'],
          borderRadius: 4
        }}]
      }},
      options: {{
        responsive: true,
        maintainAspectRatio: false,
        layout: {{ padding: {{ top: 20 }} }},
        onClick: (e, elements) => {{
          const divLista = document.getElementById('listaProfissoes');
          if (elements.length > 0) {{
            const index = elements[0].index;
            const nivel = labelsDist[index];
            const lista = dados.profissoes_por_nivel[nivel];

            let html = `<strong class="block mb-2 text-lg">Profissões em ${{nivel}} (${{lista.length}}):</strong><ul class="list-disc pl-5">`;
            lista.forEach(p => {{ html += `<li class="mb-1 text-sm">${{p}}</li>`; }});
            html += '</ul>';

            divLista.innerHTML = html;
            divLista.classList.remove('hidden');
          }} else {{
            divLista.classList.add('hidden');
          }}
        }},
        plugins: {{
          legend: {{ display: false }},
          tooltip: {{ callbacks: {{ label: (ctx) => `${{ctx.raw}} profissões` }} }},
          datalabels: {{
            color: () => corRotulo(),
            anchor: 'end',
            align: 'end',
            offset: 2,
            font: {{ weight: 'bold', size: 12 }},
            formatter: (value) => value + ' profissões'
          }}
        }},
        scales: {{
          x: {{ grid: {{ display: false }}, ticks: {{ color: '#64748B', font: {{ size: 11 }} }} }},
          y: {{ grace: '10%', grid: {{ color: 'rgba(0,0,0,0.05)' }}, ticks: {{ color: '#64748B' }} }}
        }}
      }}
    }});

    // ================= GRÁFICO FERRAMENTAS POR IDADE =================
    const ctxFerr = document.getElementById('chartFerramentas').getContext('2d');
    new Chart(ctxFerr, {{
      type: 'bar',
      data: {{
        labels: dados.extras.ferramentas_idade.faixas,
        datasets: [
          {{ label: 'ChatGPT', data: dados.extras.ferramentas_idade.ChatGPT, backgroundColor: '#06B6D4' }},
          {{ label: 'Meta AI', data: dados.extras.ferramentas_idade["Meta AI (WhatsApp)"], backgroundColor: '#3B82F6' }},
          {{ label: 'Gemini', data: dados.extras.ferramentas_idade.Gemini, backgroundColor: '#8B5CF6' }},
          {{ label: 'Copilot', data: dados.extras.ferramentas_idade.Copilot, backgroundColor: '#F59E0B' }}
        ]
      }},
      options: {{
        responsive: true,
        maintainAspectRatio: false,
        plugins: {{
          legend: {{ position: 'bottom', labels: {{ boxWidth: 12, padding: 15 }} }},
          tooltip: {{ callbacks: {{ label: (ctx) => `${{ctx.dataset.label}}: ${{ctx.raw}}%` }} }},
          datalabels: {{
            color: () => corRotulo(),
            anchor: 'end',
            align: 'end',
            offset: 2,
            font: {{ weight: 'bold', size: 10 }},
            formatter: (value) => value + '%'
          }}
        }},
        scales: {{
          x: {{ grid: {{ display: false }}, ticks: {{ color: '#64748B' }} }},
          y: {{ beginAtZero: true, max: 80, grid: {{ color: 'rgba(0,0,0,0.05)' }}, ticks: {{ color: '#64748B', callback: (v) => v + '%' }} }}
        }}
      }}
    }});

    // ================= GRÁFICO EVOLUÇÃO =================
    const ctxEvo = document.getElementById('chartEvolucao').getContext('2d');
    new Chart(ctxEvo, {{
      type: 'line',
      data: {{
        labels: dados.extras.evolucao_chatgpt.labels,
        datasets: [{{
          label: 'Uso do ChatGPT',
          data: dados.extras.evolucao_chatgpt.valores,
          borderColor: '#06B6D4',
          backgroundColor: 'rgba(6, 182, 212, 0.1)',
          borderWidth: 4,
          pointRadius: 6,
          pointBackgroundColor: '#06B6D4',
          fill: true,
          tension: 0.3
        }}]
      }},
      options: {{
        responsive: true,
        maintainAspectRatio: false,
        plugins: {{
          legend: {{ display: false }},
          datalabels: {{
            color: '#06B6D4',
            anchor: 'end',
            align: 'top',
            offset: 6,
            font: {{ weight: 'bold', size: 14 }},
            formatter: (value) => value + '%'
          }}
        }},
        scales: {{
          x: {{ grid: {{ display: false }}, ticks: {{ color: '#64748B', font: {{ size: 14 }} }} }},
          y: {{ beginAtZero: true, max: 80, grid: {{ color: 'rgba(0,0,0,0.05)' }}, ticks: {{ color: '#64748B', callback: (v) => v + '%' }} }}
        }}
      }}
    }});
  </script>
</body>
</html>
"""


def main():
    """Fluxo principal: lê o JSON e grava o index.html."""
    print("Etapa 1: lendo dados do JSON...")
    dados = ler_dados()

    print("Etapa 2: montando o HTML com tema, rótulos e drill-down...")
    html = montar_html(dados)

    print("Etapa 3: salvando index.html...")
    with open(ARQUIVO_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"OK: dashboard salvo em {ARQUIVO_HTML}")


if __name__ == "__main__":
    main()