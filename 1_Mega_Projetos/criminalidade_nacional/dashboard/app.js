"use strict";

const NOMES_UF = {
  RO: "Rondônia", AC: "Acre", AM: "Amazonas", RR: "Roraima", PA: "Pará", AP: "Amapá",
  TO: "Tocantins", MA: "Maranhão", PI: "Piauí", CE: "Ceará", RN: "Rio Grande do Norte",
  PB: "Paraíba", PE: "Pernambuco", AL: "Alagoas", SE: "Sergipe", BA: "Bahia",
  MG: "Minas Gerais", ES: "Espírito Santo", RJ: "Rio de Janeiro", SP: "São Paulo",
  PR: "Paraná", SC: "Santa Catarina", RS: "Rio Grande do Sul", MS: "Mato Grosso do Sul",
  MT: "Mato Grosso", GO: "Goiás", DF: "Distrito Federal"
};
const UFS = Object.keys(NOMES_UF);
const MAX_ESTADOS = 3;

const AVISO_SUBTIPO = "Esta é somente uma modalidade de roubo. Os estados classificam os roubos de formas diferentes, e alguns registram a maior parte em outras categorias. Para comparar estados, prefira o roubo (todas as modalidades).";

const INDICADORES = [
  { id: "roubo_total", nome: "Roubo (todas as modalidades)", grupo: "Roubos", nota: "Soma todas as modalidades de roubo do Anuário. Não inclui furtos." },
  { id: "roubo_transeunte", nome: "Roubo a transeunte", grupo: "Roubos", nota: AVISO_SUBTIPO },
  { id: "roubo_residencia", nome: "Roubo a residência", grupo: "Roubos", nota: AVISO_SUBTIPO },
  { id: "roubo_comercio", nome: "Roubo a estabelecimento comercial", grupo: "Roubos", nota: AVISO_SUBTIPO },
  { id: "celular_roubo", nome: "Roubo de celulares", grupo: "Roubos" },
  { id: "veiculo_roubo", nome: "Roubo de veículos", grupo: "Roubos" },
  { id: "celular_furto", nome: "Furto de celulares", grupo: "Furtos" },
  { id: "veiculo_furto", nome: "Furto de veículos", grupo: "Furtos" },
  { id: "celular_roubo_furto", nome: "Celulares: roubo + furto", grupo: "Roubos e furtos (somados)", nota: "Soma de roubo e furto de celulares. Por incluir furtos, o número pode ser maior que o do roubo (todas as modalidades)." },
  { id: "veiculo_roubo_furto", nome: "Veículos: roubo + furto", grupo: "Roubos e furtos (somados)", nota: "Soma de roubo e furto de veículos. Por incluir furtos, o número pode ser maior que o do roubo (todas as modalidades)." },
  { id: "mortes_violentas", nome: "Mortes violentas intencionais", grupo: "Violência", nota: "Série mais longa: de 2011 a 2025." },
  { id: "homicidio_doloso", nome: "Homicídio doloso (vítimas)", grupo: "Violência" },
  { id: "latrocinio", nome: "Latrocínio (vítimas)", grupo: "Violência" },
  { id: "feminicidio", nome: "Feminicídio", grupo: "Violência" },
  { id: "estupro", nome: "Vítimas de estupro e estupro de vulnerável", grupo: "Violência", nota: "Definição usada desde 2018." },
  { id: "letalidade_policial", nome: "Mortes por intervenção policial (total)", grupo: "Violência" },
  { id: "estelionato", nome: "Estelionato", grupo: "Fraude", nota: "Indicador secundário." }
];

const estado = { indicador: "roubo_total", medida: "taxa", anos: [], ufs: [] };

const INDICE = new Map();
for (const r of DADOS) INDICE.set(`${r.i}|${r.u}|${r.a}`, r);
const registro = (i, u, a) => INDICE.get(`${i}|${u}|${a}`);

const fmtTaxa = new Intl.NumberFormat("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const fmtAbs = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 0 });
const fmtPct = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 });

const SVG_NS = "http://www.w3.org/2000/svg";
const caminhos = {};
let mapaSvg = null;

function valorAno(i, u, a) {
  const r = registro(i, u, a);
  if (!r) return null;
  const v = estado.medida === "taxa" ? r.t : r.v;
  return v === null || v === undefined ? null : v;
}

function valor(i, u) {
  if (!estado.anos.length) return null;
  let soma = 0;
  for (const a of estado.anos) {
    const v = valorAno(i, u, a);
    if (v === null) return null;
    soma += v;
  }
  return soma;
}

