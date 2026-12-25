// Octópolis: o rastro. Cada linha executada vira uma foto; aqui dá para andar por elas e ver as listas com os ponteiros,
// o heap como árvore, a floresta de grupos, o grafo, a tabela e o "desenho do nado": que posição foi tocada em cada passo.
import { L, getLang } from '../jogo/i18n.js';
import { h, s } from '../jogo/ui.js';
import { colorir, rola } from './editor.js';

const T = () => getLang() === 'en' ? { v: 'true', f: 'false', n: 'none' } : { v: 'verdadeiro', f: 'falso', n: 'nada' };
const numero = x => Number.isInteger(x) ? String(x) : String(Math.round(x * 1e4) / 1e4);
function txt(v, max = 26) {
  if (v === null || v === undefined) return T().n; if (v === true) return T().v; if (v === false) return T().f;
  if (typeof v === 'number') return numero(v); if (typeof v === 'string') return `"${v}"`;
  let r;
  if (v.t === 'inf') return v.n ? '-∞' : '∞';
  if (v.t === 'lista') r = `[${v.v.map(x => txt(x, max)).join(', ')}${v.n > v.v.length ? ', …' : ''}]`;
  else if (v.t === 'reg') r = `{${Object.entries(v.v).map(([k, x]) => `${k}: ${x && x.t === 'reg' ? '…' : txt(x, max)}`).join(', ')}}`;
  else if (v.t === 'mapa') r = `{${v.v.map(([k, x]) => `${txt(k)}: ${txt(x)}`).join(', ')}}`;
  else r = `{${v.v.map(x => txt(Array.isArray(x) ? x[0] : x)).join(', ')}}`;
  return r.length > max ? r.slice(0, max - 1) + '…' : r;
}
const lista = v => v && v.t === 'lista';
const escalar = v => v === null || typeof v !== 'object' || v.t === 'inf';
const ehTabela = v => lista(v) && v.v.length > 1 && v.v.every(x => lista(x) && x.v.length === v.v[0].v?.length && x.v.length > 2 && x.v.every(escalar));

