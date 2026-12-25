// Octópolis: o editor do pseudocódigo. Uma área de texto comum (leitor de tela, teclado do celular e desfazer funcionam),
// com as cores desenhadas numa camada atrás, números de linha e a faixa da linha em execução ou com erro.
import { L } from '../jogo/i18n.js';
import { h } from '../jogo/ui.js';

const CHAVES = new Set('se senao enquanto para cada de ate passo repita vezes funcao devolva mostre pare continue garanta e ou nao em div mod if else while for each from to step repeat times function return show break continue assert and or not in'.split(' '));
const VALORES = new Set('verdadeiro falso nada infinito true false none infinity'.split(' '));
const PRONTAS = new Set('tamanho acrescente retire retire_frente insira remova troque lista tabela mapa conjunto fila heap ponha tire_menor pedaco copie ordenada invertida minimo maximo soma abs piso teto log2 chaves codigo texto size append pop pop_front insert remove swap list table map set queue push pop_min slice copy sorted reversed min max sum floor ceil keys code text'.split(' '));
const semAcento = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const PECA = /(#[^\n]*)|("[^"\n]*"?)|(___)|(\d+(?:\.\d+)?)|([\p{L}_][\p{L}\p{N}_]*)|(<-|←|[≤≥≠×=<>+\-*/]+)|(\s+)|(.)/gu;

// Código colorido, sem HTML vindo de texto: cada peça é um <span>
export function colorir(txt) {
  const f = document.createDocumentFragment();
  for (const [t, com, str, vao, num, nome, op] of txt.matchAll(PECA)) {
    const n = nome && semAcento(nome), c = com ? 'c-com' : str ? 'c-str' : vao ? 'c-vao' : num ? 'c-num' : op ? 'c-op' : nome ? (CHAVES.has(n) ? 'c-chave' : VALORES.has(n) ? 'c-num' : PRONTAS.has(n) ? 'c-pronta' : null) : null;
    f.append(c ? h('span', { class: c }, t) : t);
  }
  return f;
}
// Um trecho só para ler, com números de linha. Devolve { el, marcar(linha) }
export function codigoLido(txt, rotulo, numeros = true) {
  const linhas = txt.replace(/\n$/, '').split('\n').map((l, i) => h('span', { class: 'cl', 'data-l': i + 1 }, numeros ? h('span', { class: 'cl-n', 'aria-hidden': 'true' }, String(i + 1)) : null, h('span', { class: 'cl-t' }, colorir(l), '\n')));
  const el = h('pre', { class: `codigo ${numeros ? '' : 'sem-n'}`, tabindex: '0', role: 'region', 'aria-label': rotulo || L('Programa', 'Program') }, h('code', {}, linhas));
  rola(el); return { el, marcar: n => linhas.forEach((l, i) => l.classList.toggle('agora', i + 1 === n)) };
}

// Uma área que rola de lado esmaece na borda em que ainda há conteúdo: a linha comprida não parece cortada
const olho = typeof ResizeObserver === 'function' ? new ResizeObserver(es => es.forEach(e => (e.target.dataset.rola !== undefined ? e.target : e.target.parentElement)?.dispatchEvent(new Event('medir')))) : null;
export function rola(el) {
  const medir = () => { const sobra = el.scrollWidth - el.clientWidth; el.dataset.rola = sobra < 3 ? '' : (el.scrollLeft > 2 ? 'e' : '') + (el.scrollLeft < sobra - 2 ? 'd' : ''); };
  el.dataset.rola = ''; el.addEventListener('scroll', medir, { passive: true }); el.addEventListener('medir', medir);
  olho?.observe(el); if (el.firstElementChild) olho?.observe(el.firstElementChild);
  return el;
}

const SIMBOLOS = [['←', 'recebe', 'gets'], ['≤', 'menor ou igual', 'less than or equal'], ['≥', 'maior ou igual', 'greater than or equal'], ['≠', 'diferente', 'not equal'], ['×', 'vezes', 'times'], ['[ ]', 'colchetes', 'brackets'], [':', 'dois-pontos', 'colon']];

export function editor({ valor, rotulo, aoMudar, aoConferir, linhas = 8, simples = false, descrito }) {
  const cor = h('pre', { class: 'ed-cor', 'aria-hidden': 'true' }), nums = h('div', { class: 'ed-num', 'aria-hidden': 'true' }), faixa = h('div', { class: 'ed-faixa', hidden: true });
  const area = h('textarea', { class: 'ed-txt', spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off', autocorrect: 'off', wrap: 'off', 'aria-label': rotulo, 'aria-describedby': descrito || null });
  const rolagem = rola(h('div', { class: 'ed-area' }, h('div', { class: 'ed-folha' }, faixa, cor, area)));
  let solto = false, marcada = 0;
  const pintar = () => {
    cor.replaceChildren(colorir(area.value), '\n');
    const n = Math.max(linhas, area.value.split('\n').length); area.rows = n;
    if (nums.childElementCount !== n) nums.replaceChildren(...Array.from({ length: n }, (_, i) => h('span', {}, String(i + 1))));
    marcar(marcada, faixa.dataset.tipo);
  };
  function marcar(n, tipo = 'agora') {
    marcada = n || 0; faixa.hidden = !n; faixa.dataset.tipo = tipo || 'agora';
    [...nums.children].forEach((x, i) => { x.className = i + 1 === n ? 'm-' + tipo : ''; });
    if (n) faixa.style.setProperty('--l', n - 1);
  }
  // escreve no lugar do cursor sem perder o desfazer
  const escrever = t => { area.focus(); if (!document.execCommand('insertText', false, t)) { area.setRangeText(t, area.selectionStart, area.selectionEnd, 'end'); area.dispatchEvent(new Event('input')); } };
  function recuar(volta) {
    const v = area.value, a = area.selectionStart, b = area.selectionEnd, ini = v.lastIndexOf('\n', a - 1) + 1;
    if (!volta && a === b) return escrever('  ');
    const fim = v.indexOf('\n', Math.max(a, b - 1)), ate = fim < 0 ? v.length : fim, txt = v.slice(ini, ate), novo = txt.split('\n').map(l => volta ? l.replace(/^ {1,2}/, '') : '  ' + l).join('\n');
    if (novo === txt) return;
    area.setSelectionRange(ini, ate); escrever(novo);
    if (a === b) { const p = Math.max(ini, a - (txt.length - novo.length)); area.setSelectionRange(p, p); } else area.setSelectionRange(ini, ini + novo.length);
  }
  area.addEventListener('input', () => { if (marcada) marcar(0); pintar(); aoMudar?.(area.value); });
  area.addEventListener('blur', () => { solto = false; });
  area.addEventListener('keydown', e => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); aoConferir?.(); return; }
    if (e.key === 'Escape') { solto = true; return; } // Esc e depois Tab: sai do editor
    if (simples || e.isComposing) return;
    if (e.key === 'Tab' && !solto && !e.ctrlKey && !e.altKey) { e.preventDefault(); recuar(e.shiftKey); return; }
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault(); const l = area.value.slice(0, area.selectionStart).split('\n').at(-1), r = l.match(/^ */)[0];
      escrever('\n' + r + (/:\s*(#.*)?$/.test(l) ? '  ' : '')); return;
    }
    if (e.key === 'Backspace' && area.selectionStart === area.selectionEnd) { const p = area.selectionStart, l = area.value.slice(0, p).split('\n').at(-1); if (l.length > 1 && /^ +$/.test(l) && l.length % 2 === 0) { e.preventDefault(); area.setSelectionRange(p - 2, p); if (!document.execCommand('delete')) { area.setRangeText(''); area.dispatchEvent(new Event('input')); } } }
    solto = false;
  });
  const barra = h('div', { class: 'ed-barra', role: 'group', 'aria-label': L('Símbolos', 'Symbols') },
    SIMBOLOS.slice(0, simples ? 5 : 7).map(([c, pt, en]) => h('button', { type: 'button', class: 'ed-tecla', 'aria-label': L(pt, en), title: L(pt, en), onpointerdown: e => e.preventDefault(), onclick: () => { if (c === '[ ]') { escrever('[]'); area.setSelectionRange(area.selectionStart - 1, area.selectionStart - 1); } else escrever(c === ':' ? ':' : /\s$/.test(area.value.slice(0, area.selectionStart)) || !area.value ? c + ' ' : ` ${c} `); } }, c)),
    simples ? null : [['⇥', L('Recuar a linha', 'Indent the line'), false], ['⇤', L('Tirar o recuo', 'Unindent the line'), true]].map(([c, r, volta]) => h('button', { type: 'button', class: 'ed-tecla', 'aria-label': r, title: r, onpointerdown: e => e.preventDefault(), onclick: () => recuar(volta) }, c)));
  rola(barra); const el = h('div', { class: `ed ${simples ? 'simples' : ''}` }, barra, h('div', { class: 'ed-corpo' }, simples ? null : nums, rolagem));
  area.value = valor; pintar();
  return { el, area, marcar, valor: () => area.value, por(v) { area.focus(); area.select(); escrever(v); area.setSelectionRange(0, 0); if (area.value !== v) { area.value = v; area.dispatchEvent(new Event('input')); } } };
}
