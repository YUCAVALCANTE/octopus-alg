// Octópolis: o mesmo programa em Python. Não é enfeite: testes/octopolis_python.py roda esta tradução com o Python de
// verdade e compara com o que o pseudocódigo devolveu, caso a caso.
import { ler, qualPronta } from './lingua.js';

const RESERVADAS = new Set('False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield len range list set map max min sum sorted abs str ord print deque heapq math'.split(' '));
const N = n => (RESERVADAS.has(n) ? n + '_' : n);
const PREC = { ou: 1, e: 2, nao: 3, cmp: 4, em: 4, '+': 5, '-': 5, '*': 6, '/': 6, div: 6, mod: 6, neg: 7 };

// Três passadas: as primeiras descobrem, pelas chamadas, que parâmetros recebem mapa, conjunto ou fila
export function paraPython(txt) { const deParam = new Map(); traduza(txt, deParam); traduza(txt, deParam); return traduza(txt, deParam); }

function traduza(txt, deParam) {
  const arv = ler(txt).programa(), funcoes = new Set(arv.filter(c => c.c === 'funcao').map(c => c.n)), usa = new Set(), saida = [];
  let tipos = {}, params = new Set();
  // só o bastante para escolher entre .append e .add, .pop(0) e .popleft()
  const TIPOS = { conjunto: 'conj', fila: 'fila', mapa: 'mapa', lista: 'lista', tabela: 'lista', pedaco: 'lista', copie: 'lista', ordenada: 'lista', invertida: 'lista', chaves: 'lista' };
  const tipoDe = e => (e.x === 'lista' ? 'lista' : e.x === 'cham' && !funcoes.has(e.n) ? TIPOS[qualPronta(e.n)] : e.x === 'var' ? tipos[e.n] : e.x === 'bin' && e.o === '+' ? [tipoDe(e.a), tipoDe(e.b)].find(t => t === 'lista') : null) || null;
  const anote = (n, t) => { if (t) tipos[n] = t; else delete tipos[n]; };
  // lista não pode ser chave de mapa nem item de conjunto em Python: vira tupla
  const chave = e => (e.x === 'lista' ? `(${e.vs.map(v => chave(v)).join(', ')}${e.vs.length === 1 ? ',' : ''})` : tipoDe(e) === 'lista' ? `tuple(${X(e)})` : X(e));
  const ehTamanho = (e, a) => e.x === 'cham' && !funcoes.has(e.n) && qualPronta(e.n) === 'tamanho' && (!a || X(e.vs[0]) === X(a));
  // tamanho(h) > 0 como condição inteira: em Python, a própria coleção já diz se tem algo
  const cond = e => (e.x === 'cmp' && e.o === '>' && ehTamanho(e.a) && e.b.x === 'val' && e.b.v === 0 ? X(e.a.vs[0]) : X(e));
  const maisUm = (e, d) => { // soma d a uma expressão, já simplificando n - 1 + 1
    if (e.x === 'val' && typeof e.v === 'number') return String(e.v + d);
    if (e.x === 'bin' && (e.o === '+' || e.o === '-') && e.b.x === 'val') { const k = (e.o === '+' ? 1 : -1) * e.b.v + d; return k === 0 ? X(e.a, 5) : `${X(e.a, 5)} ${k > 0 ? '+' : '-'} ${Math.abs(k)}`; }
    return `${X(e, 5)} ${d > 0 ? '+' : '-'} ${Math.abs(d)}`;
  };
  function X(e, acima = 0) {
    const par = (p, s) => (p < acima ? `(${s})` : s);
    switch (e.x) {
      case 'val': if (e.v === Infinity) { usa.add('math'); return 'math.inf'; } return e.v === null ? 'None' : e.v === true ? 'True' : e.v === false ? 'False' : typeof e.v === 'string' ? JSON.stringify(e.v) : String(e.v);
      case 'var': return N(e.n);
      case 'lista': return `[${e.vs.map(v => X(v)).join(', ')}]`;
      case 'reg': return `{${e.cs.map(([k, v]) => `${JSON.stringify(k)}: ${X(v)}`).join(', ')}}`;
      case 'ind': if (e.i.x === 'bin' && e.i.o === '-' && e.i.b.x === 'val' && ehTamanho(e.i.a, e.a)) return `${X(e.a, 9)}[-${e.i.b.v}]`; return `${X(e.a, 9)}[${tipoDe(e.i) === 'lista' ? chave(e.i) : X(e.i)}]`;
      case 'campo': return `${X(e.a, 9)}[${JSON.stringify(e.n)}]`;
      case 'neg': return par(7, `-${X(e.a, 7)}`);
      case 'nao': if (e.a.x === 'em') return par(4, `${dentroDe(e.a)} not in ${X(e.a.b, 5)}`); return par(3, `not ${X(e.a, 3)}`);
      case 'e': return par(2, `${X(e.a, 2)} and ${X(e.b, 2)}`);
      case 'ou': return par(1, `${X(e.a, 1)} or ${X(e.b, 1)}`);
      case 'em': return par(4, `${dentroDe(e)} in ${X(e.b, 5)}`);
      case 'cadeia': return par(4, e.vs.map((v, i) => (i ? `${e.os[i - 1] === '=' ? '==' : e.os[i - 1]} ` : '') + X(v, 5)).join(' '));
      case 'cmp': if (e.b.x === 'val' && (e.b.v === null || typeof e.b.v === 'boolean')) return par(4, `${X(e.a, 5)} ${e.o === '=' ? 'is' : 'is not'} ${X(e.b)}`); return par(4, `${X(e.a, 5)} ${e.o === '=' ? '==' : e.o} ${X(e.b, 5)}`);
      case 'bin': { if (e.o === '-' && e.a.x === 'val' && e.a.v === 0) return par(7, `-${X(e.b, 7)}`); const p = PREC[e.o], o = { div: '//', mod: '%' }[e.o] || e.o; return par(p, `${X(e.a, p)} ${o} ${X(e.b, p + 1)}`); }
      case 'cham': return chamada(e);
    }
    throw new Error(e.x);
  }
  function dentroDe(e) { return ['mapa', 'conj'].includes(tipoDe(e.b)) && tipoDe(e.a) === 'lista' ? chave(e.a) : X(e.a, 5); }
  function chamada(e) {
    if (funcoes.has(e.n)) e.vs.forEach((a, i) => { const k = `${e.n} ${i}`, t = tipoDe(a); if (t) deParam.set(k, deParam.has(k) && deParam.get(k) !== t ? null : t); });
    const v = e.vs.map(a => X(a)); if (funcoes.has(e.n)) return `${N(e.n)}(${v.join(', ')})`;
    const alvo = e.vs[0] ? X(e.vs[0], 9) : '', q = qualPronta(e.n), tp = e.vs[0] ? tipoDe(e.vs[0]) : null;
    switch (q) {
      case 'tamanho': return `len(${v[0]})`; case 'acrescente': return tp === 'conj' ? `${alvo}.add(${chave(e.vs[1])})` : `${alvo}.append(${v[1]})`;
      case 'retire': return `${alvo}.pop()`; case 'retire_frente': return tp === 'fila' ? `${alvo}.popleft()` : `${alvo}.pop(0)`;
      case 'insira': return `${alvo}.insert(${v[1]}, ${v[2]})`; case 'remova': return tp === 'mapa' ? `${alvo}.pop(${v[1]}, None)` : tp === 'conj' ? `${alvo}.discard(${v[1]})` : `${alvo}.pop(${v[1]}, None)`;
      case 'troque': return `${alvo}[${v[1]}], ${alvo}[${v[2]}] = ${alvo}[${v[2]}], ${alvo}[${v[1]}]`;
      case 'lista': return !v.length ? '[]' : `[${v[1] ?? 'None'}] * ${X(e.vs[0], 7)}`;
      case 'tabela': return `[[${v[2]}] * ${X(e.vs[1], 7)} for _ in range(${v[0]})]`;
      case 'mapa': return '{}'; case 'conjunto': return `set(${v[0] ?? ''})`; case 'fila': usa.add('deque'); return `deque(${v[0] ?? ''})`; case 'heap': return '[]';
      case 'ponha': usa.add('heapq'); return `heapq.heappush(${v[0]}, (${v[1]}, ${v[2] === 'None' ? 0 : v[2]}))`; case 'tire_menor': usa.add('heapq'); return `heapq.heappop(${v[0]})`;
      case 'pedaco': return `${alvo}[${v[1] === '0' ? '' : v[1]}:${maisUm(e.vs[2], 1)}]`; case 'copie': return `${alvo}.copy()`; case 'ordenada': return `sorted(${v[0]})`; case 'invertida': return `${alvo}[::-1]`;
      case 'minimo': return `min(${v.join(', ')})`; case 'maximo': return `max(${v.join(', ')})`; case 'soma': return `sum(${v[0]})`; case 'abs': return `abs(${v[0]})`;
      case 'piso': case 'teto': case 'log2': usa.add('math'); return `math.${{ piso: 'floor', teto: 'ceil', log2: 'log2' }[q]}(${v[0]})`;
      case 'chaves': return `list(${v[0]})`; case 'codigo': return `ord(${v[0]})`; case 'texto': return `str(${v[0]})`;
    }
    throw new Error(e.n);
  }
  const R = k => '    '.repeat(k);
  const bloco = (cs, k) => { if (!cs.length) saida.push(`${R(k)}pass`); cs.forEach(c => C(c, k)); };
  function C(c, k) {
    const p = s => saida.push(R(k) + s);
    switch (c.c) {
      case 'funcao': { const antes = tipos; tipos = { ...antes }; params = new Set(c.ps); c.ps.forEach((n, i) => anote(n, deParam.get(`${c.n} ${i}`))); if (saida.length) saida.push('', ''); p(`def ${N(c.n)}(${c.ps.map(N).join(', ')}):`); bloco(c.corpo, k + 1); tipos = antes; saida.push(''); return; }
      case 'guarde': {
        let tipoNovo;
        if (c.alvos.length === 1 && c.alvos[0].x === 'var') tipoNovo = tipoDe(c.v);
        c.alvos.forEach((a, i) => { if (a.x === 'var' && c.v.x === 'lista' && c.v.vs[i] && c.alvos.length > 1) anote(a.n, tipoDe(c.v.vs[i])); });
        const a = c.alvos.length === 1 ? c.alvos[0] : null, v = c.v;
        // `v += outra` mexe na lista que outra variável também pode estar vendo; o pseudocódigo cria uma nova
        const junta = v.x === 'bin' && v.o === '+' && (tipoDe(v) === 'lista' || (a.x === 'var' && params.has(a.n) && v.b.x !== 'val'));
        if (tipoNovo !== undefined) { const linha = `${X(a)} = ${v.x === 'lista' && v.solta ? v.vs.map(x => X(x)).join(', ') : X(v)}`; if (junta || !(v.x === 'bin' && ['+', '-', '*'].includes(v.o) && X(v.a) === X(a))) { p(linha); anote(a.n, tipoNovo); return; } }
        if (a && v.x === 'bin' && ['+', '-', '*'].includes(v.o) && X(v.a) === X(a) && !junta) return p(`${X(a)} ${v.o}= ${X(v.b)}`);
        return p(`${c.alvos.map(x => X(x)).join(', ')} = ${v.x === 'lista' && v.solta ? v.vs.map(x => X(x)).join(', ') : X(v)}`);
      }
      case 'chame': return p(X(c.v)); case 'mostre': return p(`print(${c.vs.map(v => X(v)).join(', ')})`);
      case 'devolva': return p(c.v ? `return ${X(c.v)}` : 'return'); case 'pare': return p('break'); case 'continue': return p('continue'); case 'garanta': return p(`assert ${X(c.cond)}`);
      case 'se': c.ramos.forEach((r, i) => { p(`${i ? 'elif' : 'if'} ${cond(r.cond)}:`); bloco(r.corpo, k + 1); }); if (c.outro) { p('else:'); bloco(c.outro, k + 1); } return;
      case 'enquanto': p(`while ${cond(c.cond)}:`); return bloco(c.corpo, k + 1);
      case 'repita': p(`for _ in range(${X(c.n)}):`); return bloco(c.corpo, k + 1);
      case 'cada': p(`for ${c.vars.map(N).join(', ')} in ${X(c.col)}:`); return bloco(c.corpo, k + 1);
      case 'para': {
        const passo = c.passo ? (c.passo.x === 'neg' && c.passo.a.x === 'val' ? -c.passo.a.v : c.passo.x === 'val' ? c.passo.v : null) : 1;
        const fim = passo === null ? `${X(c.ate, 5)} + (1 if ${X(c.passo)} > 0 else -1)` : maisUm(c.ate, passo > 0 ? 1 : -1), de = X(c.de);
        p(`for ${N(c.v)} in range(${de === '0' && passo === 1 ? '' : de + ', '}${fim}${passo === 1 ? '' : `, ${X(c.passo)}`}):`); return bloco(c.corpo, k + 1);
      }
    }
  }
  arv.forEach(c => C(c, 0));
  const topo = [usa.has('heapq') && 'import heapq', usa.has('math') && 'import math', usa.has('deque') && 'from collections import deque'].filter(Boolean);
  return ((topo.length ? topo.join('\n') + '\n\n\n' : '') + saida.join('\n')).replace(/\n{4,}/g, '\n\n\n').trim() + '\n';
}
