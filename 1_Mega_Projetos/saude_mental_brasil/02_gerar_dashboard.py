import json
import os
import sys
import time

PASTA = sys.argv[1] if len(sys.argv) > 1 else r"C:\3. Python Matheus\Mega Projetos\12. Depressão"
ENTRADA = os.path.join(PASTA, "dados_depressao.json")
SAIDA = os.path.join(PASTA, "index.html")

MODELO = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Depressão no Brasil</title>
<script>try{var t=localStorage.getItem("tema_depressao");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t);}catch(e){}</script>
<style>
:root{color-scheme:dark;--bg:#0f0f10;--surface:#191919;--text:#efefef;--text2:#9c9c9c;--grid:#2c2c2c;--grid2:#4d4d4d;--faixa:#242424;--borda:#2a2a2a;--s1:#338ced;--s2:#e76624;--s3:#00a888;--accent:#5aa5f5}
:root[data-theme="light"]{color-scheme:light;--bg:#f4f5f7;--surface:#ffffff;--text:#191919;--text2:#666666;--grid:#e6e6e6;--grid2:#b5b5b5;--faixa:#ececec;--borda:#e1e3e6;--s1:#257de0;--s2:#f47230;--s3:#00b894;--accent:#1a64bd}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;line-height:1.5}
header,main,footer{max-width:1080px;margin:0 auto;padding:0 18px}
header{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;padding-top:32px;padding-bottom:8px}
h1{font-size:30px;margin:0 0 6px}
.sub{color:var(--text2);margin:0;max-width:760px}
h2{font-size:18px;margin:0 0 4px}
.card{background:var(--surface);border:1px solid var(--borda);border-radius:14px;padding:20px;margin:16px 0}
.desc{color:var(--text2);font-size:14px;margin:0 0 12px}
.nota{color:var(--text2);font-size:13px;margin:12px 0 0}
.nota b{color:var(--text)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:16px 0}
.kpi{background:var(--surface);border:1px solid var(--borda);border-radius:14px;padding:14px 16px}
.kpi-n{display:block;font-size:26px;font-weight:700;line-height:1.1;white-space:nowrap}
.kpi-t{display:block;font-size:13px;color:var(--text2);margin-top:4px}
.frase{font-size:17px;margin:16px 0 0}
.barra{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0 4px;font-size:14px;color:var(--text2)}
.botoes{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}
button{font:inherit;font-size:14px;padding:6px 12px;border-radius:8px;border:1px solid var(--borda);background:var(--surface);color:var(--text);cursor:pointer}
button.on{background:var(--text);color:var(--surface);border-color:var(--text)}
button:focus-visible{outline:2px solid var(--s1);outline-offset:2px}
.legenda{display:flex;flex-wrap:wrap;gap:14px;font-size:13px;margin:0 0 8px}
.leg i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px}
.grade{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media (max-width:820px){.grade{grid-template-columns:1fr}}
.grade .card{margin:0}
svg{display:block;max-width:100%;overflow:visible}
svg text{font-size:12px;fill:var(--text2);font-family:inherit}
svg text.rot{font-size:12px;fill:var(--text)}
svg text.val{font-size:11px}
svg text.forte{fill:var(--text);font-weight:600}
#tip{position:absolute;display:none;pointer-events:none;background:var(--surface);color:var(--text);border:1px solid var(--grid2);border-radius:10px;padding:8px 10px;font-size:13px;box-shadow:0 4px 14px rgba(0,0,0,.18);z-index:10;max-width:280px}
.tl i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px}
.tl .n{color:var(--text2);font-size:12px}
table{border-collapse:collapse;width:100%;font-size:13px;margin-top:10px}
th,td{border-bottom:1px solid var(--borda);padding:6px 8px;text-align:right}
th:first-child,td:first-child{text-align:left}
details{margin-top:12px;font-size:14px}
summary{cursor:pointer;color:var(--text2)}
ul{margin:8px 0 0;padding-left:20px;font-size:14px}
li{margin:4px 0}
footer{padding-bottom:40px;color:var(--text2);font-size:13px}
footer a{color:var(--accent);margin-left:8px}
</style>
</head>
<body>
<header>
  <div>
    <h1>Depressão no Brasil</h1>
    <p class="sub">O diagnóstico de depressão está aumentando? Os dados vêm do Vigitel (capitais, 2020 a 2024) e do Covitel 2023 (Brasil, com ansiedade e remédios).</p>
  </div>
  <button id="bTema" type="button"></button>
</header>
<main>
  <p class="frase" id="frase"></p>
  <div class="kpis" id="kpis"></div>
  <div class="barra"><span>Forma de cálculo:</span><div class="botoes" id="bPeso" style="margin:0"></div></div>
  <p class="nota" style="margin-top:0">"Com peso" ajusta a amostra para representar a população adulta de cada capital (recomendado). "Sem peso" é a contagem simples das respostas.</p>

  <section class="card">
    <h2>Diagnóstico de depressão ao longo do tempo</h2>
    <p class="desc">Porcentagem de adultos das capitais que dizem ter recebido de um médico o diagnóstico de depressão.</p>
    <div class="legenda" id="legT"></div>
    <div id="gTempo"></div>
    <p class="nota"><b>Sobre 2022:</b> o arquivo oficial do Vigitel não traz nenhuma entrevista de 2022, e a pergunta sobre depressão só existe a partir de 2020. Por isso o ano aparece como uma faixa vazia. O trecho tracejado liga 2021 a 2023 só para guiar o olhar, não é medição. <b>Celular:</b> até 2021 o Vigitel ligou apenas para telefones fixos, e de 2023 em diante inclui celulares. Essa mudança pode afetar a comparação entre 2021 e 2023.</p>
    <details>
      <summary>Ver os números em tabela</summary>
      <div id="tabela"></div>
    </details>
  </section>

  <div class="grade">
    <section class="card">
      <h2>Homens e mulheres</h2>
      <p class="desc">Diagnóstico de depressão por sexo.</p>
      <div class="legenda" id="legS"></div>
      <div id="gSexo"></div>
    </section>
    <section class="card">
      <h2>Remédios entre quem tem o diagnóstico</h2>
      <p class="desc">Receberam receita (entre os diagnosticados) e estavam tomando o remédio na época da pesquisa (entre quem recebeu receita).</p>
      <div class="legenda" id="legM"></div>
      <div id="gMed"></div>
    </section>
  </div>

  <section class="card">
    <h2>Quem tem mais diagnóstico?</h2>
    <p class="desc">Compare grupos em um ano. Escolha o recorte e o ano.</p>
    <div class="botoes" id="bDimV"></div>
    <div class="botoes" id="bAnoV"></div>
    <div id="gGrupoV"></div>
  </section>

  <h2 style="margin:28px 0 0">Retrato de 2023 no Brasil (Covitel)</h2>
  <p class="desc" style="margin-top:4px">O Covitel cobre o Brasil e as cinco regiões, mas é de um ano só. Serve para comparar diagnósticos e remédios, não para mostrar tendência.</p>

  <div class="grade">
    <section class="card">
      <h2>Depressão, ansiedade e as duas</h2>
      <p class="desc">Porcentagem de adultos com cada diagnóstico informado.</p>
      <div id="gCovTotal"></div>
    </section>
    <section class="card">
      <h2>Remédios entre quem tem o diagnóstico</h2>
      <p class="desc">Porcentagem entre as pessoas com cada diagnóstico.</p>
      <div class="legenda" id="legCM"></div>
      <div id="gCovMed"></div>
    </section>
  </div>

  <section class="card">
    <h2>Quem tem mais diagnóstico? (Covitel 2023)</h2>
    <p class="desc">Depressão, ansiedade e as duas juntas, por grupo.</p>
    <div class="botoes" id="bDimC"></div>
    <div class="legenda" id="legCG"></div>
    <div id="gCovGrupo"></div>
  </section>

  <section class="card">
    <h2>Referência: PNS 2019 (IBGE)</h2>
    <p class="desc" style="margin:0">Cerca de <b>7,8 milhões</b> de adultos com diagnóstico de depressão usaram medicamento nas duas semanas anteriores à pesquisa. É um número único de 2019, usado só como referência de tamanho. Não mostra tendência e não é comparável diretamente com as porcentagens acima.</p>
  </section>

  <section class="card">
    <h2>Como ler este painel</h2>
    <ul id="avisos"></ul>
  </section>
</main>
<footer>
  <p id="rodape"></p>
  <p style="margin-top:1.5rem;font-weight:bold;color:var(--accent);">
    Desenvolvido por Matheus Barbosa | Projeto com IA (Claude), Python e JavaScript puro
    <a href="https://github.com/matheusbarbosadados" target="_blank" rel="noopener">Acesse meu GitHub</a>
  </p>
</footer>
<div id="tip" role="tooltip"></div>
<script id="dados" type="application/json">__DADOS__</script>
<script>
(function(){
const D = JSON.parse(document.getElementById('dados').textContent);
const V = D.vigitel, C = D.covitel_2023;
const NS = 'http://www.w3.org/2000/svg';
const $ = id => document.getElementById(id);
const estado = {peso:true, dimV:'sexo', anoV:V.anos[V.anos.length-1], dimC:'sexo'};

function val(t){ if(!t) return null; const v = estado.peso ? t.com_peso : t.sem_peso; return v==null ? t.sem_peso : v; }
const f1 = v => v==null ? '–' : v.toFixed(1).replace('.',',')+'%';
const nf = n => n.toLocaleString('pt-BR');
function el(tag, attrs, pai){ const e=document.createElementNS(NS,tag); for(const k in attrs) e.setAttribute(k,attrs[k]); if(pai) pai.appendChild(e); return e; }
function txt(pai,x,y,s,attrs){ const t=el('text',Object.assign({x:x,y:y},attrs||{}),pai); t.textContent=s; return t; }
function escala(max){ const passo = max<=12 ? 2 : (max<=30 ? 5 : 20); return {passo:passo, max:Math.ceil(max/passo)*passo}; }

const tip = $('tip');
function mover(ev){
  const r = tip.getBoundingClientRect();
  let x = ev.clientX+14, y = ev.clientY+14;
  if(x+r.width > window.innerWidth-8) x = ev.clientX-r.width-14;
  if(y+r.height > window.innerHeight-8) y = ev.clientY-r.height-14;
  tip.style.left = (x+window.scrollX)+'px';
  tip.style.top = (y+window.scrollY)+'px';
}
function mostrar(html, ev){ tip.innerHTML = html; tip.style.display = 'block'; mover(ev); }
function esconder(){ tip.style.display = 'none'; }

function linhaDica(cor, nome, t){
  if(!t) return '';
  return '<div class="tl"><i style="background:'+cor+'"></i>'+nome+': <b>'+f1(val(t))+'</b><span class="n"> · '+nf(t.n)+' respostas</span></div>';
}

function legenda(id, series){
  const alvo = $(id); alvo.innerHTML = '';
  if(series.length < 2) return;
  series.forEach(s => { const i = document.createElement('span'); i.className = 'leg'; i.innerHTML = '<i style="background:'+s.cor+'"></i>'+s.nome; alvo.appendChild(i); });
}

function botoes(id, ops, atual, fn){
  const c = $(id); c.innerHTML = '';
  ops.forEach(op => {
    const b = document.createElement('button');
    b.textContent = op.rot;
    b.className = op.id === atual ? 'on' : '';
    b.setAttribute('aria-pressed', String(op.id === atual));
    b.onclick = () => fn(op.id);
    c.appendChild(b);
  });
}

function linhas(alvo, o){
  alvo.innerHTML = '';
  const W = Math.max(alvo.clientWidth, 320), H = o.altura || 320;
  const m = {l:46, r:o.rotulos ? 160 : 24, t:22, b:34};
  const svg = el('svg',{width:W,height:H,viewBox:'0 0 '+W+' '+H,role:'img','aria-label':o.titulo},alvo);
  const a0 = Math.min.apply(null,o.anos), a1 = Math.max.apply(null,o.anos);
  const X = a => m.l + (a-a0)/(a1-a0)*(W-m.l-m.r);
  const valores = [];
  o.series.forEach(s => o.anos.forEach(a => { const v = s.dados[a]; if(v!=null) valores.push(v); }));
  const esc = escala(o.yMax || Math.max.apply(null,valores)*1.2);
  const Y = v => H-m.b-(v/esc.max)*(H-m.t-m.b);

  for(let v=0; v<=esc.max; v+=esc.passo){
    el('line',{x1:m.l,x2:W-m.r,y1:Y(v),y2:Y(v),style:'stroke:'+(v===0?'var(--grid2)':'var(--grid)')+';stroke-width:1'},svg);
    txt(svg,m.l-8,Y(v)+4,v+'%',{style:'text-anchor:end'});
  }
  for(let a=a0; a<=a1; a++){
    const tem = o.anos.indexOf(a) >= 0;
    txt(svg,X(a),H-m.b+20,String(a),{style:'text-anchor:middle'+(tem?'':';opacity:.55')});
    if(!tem){
      const xa = Math.max(X(a-0.5), m.l), xb = Math.min(X(a+0.5), W-m.r);
      el('rect',{x:xa,y:m.t,width:xb-xa,height:H-m.t-m.b,style:'fill:var(--faixa)'},svg);
      txt(svg,(xa+xb)/2,m.t+16,'Sem dados',{style:'text-anchor:middle'});
      txt(svg,(xa+xb)/2,m.t+30,'em '+a,{style:'text-anchor:middle'});
    }
  }
  if(o.quebra && o.anos.indexOf(o.quebra) >= 0 && a0 < o.quebra){
    const xq = X(o.quebra);
    el('line',{x1:xq,x2:xq,y1:m.t,y2:H-m.b,style:'stroke:var(--grid2);stroke-width:1.5;stroke-dasharray:4 4'},svg);
    txt(svg,xq+6,m.t+16,'Celulares entram',{});
    txt(svg,xq+6,m.t+30,'na pesquisa',{});
  }
  const cruz = el('line',{y1:m.t,y2:H-m.b,style:'stroke:var(--grid2);stroke-width:1;display:none'},svg);

  const fins = [];
  o.series.forEach(s => {
    const pts = o.anos.filter(a => s.dados[a] != null);
    for(let i=1; i<pts.length; i++){
      const salto = pts[i]-pts[i-1] > 1;
      el('path',{d:'M'+X(pts[i-1])+' '+Y(s.dados[pts[i-1]])+' L'+X(pts[i])+' '+Y(s.dados[pts[i]]),
        style:'fill:none;stroke:'+s.cor+';stroke-width:2.5;stroke-linecap:round'+(salto?';stroke-dasharray:3 6;opacity:.8':'')},svg);
    }
    pts.forEach(a => el('circle',{cx:X(a),cy:Y(s.dados[a]),r:5,style:'fill:'+s.cor+';stroke:var(--surface);stroke-width:2'},svg));
    if(!o.rotulos){
      pts.forEach(a => txt(svg,X(a),Y(s.dados[a])-12,f1(s.dados[a]),{class:'forte',style:'text-anchor:middle'}));
    } else if(pts.length){
      const u = pts[pts.length-1];
      fins.push({y:Y(s.dados[u]), x:X(u), t:s.nome+' '+f1(s.dados[u])});
    }
  });
  fins.sort((p,q)=>p.y-q.y);
  for(let i=1; i<fins.length; i++){ if(fins[i].y-fins[i-1].y < 16) fins[i].y = fins[i-1].y+16; }
  fins.forEach(f => txt(svg,f.x+12,f.y+4,f.t,{class:'forte'}));

  const ov = el('rect',{x:m.l,y:m.t,width:W-m.l-m.r,height:H-m.t-m.b,style:'fill:transparent'},svg);
  ov.addEventListener('mousemove', ev => {
    const r = svg.getBoundingClientRect(); const mx = ev.clientX - r.left;
    let melhor = o.anos[0];
    o.anos.forEach(a => { if(Math.abs(X(a)-mx) < Math.abs(X(melhor)-mx)) melhor = a; });
    cruz.setAttribute('x1',X(melhor)); cruz.setAttribute('x2',X(melhor)); cruz.style.display = 'block';
    mostrar(o.dica(melhor), ev);
  });
  ov.addEventListener('mouseleave', () => { cruz.style.display = 'none'; esconder(); });
}

function caminho(x,y,w,h,r){
  r = Math.min(r, w/2, h/2);
  return 'M'+x+' '+y+' H'+(x+w-r)+' Q'+(x+w)+' '+y+' '+(x+w)+' '+(y+r)+' V'+(y+h-r)+' Q'+(x+w)+' '+(y+h)+' '+(x+w-r)+' '+(y+h)+' H'+x+' Z';
}

function barras(alvo, o){
  alvo.innerHTML = '';
  const W = Math.max(alvo.clientWidth, 320);
  const ns = o.series.length, muitos = o.itens.length > 12;
  const bh = ns > 1 ? 16 : (muitos ? 15 : 22);
  const gap = ns > 1 ? 14 : (muitos ? 6 : 14);
  const maiorNome = Math.max.apply(null, o.itens.map(i => i.nome.length));
  const rotW = Math.min(W*0.4, Math.max(90, maiorNome*6.8), 200);
  const m = {t:8, r:56, b:8, l:rotW+10};
  const blocoH = ns*bh + (ns-1)*3;
  const H = m.t + m.b + o.itens.length*(blocoH+gap);
  const svg = el('svg',{width:W,height:H,viewBox:'0 0 '+W+' '+H,role:'img','aria-label':o.titulo},alvo);
  const todos = [];
  o.itens.forEach(i => i.v.forEach(x => { if(x!=null) todos.push(x); }));
  const vmax = o.max || Math.max.apply(null,todos)*1.1;
  const Xw = v => (v/vmax)*(W-m.l-m.r);
  el('line',{x1:m.l,x2:m.l,y1:m.t,y2:H-m.b,style:'stroke:var(--grid2);stroke-width:1'},svg);
  o.itens.forEach((it,idx) => {
    const y0 = m.t + idx*(blocoH+gap) + gap/2;
    txt(svg,m.l-10,y0+blocoH/2+4,it.nome,{class:'rot',style:'text-anchor:end'});
    it.v.forEach((v,k) => {
      if(v==null) return;
      const y = y0 + k*(bh+3), w = Math.max(Xw(v),2);
      el('path',{d:caminho(m.l,y,w,bh,4),style:'fill:'+o.series[k].cor},svg);
      txt(svg,m.l+w+6,y+bh/2+4,f1(v),{class:'val'});
    });
    const hit = el('rect',{x:0,y:y0-gap/2,width:W,height:blocoH+gap,style:'fill:transparent'},svg);
    hit.addEventListener('mousemove', ev => mostrar(it.dica, ev));
    hit.addEventListener('mouseleave', esconder);
  });
}

const ORDEM_V = {
  sexo:['Masculino','Feminino'],
  idade:['18 a 24','25 a 34','35 a 44','45 a 54','55 a 64','65 ou mais'],
  escolaridade:['0 a 8 anos','9 a 11 anos','12 anos ou mais']
};
const DIMS_V = [
  {id:'sexo',rot:'Sexo',chave:'por_sexo'},
  {id:'idade',rot:'Faixa de idade',chave:'por_idade'},
  {id:'escolaridade',rot:'Escolaridade',chave:'por_escolaridade'},
  {id:'capital',rot:'Capital',chave:'por_capital'}
].filter(d => V[d.chave]);

const ROT_C = {
  sexo:{fem:'Feminino',masc:'Masculino'},
  idade3gr:{'18-34 anos':'18 a 34 anos','35-49 anos':'35 a 49 anos','50+ anos':'50 anos ou mais'},
  educnivel:{'0-medio incompleto':'Até médio incompleto','medio completo ou mais':'Médio completo ou mais'},
  regional:{'NORTE':'Norte','NORDESTE':'Nordeste','CENTRO OESTE':'Centro-Oeste','SUDESTE':'Sudeste','SUL':'Sul'}
};
const DIMS_C = [
  {id:'sexo',rot:'Sexo'},{id:'idade3gr',rot:'Idade'},{id:'educnivel',rot:'Escolaridade'},{id:'regional',rot:'Região'}
].filter(d => C.grupos && C.grupos[d.id]);

function render(){
  const anos = V.anos, tot = V.total;
  const a0 = anos[0], a1 = anos[anos.length-1];
  const quebra = anos.indexOf(2023) >= 0 ? 2023 : null;

  // resumo
  const v0 = val(tot[a0].depressao), v1 = val(tot[a1].depressao);
  const dif = v1 - v0;
  $('frase').textContent = 'Nas capitais, o diagnóstico informado de depressão foi de ' + f1(v0) + ' em ' + a0 + ' para ' + f1(v1) + ' em ' + a1 + '. Isso mostra mais diagnósticos informados, mas não prova que há mais doença, e a pesquisa mudou de método em 2023.';
  const sinal = dif >= 0 ? '+' : '−';
  const kp = [
    [f1(v0), 'Vigitel ' + a0 + ' (capitais)'],
    [f1(v1), 'Vigitel ' + a1 + ' (capitais)'],
    [sinal + Math.abs(dif).toFixed(1).replace('.',',') + ' p.p.', 'Variação entre ' + a0 + ' e ' + a1],
    [f1(val(C.total.dep.diagnostico)), 'Depressão, Covitel 2023 (Brasil)'],
    [f1(val(C.total.ans.diagnostico)), 'Ansiedade, Covitel 2023 (Brasil)'],
    [f1(val(C.total.ambos)), 'As duas, Covitel 2023 (Brasil)']
  ];
  $('kpis').innerHTML = kp.map(k => '<div class="kpi"><span class="kpi-n">'+k[0]+'</span><span class="kpi-t">'+k[1]+'</span></div>').join('');

  botoes('bPeso',[{id:'sim',rot:'Com peso'},{id:'nao',rot:'Sem peso'}], estado.peso?'sim':'nao', id => { estado.peso = id==='sim'; render(); });

  // linha do tempo
  const dT = {}; anos.forEach(a => dT[a] = val(tot[a].depressao));
  legenda('legT',[{nome:'Depressão',cor:'var(--s1)'}]);
  linhas($('gTempo'),{
    titulo:'Diagnóstico de depressão por ano nas capitais', anos:anos, quebra:quebra, altura:340,
    series:[{nome:'Depressão',cor:'var(--s1)',dados:dT}],
    dica:a => '<b>'+a+'</b>'+linhaDica('var(--s1)','Depressão',tot[a].depressao)
  });

  // tabela
  let th = '<table><thead><tr><th>Ano</th><th>Respostas válidas</th><th>Com peso</th><th>Sem peso</th><th>Receita</th><th>Estavam tomando</th></tr></thead><tbody>';
  anos.forEach(a => {
    const t = tot[a];
    th += '<tr><td>'+a+'</td><td>'+nf(t.depressao.n)+'</td><td>'+f1(t.depressao.com_peso)+'</td><td>'+f1(t.depressao.sem_peso)+'</td><td>'+f1(val(t.receita))+'</td><td>'+f1(val(t.tomando))+'</td></tr>';
  });
  $('tabela').innerHTML = th + '</tbody></table><p class="nota">Receita: entre os diagnosticados. Estavam tomando: entre quem recebeu receita, na época da pesquisa. 2022 não existe nos dados.</p>';

  // sexo
  if(V.por_sexo){
    const sx = [{nome:'Masculino',cor:'var(--s1)'},{nome:'Feminino',cor:'var(--s2)'}];
    sx.forEach(s => { s.dados = {}; anos.forEach(a => { const t = V.por_sexo[a] && V.por_sexo[a][s.nome]; s.dados[a] = t ? val(t) : null; }); });
    legenda('legS', sx);
    linhas($('gSexo'),{
      titulo:'Diagnóstico de depressão por sexo', anos:anos, quebra:quebra, series:sx, rotulos:true,
      dica:a => '<b>'+a+'</b>'+sx.map(s => linhaDica(s.cor, s.nome, V.por_sexo[a] && V.por_sexo[a][s.nome])).join('')
    });
  }

  // remédios (Vigitel)
  const md = [{nome:'Receberam receita',cor:'var(--s1)',dados:{}},{nome:'Estavam tomando',cor:'var(--s2)',dados:{}}];
  anos.forEach(a => { md[0].dados[a] = val(tot[a].receita); md[1].dados[a] = val(tot[a].tomando); });
  legenda('legM', md);
  linhas($('gMed'),{
    titulo:'Receita e uso de remédio entre diagnosticados', anos:anos, quebra:quebra, series:md, rotulos:true, yMax:100,
    dica:a => '<b>'+a+'</b>'+linhaDica('var(--s1)','Receberam receita',tot[a].receita)+linhaDica('var(--s2)','Estavam tomando',tot[a].tomando)
  });

  // grupos (Vigitel)
  botoes('bDimV', DIMS_V.map(d => ({id:d.id,rot:d.rot})), estado.dimV, id => { estado.dimV = id; render(); });
  botoes('bAnoV', anos.map(a => ({id:a,rot:String(a)})), estado.anoV, id => { estado.anoV = id; render(); });
  const dim = DIMS_V.filter(d => d.id === estado.dimV)[0] || DIMS_V[0];
  const dadosG = V[dim.chave][String(estado.anoV)] || {};
  let nomes = Object.keys(dadosG);
  if(ORDEM_V[dim.id]) nomes = ORDEM_V[dim.id].filter(n => dadosG[n]);
  else nomes.sort((p,q) => (val(dadosG[q])||0) - (val(dadosG[p])||0));
  barras($('gGrupoV'),{
    titulo:'Diagnóstico de depressão por '+dim.rot, series:[{nome:'Depressão',cor:'var(--s1)'}],
    itens:nomes.map(n => ({nome:n, v:[val(dadosG[n])], dica:'<b>'+n+' ('+estado.anoV+')</b>'+linhaDica('var(--s1)','Depressão',dadosG[n])}))
  });

  // Covitel: totais
  const ct = C.total;
  const itT = [['Depressão',ct.dep.diagnostico],['Ansiedade',ct.ans.diagnostico],['As duas',ct.ambos],['Pelo menos uma',ct.pelo_menos_um]];
  barras($('gCovTotal'),{
    titulo:'Diagnósticos no Covitel 2023', series:[{nome:'Adultos',cor:'var(--s1)'}],
    itens:itT.map(p => ({nome:p[0], v:[val(p[1])], dica:'<b>'+p[0]+'</b>'+linhaDica('var(--s1)','Adultos',p[1])}))
  });

  // Covitel: remédios
  const sMed = [{nome:'Depressão',cor:'var(--s1)'},{nome:'Ansiedade',cor:'var(--s2)'}];
  legenda('legCM', sMed);
  const itM = [['Diagnóstico novo (últimos 12 meses)','novo12m'],['Recebeu receita de remédio','receita'],['Tomava remédio na época','tomando']];
  barras($('gCovMed'),{
    titulo:'Remédios entre quem tem o diagnóstico', series:sMed, max:100,
    itens:itM.map(p => ({nome:p[0], v:[val(ct.dep[p[1]]),val(ct.ans[p[1]])],
      dica:'<b>'+p[0]+'</b>'+linhaDica('var(--s1)','Depressão',ct.dep[p[1]])+linhaDica('var(--s2)','Ansiedade',ct.ans[p[1]])}))
  });

  // Covitel: grupos
  botoes('bDimC', DIMS_C.map(d => ({id:d.id,rot:d.rot})), estado.dimC, id => { estado.dimC = id; render(); });
  const dc = DIMS_C.filter(d => d.id === estado.dimC)[0] || DIMS_C[0];
  const g = C.grupos[dc.id], rot = ROT_C[dc.id] || {};
  const chaves = Object.keys(rot).filter(k => g.depressao[k]);
  const outras = Object.keys(g.depressao).filter(k => !rot[k]);
  const sG = [{nome:'Depressão',cor:'var(--s1)'},{nome:'Ansiedade',cor:'var(--s2)'},{nome:'As duas',cor:'var(--s3)'}];
  legenda('legCG', sG);
  barras($('gCovGrupo'),{
    titulo:'Diagnósticos por '+dc.rot+' no Covitel 2023', series:sG,
    itens:chaves.concat(outras).map(k => ({nome:rot[k]||k, v:[val(g.depressao[k]),val(g.ansiedade[k]),val(g.ambos[k])],
      dica:'<b>'+(rot[k]||k)+'</b>'+linhaDica('var(--s1)','Depressão',g.depressao[k])+linhaDica('var(--s2)','Ansiedade',g.ansiedade[k])+linhaDica('var(--s3)','As duas',g.ambos[k])}))
  });

  $('avisos').innerHTML = D.avisos.map(t => '<li>'+t+'</li>').join('');
  $('rodape').textContent = 'Fontes: Vigitel (Ministério da Saúde), Covitel 2023 e PNS 2019 (IBGE). Painel gerado em ' + D.gerado_em + '.';
}

function temaAtual(){ return document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark'; }
function rotuloTema(){ $('bTema').textContent = temaAtual() === 'light' ? 'Tema escuro' : 'Tema claro'; }
$('bTema').onclick = () => {
  const novo = temaAtual() === 'light' ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', novo);
  try { localStorage.setItem('tema_depressao', novo); } catch(e) {}
  rotuloTema();
};
rotuloTema();

let espera = null;
window.addEventListener('resize', () => { clearTimeout(espera); espera = setTimeout(render, 150); });
render();
})();
</script>
</body>
</html>
"""


def main():
    inicio = time.time()
    if not os.path.exists(ENTRADA):
        print(f"Arquivo não encontrado: {ENTRADA}")
        print("Rode primeiro o 01_etl_depressao.py.")
        return

    with open(ENTRADA, "r", encoding="utf-8") as f:
        dados = json.load(f)

    texto = json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")
    html = MODELO.replace("__DADOS__", texto)

    with open(SAIDA, "w", encoding="utf-8") as f:
        f.write(html)

    anos = dados["vigitel"]["anos"]
    faltando = [a for a in range(min(anos), max(anos) + 1) if a not in anos]
    print(f"Anos com dados no Vigitel: {anos}")
    print(f"Anos sem dados dentro do período: {faltando}")
    print(f"Arquivo gerado: {SAIDA}")
    print(f"Tempo: {time.time() - inicio:.1f} s")


main()