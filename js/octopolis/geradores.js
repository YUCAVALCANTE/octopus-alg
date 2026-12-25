// Octópolis: as entradas sorteadas das provas e os conferentes dos exercícios que aceitam mais de uma resposta.
// Cada gerador recebe (n, r) e devolve { args, t }: r() sorteia de 0 a 1; t é o tamanho que entra na conta do limite.
import { Registro, Mapa, iguais, copiar } from './lingua.js';

export const sorteador = semente => { let a = semente >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const de = (r, a, b) => a + Math.floor(r() * (b - a + 1));
const lista = (n, f) => Array.from({ length: n }, (_, i) => f(i));
const num = (a, b) => a - b;
const mistura = (v, r) => { const a = v.slice(); for (let i = a.length - 1; i > 0; i--) { const j = de(r, 0, i); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const PAL = ['alga', 'boia', 'coral', 'duna', 'enguia', 'farol', 'gruta', 'ilha', 'jangada', 'krill', 'lula', 'mare', 'nautilo', 'onda', 'polvo', 'quilha'];

// grafo sem direção, com árvore geradora ao acaso e mais algumas arestas: [custo, a, b]
function rede(n, r, extra, conexo = true, max = 20) {
  const as = [], ordem = mistura(lista(n, i => i), r);
  for (let i = 1; i < n; i++) if (conexo || r() < .7) as.push([de(r, 1, max), ordem[de(r, 0, i - 1)], ordem[i]]);
  for (let k = 0; k < extra && n > 1; k++) { const a = de(r, 0, n - 1), b = de(r, 0, n - 1); if (a !== b) as.push([de(r, 1, max), a, b]); }
  return mistura(as, r);
}
const vizinhanca = (n, as) => { const v = lista(n, () => []); for (const [c, a, b] of as) { v[a].push([b, c]); v[b].push([a, c]); } return v; };
// arestas de mão única com pesos negativos e sem ciclo negativo: o peso sai de um relevo (potencial) mais um custo ≥ 0
function relevo(n, r, extra) { const h = lista(n, () => de(r, 0, 12)), as = []; for (let i = 1; i < n; i++) if (r() < .85) { const a = de(r, 0, i - 1); as.push([a, i, h[i] - h[a] + de(r, 0, 5)]); } for (let k = 0; k < extra && n > 1; k++) { const a = de(r, 0, n - 1), b = de(r, 0, n - 1); if (a !== b) as.push([a, b, h[b] - h[a] + de(r, 0, 5)]); } return mistura(as, r); }
const cidades = (n, r) => { const p = lista(n, () => [de(r, 0, 60), de(r, 0, 60)]); return p.map(a => p.map(b => Math.round(Math.hypot(a[0] - b[0], a[1] - b[1])))); };
const reg = (chave, esq, dir, alt) => new Registro(alt === undefined ? { chave, esq, dir } : { chave, esq, dir, alt });
const altura = no => (no ? no.c.alt : 0);
// árvore equilibrada de altura h, com chaves em ordem a partir de um contador
function avl(h, r, cont) { if (h <= 0) return null; const folga = h > 1 && r() < .5 ? 1 : 0, lado = r() < .5; const e = avl(h - 1 - (lado ? folga : 0), r, cont), k = cont.v += de(r, 1, 4), d = avl(h - 1 - (lado ? 0 : folga), r, cont); return reg(k, e, d, 1 + Math.max(altura(e), altura(d))); }

const florestaDe = (n, r) => { const o = mistura(lista(n, i => i), r), f = lista(n, i => i); for (let i = 1; i < n; i++) if (r() < .75) f[o[i]] = o[de(r, Math.max(0, i - 2), i - 1)]; return f; };
const setas = (n, r, extra) => relevo(n, r, extra).map(([a, b, w]) => [w, a, b]);
// taxas coerentes com uma pequena perda em cada troca; com q > 1, uma volta por q moedas passa a render
function cambio(n, r, q) {
  const p = lista(n, () => de(r, 10, 90) / 10), t = p.map((a, i) => p.map((b, j) => (i === j ? 1 : a / b * .97)));
  if (q > 1 && q <= n) { const c = mistura(lista(n, i => i), r).slice(0, q), g = (1.05 / .97 ** q) ** (1 / q); c.forEach((x, i) => { t[x][c[(i + 1) % q]] *= g; }); }
  return t.map(l => l.map(x => Math.round(x * 1e6) / 1e6));
}
const semAlt = no => (no ? reg(no.c.chave, semAlt(no.c.esq), semAlt(no.c.dir)) : null);
const solta = (no, x) => { if (!no) return reg(x, null, null); if (x < no.c.chave) no.c.esq = solta(no.c.esq, x); else no.c.dir = solta(no.c.dir, x); return no; };
const fazHeap = v => {
  const h = v.slice();
  for (let r = (h.length >> 1) - 1; r >= 0; r--) for (let i = r, f; (f = 2 * i + 1) < h.length; i = f) { if (h[f + 1] < h[f]) f++; if (h[i] <= h[f]) break; [h[i], h[f]] = [h[f], h[i]]; }
  return h;
};

export const GERADORES = {
  ordenada_alvo: (n, r) => { const v = lista(n, () => de(r, 0, 9)).sort(num); return { args: [v, de(r, -1, 10)] }; },
  muitos_iguais: (n, r) => { const q = de(r, 1, 5), v = lista(n, i => (i < n / 8 ? i % 3 : i > n * 7 / 8 ? 900 + i : 50)).sort(num); return { args: [v, 50, q].slice(0, 2) }; },
  ordenada_faixa: (n, r) => { const v = lista(n, () => de(r, 0, Math.max(9, n))).sort(num), a = de(r, 0, Math.max(9, n) >> 1); return { args: [v, a, a + de(r, 0, Math.max(9, n) >> 1)] }; },
  tanques: (n, r) => { const v = lista(n, () => de(r, 1, 30)); return { args: [v, n + de(r, 0, 12)] }; },
  ordenada_soma: (n, r) => { const v = lista(n, () => de(r, 1, 12)).sort(num); return { args: [v, n > 1 && r() < .6 ? v[0] + v[n - 1] - de(r, 0, 3) : de(r, 2, 26)] }; },
  sem_par: (n, r) => { const v = lista(n, i => 4 * i + 2 * de(r, 0, 1)); return { args: [v, 2 * de(r, n >> 1, n) + 1] }; },
  palavra: (n, r) => ({ args: [lista(n, () => 'abcdefg'[de(r, 0, 6)]).join('')] }),
  texto_variado: n => ({ args: [lista(n, i => String.fromCodePoint(0x4e00 + (i % (n >> 1)))).join('')] }),
  positivos_alvo: (n, r) => ({ args: [lista(n, () => de(r, 1, 9)), de(r, 1, 30)] }),
  positivos_grande: (n, r) => ({ args: [lista(n, () => de(r, 1, 9)), n * 2] }),
  alturas: (n, r) => ({ args: [lista(n, () => de(r, 0, 30))] }),
  inteiros: (n, r) => ({ args: [lista(n, () => de(r, -9, 20))] }),
  consultas: (n, r) => ({ args: [lista(n, () => de(r, -9, 20)), lista(n > 20 ? n >> 2 : de(r, 0, 5), () => { const a = de(r, 0, n - 1); return [a, de(r, a, n - 1)]; })] }),
  reservas: (n, r) => ({ args: [n, lista(n > 20 ? n >> 2 : de(r, 0, 5), () => { const a = de(r, 0, n - 1); return [a, de(r, a, n - 1), de(r, 1, 9)]; })] }),
  saldos: (n, r) => ({ args: [lista(n, () => de(r, -3, 3)), de(r, -2, 4)] }),
  poucos_valores: (n, r) => ({ args: [lista(n, () => de(r, -4, 3))] }),
  duas_ordenadas: (n, r) => ({ args: [lista(n, () => de(r, 0, 2 * n)).sort(num), lista(n > 20 ? n : de(r, 0, 6), () => de(r, 0, 2 * n)).sort(num)] }),
  separar: (n, r) => ({ args: [lista(n, () => de(r, 0, 9)), de(r, 0, 10)] }),
  entregas: (n, r) => ({ args: [n, lista(de(r, 0, 7), () => [de(r, 0, n - 1), de(r, 1, 9)])] }),
  girar: (n, r) => ({ args: [lista(n, () => de(r, 0, 99)), n > 20 ? (n >> 1) + de(r, 0, 9) : de(r, 0, 2 * n + 2)] }),
  heap_sobe: (n, r) => { const h = fazHeap(lista(n, () => de(r, 5, 60))), i = de(r, n >> 1, n - 1); h[i] = de(r, n > 50 ? 0 : 0, n > 50 ? 1 : h[i]); return { args: [h, i] }; },
  heap_desce: (n, r) => { const h = fazHeap(lista(n, () => de(r, 0, 50))); h[0] = de(r, 0, 70); const extra = n < 50 ? lista(de(r, 0, 2), () => de(r, 0, 9)) : []; return { args: [[...h, ...extra], 0, n] }; },
  decrescente: n => ({ args: [lista(n, i => n - i)] }),
  maiores_k: (n, r) => ({ args: [lista(n, () => de(r, -20, 200)), n > 50 ? 8 : de(r, 0, 5)] }),
  arvore_solta: (n, r) => { let raiz = null; for (const x of mistura(lista(n, i => i + 1), r)) raiz = solta(raiz, x); return { args: [r() < .5 ? raiz : semAlt(avl(de(r, 0, 4), r, { v: 0 }))] }; },
  avl_girar: (n, r) => { let t = null; while (!t || !t.c.esq) t = avl(n, r, { v: 0 }); return { args: [t] }; },
  avl_torta: (n, r) => { const c = { v: 0 }, h = de(r, 0, n), lado = r() < .5; if (r() < .2) return { args: [avl(h + 1, r, c)] }; const e = avl(lado ? h + 2 : h, r, c), k = c.v += de(r, 1, 3), d = avl(lado ? h : h + 2, r, c); return { args: [reg(k, e, d, h + 3)] }; },
  chaves: (n, r) => ({ args: [lista(n, () => de(r, 0, 20))] }),
  em_fila: n => ({ args: [lista(n, i => i)] }),
  arvore_entre: (n, r) => { let raiz = null; for (const x of mistura(lista(n, i => 2 * i + 1), r)) raiz = solta(raiz, x); const a = de(r, -1, 2 * n); return { args: [raiz, a, a + de(r, 0, 8)] }; },
  arvore_entre_grande: (n, r) => { const cheia = (a, b) => { if (a > b) return null; const m = (a + b) >> 1; return reg(2 * m, cheia(a, m - 1), cheia(m + 1, b)); }, a = de(r, 0, n); return { args: [cheia(0, n - 1), a, a + 10] }; },
  faixa_k: (n, r) => { const k = n > 20 ? n >> 1 : de(r, 1, 6); return { args: [lista(n, () => de(r, 0, k - 1)), k] }; },
  pedidos: (n, r) => { const k = n > 20 ? n >> 1 : de(r, 1, 4); return { args: [lista(n, i => [de(r, 0, k - 1), `p${i}`]), k] }; },
  codigos: (n, r) => ({ args: [lista(n, () => Math.floor(10 ** (r() * 6)) - (r() < .1 ? 1 : 0)).map(x => Math.max(0, Math.min(999999, x)))] }),
  crachas: (n, r) => ({ args: [lista(n, () => de(r, 0, 12))] }),
  sem_repetir: (n, r) => ({ args: [mistura(lista(n, i => i), r)] }),
  roda: (n, r) => ({ args: [n, de(r, 1, 6)] }),
  roda_grande: n => ({ args: [n, 3] }),
  avisos: (n, r) => ({ args: [lista(n, () => PAL[Math.floor(r() * r() * 8)]), de(r, 0, 5)] }),
  avisos_grande: (n, r) => ({ args: [lista(n, () => 'a' + de(r, 0, n >> 1)), 10] }),
  cache: (n, r) => ({ args: [de(r, 1, 4), lista(n, () => de(r, 0, 5))] }),
  cache_grande: (n, r) => ({ args: [n >> 2, lista(n, () => de(r, 0, n))] }),
  floresta: (n, r) => { const f = florestaDe(n, r); return { args: [f, de(r, 0, n - 1)] }; },
  cabos: (n, r) => ({ args: [n, lista(de(r, 0, n + 3), () => [de(r, 0, n - 1), de(r, 0, n - 1)])] }),
  cabos_fila: n => ({ args: [n, lista(n - 1, i => [i, i + 1])] }),
  cabos_muitos: (n, r) => ({ args: [n, lista(n, () => [de(r, 0, n - 1), de(r, 0, n - 1)])] }),
  cabos_ordem: (n, r) => { const as = rede(n, r, n >> 1).map(e => [e[1], e[2]]); return { args: [n, as] }; },
  atalho: (n, r) => ({ args: [florestaDe(n, r), lista(de(r, 1, 6), () => de(r, 0, n - 1))] }),
  atalho_grande: n => ({ args: [lista(n, i => Math.max(0, i - 1)), lista(n, () => n - 1)] }),
  corte: (n, r) => { const as = rede(n, r, 3), cs = mistura(lista(30, i => i + 1), r); return { args: [as.map((e, i) => [cs[i], e[1], e[2]]), mistura(lista(n, i => i), r).slice(0, de(r, 1, n))] }; },
  rede: (n, r) => ({ args: [n, rede(n, r, n, true, n > 20 ? 999 : 12)] }),
  rede_k: (n, r) => ({ args: [n, rede(n, r, n, true, n > 20 ? 999 : 12), n > 20 ? 4 : de(r, 1, n + 1)] }),
  rede_viz: (n, r) => ({ args: [vizinhanca(n, rede(n, r, n, true, n > 20 ? 999 : 12))] }),
  setas: (n, r) => ({ args: [n, setas(n, r, n), de(r, 0, n - 1)] }),
  setas_grande: (n, r) => { const as = setas(n, r, n); return { args: [n, as, 0], t: n * as.length }; },
  setas_ciclo: (n, r) => { const as = setas(n, r, 2); if (r() < .6) { const q = de(r, 1, Math.min(4, n)), c = mistura(lista(n, i => i), r).slice(0, q); let s = 0; c.forEach((x, i) => { const w = de(r, -3, 5); s += w; as.push([i === q - 1 ? w - s - (r() < .75 ? de(r, 1, 3) : 0) : w, x, c[(i + 1) % q]]); }); } return { args: [n, mistura(as, r)] }; },
  setas_rota: (n, r) => ({ args: [n, setas(n, r, n), de(r, 0, n - 1), de(r, 0, n - 1)] }),
  setas_rota_grande: (n, r) => { const as = setas(n, r, n); return { args: [n, as, 0, n - 1], t: n * as.length }; },
  cambio: (n, r) => ({ args: [cambio(n, r, r() < .55 ? de(r, 2, 4) : 0)] }),
  cambio_grande: (n, r) => ({ args: [cambio(n, r, n > 10 ? 4 : 0)] }),
  ate: n => ({ args: [n] }),
  potencias: (n, r) => ({ args: [de(r, 0, 40), n, de(r, 1, n > 50 ? 30000 : 50)] }),
  base_expoente: (n, r) => ({ args: [de(r, 1, 5), n] }),
  inteiros_grandes: (n, r) => ({ args: [lista(n, () => de(r, 0, 4 * n))] }),
  kesimo: (n, r) => ({ args: [mistura(lista(n, () => de(r, 0, n > 20 ? n >> 2 : 9)), r), n > 20 ? n >> 1 : de(r, 0, n - 1)] }),
  mochila: (n, r) => ({ args: [lista(n, () => [de(r, 1, 8), de(r, 1, 15)]), de(r, 0, 18)] }),
  mochila_grande: (n, r) => { const cap = 4 * n; return { args: [lista(n, () => [de(r, 1, 6), de(r, 1, 50)]), cap], t: n * cap }; },
  duas_palavras: (n, r) => ({ args: [lista(n, () => 'abcd'[de(r, 0, 3)]).join(''), lista(de(r, 0, 7), () => 'abcd'[de(r, 0, 3)]).join('')] }),
  duas_listas: (n, r) => ({ args: [lista(n, () => de(r, 0, 5)), lista(n, () => de(r, 3, 9))] }),
  duas_versoes: (n, r) => { const a = lista(n, () => PAL[de(r, 0, 5)]), b = a.filter(() => r() > .25); for (let k = de(r, 0, 2); k > 0; k--) b.splice(de(r, 0, b.length), 0, PAL[de(r, 0, 7)]); return { args: [a, b] }; },
  mapa: (n, r) => ({ args: [cidades(n, r)] }),
  mapa_cortes: (n, r) => { const f = sorteador(77); return { args: [cidades(n, f)] }; },
  rota_mapa: (n, r) => ({ args: [mistura(lista(n, i => i), r), cidades(n, r)] }),
  rota_mapa_fixa: (n, r) => ({ args: [[0, ...mistura(lista(n - 1, i => i + 1), r)], cidades(n, r)] }),
  diarios: (n, r) => ({ args: [lista(n, () => lista(de(r, 0, 5), () => PAL[de(r, 0, 5)]))] }),
  diarios_grandes: (n, r) => ({ args: [lista(n, i => ['mar', PAL[de(r, 0, 9)], 'p' + i])], t: 3 * n }),
  duas_sem_repetir: (n, r) => { const q = n > 20 ? 2 * n : 12, f = () => mistura(lista(q, i => i), r).slice(0, n).sort(num); return { args: [f(), f()] }; },
  grutas_origem: (n, r) => ({ args: [vizinhanca(n, rede(n, r, n, n > 20)), de(r, 0, n - 1)] }),
  mergulho: (n, r) => { const g = de(r, 1, 5), ts = lista(de(r, 1, 3), () => PAL[de(r, 0, 3)]); if (r() < .1) ts.push('zzz'); return { args: [lista(n, () => lista(de(r, 1, 6), () => PAL[de(r, 0, 4)])), lista(n, () => de(r, 0, g - 1)), vizinhanca(g, rede(g, r, 2, r() < .6)), ts, de(r, 0, g - 1)] }; },
  mergulho_grande: (n, r) => ({ args: [lista(n, () => [PAL[de(r, 0, 2)], PAL[de(r, 0, 2)], PAL[de(r, 3, 9)]]), lista(n, () => de(r, 0, n - 1)), vizinhanca(n, rede(n, r, n >> 1)), [PAL[0], PAL[1]], 0] }),
  tanques_grandes: (n, r) => { const v = lista(n, () => de(r, 5e5, 1e6)); return { args: [v, n + de(r, 1, 3 * n)], t: n }; },
};

// Conferentes: recebem { args, veio, certo, depois } e devolvem null (certo) ou { pt, en } dizendo o que está errado.
const D = (pt, en) => ({ pt, en }), ehLista = v => Array.isArray(v);
export const CONFERENTES = {
  par: ({ args: [v, alvo], veio, certo }) => {
    if (!ehLista(veio)) return D('A resposta precisa ser uma lista: `[i, j]` ou `[]`.', 'The answer must be a list: `[i, j]` or `[]`.');
    if (!certo.length) return veio.length ? {} : null;
    if (veio.length !== 2) return {};
    const [i, j] = veio;
    if (!Number.isInteger(i) || !Number.isInteger(j) || i < 0 || j >= v.length) return D('Essas posições não existem na lista.', 'Those positions are not in the list.');
    if (i >= j) return D('As duas caixas precisam ser diferentes, com `i < j`.', 'The two crates must be different, with `i < j`.');
    return v[i] + v[j] === alvo ? null : D(`As posições ${i} e ${j} somam ${v[i] + v[j]}, e o alvo é ${alvo}.`, `Positions ${i} and ${j} add up to ${v[i] + v[j]}, and the target is ${alvo}.`);
  },
};
// O que uma entrada escrita pela pessoa precisa respeitar para valer como contraexemplo
const quebraHeap = (h, n) => { for (let i = 1; i < n; i++) if (h[i] < h[(i - 1) >> 1]) return i; return 0; };
const mesmos = (a, b) => iguais(a.slice().sort(num), b.slice().sort(num));
const heapOk = (veio, antes, n) => {
  if (!mesmos(veio, antes)) return D('A lista perdeu ou ganhou valores: só troque itens de lugar.', 'The list lost or gained values: only swap items around.');
  const i = quebraHeap(veio, n); return i ? D(`A regra quebra na posição ${i}: ${veio[i]} é menor que o pai, ${veio[(i - 1) >> 1]}.`, `The rule breaks at position ${i}: ${veio[i]} is smaller than its parent, ${veio[(i - 1) >> 1]}.`) : null;
};
CONFERENTES.heap = ({ args, veio }) => heapOk(veio, args[0], veio.length);
CONFERENTES.heap_n = ({ args, veio }) => (iguais(veio.slice(args[2]), args[0].slice(args[2])) ? heapOk(veio, args[0], args[2]) : D('Mudou algo depois da posição `n`, que não faz parte do heap.', 'Something changed after position `n`, which is not part of the heap.'));
const F = no => { const c = no.c; return { k: c.chave ?? c.key, e: 'esq' in c ? c.esq : c.left, d: 'dir' in c ? c.dir : c.right, a: c.alt ?? c.height }; };
CONFERENTES.avl = ({ veio, certo }) => {
  const chaves = (t, o = []) => { if (t instanceof Registro) { const f = F(t); chaves(f.e, o); o.push(f.k); chaves(f.d, o); } return o; };
  let ruim = null; const alt = t => { if (t === null) return 0; const f = F(t), a = alt(f.e), b = alt(f.d); if (Math.abs(a - b) > 1) ruim = D(`O nó ${f.k} ficou torto: um lado tem altura ${a} e o outro ${b}.`, `Node ${f.k} is lopsided: one side has height ${a} and the other ${b}.`); else if (f.a !== 1 + Math.max(a, b)) ruim = ruim || D(`A altura guardada no nó ${f.k} é ${f.a}, e deveria ser ${1 + Math.max(a, b)}.`, `The height stored in node ${f.k} is ${f.a}, and it should be ${1 + Math.max(a, b)}.`); return 1 + Math.max(a, b); };
  if (!(veio instanceof Registro)) return D('A função precisa devolver a raiz da árvore.', 'The function must return the root of the tree.');
  if (!iguais(chaves(veio), chaves(certo))) return D('A leitura em ordem mudou: alguma chave se perdeu ou trocou de lado.', 'The in-order reading changed: some key was lost or switched sides.');
  alt(veio); return ruim;
};
CONFERENTES.ordem_altura = ({ veio, certo }) => {
  if (!iguais(veio[0], certo[0])) return D('Lidas em ordem, as chaves da árvore não são as que foram inseridas.', 'Read in order, the keys in the tree are not the ones that were inserted.');
  const n = certo[0].length, teto = Math.floor(1.4405 * Math.log2(n + 2)); return veio[1] <= teto ? null : D(`A árvore ficou com altura ${veio[1]}, e com ${n} chaves uma árvore equilibrada não passa de ${teto}.`, `The tree ended up with height ${veio[1]}, and with ${n} keys a balanced tree never exceeds ${teto}.`);
};
const mesmosGrupos = (a, b) => { const p = new Map(), q = new Map(); return a.length === b.length && a.every((x, i) => { if (!p.has(x) && !q.has(b[i])) { p.set(x, b[i]); q.set(b[i], x); } return p.get(x) === b[i] && q.get(b[i]) === x; }); };
CONFERENTES.grupos_fundo = ({ args: [n], veio, certo }) => {
  if (!mesmosGrupos(veio[1], certo[1])) return D('Depois das uniões, os grupos não são os que os cabos formam.', 'After the joins, the groups are not the ones the cables form.');
  if (!iguais(veio[0], certo[0])) return D('Os grupos estão certos, mas o valor devolvido não: verdadeiro quando juntou, falso quando já estavam juntos.', 'The groups are right, but the returned value is not: true when it joined them, false when they were already together.');
  const teto = Math.floor(Math.log2(n)); return veio[2] <= teto ? null : D(`Há uma ilha a ${veio[2]} passos da raiz. Com ${n} ilhas, unir pelo menor deixa no máximo ${teto}.`, `One island is ${veio[2]} steps from its root. With ${n} islands, joining the smaller one leaves at most ${teto}.`);
};
CONFERENTES.rota = ({ args: [, as, a, b], veio, certo }) => {
  if (!ehLista(veio)) return D('A resposta precisa ser uma lista de pontos.', 'The answer must be a list of points.');
  if (!certo.length) return veio.length ? D('Não há caminho até esse ponto: a resposta é `[]`.', 'There is no path to that point: the answer is `[]`.') : null;
  if (!veio.length) return D('Existe caminho, e veio uma lista vazia.', 'There is a path, and an empty list came back.');
  if (veio[0] !== a || veio.at(-1) !== b) return D(`O caminho precisa começar em ${a} e terminar em ${b}.`, `The path must start at ${a} and end at ${b}.`);
  const custo = v => { let s = 0; for (let i = 1; i < v.length; i++) { const ws = as.filter(e => e[1] === v[i - 1] && e[2] === v[i]).map(e => e[0]); if (!ws.length) return [v[i - 1], v[i]]; s += Math.min(...ws); } return s; };
  const x = custo(veio), y = custo(certo); if (Array.isArray(x)) return D(`Não existe aresta de ${x[0]} para ${x[1]}.`, `There is no edge from ${x[0]} to ${x[1]}.`);
  return x === y ? null : D(`Esse caminho existe e custa ${x}. O melhor custa ${y}.`, `That path exists and costs ${x}. The best costs ${y}.`);
};
CONFERENTES.carga = ({ args: [itens, cap], veio, certo }) => {
  if (!ehLista(veio) || !veio.every(i => Number.isInteger(i) && i >= 0 && i < itens.length)) return D('A resposta é uma lista de posições de objetos, começando em 0.', 'The answer is a list of object positions, starting at 0.');
  if (veio.some((x, i) => i && x <= veio[i - 1])) return D('As posições precisam vir em ordem crescente e sem repetir.', 'The positions must come in increasing order, without repeats.');
  const s = (v, k) => v.reduce((a, i) => a + itens[i][k], 0), p = s(veio, 0), v = s(veio, 1), m = s(certo, 1);
  return p > cap ? D(`Essa carga pesa ${p}, e o limite é ${cap}.`, `This cargo weighs ${p}, and the limit is ${cap}.`) : v < m ? D(`Essa carga cabe e vale ${v}. Dá para chegar a ${m}.`, `This cargo fits and is worth ${v}. You can get to ${m}.`) : null;
};
CONFERENTES.diferencas = ({ args: [a, b], veio, certo }) => {
  if (!ehLista(veio) || !veio.every(x => ehLista(x) && x.length === 2 && ['=', '-', '+'].includes(x[0]))) return D('Cada item da resposta é um par `[sinal, linha]`, com sinal `"="`, `"-"` ou `"+"`.', 'Each item in the answer is a pair `[sign, line]`, with sign `"="`, `"-"` or `"+"`.');
  const le = s => veio.filter(x => x[0] === '=' || x[0] === s).map(x => x[1]);
  if (!iguais(le('-'), a)) return D('Lendo só `=` e `-`, não sai a versão antiga.', 'Reading only `=` and `-` does not give the old version.');
  if (!iguais(le('+'), b)) return D('Lendo só `=` e `+`, não sai a versão nova.', 'Reading only `=` and `+` does not give the new version.');
  const q = v => v.filter(x => x[0] === '=').length; return q(veio) >= q(certo) ? null : D(`As duas versões saem certas, mas só ${q(veio)} ${q(veio) === 1 ? 'linha ficou' : 'linhas ficaram'} com \`=\`, e dá para manter ${q(certo)}.`, `Both versions come out right, but only ${q(veio)} ${q(veio) === 1 ? 'line' : 'lines'} kept \`=\`, and you can keep ${q(certo)}.`);
};
CONFERENTES.vinte = ({ veio, certo }) => (veio >= certo * 1.2 ? D('', '') : null);
CONFERENTES.melhoria = ({ args: [rota, d], veio }) => {
  if (!ehLista(veio) || !iguais(veio.slice().sort(num), rota.slice().sort(num))) return D('A rota devolvida precisa ter as mesmas grutas, uma vez cada.', 'The returned route must have the same caves, once each.');
  if (veio[0] !== rota[0]) return D('A rota precisa começar na mesma gruta.', 'The route must start at the same cave.');
  const n = veio.length, anda = v => v.reduce((s, x, i) => s + d[x][v[(i + 1) % n]], 0), x = anda(veio), y = anda(rota);
  if (x > y) return D(`A rota piorou: media ${y} e agora mede ${x}.`, `The route got worse: it measured ${y} and now measures ${x}.`);
  for (let i = 1; i < n - 1; i++) for (let j = i + 1; j < n; j++) { const a = veio[i - 1], b = veio[i], c = veio[j], e = veio[(j + 1) % n], g = d[a][b] + d[c][e] - d[a][c] - d[b][e]; if (g > 0) return D(`Ainda dá para melhorar: invertendo o pedaço das posições ${i} a ${j}, a volta encurta ${g}.`, `It can still improve: reversing the piece from position ${i} to ${j} shortens the tour by ${g}.`); }
  return null;
};
const soNumeros = v => ehLista(v) && v.every(x => typeof x === 'number' && Number.isFinite(x));
export const REGRAS = {
  lista_curta: ([v]) => (!soNumeros(v) || v.length < 1 || v.length > 8 ? D('Escreva uma lista com 1 a 8 números, como `[4, 2]`.', 'Write a list with 1 to 8 numbers, such as `[4, 2]`.') : null),
  com_negativo: ([v, alvo]) => (!soNumeros(v) || !v.length || v.length > 12 ? D('O primeiro valor é uma lista com 1 a 12 números.', 'The first value is a list with 1 to 12 numbers.') : !(alvo >= 1) ? D('O alvo é um número maior ou igual a 1.', 'The target is a number greater than or equal to 1.') : !v.some(x => x < 0) ? D('Falta um balão: pelo menos um peso negativo. Com pesos positivos a janela está certa.', 'A balloon is missing: at least one negative weight. With positive weights the window is right.') : null),
};
const arestasOk = (n, as, min, max) => (!Number.isInteger(n) || n < 2 || n > max ? D(`O primeiro valor é o número de pontos, de 2 a ${max}.`, `The first value is the number of points, from 2 to ${max}.`) : !ehLista(as) || !as.length || as.length > 14 ? D('O segundo valor é uma lista com 1 a 14 arestas.', 'The second value is a list with 1 to 14 edges.') : !as.every(e => ehLista(e) && e.length === 3 && e.every(Number.isInteger) && Math.abs(e[0]) <= 99 && e[0] >= min && e[1] >= 0 && e[1] < n && e[2] >= 0 && e[2] < n) ? D(`Cada aresta é \`[${min > 0 ? 'custo' : 'peso'}, a, b]\`, com pontos de 0 a ${n - 1}${min > 0 ? ' e custo de 1 a 99' : ''}.`, `Each edge is \`[${min > 0 ? 'cost' : 'weight'}, a, b]\`, with points from 0 to ${n - 1}${min > 0 ? ' and cost from 1 to 99' : ''}.`) : null);
REGRAS.mapa_ligado = ([n, as]) => {
  const ruim = arestasOk(n, as, 1, 7); if (ruim) return ruim;
  const v = new Set([0]); for (let k = 0; k < n; k++) for (const [, a, b] of as) if (v.has(a) || v.has(b)) { v.add(a); v.add(b); }
  return v.size === n ? null : D('Nesse mapa há torres que nenhum cabo alcança. Precisa ser possível ligar todas.', 'On this map some towers are out of reach of any cable. It must be possible to connect them all.');
};
REGRAS.setas_negativas = ([n, as]) => {
  const ruim = arestasOk(n, as, -99, 6); if (ruim) return ruim;
  if (!as.some(e => e[0] < 0)) return D('Falta um peso negativo. Com todos positivos, o Dijkstra está certo.', 'A negative weight is missing. With all of them positive, Dijkstra is right.');
  const d = Array(n).fill(0); for (let k = 0; k < n; k++) for (const [w, a, b] of as) if (d[a] + w < d[b]) d[b] = d[a] + w;
  return as.some(([w, a, b]) => d[a] + w < d[b]) ? D('Esse mapa tem um ciclo negativo: dar voltas nele rende para sempre, e não existe menor caminho.', 'This map has a negative cycle: going round it pays forever, and there is no shortest path.') : null;
};
REGRAS.na_linha = ([p]) => (!ehLista(p) || p.length < 3 || p.length > 8 || !p.every(Number.isInteger) ? D('Escreva uma lista com 3 a 8 números inteiros.', 'Write a list with 3 to 8 whole numbers.') : new Set(p).size !== p.length ? D('Duas grutas estão no mesmo lugar. Use posições diferentes.', 'Two caves are in the same place. Use different positions.') : p.some(x => Math.abs(x) > 1000) ? D('Use posições de -1000 a 1000.', 'Use positions from -1000 to 1000.') : null);
REGRAS.mergulho = ([docs, onde, viz, termos, origem]) => {
  const textos = v => ehLista(v) && v.every(x => typeof x === 'string'), g = ehLista(viz) ? viz.length : 0, gruta = x => Number.isInteger(x) && x >= 0 && x < g;
  if (!ehLista(docs) || !docs.length || docs.length > 6 || !docs.every(textos)) return D('`docs` é uma lista de 1 a 6 diários, cada um uma lista de palavras entre aspas.', '`docs` is a list of 1 to 6 logs, each one a list of words in quotes.');
  if (!g || g > 5 || !viz.every(v => ehLista(v) && v.every(e => ehLista(e) && e.length === 2 && gruta(e[0]) && e[1] > 0))) return D('`viz` tem de 1 a 5 grutas, e cada canal é um par `[gruta, distância]` com distância positiva.', '`adj` has 1 to 5 caves, and each canal is a pair `[cave, distance]` with a positive distance.');
  if (!ehLista(onde) || onde.length !== docs.length || !onde.every(gruta)) return D('`onde` precisa ter uma gruta que existe para cada diário.', '`where` must have one existing cave for each log.');
  if (!textos(termos) || !termos.length) return D('`termos` é uma lista com pelo menos uma palavra.', '`terms` is a list with at least one word.');
  return gruta(origem) ? null : D(`A origem é uma gruta de 0 a ${g - 1}.`, `The source is a cave from 0 to ${g - 1}.`);
};
export { PAL, de, lista, mistura, rede, vizinhanca, relevo, cidades, reg, avl, altura, num, Registro, Mapa, iguais, copiar };
