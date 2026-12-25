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
const soNumeros = v => ehLista(v) && v.every(x => typeof x === 'number' && Number.isFinite(x));
export const REGRAS = {
  lista_curta: ([v]) => (!soNumeros(v) || v.length < 1 || v.length > 8 ? D('Escreva uma lista com 1 a 8 números, como `[4, 2]`.', 'Write a list with 1 to 8 numbers, such as `[4, 2]`.') : null),
  com_negativo: ([v, alvo]) => (!soNumeros(v) || !v.length || v.length > 12 ? D('O primeiro valor é uma lista com 1 a 12 números.', 'The first value is a list with 1 to 12 numbers.') : !(alvo >= 1) ? D('O alvo é um número maior ou igual a 1.', 'The target is a number greater than or equal to 1.') : !v.some(x => x < 0) ? D('Falta um balão: pelo menos um peso negativo. Com pesos positivos a janela está certa.', 'A balloon is missing: at least one negative weight. With positive weights the window is right.') : null),
};
export { PAL, de, lista, mistura, rede, vizinhanca, relevo, cidades, reg, avl, altura, num, Registro, Mapa, iguais, copiar };
