// Octopus.alg: conquistas. Celebram competências que o próprio jogo consegue observar (concluir um mundo,
// prever bem antes de rodar, acertar sem errar, revisar). Não liberam nada: XP e selos não substituem domínio.
import { L } from './i18n.js';
import { h } from './ui.js';

const doMundo = (no, cor, icone, nome, desc) => ({
  id: `mundo-${no}`, cor, icone, nome, desc,
  medir: (C, st) => {
    const m = C.mundos.find(x => x.numero === no);
    const ids = m ? [...(m.licoes || []), m.desafio].filter(id => id && !C.licoes?.[id]?.extra) : [];
    return { feitos: ids.filter(id => st.licoes[id]?.concluida).length, total: ids.length };
  },
});

export const CONQUISTAS = [
  doMundo('01', '#C2477A', 'M4 6h6v4H4zM14 14h6v4h-6zM10 8h4v8M7 10v8h7',
    { pt: 'Primeiros passos', en: 'First steps' },
    { pt: 'Concluiu o Mundo 01: passos, estado e invariantes.', en: 'Completed World 01: steps, state and invariants.' }),
  doMundo('02', '#A86A0E', 'M3 20h18M5 20c3-1 6-4 8-8s3-7 6-8',
    { pt: 'Medidor de esforço', en: 'Effort meter' },
    { pt: 'Concluiu o Mundo 02: contar passos e o O grande.', en: 'Completed World 02: counting steps and Big O.' }),
  doMundo('03', '#178077', 'M3 8h4v8H3zM10 8h4v8h-4zM17 8h4v8h-4z',
    { pt: 'Prateleira em ordem', en: 'Tidy shelf' },
    { pt: 'Concluiu o Mundo 03: vetores e listas encadeadas.', en: 'Completed World 03: arrays and linked lists.' }),
  doMundo('04', '#6D4FC4', 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM16 16l5 5',
    { pt: 'Caçador de chaves', en: 'Key hunter' },
    { pt: 'Concluiu o Mundo 04: busca linear e busca binária.', en: 'Completed World 04: linear and binary search.' }),
  doMundo('05', '#C25A3E', 'M6 18h12v3H6zM6 13h12v3H6zM6 8h12v3H6z',
    { pt: 'Torre de pedidos', en: 'Request tower' },
    { pt: 'Concluiu o Mundo 05: pilhas, filas e deques.', en: 'Completed World 05: stacks, queues and deques.' }),
  doMundo('06', '#2E7F9C', 'M9 4L7 20M17 4l-2 16M4 9h16M3 15h16',
    { pt: 'Voz da caverna', en: 'Voice of the cave' },
    { pt: 'Concluiu o Mundo 06: tabelas hash, conjuntos e mapas.', en: 'Completed World 06: hash tables, sets and maps.' }),
  doMundo('07', '#1E8A6C', 'M5 20v-4M10 20v-8M15 20v-11M20 20V5',
    { pt: 'Domador da correnteza', en: 'Current tamer' },
    { pt: 'Concluiu o Mundo 07: seleção, inserção, merge sort e quicksort.', en: 'Completed World 07: selection, insertion, merge sort and quicksort.' }),
  doMundo('08', '#A8741A', 'M4 4h16v16H4zM8 8h8v8H8zM11 11h2v2h-2z',
    { pt: 'Espiral sem fim (que tem fim)', en: 'Endless spiral (that ends)' },
    { pt: 'Concluiu o Mundo 08: recursão, pilha de chamadas e memoização.', en: 'Completed World 08: recursion, the call stack and memoization.' }),
  doMundo('09', '#B23C6E', 'M12 3v5M12 8l-6 6M12 8l6 6M6 14v5M18 14v5',
    { pt: 'Guardião do bosque', en: 'Grove keeper' },
    { pt: 'Concluiu o Mundo 09: árvores, percursos, árvores de busca e heaps.', en: 'Completed World 09: trees, traversals, search trees and heaps.' }),
  doMundo('10', '#B5651D', 'M5 6l7 6M19 5l-7 7M12 12l-6 7M12 12l7 7',
    { pt: 'Cartógrafo das fontes', en: 'Spring cartographer' },
    { pt: 'Concluiu o Mundo 10: grafos, BFS, DFS e Dijkstra.', en: 'Completed World 10: graphs, BFS, DFS and Dijkstra.' }),
  doMundo('11', '#4A5FC2', 'M3 20V14l6-4 4 3 8-8M9 10V4h5l-1.5 2 1.5 2H9',
    { pt: 'Chefe da expedição', en: 'Expedition leader' },
    { pt: 'Concluiu o Mundo 11: guloso, programação dinâmica e backtracking.', en: 'Completed World 11: greedy, dynamic programming and backtracking.' }),
  doMundo('12', '#7B4FB0', 'M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM8.5 12l2.5 2.5L16 9',
    { pt: 'Defensor da fossa', en: 'Trench defender' },
    { pt: 'Concluiu o Mundo 12: invariantes, casos de borda, custos e defesa de soluções.', en: 'Completed World 12: invariants, edge cases, costs and defending solutions.' }),
  {
    id: 'previsor', cor: '#2E7FA8', icone: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z',
    nome: { pt: 'Olho de polvo', en: 'Octopus eye' },
    desc: { pt: 'Acertou 8 previsões antes de rodar a bancada.', en: 'Got 8 predictions right before running the bench.' },
    medir: (C, st) => ({ feitos: Math.min((st.previsoes || []).filter(p => p.certa).length, 8), total: 8 }),
  },
  {
    id: 'surpresa', cor: '#8A4FA0', icone: 'M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M18 6l-2.5 2.5M8.5 15.5L6 18',
    nome: { pt: 'Mudou de ideia', en: 'Changed your mind' },
    desc: { pt: 'Teve certeza, viu que não era bem assim e seguiu em frente. Duas vezes.', en: 'Was sure, saw it was not quite so, and carried on. Twice.' },
    medir: (C, st) => ({ feitos: Math.min((st.previsoes || []).filter(p => p.conf === 3 && !p.certa).length, 2), total: 2 }),
  },
  {
    id: 'limpo', cor: '#B0466A', icone: 'M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6-4.5-4.2 6.1-.7z',
    nome: { pt: 'Sem tinta derramada', en: 'No ink spilled' },
    desc: { pt: 'Concluiu 5 lições sem errar nenhuma resposta.', en: 'Completed 5 lessons without a single wrong answer.' },
    medir: (C, st) => ({ feitos: Math.min(Object.values(st.licoes).filter(r => r.concluida && r.semErro).length, 5), total: 5 }),
  },
  {
    id: 'memoria', cor: '#2F7D6B', icone: 'M4 12a8 8 0 1 0 2.3-5.7M4 4v4h4M12 8v4l3 2',
    nome: { pt: 'Memória de oito braços', en: 'Eight-armed memory' },
    desc: { pt: 'Fez a revisão em 3 dias diferentes.', en: 'Did the review on 3 different days.' },
    medir: (C, st) => ({ feitos: Math.min((st.revisoes || []).length, 3), total: 3 }),
  },
];

