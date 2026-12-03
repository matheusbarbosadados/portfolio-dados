import json
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ARQUIVO_HTML = PASTA / "index_emprego.html"

# ---------------- DADOS (todos conferidos nas fontes) ----------------
DADOS = {
    "challenger": {
        "labels": ["2023 e 2024 (juntos)", "2025", "2026 (jan a out)"],
        "valores": [16989, 54836, 121401],
    },
    "vagas": {
        "labels": [
            ["Banco Mundial: vagas anunciadas", "(EUA, ocupações mais substituíveis)"],
            ["Banco Mundial: vagas sem exigir", "experiência (EUA)"],
            ["FMI: vagas anunciadas (110 economias,", "fim do período; média de 6%)"],
            ["Stanford: emprego de jovens", "de 22 a 25 anos (EUA)"],
        ],
        "valores": [12, 20, 10, 19],
    },
    "ocde_papel": {
        "labels": ["IA teve papel principal", "IA teve papel pequeno", "IA não teve papel"],
        "valores": [9, 24, 64],
    },
    "ocde_quem": {
        "labels": [
            ["Iniciantes mais afetados", "que os experientes"],
            ["Experientes mais afetados", "que os iniciantes"],
            ["Baixa qualificação mais", "afetada que a alta"],
            ["Alta qualificação mais", "afetada que a baixa"],
        ],
        "valores": [47, 9, 45, 18],
    },
}

TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR" class="light">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>A IA está fechando vagas e causando demissões?</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script>tailwind.config = { darkMode: 'class' };</script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.0.0"></script>
  <style>
    :root { --bg: #f8fafc; --card: #ffffff; --text: #0f172a; --text-muted: #64748b; --border: #e2e8f0; }
    .dark { --bg: #0f172a; --card: #1e293b; --text: #f8fafc; --text-muted: #94a3b8; --border: #334155; }
    body { background-color: var(--bg); color: var(--text); transition: background-color 0.3s, color 0.3s; font-family: 'Segoe UI', system-ui, sans-serif; }
    .card-bg { background-color: var(--card); border: 1px solid var(--border); transition: background-color 0.3s; }
    .text-muted { color: var(--text-muted); }
  </style>
</head>
<body class="p-4 md:p-6 min-h-screen">

  <header class="flex flex-col lg:flex-row lg:items-center justify-between pb-6 border-b border-slate-200 dark:border-slate-800 gap-4 mb-6">
    <div>
      <div class="flex items-center gap-2">
        <span class="inline-block w-3 h-3 rounded-full bg-cyan-500 animate-pulse"></span>
        <h1 class="text-xl md:text-2xl font-bold tracking-wide">A IA ESTÁ FECHANDO VAGAS E CAUSANDO DEMISSÕES?</h1>
      </div>
      <p class="text-xs md:text-sm text-muted mt-1">O que as pesquisas mostram entre 2023 e 2026</p>
    </div>
    <div class="flex items-center gap-4">
      <a href="index.html" class="text-xs text-cyan-600 hover:underline">Voltar ao painel de exposição por profissão</a>
      <button id="themeToggle" class="card-bg px-4 py-2 rounded-lg text-sm font-semibold hover:opacity-80 transition">Alternar Tema</button>
    </div>
  </header>

  <section class="card-bg p-5 rounded-xl mb-6 border-l-4 border-cyan-500">
    <h2 class="text-base font-bold mb-3">Resposta curta</h2>
    <p class="text-sm mb-2"><strong>1.</strong> A IA já aparece como motivo de cortes anunciados nos EUA, e o número cresceu muito em 2025 e 2026.</p>
    <p class="text-sm mb-2"><strong>2.</strong> O efeito mais claro é nas vagas que deixam de ser abertas, principalmente as de entrada e para jovens.</p>
    <p class="text-sm"><strong>3.</strong> Ainda não há prova de demissão em massa generalizada. Hoje o problema aparece mais na porta de entrada do mercado.</p>
  </section>

  <section class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
    <div class="card-bg p-4 rounded-xl">
      <h2 class="text-base font-bold mb-1">1. Demissões anunciadas com a IA como motivo (EUA)</h2>
      <p class="text-xs text-muted mb-1">Número de cortes anunciados por empresas dos EUA que citaram a IA.</p>
      <p class="text-xs text-slate-500 mb-4">Fonte: Challenger, Gray &amp; Christmas (relatórios de dezembro de 2025 e outubro de 2026).</p>
      <div class="h-72"><canvas id="chartChallenger"></canvas></div>
      <ul class="text-sm mt-4 list-disc pl-5 space-y-1">
        <li>Em 2025, a IA foi o motivo de 4,5% de todos os cortes anunciados.</li>
        <li>Em 2026, até outubro, foi cerca de 20% do total.</li>
        <li>Outubro de 2026 teve 1.265 cortes por IA, o menor mês do ano. Condições de mercado passaram a ser o motivo líder.</li>
      </ul>
      <p class="text-xs text-muted mt-3">Limite: são anúncios, não demissões confirmadas, e o motivo é o que a própria empresa declara.</p>
    </div>

    <div class="card-bg p-4 rounded-xl">
      <h2 class="text-base font-bold mb-1">2. Vagas e empregos que deixam de existir</h2>
      <p class="text-xs text-muted mb-1">Queda relativa (%) em ocupações mais expostas à IA, comparadas às menos expostas.</p>
      <p class="text-xs text-slate-500 mb-4">Fontes: Banco Mundial (2025), FMI (2026), Stanford com ADP (agosto de 2026).</p>
      <div class="h-72"><canvas id="chartVagas"></canvas></div>
      <p class="text-xs text-muted mt-3">Atenção: as medidas são diferentes (vagas anunciadas e emprego), então as barras não são comparáveis entre si. O estudo de Stanford é descritivo e não prova causa.</p>
    </div>
  </section>

  <section class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
    <div class="card-bg p-4 rounded-xl">
      <h2 class="text-base font-bold mb-1">3. O que as empresas dizem: o papel da IA nos cortes</h2>
      <p class="text-xs text-muted mb-1">Entre as empresas que usam IA e reduziram o quadro no último ano (11% delas).</p>
      <p class="text-xs text-slate-500 mb-4">Fonte: OCDE (2026), 8 mil empresas em 13 países da OCDE, sem o Brasil.</p>
      <div class="h-64"><canvas id="chartOcdePapel"></canvas></div>
      <p class="text-xs text-muted mt-3">Isso equivale a cerca de 1% das empresas que usam IA com cortes tendo a IA como causa principal.</p>
    </div>

    <div class="card-bg p-4 rounded-xl">
      <h2 class="text-base font-bold mb-1">Quem é mais afetado quando a IA contribui</h2>
      <p class="text-xs text-muted mb-1">% das empresas que relataram cortes com participação da IA.</p>
      <p class="text-xs text-slate-500 mb-4">Fonte: OCDE (2026).</p>
      <div class="h-64"><canvas id="chartOcdeQuem"></canvas></div>
      <p class="text-xs text-muted mt-3">As empresas também relatam congelar contratações (38%) mais do que demitir (28%). Os demais casos usam os dois métodos.</p>
    </div>
  </section>

  <section class="card-bg p-5 rounded-xl mb-6">
    <h2 class="text-base font-bold mb-1">4. E no Brasil?</h2>
    <p class="text-xs text-slate-500 mb-4">Fonte: FGV (Daniel Duque), com base na PNAD Contínua de 2022 a meados de 2025.</p>
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
      <div class="p-4 rounded-lg bg-slate-100 dark:bg-slate-800">
        <div class="text-3xl font-bold text-cyan-600 dark:text-cyan-400">29,6%</div>
        <div class="text-sm text-muted">dos ocupados (quase 30 milhões) estavam em ocupações com algum grau de exposição à IA generativa no 3º trimestre de 2025.</div>
      </div>
      <div class="p-4 rounded-lg bg-slate-100 dark:bg-slate-800">
        <div class="text-3xl font-bold text-red-500">5,2 milhões</div>
        <div class="text-sm text-muted">de trabalhadores estavam no grau mais alto de exposição.</div>
      </div>
      <div class="p-4 rounded-lg bg-slate-100 dark:bg-slate-800">
        <div class="text-3xl font-bold text-yellow-500">18 a 29 anos</div>
        <div class="text-sm text-muted">é a faixa com queda relativa na chance de estar ocupado e na renda. De 30 a 59 anos, o efeito é próximo de zero.</div>
      </div>
    </div>
    <p class="text-xs text-muted">Limites: a exposição mede o potencial, não o uso real. A janela de tempo é curta. O autor afirma que não há colapso generalizado do emprego e que o resultado deve ser lido com cautela.</p>
  </section>

  <section class="card-bg p-5 rounded-xl mb-6">
    <h2 class="text-base font-bold mb-3">5. O que fazer: recomendações da OCDE</h2>
    <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
      <div class="p-4 rounded-lg bg-slate-100 dark:bg-slate-800"><strong>Monitorar</strong> o impacto da IA no mercado de trabalho para detectar cedo quem está sendo afetado.</div>
      <div class="p-4 rounded-lg bg-slate-100 dark:bg-slate-800"><strong>Capacitar</strong> trabalhadores e empresas em habilidades que complementam a IA, com foco em quem tem menos escolaridade.</div>
      <div class="p-4 rounded-lg bg-slate-100 dark:bg-slate-800"><strong>Apoiar</strong> quem perde o emprego: recolocação, proteção social e requalificação, priorizando iniciantes e baixa qualificação.</div>
      <div class="p-4 rounded-lg bg-slate-100 dark:bg-slate-800"><strong>Abrir caminhos</strong> para os jovens ganharem experiência, como aprendizagem profissional e microcertificações.</div>
    </div>
  </section>

  <section class="card-bg p-5 rounded-xl mb-6 border-l-4 border-yellow-500">
    <h2 class="text-base font-bold mb-3">Conclusão: o que os dados permitem afirmar</h2>
    <p class="text-sm font-bold mb-1">Dá para afirmar:</p>
    <ul class="text-sm list-disc pl-5 mb-3 space-y-1">
      <li>A IA aparece como motivo de cortes anunciados nos EUA, e o número cresceu de 2024 para 2026.</li>
      <li>Ocupações mais expostas têm menos vagas anunciadas e menos emprego de jovens.</li>
      <li>No Brasil, o sinal aparece nos jovens de 18 a 29 anos.</li>
    </ul>
    <p class="text-sm font-bold mb-1">Ainda não dá para afirmar:</p>
    <ul class="text-sm list-disc pl-5 space-y-1">
      <li>Que existe demissão em massa generalizada causada pela IA. A OCDE e Stanford não encontraram isso.</li>
      <li>Que a causa é só a IA. Os estudos de vagas e de jovens são descritivos, e outros fatores também atuam.</li>
      <li>Como foi 2026 no Brasil, porque os dados disponíveis terminam antes.</li>
    </ul>
  </section>

  <footer class="mt-8 text-center text-muted text-xs max-w-4xl mx-auto leading-relaxed border-t border-slate-200 dark:border-slate-800 pt-6">
    <p><strong>Fontes:</strong>
      <a class="text-cyan-600 hover:underline" target="_blank" href="https://www.challengergray.com/wp-content/uploads/2026/01/Challenger-Report-December-2025.pdf">Challenger (dez/2025)</a>,
      Challenger (out/2026), OCDE (2026),
      <a class="text-cyan-600 hover:underline" target="_blank" href="https://openknowledge.worldbank.org/entities/publication/b5d5c33c-9419-4dc7-93fb-ec9d6b997c4b">Banco Mundial (2025)</a>,
      FMI (2026),
      <a class="text-cyan-600 hover:underline" target="_blank" href="https://digitaleconomy.stanford.edu/news/canariesaug26/">Stanford (ago/2026)</a>,
      FGV (2026).</p>
    <p class="mt-3">Desenvolvido por Matheus Barbosa | Projeto Python + IA |
      <a href="https://github.com/matheusbarbosadados" target="_blank" class="text-cyan-600 hover:underline">Acesse meu GitHub</a>
    </p>
  </footer>

  <script>
    const dados = __DADOS_JS__;
    Chart.register(ChartDataLabels);

    const ehEscuro = () => document.documentElement.classList.contains('dark');
    const corRotulo = () => ehEscuro() ? '#E2E8F0' : '#0F172A';
    Chart.defaults.color = '#64748B';

    document.getElementById('themeToggle').addEventListener('click', () => {
      document.documentElement.classList.toggle('dark');
      const textColor = ehEscuro() ? '#94A3B8' : '#64748B';
      Chart.defaults.color = textColor;
      Object.values(Chart.instances).forEach(chart => {
        if (chart.options.scales) {
          if (chart.options.scales.x) chart.options.scales.x.ticks.color = textColor;
          if (chart.options.scales.y) chart.options.scales.y.ticks.color = textColor;
        }
        chart.update();
      });
    });

    const fmtNum = (v) => Number(v).toLocaleString('pt-BR');
    const fmtPct = (v) => v + '%';

    function barra(id, labels, valores, cores, horizontal, maximo, formato) {
      const eixoValor = {
        beginAtZero: true, max: maximo,
        grid: { color: 'rgba(0,0,0,0.05)' },
        ticks: { color: '#64748B', callback: (v) => formato(v) }
      };
      const eixoCat = { grid: { display: false }, ticks: { color: '#64748B', font: { size: 11 } } };
      return new Chart(document.getElementById(id).getContext('2d'), {
        type: 'bar',
        data: { labels: labels, datasets: [{ data: valores, backgroundColor: cores, borderRadius: 4 }] },
        options: {
          indexAxis: horizontal ? 'y' : 'x',
          responsive: true,
          maintainAspectRatio: false,
          layout: { padding: { top: horizontal ? 0 : 22, right: horizontal ? 45 : 0 } },
          plugins: {
            legend: { display: false },
            tooltip: { callbacks: { label: (ctx) => formato(ctx.raw) } },
            datalabels: {
              color: () => corRotulo(),
              anchor: 'end', align: 'end', offset: 2,
              font: { weight: 'bold', size: 12 },
              formatter: (v) => formato(v)
            }
          },
          scales: horizontal ? { x: eixoValor, y: eixoCat } : { x: eixoCat, y: eixoValor }
        }
      });
    }

    barra('chartChallenger', dados.challenger.labels, dados.challenger.valores,
          ['#F59E0B', '#F97316', '#EF4444'], false, 140000, fmtNum);

    barra('chartVagas', dados.vagas.labels, dados.vagas.valores,
          ['#3B82F6', '#6366F1', '#8B5CF6', '#EF4444'], true, 30, fmtPct);

    barra('chartOcdePapel', dados.ocde_papel.labels, dados.ocde_papel.valores,
          ['#EF4444', '#F59E0B', '#10B981'], false, 80, fmtPct);

    barra('chartOcdeQuem', dados.ocde_quem.labels, dados.ocde_quem.valores,
          ['#EF4444', '#94A3B8', '#F97316', '#94A3B8'], true, 70, fmtPct);
  </script>
</body>
</html>
"""


def main():
    print("Etapa 1: montando o HTML do painel de emprego...")
    html = TEMPLATE.replace("__DADOS_JS__", json.dumps(DADOS, ensure_ascii=False))

    print("Etapa 2: salvando index_emprego.html...")
    with open(ARQUIVO_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"OK: painel salvo em {ARQUIVO_HTML}")


if __name__ == "__main__":
    main()