function formatar(v) {
  if (v === null) return "sem dado";
  return (estado.medida === "taxa" ? fmtTaxa : fmtAbs).format(v);
}

function baseTaxa() {
  if (estado.indicador === "feminicidio") return "por 100 mil mulheres";
  if (estado.indicador.startsWith("veiculo_")) return "por 100 mil veículos";
  return "por 100 mil hab.";
}

function unidade() {
  const varios = estado.anos.length > 1;
  if (estado.medida === "taxa") {
    return varios ? `soma das taxas anuais, ${baseTaxa()}` : baseTaxa();
  }
  return varios ? "soma dos anos, número absoluto" : "número absoluto";
}

function rotuloAnos() {
  const a = estado.anos;
  if (a.length === 1) return String(a[0]);
  const seguidos = a.every((v, k) => k === 0 || v === a[k - 1] + 1);
  if (seguidos) return `${a[0]} a ${a[a.length - 1]}`;
  return a.slice(0, -1).join(", ") + " e " + a[a.length - 1];
}

function alertaUf(uf) {
  const notas = [];
  for (const a of estado.anos) {
    const r = registro(estado.indicador, uf, a);
    if (r && r.al) notas.push(`${a}: ${r.n}`);
  }
  return notas.join(" || ");
}

function indicadorAtual() {
  return INDICADORES.find(x => x.id === estado.indicador);
}

function anosDoIndicador() {
  const anos = new Set();
  for (const r of DADOS) if (r.i === estado.indicador) anos.add(r.a);
  return [...anos].sort((a, b) => a - b);
}

function dominio() {
  let min = Infinity, max = -Infinity;
  for (const uf of UFS) {
    const v = valor(estado.indicador, uf);
    if (v === null) continue;
    if (v < min) min = v;
    if (v > max) max = v;
  }
  return [min, max];
}

function hexParaRgb(h) {
  const s = h.replace("#", "");
  return [0, 2, 4].map(k => parseInt(s.slice(k, k + 2), 16));
}

function criarEscala() {
  const css = getComputedStyle(document.documentElement);
  const a = hexParaRgb(css.getPropertyValue("--escala-baixa").trim());
  const b = hexParaRgb(css.getPropertyValue("--escala-alta").trim());
  return t => {
    const c = a.map((x, k) => Math.round(x + (b[k] - x) * t));
    return `rgb(${c[0]}, ${c[1]}, ${c[2]})`;
  };
}

function listaUfs() {
  return UFS.map(uf => ({ uf, v: valor(estado.indicador, uf) }));
}

function percorrer(coords, fn) {
  if (typeof coords[0] === "number") fn(coords);
  else coords.forEach(c => percorrer(c, fn));
}

function construirMapa() {
  let minLon = Infinity, maxLon = -Infinity, minLat = Infinity, maxLat = -Infinity;
  for (const f of MAPA.features) {
    percorrer(f.geometry.coordinates, p => {
      if (p[0] < minLon) minLon = p[0];
      if (p[0] > maxLon) maxLon = p[0];
      if (p[1] < minLat) minLat = p[1];
      if (p[1] > maxLat) maxLat = p[1];
    });
  }
  const k = Math.cos(14 * Math.PI / 180);
  const esc = 10;
  const largura = (maxLon - minLon) * k * esc;
  const altura = (maxLat - minLat) * esc;
  const proj = p => `${((p[0] - minLon) * k * esc).toFixed(2)},${((maxLat - p[1]) * esc).toFixed(2)}`;

  mapaSvg = document.createElementNS(SVG_NS, "svg");
  mapaSvg.setAttribute("viewBox", `0 0 ${largura.toFixed(1)} ${altura.toFixed(1)}`);
  mapaSvg.setAttribute("role", "img");
  mapaSvg.setAttribute("aria-label", "Mapa do Brasil por estado");

  for (const f of MAPA.features) {
    const uf = f.properties.sigla_uf;
    if (!uf) continue;
    const g = f.geometry;
    const poligonos = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
    let d = "";
    for (const pol of poligonos) {
      for (const anel of pol) d += "M" + anel.map(proj).join("L") + "Z";
    }
    const p = document.createElementNS(SVG_NS, "path");
    p.setAttribute("d", d);
    p.setAttribute("class", "uf");
    p.addEventListener("mousemove", e => mostrarDica(e, uf));
    p.addEventListener("mouseleave", esconderDica);
    p.addEventListener("click", () => selecionar(uf));
    mapaSvg.appendChild(p);
    caminhos[uf] = p;
  }
  document.getElementById("mapa").appendChild(mapaSvg);
}