export function calcularConquistas(C, st) {
  return CONQUISTAS.map(c => {
    const { feitos, total } = c.medir(C, st);
    return { ...c, feitos, total, ganha: total > 0 && feitos >= total };
  });
}
export const idsGanhas = (C, st) => new Set(calcularConquistas(C, st).filter(c => c.ganha).map(c => c.id));
export const novasDesde = (C, st, antes) => calcularConquistas(C, st).filter(c => c.ganha && !antes.has(c.id));

export function seloSVG(c, ganha = true) {
  const NS = 'http://www.w3.org/2000/svg';
  const s = document.createElementNS(NS, 'svg');
  s.setAttribute('viewBox', '0 0 48 48'); s.setAttribute('aria-hidden', 'true'); s.setAttribute('class', 'selo-svg');
  const el = (pai, tag, attrs) => { const e = document.createElementNS(NS, tag); Object.entries(attrs).forEach(([k, v]) => e.setAttribute(k, v)); pai.append(e); return e; };
  const claro = '#FBF6F2';
  el(s, 'path', { d: 'M24 2l19 11v22L24 46 5 35V13z', fill: ganha ? c.cor : 'none', stroke: ganha ? c.cor : 'currentColor', 'stroke-width': 2, 'stroke-dasharray': ganha ? '' : '4 4', opacity: ganha ? 1 : 0.5 });
  el(s, 'path', { d: 'M24 7l15 8.7v16.6L24 41 9 32.3V15.7z', fill: 'none', stroke: ganha ? claro : 'currentColor', 'stroke-width': 1, opacity: ganha ? 0.55 : 0.3 });
  const g = el(s, 'g', { transform: 'translate(12 12)', fill: 'none', stroke: ganha ? claro : 'currentColor', 'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', opacity: ganha ? 1 : 0.5 });
  el(g, 'path', { d: c.icone });
  return s;
}

const rotuloProgresso = c => c.ganha ? L('Conquistada', 'Earned') : L(`${c.feitos} de ${c.total}`, `${c.feitos} of ${c.total}`);

// Seção do mapa com todas as conquistas e quanto falta para cada uma
export function secaoConquistas(C, st) {
  const lista = calcularConquistas(C, st);
  const n = lista.filter(c => c.ganha).length;
  return h('section', { class: 'conquistas', 'aria-labelledby': 'conq-t' },
    h('div', { class: 'conq-cab' }, h('h2', { id: 'conq-t' }, L('Conquistas', 'Achievements')),
      h('p', { class: 'small' }, L(`${n} de ${lista.length}. Marcam o caminho; não liberam nada.`, `${n} of ${lista.length}. They mark the path; they don't unlock anything.`))),
    h('ul', { class: 'conq-lista' }, lista.map(c => h('li', { class: `conq ${c.ganha ? 'ganha' : ''}` },
      seloSVG(c, c.ganha),
      h('div', {}, h('b', {}, L(c.nome.pt, c.nome.en)), h('p', {}, L(c.desc.pt, c.desc.en)),
        h('p', { class: 'conq-prog' }, rotuloProgresso(c),
          c.ganha ? null : h('progress', { class: 'barra', max: c.total, value: c.feitos, 'aria-hidden': 'true' })))))));
}

// Cartão que aparece quando uma conquista nova chega (fim de missão ou de revisão)
export function avisoNovas(novas) {
  if (!novas.length) return null;
  return h('div', { class: 'conq-nova', role: 'status' },
    ...novas.map(c => h('div', { class: 'conq-nova-item' }, seloSVG(c, true),
      h('div', {}, h('p', { class: 'kicker' }, L('Nova conquista', 'New achievement')), h('b', {}, L(c.nome.pt, c.nome.en)), h('p', {}, L(c.desc.pt, c.desc.en))))));
}
