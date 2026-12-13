// Octopus.alg: regras puras (sem tela), testadas no Node em testes/logica.test.mjs.
// Contagem de operações das rotinas, leitura de números digitados, níveis e XP.

// ---------- sorteio reproduzível ----------
// mulberry32: a mesma semente gera sempre a mesma sequência (os embaralhamentos podem ser refeitos e testados).
export function rng(semente = 1) {
  let a = semente >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
// Embaralha uma cópia (Fisher-Yates) com o sorteio dado
export function embaralhar(v, r = Math.random) {
  const a = v.slice();
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}

// ---------- quantas operações uma rotina faz para n itens ----------
// '1' constante, 'log' log2(n), 'n' linear, 'nlog' n·log2(n), 'npares' n(n−1)/2 (comparar todos os pares), 'n2' n².
export function operacoes(formula, n) {
  n = Math.max(0, n);
  switch (formula) {
    case '1': return 1;
    case 'log': return n <= 1 ? 1 : Math.log2(n);
    case 'logteto': return n <= 1 ? 1 : Math.ceil(Math.log2(n + 1));
    case 'n': return n;
    case 'nlog': return n <= 1 ? 1 : n * Math.log2(n);
    case 'npares': return n * (n - 1) / 2;
    case 'n2': return n * n;
    default: throw new Error('fórmula desconhecida: ' + formula);
  }
}
// Rótulo legível da fórmula (notação O grande)
export const NOTACAO = { '1': 'O(1)', log: 'O(log n)', logteto: 'O(log n)', n: 'O(n)', nlog: 'O(n log n)', npares: 'O(n²)', n2: 'O(n²)' };

// Busca binária passo a passo: devolve os índices abertos até achar (ou -1 se não há)
export function passosBinaria(valores, alvo) {
  let lo = 0, hi = valores.length - 1; const abertos = [];
  while (lo <= hi) {
    const m = Math.floor((lo + hi) / 2); abertos.push(m);
    if (valores[m] === alvo) return { achou: m, abertos };
    if (valores[m] < alvo) lo = m + 1; else hi = m - 1;
  }
  return { achou: -1, abertos };
}

// ---------- números digitados ----------
// Arredonda para exibir (vírgula em PT, separador de milhar)
export function fmt(x, casas = 1, lang = 'pt') {
  if (x == null || Number.isNaN(x)) return '—';
  const r = Math.round(x * 10 ** casas) / 10 ** casas;
  return r.toLocaleString(lang === 'en' ? 'en-US' : 'pt-BR', { maximumFractionDigits: casas });
}
// Lê um número digitado em PT ou EN ("12,5", "12.5", " 3 ", "1.000.000" e "1 000 000" valem um milhão)
export function lerNumero(txt) {
  let s = String(txt ?? '').trim().replace(/\s/g, '');
  if (/^\d{1,3}([.,]\d{3}){2,}$/.test(s)) s = s.replace(/[.,]/g, '');
  s = s.replace(',', '.');
  if (!/^[-+]?(\d+\.?\d*|\.\d+)$/.test(s)) return null;
  return Number(s);
}
// Confere um número digitado: resp = { valor, tol?, erros?: [{ valor, fb }] }
export function conferirNumero(txt, resp) {
  const x = lerNumero(txt);
  if (x == null) return { ok: false, motivo: 'invalido' };
  const tol = resp.tol ?? 0;
  if (Math.abs(x - resp.valor) <= tol + 1e-9) return { ok: true, x, alvo: resp.valor };
  const erro = (resp.erros || []).find(e => Math.abs(x - e.valor) <= (e.tol ?? tol) + 1e-9);
  return { ok: false, motivo: erro ? 'conhecido' : 'longe', erro, x, alvo: resp.valor };
}

// ---------- calibração das previsões ----------
// previsoes: lista de { conf: 1 | 2 | 3, certa: bool }. Devolve, por nível de certeza, quantas e quantas certas.
export function calibracao(previsoes) {
  const niveis = [1, 2, 3].map(conf => {
    const l = previsoes.filter(p => p.conf === conf);
    return { conf, total: l.length, certas: l.filter(p => p.certa).length };
  });
  const surpresas = previsoes.filter(p => p.conf === 3 && !p.certa).length;
  return { niveis, surpresas, total: previsoes.length };
}

// ---------- XP e nível (como no Silk.web: o nível sobe a cada faixa de XP) ----------
export const XP = { licao: 20, desafio: 40, semErro: 10, revisao: 5, diagnostico: 10 };
// Faixas crescentes: 0, 40, 100, 180, 280, 400, 540, 700...
export function limiteNivel(k) { return 20 * k * (k + 1); }
export function nivelPorXP(xp) {
  let k = 0;
  while (xp >= limiteNivel(k + 1)) k++;
  const base = limiteNivel(k), prox = limiteNivel(k + 1);
  return { nivel: k + 1, dentro: xp - base, faixa: prox - base };
}