function pintarMapa() {
  const [min, max] = dominio();
  const escala = criarEscala();
  for (const uf in caminhos) {
    const v = valor(estado.indicador, uf);
    const t = max > min && v !== null ? (v - min) / (max - min) : 0;
    caminhos[uf].style.fill = v === null ? "var(--sem-dado)" : escala(t);
    caminhos[uf].classList.toggle("selecionado", estado.ufs.includes(uf));
  }
  for (const uf of estado.ufs) {
    if (caminhos[uf]) mapaSvg.appendChild(caminhos[uf]);
  }
  document.getElementById("legMin").textContent = formatar(min);
  document.getElementById("legMax").textContent = formatar(max);
}

function mostrarDica(e, uf) {
  const d = document.getElementById("dica");
  const v = valor(estado.indicador, uf);
  const extra = v !== null && (estado.medida === "taxa" || estado.anos.length > 1) ? " " + unidade() : "";
  d.innerHTML = `<strong>${NOMES_UF[uf]}</strong><br>${formatar(v)}${extra}`;
  d.hidden = false;
  d.style.left = (e.clientX + 14) + "px";
  d.style.top = (e.clientY + 14) + "px";
}

function esconderDica() {
  document.getElementById("dica").hidden = true;
}

function desenharRanking() {
  const [min, max] = dominio();
  const escala = criarEscala();
  const lista = listaUfs();
  const com = lista.filter(x => x.v !== null).sort((a, b) => b.v - a.v);
  const sem = lista.filter(x => x.v === null);

  const linha = (x, pos) => {
    const sel = estado.ufs.includes(x.uf) ? " selecionado" : "";
    const nota = alertaUf(x.uf);
    const aviso = nota ? `<span class="aviso" title="Valores nas edições: ${nota}">!</span>` : "";
    if (x.v === null) {
      return `<button type="button" class="linha${sel}" data-uf="${x.uf}">
        <span class="pos">-</span><span class="nome">${NOMES_UF[x.uf]}</span>
        <span class="trilho"></span><span class="num sem">sem dado</span></button>`;
    }
    const largura = max > 0 ? (x.v / max) * 100 : 0;
    const t = max > min ? (x.v - min) / (max - min) : 0;
    return `<button type="button" class="linha${sel}" data-uf="${x.uf}">
      <span class="pos">${pos}</span><span class="nome">${NOMES_UF[x.uf]}</span>
      <span class="trilho"><span class="preench" style="width:${largura.toFixed(1)}%;background:${escala(t)}"></span></span>
      <span class="num">${formatar(x.v)}${aviso}</span></button>`;
  };

  const html = com.map((x, i) => linha(x, i + 1)).join("") + sem.map(x => linha(x, null)).join("");
  const el = document.getElementById("ranking");
  el.innerHTML = html;
  el.querySelectorAll(".linha").forEach(b => b.addEventListener("click", () => selecionar(b.dataset.uf)));
}

function desenharKpis() {
  const i = estado.indicador;
  const rot = rotuloAnos();
  const br = valor(i, "BR");
  const lista = listaUfs().filter(x => x.v !== null).sort((a, b) => b.v - a.v);

  let detalhe;
  if (estado.anos.length === 1) {
    const ano = estado.anos[0];
    const ant = valorAno(i, "BR", ano - 1);
    detalhe = "primeiro ano da série";
    if (ant !== null && ant > 0 && br !== null) {
      const p = (br / ant - 1) * 100;
      detalhe = `${p >= 0 ? "+" : ""}${fmtPct.format(p)}% em relação a ${ano - 1}`;
    }
  } else {
    detalhe = `soma de ${estado.anos.length} anos`;
  }
  const maior = lista[0];
  const menor = lista[lista.length - 1];

  document.getElementById("kpis").innerHTML = `
    <div class="kpi"><span class="rotulo">Brasil em ${rot}</span><strong>${formatar(br)}</strong><span class="detalhe">${detalhe}</span></div>
    <div class="kpi"><span class="rotulo">Maior valor em ${rot}</span><strong>${maior ? formatar(maior.v) : "-"}</strong><span class="detalhe">${maior ? NOMES_UF[maior.uf] : ""}</span></div>
    <div class="kpi"><span class="rotulo">Menor valor em ${rot}</span><strong>${menor ? formatar(menor.v) : "-"}</strong><span class="detalhe">${menor ? NOMES_UF[menor.uf] : ""}</span></div>`;
}