// casas em fila, com índice embaixo e os ponteiros em cima
function casas(nome, v, foto, pont, barras) {
  const itens = typeof v === 'string' ? [...v].slice(0, 60) : v.v, id = typeof v === 'string' ? 's:' + v.slice(0, 80) : v.id, n = typeof v === 'string' ? v.length : v.n;
  const lidas = new Set(), gravadas = new Set(); foto.toq.forEach(([o, i, m]) => { if (o === id) (m ? gravadas : lidas).add(i); });
  const acima = {}; for (const p of pont || []) { const x = foto.vars[p]; if (Number.isInteger(x) && x >= -1 && x <= n) (acima[x] ??= []).push(p); }
  const max = barras ? Math.max(1, ...itens.filter(x => typeof x === 'number')) : 0;
  const casa = (x, i, fora) => h('li', { class: `casa-l ${gravadas.has(i) ? 'gravou' : lidas.has(i) ? 'leu' : ''} ${fora ? 'fora' : ''}` },
    h('span', { class: 'ponta' }, (acima[i] || []).map(p => h('b', {}, p))),
    barras && !fora ? h('span', { class: 'barra-v' }, h('i', { style: `height:${Math.round(Math.max(0, x) / max * 72) + 2}px` })) : null,
    h('span', { class: 'valor' }, fora ? '' : txt(x, 18).replace(typeof v === 'string' ? /"/g : /$^/, '')), h('span', { class: 'indice' }, fora && i < 0 ? '-1' : String(i)));
  return h('div', { class: 'var-lista' }, h('p', { class: 'var-nome' }, nome, h('span', {}, n === 1 ? L('1 item', '1 item') : L(`${n} itens`, `${n} items`))),
    n || acima[0] ? rola(h('ol', { class: `casas-l ${Object.keys(acima).length ? 'com-ponta' : ''}`, tabindex: '0', 'aria-label': `${nome}: ${txt(v, 200)}` }, acima[-1] ? casa(null, -1, true) : null, itens.map((x, i) => casa(x, i)), n > itens.length ? h('li', { class: 'casa-l mais' }, '…') : acima[n] ? casa(null, n, true) : null)) : h('p', { class: 'var-vazia' }, L('vazia', 'empty')));
}
function tabela(nome, v, foto) {
  const lin = new Map(v.v.map((l, i) => [l.id, i])), leu = new Set(), gravou = new Set(); foto.toq.forEach(([o, j, m]) => { if (lin.has(o)) (m ? gravou : leu).add(lin.get(o) + ',' + j); });
  return h('div', { class: 'var-lista' }, h('p', { class: 'var-nome' }, nome, h('span', {}, L(`${v.n} linhas × ${v.v[0].n} colunas`, `${v.n} rows × ${v.v[0].n} columns`))),
    rola(h('div', { class: 'tab-r', tabindex: '0', role: 'group', 'aria-label': `${nome}: ${txt(v, 300)}` }, h('table', { class: 'tab-t' }, h('thead', {}, h('tr', {}, h('td'), v.v[0].v.map((_, j) => h('th', { scope: 'col' }, String(j))))),
      h('tbody', {}, v.v.map((l, i) => h('tr', {}, h('th', { scope: 'row' }, String(i)), l.v.map((x, j) => h('td', { class: gravou.has(i + ',' + j) ? 'gravou' : leu.has(i + ',' + j) ? 'leu' : null }, txt(x))))))))));
}
const no = (x, y, t, c = '', r = 17) => s('g', { class: `g-no ${c}` }, s('circle', { cx: x, cy: y, r }), s('text', { x, y: y + 5 }, t));
const rotuloG = (x, y, t, c = 'g-rot') => s('text', { x, y, class: c }, t);
const desenho = (nome, w, a, filhos, desc) => h('div', { class: 'var-lista' }, h('p', { class: 'var-nome' }, nome), rola(h('div', { class: 'des-r', tabindex: w > 270 ? '0' : null, role: w > 270 ? 'group' : null, 'aria-label': w > 270 ? nome : null }, s('svg', { viewBox: `0 0 ${w} ${a}`, class: 'desenho', width: Math.round(w), role: 'img', 'aria-label': `${nome}: ${desc}` }, filhos))));

function heap(nome, v, foto) { // a lista desenhada como árvore: filhos de i em 2i + 1 e 2i + 2
  const it = v.t === 'heap' ? v.v.map(x => x[0]) : v.v, n = Math.min(it.length, 31); if (!n) return null;
  const niveis = Math.floor(Math.log2(n)) + 1, w = Math.max(260, 2 ** (niveis - 1) * 44), p = i => { const k = Math.floor(Math.log2(i + 1)), j = i + 1 - 2 ** k; return [w / 2 ** k * (j + .5), 24 + k * 54]; };
  const tocou = new Map(foto.toq.filter(t => t[0] === v.id).map(t => [t[1], t[2]])), f = [];
  for (let i = 1; i < n; i++) { const [x, y] = p(i), [a, b] = p((i - 1) >> 1), ruim = typeof it[i] === 'number' && it[i] < it[(i - 1) >> 1]; f.push(s('line', { x1: a, y1: b, x2: x, y2: y, class: ruim ? 'g-ar ruim' : 'g-ar' })); }
  for (let i = 0; i < n; i++) f.push(no(...p(i), txt(it[i], 5), tocou.has(i) ? (tocou.get(i) ? 'gravou' : 'leu') : ''));
  return desenho(L(`${nome} como árvore`, `${nome} as a tree`), w, niveis * 54, f, txt(v, 160));
}
const campo = (r, a, b) => r.v[a] !== undefined ? r.v[a] : r.v[b];
function arvore(raizes, foto) {
  const pos = [], ar = []; let col = 0, fundo = 0;
  const anda = (t, k) => { if (!t || t.t !== 'reg' || k > 9) return null; const e = anda(campo(t, 'esq', 'left'), k + 1), eu = { x: 0, y: 42 + k * 56, t }; if (pos.length < 63) { eu.x = 26 + col++ * 42; pos.push(eu); } const d = anda(campo(t, 'dir', 'right'), k + 1); fundo = Math.max(fundo, k); if (e) ar.push([eu, e]); if (d) ar.push([eu, d]); return eu; };
  raizes.forEach(([, t], i) => { if (i) col += .7; anda(t, 0); }); if (!pos.length) return null;
  const nomes = {}; for (const [k, v] of Object.entries(foto.vars)) if (v && v.t === 'reg') (nomes[v.id] ??= []).push(k);
  const w = Math.max(240, col * 42 + 14), f = ar.map(([a, b]) => s('line', { x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: 'g-ar' }));
  pos.forEach(({ x, y, t }) => { f.push(no(x, y, txt(campo(t, 'chave', 'key'), 4), nomes[t.id] ? 'leu' : '')); if (nomes[t.id]) f.push(rotuloG(x, y - 21, nomes[t.id].join(', '), 'g-ponta')); const a = campo(t, 'alt', 'height'); if (typeof a === 'number') f.push(rotuloG(x + 21, y + 17, String(a), 'g-alt')); });
  return desenho(raizes.map(r => r[0]).join(', '), w, 48 + (fundo + 1) * 56 - 24, f, raizes.map(r => txt(r[1], 160)).join('; '));
}
function floresta(nome, v, foto, marca) { // cada ilha aponta para o pai; raízes em cima
  const pai = v.v, n = pai.length; if (!n) return null; const filhos = pai.map(() => []), raizes = [];
  pai.forEach((p, i) => { if (p === i || !Number.isInteger(p) || p < 0 || p >= n) raizes.push(i); else filhos[p].push(i); });
  const pos = {}, visto = new Set(); let col = 0, fundo = 0;
  const anda = (i, k) => { if (visto.has(i)) return; visto.add(i); fundo = Math.max(fundo, k); const de = col; filhos[i].forEach(c => anda(c, k + 1)); if (col === de) col++; pos[i] = [24 + (de + col - 1) / 2 * 46, 26 + k * 52]; };
  raizes.forEach(r => { anda(r, 0); col += .3; });
  const w = Math.max(220, col * 46 + 10), m = foto.vars[marca], tocou = new Map(foto.toq.filter(t => t[0] === v.id).map(t => [t[1], t[2]])), f = [];
  pai.forEach((p, i) => { if (pos[i] && pos[p] && p !== i) f.push(s('line', { x1: pos[i][0], y1: pos[i][1], x2: pos[p][0], y2: pos[p][1], class: 'g-ar' })); });
  Object.entries(pos).forEach(([i, [x, y]]) => f.push(no(x, y, i, `${raizes.includes(+i) ? 'raiz' : ''} ${tocou.has(+i) ? (tocou.get(+i) ? 'gravou' : 'leu') : ''} ${m === +i ? 'aqui' : ''}`)));
  return desenho(L('os grupos', 'the groups'), w, 40 + (fundo + 1) * 52, f, txt(v, 160));
}
function grafo(nome, v, foto, tipo, marca) {
  const ar = []; let n = 0; const tocadas = new Set(foto.toq.map(t => t[0]));
  if (tipo === 'vizinhos') { n = v.n; v.v.forEach((l, a) => l.v?.forEach(e => { const [b, w] = e.v || []; if (a < b || !v.v[b]?.v.some(x => x.v?.[0] === a)) ar.push([w, a, b, tocadas.has(e.id)]); else if (tocadas.has(e.id)) { const q = ar.find(z => z[1] === b && z[2] === a); if (q) q[3] = true; } })); }
  else { v.v.forEach(e => { if (lista(e) && e.v.length === 3) { ar.push([...e.v, tocadas.has(e.id)]); n = Math.max(n, e.v[1] + 1, e.v[2] + 1); } }); if (Number.isInteger(foto.vars.n) && foto.vars.n < 40) n = Math.max(n, foto.vars.n); }
  if (!n || n > 16) return null;
  const R = Math.min(120, 46 + n * 13), cx = R + 44, cy = R + 30, p = i => n === 1 ? [cx, cy] : [cx + R * 1.18 * Math.sin(i / n * 2 * Math.PI), cy - R * Math.cos(i / n * 2 * Math.PI)], f = [];
  const mv = foto.vars[marca], dentro = new Set(mv && mv.v ? mv.v.filter(x => typeof x === 'number') : []), fech = foto.vars[L('fechado', 'closed')] || foto.vars[L('visto', 'visited')]; if (lista(fech)) fech.v.forEach((x, i) => x === true && dentro.add(i));
  const pares = {};
  ar.forEach(([w, a, b, viva]) => { const [x1, y1] = p(a), [x2, y2] = p(b), d = Math.hypot(x2 - x1, y2 - y1) || 1, k = [a, b].sort().join(), q = pares[k] = (pares[k] || 0) + 1, dobra = tipo === 'setas' || q > 1 ? 14 * (q > 1 ? q : 1) : 0, mx = (x1 + x2) / 2 - (y2 - y1) / d * dobra, my = (y1 + y2) / 2 + (x2 - x1) / d * dobra;
    if (a === b) { f.push(s('circle', { cx: x1 + 18, cy: y1 - 18, r: 12, class: `g-ar ${viva ? 'viva' : ''}` }), rotuloG(x1 + 34, y1 - 26, txt(w), 'g-peso')); return; }
    f.push(s('path', { d: `M${x1} ${y1}Q${mx} ${my} ${x2} ${y2}`, class: `g-ar ${viva ? 'viva' : ''} ${w < 0 ? 'neg' : ''}` }));
    if (tipo === 'setas') { const vx = x2 - mx, vy = y2 - my, l = Math.hypot(vx, vy), ux = vx / l, uy = vy / l, tx2 = x2 - ux * 18, ty2 = y2 - uy * 18; f.push(s('path', { d: `M${tx2} ${ty2}l${-ux * 11 - uy * 6} ${-uy * 11 + ux * 6}l${uy * 12} ${-ux * 12}z`, class: `g-seta ${viva ? 'viva' : ''} ${w < 0 ? 'neg' : ''}` })); }
    const lx = (x1 + x2) / 4 + mx / 2, ly = (y1 + y2) / 4 + my / 2; f.push(s('g', { class: `g-custo ${viva ? 'viva' : ''}` }, s('rect', { x: lx - 14, y: ly - 11, width: 28, height: 21, rx: 6 }), s('text', { x: lx, y: ly + 5 }, txt(w)))); });
  const dist = foto.vars.dist;
  for (let i = 0; i < n; i++) { const [x, y] = p(i); f.push(no(x, y, String(i), dentro.has(i) ? 'dentro' : '')); if (lista(dist) && dist.v[i] !== undefined) f.push(rotuloG(x + (Math.sin(i / n * 2 * Math.PI) >= -.1 ? 23 : -23), y + 5, txt(dist.v[i]), `g-dist ${Math.sin(i / n * 2 * Math.PI) >= -.1 ? '' : 'esq'}`)); }
  return desenho(L('o mapa', 'the map'), cx + R * 1.18 + 44, cy + R + 28, f, txt(v, 200));
}
function outros(nome, v) {
  const tipo = { mapa: L('mapa', 'map'), conj: L('conjunto', 'set'), fila: L('fila', 'queue'), heap: 'heap', reg: L('registro', 'record') }[v.t], itens = v.t === 'reg' ? Object.entries(v.v) : v.v;
  return h('div', { class: 'var-lista' }, h('p', { class: 'var-nome' }, nome, h('span', {}, tipo)), itens.length ? h('ul', { class: `saco saco-${v.t}`, tabindex: '0', 'aria-label': nome }, itens.map(x => h('li', {}, v.t === 'mapa' || v.t === 'reg' || v.t === 'heap' ? [h('b', {}, v.t === 'reg' ? x[0] : txt(x[0])), x[1] === null && v.t === 'heap' ? '' : ' ' + txt(x[1])] : txt(x)))) : h('p', { class: 'var-vazia' }, L('vazio', 'empty')));
}

// O desenho do nado: uma coluna por passo, uma altura por posição. A forma do algoritmo aparece inteira.
function nado(passos, aoIr) {
  const conta = new Map(); passos.forEach(p => p.toq.forEach(([o, i]) => { if (typeof i === 'number') { const c = conta.get(o) || { n: 0, max: 0, id: o }; c.n++; c.max = Math.max(c.max, i); conta.set(o, c); } }));
  const alvo = [...conta.values()].filter(c => c.max > 1).sort((a, b) => b.n - a.n)[0]; if (!alvo || alvo.n < 6) return null;
  let nome = ''; for (const p of passos) { for (const [k, v] of Object.entries(p.vars)) if ((typeof v === 'string' ? 's:' + v.slice(0, 80) : v?.id) === alvo.id) { nome = k; break; } if (nome) break; }
  const W = 640, A = 108, N = passos.length, px = k => 8 + k / Math.max(1, N - 1) * (W - 16), py = i => A - 10 - i / Math.max(1, alvo.max) * (A - 22), g = [], cur = s('line', { x1: 8, x2: 8, y1: 2, y2: A - 2, class: 'nado-agora' });
  passos.forEach((p, k) => p.toq.forEach(([o, i, m]) => { if (o === alvo.id && g.length < 1600) g.push(s('rect', { x: (px(k) - 2.4).toFixed(1), y: (py(i) - 2.4).toFixed(1), width: 4.8, height: 4.8, transform: `rotate(45 ${px(k).toFixed(1)} ${py(i).toFixed(1)})`, class: m ? 'n-g' : 'n-l' })); }));
  const svg = s('svg', { viewBox: `0 0 ${W} ${A}`, class: 'nado', 'aria-hidden': 'true', preserveAspectRatio: 'none', onclick: e => { const b = svg.getBoundingClientRect(); aoIr(Math.round(Math.max(0, Math.min(1, ((e.clientX - b.left) / b.width * W - 8) / (W - 16))) * (N - 1))); } }, g, cur);
  return { el: h('figure', { class: 'nado-q' }, svg, h('figcaption', {}, L('O desenho do nado', 'The swim drawing'), h('span', {}, L(`posições de ${nome || 'a lista'} tocadas em cada passo: `, `positions of ${nome || 'the list'} touched at each step: `), h('i', { class: 'p-l' }), L('leu ', 'read '), h('i', { class: 'p-g' }), L('gravou', 'wrote')))), ir: k => { cur.setAttribute('x1', px(k)); cur.setAttribute('x2', px(k)); } };
}

// r = saída de rastrear(); opções: { codigo, des (como desenhar), aoLinha(linha) }
export function tocador(r, { codigo, des, aoLinha }) {
  const P = r.passos, linhas = codigo.trimEnd().split('\n'), dela = f => f.lin <= linhas.length; let k = 0, toca = null;
  const palco = h('div', { class: 'r-palco' }), faixa = h('p', { class: 'r-linha' }), pilha = h('div', { class: 'r-pilha' }), cont = h('span', { class: 'r-cont' });
  const cursor = h('input', { type: 'range', class: 'r-cursor', min: 0, max: Math.max(0, P.length - 1), value: 0, 'aria-label': L('Passo do rastro', 'Trace step'), oninput: e => { parar(); ir(+e.target.value); } });
  const bot = (rot, d, f) => h('button', { type: 'button', class: 'r-bot', 'aria-label': rot, title: rot, onclick: f }, s('svg', { viewBox: '0 0 24 24', 'aria-hidden': 'true' }, s('path', { d, fill: 'currentColor' })));
  const PLAY = 'M7 4l13 8-13 8z', PAUSA = 'M6 5h4v14H6zM14 5h4v14h-4z';
  const play = bot(L('Tocar', 'Play'), PLAY, () => { if (toca) return parar(); if (k >= P.length - 1) ir(0); play.setAttribute('aria-label', L('Pausar', 'Pause')); play.querySelector('path').setAttribute('d', PAUSA); toca = setInterval(() => { if (!palco.isConnected || k >= P.length - 1) return parar(); ir(k + 1); }, P.length > 120 ? 160 : 480); });
  function parar() { clearInterval(toca); toca = null; play.setAttribute('aria-label', L('Tocar', 'Play')); play.querySelector('path').setAttribute('d', PLAY); }
  const nd = nado(P, x => { parar(); ir(x); });
  function ir(x) {
    k = Math.max(0, Math.min(P.length - 1, x)); const f = P[k]; if (!f) return;
    cursor.value = k; cursor.setAttribute('aria-valuetext', L(`passo ${k + 1} de ${P.length}`, `step ${k + 1} of ${P.length}`)); cont.textContent = `${k + 1}/${P.length}`; nd?.ir(k); aoLinha?.(dela(f) ? f.lin : 0);
    const extra = 'ret' in f ? L(` devolve ${txt(f.ret, 60)}`, ` returns ${txt(f.ret, 60)}`) : typeof f.cond === 'boolean' ? (f.cond ? L(' sim', ' yes') : L(' não', ' no')) : '';
    faixa.replaceChildren(...(dela(f) ? [h('b', {}, L(`Linha ${f.lin}`, `Line ${f.lin}`)), h('code', {}, colorir(linhas[f.lin - 1].trim().replace(/\s*#.*/, '')))] : [h('b', {}, L('Preparação da prova', 'Test set-up'))]), extra && dela(f) ? h('span', { class: `r-extra ${f.cond === false ? 'nao' : ''}` }, extra) : '');
    pilha.replaceChildren(...(f.pilha || []).map(c => h('span', {}, c)));
    const V = f.vars, blocos = [], usados = new Set(), sol = [];
    if (des?.tipo === 'arvore') { const rs = Object.entries(V).filter(([, v]) => v?.t === 'reg'); const raizes = rs.filter(([a, v]) => !rs.some(([b, w]) => a !== b && w.id !== v.id && contem(w, v.id))).filter(([, v], i, t) => t.findIndex(z => z[1].id === v.id) === i); rs.forEach(z => usados.add(z[0])); const a = arvore(raizes, f); if (a) blocos.push(a); }
    const v = des && V[des.de];
    if (v) { const d = { heap: () => v.t === 'heap' || lista(v) ? heap(des.de, v, f) : null, floresta: () => lista(v) && floresta(des.de, v, f, des.marca), grafo: () => lista(v) && grafo(des.de, v, f, 'grafo', des.marca), setas: () => lista(v) && grafo(des.de, v, f, 'setas', des.marca), vizinhos: () => lista(v) && grafo(des.de, v, f, 'vizinhos', des.marca) }[des.tipo]?.(); if (d) { blocos.push(d); if (['grafo', 'setas', 'vizinhos'].includes(des.tipo) || v.t === 'heap') usados.add(des.de); } }
    const ord = Object.entries(V).sort((a, b) => (b[0] === des?.de) - (a[0] === des?.de));
    for (const [nome, x] of ord) {
      if (usados.has(nome) || x === undefined) continue;
      const pont = r.ponteiros?.[nome];
      if (typeof x === 'string' && pont && x.length > 1) blocos.push(casas(nome, x, f, pont));
      else if (escalar(x)) sol.push([nome, x]);
      else if (ehTabela(x)) blocos.push(tabela(nome, x, f));
      else if (lista(x)) blocos.push(casas(nome, x, f, pont, des?.tipo === 'barras' && des.de === nome));
      else blocos.push(outros(nome, x));
    }
    palco.replaceChildren(...(sol.length ? [h('dl', { class: 'soltas' }, sol.map(([n, x]) => h('div', { class: k && P[k - 1].prof === f.prof && JSON.stringify(P[k - 1].vars[n]) !== JSON.stringify(x) ? 'mudou' : null }, h('dt', {}, n), h('dd', {}, txt(x)))))] : []), ...blocos);
  }
  const contem = (w, id) => w && w.t === 'reg' && Object.values(w.v).some(x => x?.t === 'reg' && (x.id === id || contem(x, id)));
  const el = h('div', { class: 'tocador' },
    h('div', { class: 'r-ctrl', role: 'group', 'aria-label': L('Andar pelo rastro', 'Move through the trace') }, bot(L('Voltar ao começo', 'Back to the start'), 'M5 5h3v14H5zM20 5v14L9 12z', () => { parar(); ir(0); }), bot(L('Um passo para trás', 'One step back'), 'M17 4v16L6 12z', () => { parar(); ir(k - 1); }), play, bot(L('Um passo à frente', 'One step forward'), 'M7 4l11 8-11 8z M18 4h1v16h-1z', () => { parar(); ir(k + 1); }), bot(L('Ir ao fim', 'Go to the end'), 'M4 5v14l11-7zM16 5h3v14h-3z', () => { parar(); ir(P.length - 1); }), h('span', { class: 'r-barra' }, cursor, cont)),
    faixa, pilha, palco, nd?.el,
    r.cortado ? h('p', { class: 'small' }, L(`O rastro guarda os ${P.length} primeiros passos. O programa continuou depois deles.`, `The trace keeps the first ${P.length} steps. The program went on after them.`)) : null);
  if (P.length) ir(Math.max(0, P.findIndex(dela))); else palco.append(h('p', { class: 'var-vazia' }, L('Nenhum passo para mostrar.', 'No steps to show.')));
  return { el, ir, parar, fim: () => ir(P.length - 1) };
}
export { txt };
