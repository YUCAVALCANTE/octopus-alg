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
const soNumeros = v => ehLista(v) && v.every(x => typeof x === 'number' && Number.isFinite(x));
export const REGRAS = {
  lista_curta: ([v]) => (!soNumeros(v) || v.length < 1 || v.length > 8 ? D('Escreva uma lista com 1 a 8 números, como `[4, 2]`.', 'Write a list with 1 to 8 numbers, such as `[4, 2]`.') : null),
  com_negativo: ([v, alvo]) => (!soNumeros(v) || !v.length || v.length > 12 ? D('O primeiro valor é uma lista com 1 a 12 números.', 'The first value is a list with 1 to 12 numbers.') : !(alvo >= 1) ? D('O alvo é um número maior ou igual a 1.', 'The target is a number greater than or equal to 1.') : !v.some(x => x < 0) ? D('Falta um balão: pelo menos um peso negativo. Com pesos positivos a janela está certa.', 'A balloon is missing: at least one negative weight. With positive weights the window is right.') : null),
};
export { PAL, de, lista, mistura, rede, vizinhanca, relevo, cidades, reg, avl, altura, num, Registro, Mapa, iguais, copiar };