function desenharLinha() {
  if (!estado.ufs.length) {
    document.getElementById("legendaLinhas").innerHTML = "";
    document.getElementById("grafLinha").innerHTML = '<p class="nota">Nenhum estado selecionado. Clique em até 3 estados no mapa ou no ranking.</p>';
    return;
  }
  const anos = anosDoIndicador();
  const series = [];
  estado.ufs.forEach((uf, k) => {
    series.push({ uf, classe: `serie-${k}`, rotulo: NOMES_UF[uf], chave: `c${k}` });
  });

  document.getElementById("legendaLinhas").innerHTML =
    series.map(s => `<span><i class="chave ${s.chave}"></i>${s.rotulo}</span>`).join("");

  const L = 760, A = 280, mE = 58, mD = 18, mT = 18, mB = 34;
  let max = 0;
  for (const s of series) {
    for (const a of anos) {
      const v = valorAno(estado.indicador, s.uf, a);
      if (v !== null && v > max) max = v;
    }
  }
  if (max === 0) max = 1;
  const topo = max * 1.08;
  const x = k => mE + (anos.length === 1 ? 0 : k * (L - mE - mD) / (anos.length - 1));
  const y = v => A - mB - (v / topo) * (A - mT - mB);
  const fmtEixo = v => (topo >= 100 ? fmtAbs : fmtTaxa).format(v);

  let svg = `<svg viewBox="0 0 ${L} ${A}" role="img" aria-label="Evolução do indicador por ano">`;
  for (let t = 0; t <= 4; t++) {
    const v = topo * t / 4;
    svg += `<line class="grade" x1="${mE}" x2="${L - mD}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}"/>`;
    svg += `<text class="eixo" x="${mE - 8}" y="${(y(v) + 4).toFixed(1)}" text-anchor="end">${fmtEixo(v)}</text>`;
  }
  const passo = anos.length > 10 ? 2 : 1;
  anos.forEach((a, k) => {
    if (k % passo === 0 || k === anos.length - 1) {
      svg += `<text class="eixo" x="${x(k).toFixed(1)}" y="${A - 10}" text-anchor="middle">${a}</text>`;
    }
  });

  for (const s of series) {
    let d = "";
    let aberto = false;
    let pontos = "";
    anos.forEach((a, k) => {
      const v = valorAno(estado.indicador, s.uf, a);
      if (v === null) { aberto = false; return; }
      d += `${aberto ? "L" : "M"}${x(k).toFixed(1)},${y(v).toFixed(1)}`;
      aberto = true;
      pontos += `<circle class="ponto ${s.classe}" cx="${x(k).toFixed(1)}" cy="${y(v).toFixed(1)}" r="3"/>`;
      if (estado.anos.includes(a)) {
        pontos += `<circle class="anel" cx="${x(k).toFixed(1)}" cy="${y(v).toFixed(1)}" r="7"/>`;
      }
    });
    svg += `<path class="linha-serie ${s.classe}" d="${d}"/>${pontos}`;
  }
  svg += "</svg>";
  document.getElementById("grafLinha").innerHTML = svg;
}

function textoDetalhe() {
  if (!estado.ufs.length) {
    return "Clique em até 3 estados no mapa ou no ranking para compará-los.";
  }
  const rot = rotuloAnos();
  const lista = listaUfs().filter(x => x.v !== null).sort((a, b) => b.v - a.v);
  const partes = estado.ufs.map(uf => {
    const atual = lista.find(x => x.uf === uf);
    if (!atual) return `<strong>${NOMES_UF[uf]}</strong>: sem dado em ${rot}.`;
    const pos = lista.indexOf(atual) + 1;
    let t = `<strong>${NOMES_UF[uf]}</strong> em ${rot}: ${formatar(atual.v)} (${pos}º maior entre ${lista.length} estados).`;
    const nota = alertaUf(uf);
    if (nota) {
      t += ` <span class="alerta-texto">Atenção: há valores que mudam mais de 50% entre edições do Anuário (${nota}). Foi usado o da edição mais recente.</span>`;
    }
    return t;
  });
  return partes.join("<br>");
}

function montarSeletor() {
  const grupos = [...new Set(INDICADORES.map(i => i.grupo))];
  document.getElementById("selIndicador").innerHTML = grupos.map(g =>
    `<optgroup label="${g}">` +
    INDICADORES.filter(i => i.grupo === g).map(i => `<option value="${i.id}">${i.nome}</option>`).join("") +
    "</optgroup>"
  ).join("");
}

function ajustarAnos() {
  const anos = anosDoIndicador();
  estado.anos = estado.anos.filter(a => anos.includes(a));
  if (!estado.anos.length) estado.anos = [anos[anos.length - 1]];
  document.getElementById("grupoAnos").innerHTML =
    anos.map(a => `<button type="button" data-ano="${a}">${a}</button>`).join("") +
    `<button type="button" data-ano="todos">Todos</button>`;
}

function selecionar(uf) {
  const k = estado.ufs.indexOf(uf);
  if (k >= 0) {
    estado.ufs.splice(k, 1);
  } else {
    if (estado.ufs.length >= MAX_ESTADOS) estado.ufs.shift();
    estado.ufs.push(uf);
  }
  atualizar();
}

function atualizar() {
  const ind = indicadorAtual();
  const rot = rotuloAnos();
  const varios = estado.anos.length > 1;
  const total = anosDoIndicador().length;

  let nota = ind.nota || "";
  if (estado.medida === "taxa" && baseTaxa() !== "por 100 mil hab.") {
    nota += (nota ? " " : "") + `Atenção: a taxa deste indicador é calculada ${baseTaxa()}, e não por habitantes. Não compare com os demais indicadores.`;
  }
  if (varios) nota += (nota ? " " : "") + "Vários anos selecionados: os valores são somados.";
  document.getElementById("notaIndicador").textContent = nota;

  document.getElementById("tituloMapa").textContent = `${ind.nome} - ${rot} (${unidade()})`;
  document.getElementById("tituloRanking").textContent = `Ranking dos estados em ${rot}`;

  let notaRanking = "";
  if (estado.medida === "absoluto") {
    notaRanking = "Números absolutos favorecem estados com mais habitantes. Para comparar estados, prefira a taxa por 100 mil.";
  }
  if (varios && estado.medida === "taxa") {
    notaRanking += (notaRanking ? " " : "") + "A taxa do período é a soma das taxas de cada ano, uma medida acumulada aproximada, porque a população muda.";
  }
  if (varios) {
    notaRanking += (notaRanking ? " " : "") + "Estados sem dado em algum dos anos escolhidos aparecem como sem dado.";
  }
  document.getElementById("notaRanking").textContent = notaRanking;

  document.querySelectorAll("#grupoAnos button").forEach(b => {
    const t = b.dataset.ano;
    const ativo = t === "todos" ? estado.anos.length === total : estado.anos.includes(Number(t));
    b.classList.toggle("ativo", ativo);
  });

  pintarMapa();
  desenharRanking();
  desenharKpis();
  desenharLinha();
  document.getElementById("textoDetalhe").innerHTML = textoDetalhe();
}

function aplicarTema(tema) {
  document.documentElement.dataset.tema = tema;
  document.getElementById("botaoTema").textContent = tema === "escuro" ? "Tema claro" : "Tema escuro";
  try { localStorage.setItem("tema", tema); } catch (e) { /* ignora */ }
}

function iniciar() {
  let tema = "claro";
  try { tema = localStorage.getItem("tema") || (window.matchMedia("(prefers-color-scheme: dark)").matches ? "escuro" : "claro"); } catch (e) { /* ignora */ }
  aplicarTema(tema);

  montarSeletor();
  construirMapa();
  ajustarAnos();

  document.getElementById("selIndicador").addEventListener("change", e => {
    estado.indicador = e.target.value;
    ajustarAnos();
    atualizar();
  });
  document.getElementById("grupoMedida").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    estado.medida = b.dataset.medida;
    document.querySelectorAll("#grupoMedida button").forEach(x => x.classList.toggle("ativo", x === b));
    atualizar();
  });
  document.getElementById("grupoAnos").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    const todos = anosDoIndicador();
    if (b.dataset.ano === "todos") {
      estado.anos = estado.anos.length === todos.length ? [todos[todos.length - 1]] : [...todos];
    } else {
      const a = Number(b.dataset.ano);
      const k = estado.anos.indexOf(a);
      if (k >= 0) {
        if (estado.anos.length > 1) estado.anos.splice(k, 1);
      } else {
        estado.anos.push(a);
        estado.anos.sort((x, y) => x - y);
      }
    }
    atualizar();
  });
  document.getElementById("botaoTema").addEventListener("click", () => {
    aplicarTema(document.documentElement.dataset.tema === "escuro" ? "claro" : "escuro");
    atualizar();
  });

  atualizar();
}

iniciar();