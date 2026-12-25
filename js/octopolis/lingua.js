// Octópolis: o pseudocódigo do curso, agora executável. É a mesma escrita das lições (←, enquanto, para i de a até b,
// devolva), em português ou em inglês, com ou sem acento. Este arquivo lê o texto, monta a árvore e executa contando
// cada operação; por isso o custo é medido em passos, nunca em segundos, e um laço sem fim para sozinho.
// Sem tela e sem eval: roda igual no navegador, no trabalhador e no Node (testes/octopolis.mjs).

export class Falha extends Error {
  // tipo: 'escrita' | 'nome' | 'valor' | 'indice' | 'laco' | 'pilha' | 'memoria' | 'garanta' | 'divisao'
  constructor(tipo, linha, pt, en, extra) { super(pt); Object.assign(this, { tipo, linha, pt, en: en || pt, extra: extra || null }); }
}
const semAcento = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '');

// ---------- palavras ----------
const CHAVES = {
  se: 'se', if: 'se', senao: 'senao', else: 'senao', enquanto: 'enquanto', while: 'enquanto', para: 'para', for: 'para',
  repita: 'repita', repeat: 'repita', funcao: 'funcao', function: 'funcao', devolva: 'devolva', return: 'devolva', retorne: 'devolva',
  mostre: 'mostre', show: 'mostre', pare: 'pare', break: 'pare', continue: 'continue', garanta: 'garanta', assert: 'garanta',
};
const OPER = { e: 'e', and: 'e', ou: 'ou', or: 'ou', nao: 'nao', not: 'nao', em: 'em', in: 'em', div: 'div', mod: 'mod' };
const VALOR = { verdadeiro: true, true: true, falso: false, false: false, nada: null, none: null, infinito: Infinity, infinity: Infinity };
const PEDACOS = { cada: 'cada', each: 'cada', de: 'de', from: 'de', ate: 'ate', to: 'ate', passo: 'passo', step: 'passo', vezes: 'vezes', times: 'vezes' };
const canon = (tab, w) => { const k = semAcento(w); return Object.hasOwn(tab, k) ? tab[k] : undefined; };

// ---------- leitura: do texto às peças ----------
const SIMB = { '≤': '<=', '≥': '>=', '≠': '!=', '×': '*', '·': '*', '−': '-', '–': '-', '÷': '/', '←': '<-', ':=': '<-', '==': '=', '<>': '!=', '//': 'div', '%': 'mod' };
export function pecas(txt) {
  const saida = [], recuos = [0], linhas = String(txt).normalize('NFC').replace(/\r/g, '').split('\n');
  let dentro = 0, abriu = 0;
  linhas.forEach((bruta, k) => {
    const lin = k + 1, l = bruta.replace(/\t/g, '  ').replace(/\u00a0/g, ' ');
    let i = 0;
    if (!dentro) {
      while (l[i] === ' ') i++;
      if (i >= l.length || l[i] === '#') return;
      if (i > recuos.at(-1)) { recuos.push(i); saida.push({ t: 'abre', lin }); }
      while (i < recuos.at(-1)) { recuos.pop(); saida.push({ t: 'fecha', lin }); }
      if (i !== recuos.at(-1)) throw new Falha('escrita', lin, 'O recuo desta linha não combina com nenhum bloco acima. Alinhe com a linha do mesmo nível.', 'This line\'s indentation does not match any block above. Line it up with the line at the same level.');
    }
    while (i < l.length) {
      const c = l[i];
      if (c === ' ') { i++; continue; }
      if (c === '#') break;
      let m;
      if ((m = /^\d+(\.\d+)?/.exec(l.slice(i)))) {
        i += m[0].length;
        if (/[\p{L}_]/u.test(l[i] || '')) throw new Falha('escrita', lin, `\`${m[0]}${l[i]}\` não é número nem nome. Um nome não começa com algarismo, e a multiplicação se escreve com ×.`, `\`${m[0]}${l[i]}\` is neither a number nor a name. A name can't start with a digit, and multiplication is written with ×.`);
        saida.push({ t: 'num', v: Number(m[0]), lin }); continue;
      }
      if ((m = /^[\p{L}_][\p{L}\p{N}_]*/u.exec(l.slice(i)))) { saida.push({ t: 'nome', v: m[0], lin }); i += m[0].length; continue; }
      if (c === '"' || c === '“' || c === '\'' || c === '”') {
        const fim = c === '\'' ? '\'' : null; let j = i + 1, s = '';
        while (j < l.length && (fim ? l[j] !== fim : !'"”“'.includes(l[j]))) s += l[j++];
        if (j >= l.length) throw new Falha('escrita', lin, 'Um texto foi aberto com aspas e não foi fechado nesta linha.', 'A text was opened with a quote and not closed on this line.');
        saida.push({ t: 'txt', v: s, lin }); i = j + 1; continue;
      }
      if (c === '∞') { saida.push({ t: 'nome', v: 'infinito', lin }); i++; continue; }
      const dois = l.slice(i, i + 2), op = ['<-', ':=', '<=', '>=', '!=', '<>', '==', '//'].includes(dois) ? dois : c;
      if (op.length === 1 && !'←≤≥≠×·−–÷+-*/%=<>()[]{}.,;:'.includes(c)) throw new Falha('escrita', lin, `O sinal \`${c}\` não existe no pseudocódigo.`, `The symbol \`${c}\` does not exist in the pseudocode.`);
      if ('([{'.includes(op)) { if (!dentro++) abriu = lin; }
      if (')]}'.includes(op)) { if (!dentro) throw new Falha('escrita', lin, `Há um \`${op}\` sobrando: nada foi aberto antes dele.`, `There is an extra \`${op}\`: nothing was opened before it.`); dentro--; }
      saida.push({ t: 'op', v: SIMB[op] || op, cru: op, lin }); i += op.length;
    }
    if (!dentro) saida.push({ t: 'nl', lin });
  });
  const ult = linhas.length;
  if (dentro) throw new Falha('escrita', abriu, 'Um parêntese, colchete ou chave aberto nesta linha não foi fechado.', 'A parenthesis, bracket or brace opened on this line was never closed.');
  while (recuos.length > 1) { recuos.pop(); saida.push({ t: 'fecha', lin: ult }); }
  saida.push({ t: 'fim', lin: ult });
  return saida;
}

// ---------- gramática: das peças à árvore ----------
export function ler(txt) {
  const P = pecas(txt); let p = 0;
  const ve = (k = 0) => P[Math.min(p + k, P.length - 1)], eh = v => ve().t === 'op' && ve().v === v;
  const erro = (pt, en, lin = ve().lin) => { throw new Falha('escrita', lin, pt, en); };
  const nomePeca = x => (x.t === 'nl' || x.t === 'fim' || x.t === 'fecha' || x.t === 'abre' ? null : x.t === 'txt' ? `"${x.v}"` : String(x.cru || x.v));
  const achou = () => { const n = nomePeca(ve()); return n ? [`apareceu \`${n}\``, `found \`${n}\``] : ['a linha acabou', 'the line ended']; };
  const quer = (v, pt, en) => { if (eh(v)) return P[p++]; const [a, b] = achou(); erro(`${pt || `Faltou \`${v}\``}: ${a}.`, `${en || `Missing \`${v}\``}: ${b}.`, ve().t === 'nl' ? ve().lin : ve(-1)?.lin ?? ve().lin); };
  const chave = () => (ve().t === 'nome' ? canon(CHAVES, ve().v) : undefined);
  const pedaco = w => ve().t === 'nome' && canon(PEDACOS, ve().v) === w;
  const oper = () => (ve().t === 'nome' ? canon(OPER, ve().v) : ve().t === 'op' && (ve().v === 'div' || ve().v === 'mod') ? ve().v : undefined);

  function programa() {
    const corpo = [];
    while (ve().t !== 'fim') {
      if (ve().t === 'nl') { p++; continue; }
      if (ve().t === 'abre') erro('Esta linha está recuada sem motivo: o recuo só entra depois de uma linha que termina com `:`.', 'This line is indented for no reason: indentation only follows a line ending in `:`.');
      corpo.push(...linha(true));
    }
    return corpo;
  }
  function bloco(dono) {
    const lin = ve(-1)?.lin ?? ve().lin;
    if (!eh(':')) {
      const [a, b] = achou();
      if (eh('<-') || eh('=')) erro('Para comparar, use `=` entre os dois valores e termine a linha com `:`.', 'To compare, put `=` between the two values and end the line with `:`.');
      erro(`A linha do \`${dono}\` termina com dois-pontos, e aqui ${a}.`, `The \`${dono}\` line ends with a colon, and here ${b === 'the line ended' ? b : `we ${b}`}.`, lin);
    }
    p++;
    if (ve().t !== 'nl') return linha(false);
    p++;
    if (ve().t !== 'abre') erro(`O bloco do \`${dono}\` está vazio. O que fica dentro dele vai na linha de baixo, com recuo.`, `The \`${dono}\` block is empty. What goes inside it belongs on the next line, indented.`, lin);
    p++;
    const corpo = [];
    while (ve().t !== 'fecha' && ve().t !== 'fim') { if (ve().t === 'nl') { p++; continue; } if (ve().t === 'abre') erro('Esta linha está mais recuada do que as vizinhas do mesmo bloco.', 'This line is indented more than its neighbours in the same block.'); corpo.push(...linha(false)); }
    if (ve().t === 'fecha') p++;
    return corpo;
  }
  // uma linha pode ter vários comandos separados por ;
  function linha(topo) {
    const saida = [];
    for (;;) {
      const c = comando(topo); saida.push(c);
      if (eh(';')) { p++; if (ve().t === 'nl') { p++; return saida; } continue; }
      if (c.bloco) return saida;
      if (ve().t === 'nl') { p++; return saida; }
      if (ve().t === 'fim' || ve().t === 'fecha') return saida;
      const [a, b] = achou();
      if (oper() === undefined && ve().t === 'nome' && ve(-1).t === 'nome') erro(`Não entendi esta linha: depois de \`${nomePeca(ve(-1))}\` ${a}. Falta um sinal ou uma vírgula entre os dois?`, `I couldn't read this line: after \`${nomePeca(ve(-1))}\` we ${b}. Is there a sign or a comma missing between them?`);
      erro(`Sobrou algo no fim da linha: ${a}.`, `Something is left over at the end of the line: ${b}.`);
    }
  }
  function comando(topo) {
    const lin = ve().lin, k = chave(), seg = ve(1), palavra = ve().v;
    const atrib = seg.t === 'op' && ['<-', '=', '[', '.', ','].includes(seg.v) && k !== 'devolva' && k !== 'mostre' && !(seg.v === '[' && ['se', 'enquanto', 'garanta'].includes(k)); // se [a, b] em pares:
    if (k && !atrib) {
      p++;
      if (k === 'se') {
        const ramos = [{ lin, cond: expr(), corpo: bloco(palavra) }]; let outro = null;
        for (;;) {
          while (ve().t === 'nl' && chaveEm(1) === 'senao') p++;
          if (chave() !== 'senao') break;
          const l2 = ve().lin, w = ve().v; p++; if (eh(',')) p++;
          if (chave() === 'se') { p++; ramos.push({ lin: l2, cond: expr(), corpo: bloco(w) }); continue; }
          outro = bloco(w); break;
        }
        return { c: 'se', lin, ramos, outro, bloco: true };
      }
      if (k === 'senao') erro(`Este \`${palavra}\` não tem um \`se\` logo acima, no mesmo recuo.`, `This \`${palavra}\` has no matching \`if\` right above it, at the same indentation.`, lin);
      if (k === 'enquanto') return { c: 'enquanto', lin, cond: expr(), corpo: bloco(palavra), bloco: true };
      if (k === 'repita') { const n = expr(); if (!pedaco('vezes')) erro('Escreva `repita n vezes:`.', 'Write `repeat n times:`.', lin); p++; return { c: 'repita', lin, n, corpo: bloco(palavra), bloco: true }; }
      if (k === 'para') {
        if (pedaco('cada')) {
          p++; const paren = eh('('); if (paren) p++;
          const vars = [nome('variável', 'variable')]; while (eh(',')) { p++; vars.push(nome('variável', 'variable')); }
          if (paren) quer(')');
          if (oper() !== 'em') erro('Escreva `para cada x em lista:`.', 'Write `for each x in list:`.', lin);
          p++; const col = expr(); return { c: 'cada', lin, vars, col, corpo: bloco(palavra), bloco: true };
        }
        const v = nome('variável', 'variable');
        if (!pedaco('de')) erro(`Escreva \`para ${v} de 0 até n - 1:\` ou \`para cada ${v} em lista:\`.`, `Write \`for ${v} from 0 to n - 1:\` or \`for each ${v} in list:\`.`, lin);
        p++; const de = expr();
        if (!pedaco('ate')) erro(`Faltou o \`até\`: \`para ${v} de 0 até n - 1:\`.`, `The \`to\` is missing: \`for ${v} from 0 to n - 1:\`.`, lin);
        p++; const ate = expr(); let passo = null;
        if (pedaco('passo')) { p++; passo = expr(); }
        return { c: 'para', lin, v, de, ate, passo, corpo: bloco(palavra), bloco: true };
      }
      if (k === 'funcao') {
        if (!topo) erro('Uma função se escreve fora das outras, sem recuo.', 'A function is written outside the others, with no indentation.', lin);
        const n = nome('função', 'function'); quer('('); const ps = [];
        while (!eh(')')) { ps.push(nome('parâmetro', 'parameter')); if (eh(',')) p++; else if (!eh(')')) quer(')', 'Os parâmetros são separados por vírgula', 'Parameters are separated by commas'); }
        p++; return { c: 'funcao', lin, n, ps, corpo: bloco(palavra), bloco: true };
      }
      if (k === 'devolva') return { c: 'devolva', lin, v: ['nl', 'fecha', 'fim'].includes(ve().t) || eh(';') ? null : listaExpr() };
      if (k === 'mostre') { const vs = [expr()]; while (eh(',')) { p++; vs.push(expr()); } return { c: 'mostre', lin, vs }; }
      if (k === 'garanta') return { c: 'garanta', lin, cond: expr() };
      return { c: k, lin };
    }
    if (ve().t === 'nome' && canon(OPER, palavra) === undefined && ve(1).t === 'nome' && canon(OPER, ve(1).v) === undefined) erro(`Não conheço o comando \`${palavra}\`. Para guardar um valor, escreva \`nome ← valor\`.`, `I don't know the command \`${palavra}\`. To store a value, write \`name ← value\`.`);
    const alvos = [pos()]; while (eh(',')) { p++; alvos.push(pos()); }
    if (eh('<-') || eh('=')) {
      p++;
      for (const a of alvos) if (!['var', 'ind', 'campo'].includes(a.x)) erro('À esquerda da seta vai um nome, uma posição `v[i]` ou um campo `no.chave`.', 'To the left of the arrow goes a name, a position `v[i]` or a field `node.key`.', lin);
      const v = listaExpr(); return { c: 'guarde', lin, alvos, v };
    }
    if (alvos.length === 1 && alvos[0].x === 'cham') return { c: 'chame', lin, v: alvos[0] };
    const [a, b] = achou();
    erro(`Esta linha não faz nada: ${a}. Para guardar um valor, use a seta: \`x ← 0\`.`, `This line does nothing: ${b}. To store a value, use the arrow: \`x ← 0\`.`, lin);
  }
  function chaveEm(k) { const x = ve(k); return x.t === 'nome' ? canon(CHAVES, x.v) : undefined; }
  function nome(pt, en) { if (ve().t !== 'nome') { const [a, b] = achou(); erro(`Aqui vai o nome da ${pt}, e ${a}.`, `The ${en} name goes here, and we ${b}.`); } return P[p++].v; }
  // a, b à direita da seta ou do devolva viram uma lista
  function listaExpr() { const lin = ve().lin, a = expr(); if (!eh(',')) return a; const vs = [a]; while (eh(',')) { p++; vs.push(expr()); } return { x: 'lista', lin, vs, solta: true }; }
  const bin = (abaixo, ops) => () => { let a = abaixo(); for (;;) { const o = ops(); if (!o) return a; const lin = ve().lin; p++; a = { x: 'bin', o, lin, a, b: abaixo() }; } };
  // uma conta encaixada demais estouraria a pilha do navegador: aqui vira um aviso
  let fundura = 0;
  const dentro = f => { if (++fundura > 200) erro('Esta conta tem partes demais, uma dentro da outra. Divida-a em mais de uma linha.', 'This expression has too many parts, one inside the other. Split it over more than one line.'); const v = f(); fundura--; return v; };
  const expr = () => dentro(ouE);
  const ouE = () => { let a = eE(); while (oper() === 'ou') { const lin = ve().lin; p++; a = { x: 'ou', lin, a, b: eE() }; } return a; };
  const eE = () => { let a = naoE(); while (oper() === 'e') { const lin = ve().lin; p++; a = { x: 'e', lin, a, b: naoE() }; } return a; };
  const naoE = () => { if (oper() === 'nao' && !(ve(1).t === 'op' && [')', ',', '<-'].includes(ve(1).v))) { const lin = ve().lin; p++; return { x: 'nao', lin, a: dentro(naoE) }; } return comp(); };
  const COMP = ['=', '!=', '<', '<=', '>', '>='];
  function comp() {
    const a = soma(), lin = ve().lin;
    if (ve().t === 'op' && COMP.includes(ve().v)) {
      const vs = [a], os = [];
      while (ve().t === 'op' && COMP.includes(ve().v)) { os.push(ve().v); p++; vs.push(soma()); }
      return os.length === 1 ? { x: 'cmp', o: os[0], lin, a, b: vs[1] } : { x: 'cadeia', lin, vs, os }; // 0 ≤ i < n
    }
    if (oper() === 'em') { p++; return { x: 'em', lin, a, b: soma() }; }
    if (oper() === 'nao' && ve(1).t === 'nome' && canon(OPER, ve(1).v) === 'em') { p += 2; return { x: 'nao', lin, a: { x: 'em', lin, a, b: soma() } }; }
    if (eh('<-') && ve().cru === '<-' && ve(1).t === 'num') erro('`<-` é a seta de guardar. Para comparar com um negativo, deixe um espaço: `x < -1`.', '`<-` is the store arrow. To compare with a negative number, leave a space: `x < -1`.');
    return a;
  }
  const soma = bin(() => prod(), () => (eh('+') || eh('-') ? ve().v : null));
  const prod = bin(() => sinal(), () => (eh('*') || eh('/') ? ve().v : ['div', 'mod'].includes(oper()) ? oper() : null));
  function sinal() { if (eh('-')) { const lin = ve().lin; p++; return { x: 'neg', lin, a: dentro(sinal) }; } if (eh('+')) { p++; return dentro(sinal); } return pos(); }
  function pos() {
    let a = base();
    for (;;) {
      const lin = ve().lin;
      if (eh('[')) { p++; if (eh(']')) erro('Faltou a posição dentro dos colchetes.', 'The position inside the brackets is missing.'); const i = expr(); quer(']'); a = { x: 'ind', lin, a, i }; continue; }
      if (eh('.')) { p++; a = { x: 'campo', lin, a, n: nome('campo', 'field') }; continue; }
      if (eh('(')) erro('Só um nome de função pode ser seguido de parênteses.', 'Only a function name can be followed by parentheses.');
      return a;
    }
  }
  function args(fim) { const vs = []; while (!eh(fim)) { vs.push(expr()); if (eh(',')) p++; else if (!eh(fim)) quer(fim, `Faltou uma vírgula ou \`${fim}\``, `Missing a comma or \`${fim}\``); } p++; return vs; }
  function base() {
    const x = ve(), lin = x.lin;
    if (x.t === 'num' || x.t === 'txt') { p++; return { x: 'val', lin, v: x.v }; }
    if (x.t === 'nome') {
      const val = canon(VALOR, x.v); if (val !== undefined && !(ve(1).t === 'op' && ve(1).v === '(')) { p++; return { x: 'val', lin, v: val }; }
      if (canon(CHAVES, x.v) && !(ve(1).t === 'op' && ['<-', '='].includes(ve(1).v)) && ['se', 'senao', 'enquanto', 'para', 'repita', 'funcao', 'devolva'].includes(canon(CHAVES, x.v))) erro(`\`${x.v}\` é um comando e não pode aparecer no meio de uma conta.`, `\`${x.v}\` is a command and can't appear inside an expression.`);
      p++;
      if (eh('(')) { p++; return { x: 'cham', lin, n: x.v, vs: args(')') }; }
      return { x: 'var', lin, n: x.v };
    }
    if (eh('(')) { p++; const a = expr(); if (eh(',')) { const vs = [a]; while (eh(',')) { p++; if (eh(')')) break; vs.push(expr()); } quer(')'); return { x: 'lista', lin, vs }; } quer(')'); return a; }
    if (eh('[')) { p++; return { x: 'lista', lin, vs: args(']') }; }
    if (eh('{')) {
      p++; const cs = [];
      while (!eh('}')) { const n = nome('campo', 'field'); quer(':', 'Cada campo se escreve `nome: valor`', 'Each field is written `name: value`'); cs.push([n, expr()]); if (eh(',')) p++; else if (!eh('}')) quer('}'); }
      p++; return { x: 'reg', lin, cs };
    }
    const [a, b] = achou();
    erro(`Falta um valor nesta conta: ${a}.`, `A value is missing in this expression: ${b}.`, x.t === 'nl' ? x.lin : lin);
  }
  return { programa, soExpressao: () => { while (ve().t === 'nl') p++; const v = listaExpr(); while (ve().t === 'nl') p++; if (ve().t !== 'fim') { const [a, b] = achou(); erro(`Sobrou algo depois do valor: ${a}.`, `Something is left over after the value: ${b}.`); } return v; } };
}

// ---------- valores ----------
export class Registro { constructor(c) { this.c = c; } }
export class Mapa { constructor() { this.m = new Map(); } }
export class Conjunto { constructor() { this.m = new Map(); } }
export class Fila { constructor(a = []) { this.a = a; this.i = 0; } get n() { return this.a.length - this.i; } }
export class Heap { constructor() { this.a = []; } }
const chaveDe = v => typeof v === 'number' ? v : typeof v === 'string' ? 's' + v : typeof v === 'boolean' ? 'b' + v : v === null ? 'nada' : Array.isArray(v) ? chaveDaLista(v) : undefined;
function chaveDaLista(v) { const ks = v.map(chaveDe); return ks.includes(undefined) ? undefined : `[${ks.join('\u0001')}]`; }
const TIPO = v => (v === null ? ['nada', 'none'] : typeof v === 'number' ? ['um número', 'a number'] : typeof v === 'string' ? ['um texto', 'a text'] : typeof v === 'boolean' ? ['verdadeiro ou falso', 'true or false'] : Array.isArray(v) ? ['uma lista', 'a list'] : v instanceof Mapa ? ['um mapa', 'a map'] : v instanceof Conjunto ? ['um conjunto', 'a set'] : v instanceof Fila ? ['uma fila', 'a queue'] : v instanceof Heap ? ['um heap', 'a heap'] : ['um registro', 'a record']);
export function iguais(a, b) {
  if (a === b) return true;
  if (Array.isArray(a)) return Array.isArray(b) && a.length === b.length && a.every((x, i) => iguais(x, b[i]));
  if (a instanceof Registro) return b instanceof Registro && Object.keys(a.c).length === Object.keys(b.c).length && Object.keys(a.c).every(k => k in b.c && iguais(a.c[k], b.c[k]));
  if (a instanceof Mapa) return b instanceof Mapa && a.m.size === b.m.size && [...a.m].every(([k, [, v]]) => b.m.has(k) && iguais(v, b.m.get(k)[1]));
  if (a instanceof Conjunto) return b instanceof Conjunto && a.m.size === b.m.size && [...a.m.keys()].every(k => b.m.has(k));
  if (a instanceof Fila) return b instanceof Fila && iguais(a.a.slice(a.i), b.a.slice(b.i));
  return false;
}
export function copiar(v) {
  if (Array.isArray(v)) return v.map(copiar);
  if (v instanceof Registro) return new Registro(Object.fromEntries(Object.entries(v.c).map(([k, x]) => [k, copiar(x)])));
  if (v instanceof Mapa) { const o = new Mapa(); for (const [k, [a, b]] of v.m) o.m.set(k, [a, copiar(b)]); return o; }
  if (v instanceof Conjunto) { const o = new Conjunto(); o.m = new Map(v.m); return o; }
  if (v instanceof Fila) return new Fila(v.a.slice(v.i).map(copiar));
  if (v instanceof Heap) { const o = new Heap(); o.a = v.a.map(copiar); return o; }
  return v;
}
// Escreve um valor como ele se escreve no pseudocódigo
export function escrever(v, lang = 'pt', max = 90) {
  const T = lang === 'en' ? { v: 'true', f: 'false', n: 'none', mapa: 'map', conj: 'set', fila: 'queue', heap: 'heap' } : { v: 'verdadeiro', f: 'falso', n: 'nada', mapa: 'mapa', conj: 'conjunto', fila: 'fila', heap: 'heap' };
  const w = (x, d) => {
    if (x === null || x === undefined) return T.n;
    if (x === true) return T.v; if (x === false) return T.f;
    if (typeof x === 'number') return x === Infinity ? '∞' : x === -Infinity ? '-∞' : Number.isInteger(x) ? String(x) : String(Math.round(x * 1e6) / 1e6);
    if (typeof x === 'string') return `"${x}"`;
    if (d > 8) return '…';
    const lista = a => { const s = []; let t = 0; for (const y of a) { const z = w(y, d + 1); t += z.length + 2; if (t > max) { s.push('…'); break; } s.push(z); } return s.join(', '); };
    if (Array.isArray(x)) return `[${lista(x)}]`;
    if (x instanceof Registro) return `{${Object.entries(x.c).map(([k, y]) => `${k}: ${w(y, d + 1)}`).join(', ')}}`;
    if (x instanceof Mapa) return `${T.mapa}{${[...x.m.values()].slice(0, 12).map(([k, y]) => `${w(k, d + 1)}: ${w(y, d + 1)}`).join(', ')}${x.m.size > 12 ? ', …' : ''}}`;
    if (x instanceof Conjunto) return `${T.conj}{${lista(x.m.values())}}`;
    if (x instanceof Fila) return `${T.fila}[${lista(x.a.slice(x.i))}]`;
    if (x instanceof Heap) return `${T.heap}[${lista(x.a.map(y => y.slice(0, 2)))}]`;
    return String(x);
  };
  const s = w(v, 0); return s.length > max * 3 ? s.slice(0, max * 3) + '…' : s;
}
// Ordem entre dois valores do mesmo tipo (listas comparam item a item). Devolve <0, 0, >0 ou undefined.
export function ordem(a, b) {
  if (typeof a === 'number' && typeof b === 'number') return a < b ? -1 : a > b ? 1 : 0;
  if (typeof a === 'string' && typeof b === 'string') return a < b ? -1 : a > b ? 1 : 0;
  if (Array.isArray(a) && Array.isArray(b)) { for (let i = 0; i < Math.min(a.length, b.length); i++) { if (iguais(a[i], b[i])) continue; return ordem(a[i], b[i]); } return a.length - b.length; }
  return undefined;
}

// ---------- funções prontas: [nome pt, nome en, mínimo, máximo de valores] ----------
export const PRONTAS = {
  tamanho: ['tamanho', 'size', 1, 1], acrescente: ['acrescente', 'append', 2, 2], retire: ['retire', 'pop', 1, 1], retire_frente: ['retire_frente', 'pop_front', 1, 1],
  insira: ['insira', 'insert', 3, 3], remova: ['remova', 'remove', 2, 2], troque: ['troque', 'swap', 3, 3], lista: ['lista', 'list', 0, 2], tabela: ['tabela', 'table', 3, 3],
  mapa: ['mapa', 'map', 0, 0], conjunto: ['conjunto', 'set', 0, 1], fila: ['fila', 'queue', 0, 1], heap: ['heap', 'heap', 0, 0], ponha: ['ponha', 'push', 3, 3], tire_menor: ['tire_menor', 'pop_min', 1, 1],
  pedaco: ['pedaço', 'slice', 3, 3], copie: ['copie', 'copy', 1, 1], ordenada: ['ordenada', 'sorted', 1, 1], invertida: ['invertida', 'reversed', 1, 1],
  minimo: ['mínimo', 'min', 1, 9], maximo: ['máximo', 'max', 1, 9], soma: ['soma', 'sum', 1, 1], abs: ['abs', 'abs', 1, 1], piso: ['piso', 'floor', 1, 1], teto: ['teto', 'ceil', 1, 1],
  log2: ['log2', 'log2', 1, 1], chaves: ['chaves', 'keys', 1, 1], codigo: ['código', 'code', 1, 1], texto: ['texto', 'text', 1, 1],
};
const PRONTA = {}; for (const [k, [a, b]] of Object.entries(PRONTAS)) { PRONTA[semAcento(a)] = k; PRONTA[b] = k; }
export const qualPronta = n => (Object.hasOwn(PRONTA, semAcento(n)) ? PRONTA[semAcento(n)] : null);
const MAX_CELULAS = 3e6;

// ---------- execução ----------
export function compilar(txt) {
  const arvore = ler(txt).programa(), funcoes = new Map(), usa = new Set();
  for (const c of arvore) if (c.c === 'funcao') {
    if (funcoes.has(c.n)) throw new Falha('escrita', c.lin, `A função \`${c.n}\` foi escrita duas vezes.`, `The function \`${c.n}\` was written twice.`);
    funcoes.set(c.n, { n: c.n, ps: c.ps, lin: c.lin, corpo: c.corpo });
  }
  // funções prontas usadas (para as que o exercício proíbe), e nomes usados como posição de cada lista (para os ponteiros do rastro)
  const ponteiros = {};
  const anda = (o, dentro) => { if (!o || typeof o !== 'object') return; if (Array.isArray(o)) { o.forEach(x => anda(x)); return; } if (o.x === 'cham' && !funcoes.has(o.n)) { const q = qualPronta(o.n); if (q) usa.add(q); } if (o.x === 'ind' && o.a.x === 'var') vars(o.i, o.a.n); for (const v of Object.values(o)) if (v && typeof v === 'object') anda(v, dentro); };
  const vars = (e, lista) => { if (!e) return; if (e.x === 'var') (ponteiros[lista] ??= new Set()).add(e.n); else if (e.x === 'bin') { vars(e.a, lista); vars(e.b, lista); } };
  anda(arvore);
  return { arvore, funcoes, usa, ponteiros: Object.fromEntries(Object.entries(ponteiros).map(([k, v]) => [k, [...v]])), txt };
}

// Cria uma máquina com o programa carregado. opts: { teto, rastro (máximo de passos), fundo (pilha) }
export function maquina(prog, opts = {}) {
  const K = { ops: 0, teto: opts.teto || 2e6, cel: 0, pico: 0, lin: 0, prof: 0, ret: null, saida: [], tr: null, toq: [], pilha: [], cont: { cmp: 0, ler: 0, gravar: 0, conta: 0 } };
  const FUNDO = opts.fundo || 900, globais = new Map(), ids = new WeakMap(); let serie = 0;
  const falha = (tipo, pt, en, extra) => { throw new Falha(tipo, K.lin, pt, en, extra); };
  const tique = c => { K.ops += c; if (K.ops > K.teto) falha('laco', 'O programa passou do limite de operações e foi parado.', 'The program went past the operation limit and was stopped.', lacoAtual()); };
  const ocupa = n => { K.cel += n; if (K.cel > K.pico) K.pico = K.cel; if (K.cel > MAX_CELULAS) falha('memoria', 'O programa pediu memória demais e foi parado. Há uma lista que cresce sem parar?', 'The program asked for too much memory and was stopped. Is a list growing without end?'); };
  const id = o => { if (typeof o === 'string') return 's:' + o.slice(0, 80); let i = ids.get(o); if (!i) ids.set(o, i = ++serie); return i; };
  const toca = (o, i, m) => { if (K.tr) K.toq.push([id(o), i, m]); };
  let lacos = []; // pilha de laços ativos, para explicar um laço que não termina
  function lacoAtual() { const l = lacos.findLast(x => x.voltas > 200) || lacos.at(-1); return l ? { lin: l.lin, voltas: l.voltas, antes: l.antes, agora: l.agora?.() } : null; }

  // ---- expressões ----
  const logico = (v, lin) => { if (typeof v !== 'boolean') { K.lin = lin; const [a, b] = TIPO(v); falha('valor', `Aqui precisa de uma comparação, que dá verdadeiro ou falso, e veio ${a}.`, `A comparison (true or false) is needed here, and we got ${b}.`); } return v; };
  function indexar(o, i, lin, gravar) {
    if (Array.isArray(o) || typeof o === 'string') {
      if (typeof i !== 'number' || !Number.isInteger(i)) { K.lin = lin; const [a, b] = TIPO(i); falha('indice', typeof i === 'number' ? `A posição ${i} não é um número inteiro. Use \`div\` para dividir sem sobra.` : `A posição de uma lista é um número inteiro, e veio ${a}.`, typeof i === 'number' ? `Position ${i} is not a whole number. Use \`div\` to divide without a remainder.` : `A list position is a whole number, and we got ${b}.`); }
      if (i < 0 || i >= o.length) { K.lin = lin; falha('indice', o.length ? `A posição ${i} não existe: a lista tem ${o.length} ${o.length === 1 ? 'item' : 'itens'}, da posição 0 até a ${o.length - 1}.` : `A posição ${i} não existe: a lista está vazia.`, o.length ? `Position ${i} does not exist: the list has ${o.length} ${o.length === 1 ? 'item' : 'items'}, from position 0 to ${o.length - 1}.` : `Position ${i} does not exist: the list is empty.`, { i, n: o.length }); }
      if (gravar && typeof o === 'string') falha('valor', 'Um texto não muda por dentro. Monte um texto novo.', 'A text does not change inside. Build a new one.');
      return i;
    }
    if (o instanceof Mapa) { const k = chaveDe(i); if (k === undefined) { const [a, b] = TIPO(i); falha('valor', `A chave de um mapa não pode ser ${a}.`, `A map key can't be ${b}.`); } return k; }
    K.lin = lin; const [a, b] = TIPO(o);
    falha('valor', o === null ? 'Aqui havia `nada` no lugar de uma lista. Alguém devolveu ou guardou `nada` antes?' : `Só listas, textos e mapas têm posições com colchetes, e aqui veio ${a}.`, o === null ? 'There was `none` here instead of a list. Did something return or store `none` earlier?' : `Only lists, texts and maps have positions in brackets, and here we got ${b}.`);
  }
  const numeros = (a, b, o, lin) => { if (typeof a === 'number' && typeof b === 'number') return; K.lin = lin; const r = typeof a === 'number' ? b : a, [x, y] = TIPO(r); falha('valor', r === null ? `A conta com \`${o}\` recebeu \`nada\`. Alguma função terminou sem \`devolva\`?` : `A conta com \`${o}\` precisa de dois números, e veio ${x}.`, r === null ? `The \`${o}\` operation got \`none\`. Did a function end without \`return\`?` : `The \`${o}\` operation needs two numbers, and we got ${y}.`); };
  const parecido = (n, lista) => { const d = (a, b) => { const m = Array.from({ length: a.length + 1 }, (_, i) => [i]); for (let j = 1; j <= b.length; j++) m[0][j] = j; for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) m[i][j] = Math.min(m[i - 1][j] + 1, m[i][j - 1] + 1, m[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); return m[a.length][b.length]; }; const s = semAcento(n).toLowerCase(); let melhor = null, md = Math.max(1, Math.floor(s.length / 3)) + 1; for (const c of lista) { const q = d(s, semAcento(c).toLowerCase()); if (q < md) { md = q; melhor = c; } } return melhor; };

  // uma comparação pronta para receber os dois valores
  function compara(o, lin) {
    if (o === '=' || o === '!=') return (x, y) => { tique(Array.isArray(x) && Array.isArray(y) ? Math.min(x.length, y.length) + 1 : 1); K.cont.cmp++; return iguais(x, y) === (o === '='); };
    const t = o === '<' ? r => r < 0 : o === '<=' ? r => r <= 0 : o === '>' ? r => r > 0 : r => r >= 0;
    return (x, y) => {
      tique(1); K.cont.cmp++;
      const r = typeof x === 'number' && typeof y === 'number' ? x - y : ordem(x, y);
      if (r === undefined) { K.lin = lin; const [p, q] = TIPO(x), [p2, q2] = TIPO(y); falha('valor', `Não dá para dizer qual é menor entre ${p} e ${p2}.`, `There is no telling which is smaller between ${q} and ${q2}.`); }
      return x === y ? t(0) : t(r); // ∞ − ∞ não é número
    };
  }
  // da fila e do heap só se enxerga a frente: f[0], h[0]
  function frente(o, q, lin) {
    K.lin = lin; const fila = o instanceof Fila;
    if (q !== 0) falha('indice', fila ? 'De uma fila só se vê a frente: `f[0]`.' : 'De um heap só se vê o menor: `h[0]`, que é um par `[prioridade, item]`.', fila ? 'Only the front of a queue can be seen: `f[0]`.' : 'Only the smallest item of a heap can be seen: `h[0]`, which is a pair `[priority, item]`.');
    if (fila ? !o.n : !o.a.length) falha('indice', fila ? 'A fila está vazia: não há frente para ver.' : 'O heap está vazio: não há menor para ver.', fila ? 'The queue is empty: there is no front to see.' : 'The heap is empty: there is no smallest item to see.');
    tique(1); K.cont.ler++; return fila ? o.a[o.i] : o.a[0].slice(0, 2);
  }
  const caro = n => { if (K.ops + n + 1 > K.teto) falha('laco', `Criar ${n} casas de uma vez passa do limite de trabalho.`, `Creating ${n} slots at once goes past the work limit.`, { casas: n }); };

  function E(n, S) {
    const lin = n.lin;
    switch (n.x) {
      case 'val': { const v = n.v; return () => v; }
      case 'var': {
        const nome = n.n, s = S.slot(nome);
        const nada = () => { K.lin = lin; const q = parecido(nome, [...S.nomes.keys(), ...globais.keys()].filter(x => x !== nome)); falha('nome', S.nomes.has(nome) ? `\`${nome}\` foi usada antes de receber um valor.` : `Ninguém criou \`${nome}\` antes desta linha.${q ? ` Você quis dizer \`${q}\`?` : ''}`, S.nomes.has(nome) ? `\`${nome}\` was used before getting a value.` : `Nothing created \`${nome}\` before this line.${q ? ` Did you mean \`${q}\`?` : ''}`); };
        if (s === undefined) return () => { const v = globais.get(nome); if (v === undefined) nada(); return v; };
        return f => { let v = f[s]; if (v === undefined) { v = globais.get(nome); if (v === undefined) nada(); } return v; };
      }
      case 'lista': { const vs = n.vs.map(v => E(v, S)), t = vs.length; return f => { const o = new Array(t); for (let i = 0; i < t; i++) o[i] = vs[i](f); tique(1); ocupa(t); return o; }; }
      case 'reg': { const cs = n.cs.map(([k, v]) => [k, E(v, S)]); return f => { const o = {}; for (const [k, v] of cs) o[k] = v(f); tique(1); ocupa(cs.length); return new Registro(o); }; }
      case 'neg': { const a = E(n.a, S); return f => { const v = a(f); numeros(v, 0, '-', lin); tique(1); return -v; }; }
      case 'nao': { const a = E(n.a, S); return f => !logico(a(f), lin); }
      case 'cadeia': { // 0 ≤ i < n: cada valor é calculado uma vez só
        const vs = n.vs.map(v => E(v, S)), ts = n.os.map(o => compara(o, lin));
        return f => { let antes = vs[0](f); for (let i = 0; i < ts.length; i++) { const v = vs[i + 1](f); if (!ts[i](antes, v)) return false; antes = v; } return true; };
      }
      case 'e': { const a = E(n.a, S), b = E(n.b, S); return f => logico(a(f), lin) && logico(b(f), lin); }
      case 'ou': { const a = E(n.a, S), b = E(n.b, S); return f => logico(a(f), lin) || logico(b(f), lin); }
      case 'em': {
        const a = E(n.a, S), b = E(n.b, S);
        return f => {
          const x = a(f), c = b(f);
          if (c instanceof Conjunto || c instanceof Mapa) { tique(1); K.cont.ler++; return c.m.has(chaveDe(x)); }
          if (Array.isArray(c)) { let k = 0; for (; k < c.length; k++) { toca(c, k, 0); if (iguais(c[k], x)) break; } K.lin = lin; tique(k + 1); K.cont.cmp += k + 1; return k < c.length; }
          if (typeof c === 'string') { tique(c.length + 1); return c.includes(x); }
          K.lin = lin; const [p, q] = TIPO(c); falha('valor', `\`em\` procura dentro de uma lista, conjunto ou mapa, e veio ${p}.`, `\`in\` looks inside a list, set or map, and we got ${q}.`);
        };
      }
      case 'cmp': { const a = E(n.a, S), b = E(n.b, S), t = compara(n.o, lin); return f => t(a(f), b(f)); }
      case 'bin': {
        const a = E(n.a, S), b = E(n.b, S), o = n.o;
        const conta = g => f => { const x = a(f), y = b(f); if (typeof x !== 'number' || typeof y !== 'number') numeros(x, y, { '*': '×' }[o] || o, lin); tique(1); K.cont.conta++; return g(x, y); };
        if (o === '+') return f => {
          const x = a(f), y = b(f);
          if (typeof x === 'number' && typeof y === 'number') { tique(1); K.cont.conta++; return x + y; }
          if (typeof x === 'string' && typeof y === 'string') { tique(x.length + y.length + 1); return x + y; }
          if (Array.isArray(x) && Array.isArray(y)) { tique(x.length + y.length + 1); ocupa(x.length + y.length); return x.concat(y); }
          numeros(x, y, '+', lin);
        };
        if (o === '-') return conta((x, y) => x - y);
        if (o === '*') return conta((x, y) => x * y);
        const zero = y => { if (y === 0) { K.lin = lin; falha('divisao', 'Divisão por zero.', 'Division by zero.'); } };
        if (o === '/') return conta((x, y) => { zero(y); return x / y; });
        if (o === 'div') return conta((x, y) => { zero(y); return Math.floor(x / y); });
        return conta((x, y) => { zero(y); return x - y * Math.floor(x / y); });
      }
      case 'ind': {
        const a = E(n.a, S), i = E(n.i, S);
        return f => {
          const o = a(f), q = i(f); if (o instanceof Fila || o instanceof Heap) return frente(o, q, lin); const k = indexar(o, q, lin, false); tique(1); K.cont.ler++;
          if (o instanceof Mapa) { const r = o.m.get(k); if (!r) { K.lin = lin; falha('indice', `O mapa não tem a chave ${escrever(q)}. Pergunte antes com \`em\`.`, `The map has no key ${escrever(q, 'en')}. Ask first with \`in\`.`); } return r[1]; }
          toca(o, k, 0); return o[k];
        };
      }
      case 'campo': { const a = E(n.a, S), nome = n.n; return f => { const o = a(f); if (!(o instanceof Registro)) { K.lin = lin; const [p, q] = TIPO(o); falha('valor', o === null ? `Não há registro aqui, há \`nada\`: não dá para ler \`.${nome}\`. Teste antes se é \`nada\`.` : `Só registros têm campos, e aqui veio ${p}.`, o === null ? `There is no record here, there is \`none\`: \`.${nome}\` can't be read. Check for \`none\` first.` : `Only records have fields, and here we got ${q}.`); } tique(1); K.cont.ler++; const v = o.c[nome]; if (v === undefined) { K.lin = lin; falha('nome', `O registro não tem o campo \`${nome}\`. Ele tem: ${Object.keys(o.c).join(', ')}.`, `The record has no field \`${nome}\`. It has: ${Object.keys(o.c).join(', ')}.`); } return v; }; }
      case 'cham': return chamada(n, S);
    }
    throw new Error('expressão ' + n.x);
  }

  function chamada(n, S) {
    const lin = n.lin, vs = n.vs.map(v => E(v, S)), F = prog.funcoes.get(n.n);
    if (F) {
      if (vs.length !== F.ps.length) throw new Falha('nome', lin, `\`${F.n}\` pede ${F.ps.length} ${F.ps.length === 1 ? 'valor' : 'valores'} (${F.ps.join(', ')}) e recebeu ${vs.length}.`, `\`${F.n}\` takes ${F.ps.length} ${F.ps.length === 1 ? 'value' : 'values'} (${F.ps.join(', ')}) and got ${vs.length}.`);
      return f => { const a = new Array(vs.length); for (let i = 0; i < vs.length; i++) a[i] = vs[i](f); K.lin = lin; const r = invocar(F, a); K.lin = lin; return r; };
    }
    const q = qualPronta(n.n);
    if (!q) { const s = parecido(n.n, [...prog.funcoes.keys(), ...Object.values(PRONTAS).flatMap(x => x.slice(0, 2))]); throw new Falha('nome', lin, `Não existe a função \`${n.n}\`.${s ? ` Você quis dizer \`${s}\`?` : ''}`, `There is no function \`${n.n}\`.${s ? ` Did you mean \`${s}\`?` : ''}`); }
    const [pt, en, min, max] = PRONTAS[q];
    if (vs.length < min || vs.length > max) throw new Falha('nome', lin, `\`${pt}\` pede ${min === max ? min : `de ${min} a ${max}`} ${max === 1 ? 'valor' : 'valores'} e recebeu ${vs.length}.`, `\`${en}\` takes ${min === max ? min : `${min} to ${max}`} ${max === 1 ? 'value' : 'values'} and got ${vs.length}.`);
    const g = NATIVAS[q];
    return f => { const a = new Array(vs.length); for (let i = 0; i < vs.length; i++) a[i] = vs[i](f); K.lin = lin; return g(...a); };
  }
  const errado = (nome, v) => { const [a, b] = TIPO(v), [pt, en] = PRONTAS[nome]; falha('valor', `\`${pt}\` não funciona com ${a}.`, `\`${en}\` does not work with ${b}.`); };
  const inteiro = (nome, n) => { if (!Number.isInteger(n) || n < 0) { const [pt, en] = PRONTAS[nome]; falha('valor', `\`${pt}\` precisa de um tamanho inteiro que não seja negativo, e veio ${escrever(n)}.`, `\`${en}\` needs a whole size that is not negative, and got ${escrever(n, 'en')}.`); } };
  const vazia = nome => { const [pt, en] = PRONTAS[nome]; falha('indice', `\`${pt}\` foi chamada numa estrutura vazia. Teste o tamanho antes.`, `\`${en}\` was called on an empty structure. Check the size first.`); };
  const cmpH = (a, b) => { const r = ordem(a[0], b[0]); return r || a[2] - b[2]; };
  let chegada = 0;
  const NATIVAS = {
    tamanho: v => { tique(1); return Array.isArray(v) || typeof v === 'string' ? v.length : v instanceof Mapa || v instanceof Conjunto ? v.m.size : v instanceof Fila ? v.n : v instanceof Heap ? v.a.length : errado('tamanho', v); },
    acrescente: (v, x) => { tique(1); K.cont.gravar++; if (Array.isArray(v)) { toca(v, v.length, 1); v.push(x); ocupa(1); } else if (v instanceof Fila) { v.a.push(x); ocupa(1); } else if (v instanceof Conjunto) { const k = chaveDe(x); if (k === undefined) errado('acrescente', x); if (!v.m.has(k)) { v.m.set(k, x); ocupa(1); } } else errado('acrescente', v); return null; },
    retire: v => { tique(1); K.cont.ler++; const a = Array.isArray(v) ? v : v instanceof Fila ? v.a : errado('retire', v); if (!a.length || (v instanceof Fila && !v.n)) vazia('retire'); toca(a, a.length - 1, 0); ocupa(-1); return a.pop(); },
    retire_frente: v => { if (v instanceof Fila) { if (!v.n) vazia('retire_frente'); tique(1); K.cont.ler++; ocupa(-1); const x = v.a[v.i++]; if (v.i > 5000 && v.i * 2 > v.a.length) { v.a = v.a.slice(v.i); v.i = 0; } return x; } if (!Array.isArray(v)) errado('retire_frente', v); if (!v.length) vazia('retire_frente'); tique(v.length); K.cont.gravar += v.length - 1; if (K.tr) v.forEach((_, i) => toca(v, i, 1)); ocupa(-1); return v.shift(); },
    insira: (v, i, x) => { if (!Array.isArray(v)) errado('insira', v); if (!Number.isInteger(i) || i < 0 || i > v.length) falha('indice', `Não dá para inserir na posição ${escrever(i)}: a lista aceita de 0 a ${v.length}.`, `Can't insert at position ${escrever(i, 'en')}: the list accepts 0 to ${v.length}.`); tique(v.length - i + 1); K.cont.gravar += v.length - i + 1; ocupa(1); v.splice(i, 0, x); if (K.tr) for (let k = i; k < v.length; k++) toca(v, k, 1); return null; },
    remova: (v, x) => { if (!(v instanceof Mapa || v instanceof Conjunto)) errado('remova', v); tique(1); K.cont.gravar++; if (v.m.delete(chaveDe(x))) ocupa(-1); return null; },
    troque: (v, i, j) => { if (!Array.isArray(v)) errado('troque', v); indexar(v, i, K.lin); indexar(v, j, K.lin); tique(4); K.cont.ler += 2; K.cont.gravar += 2; toca(v, i, 1); toca(v, j, 1); [v[i], v[j]] = [v[j], v[i]]; return null; },
    lista: (n = 0, x = null) => { inteiro('lista', n); caro(n); tique(n + 1); ocupa(n); return new Array(n).fill(x); },
    tabela: (l, c, x) => { inteiro('tabela', l); inteiro('tabela', c); caro(l * c); tique(l * c + 1); ocupa(l * c); return Array.from({ length: l }, () => new Array(c).fill(x)); },
    mapa: () => { tique(1); return new Mapa(); },
    conjunto: l => { const c = new Conjunto(); tique(1); if (l !== undefined) for (const x of itens(l, 'conjunto')) NATIVAS.acrescente(c, x); return c; },
    fila: l => { tique(1); if (l === undefined) return new Fila(); if (!Array.isArray(l)) errado('fila', l); tique(l.length); ocupa(l.length); return new Fila(l.slice()); },
    heap: () => { tique(1); return new Heap(); },
    ponha: (h, p, x) => { if (!(h instanceof Heap)) errado('ponha', h); const a = h.a, novo = [p, x, chegada++]; if (a.length && ordem(p, a[0][0]) === undefined) errado('ponha', p); let i = a.push(novo) - 1, c = 1; ocupa(1); while (i) { const q = (i - 1) >> 1; c += 2; if (cmpH(a[q], novo) <= 0) break; a[i] = a[q]; i = q; } a[i] = novo; tique(c); K.cont.gravar++; return null; },
    tire_menor: h => { if (!(h instanceof Heap)) errado('tire_menor', h); const a = h.a; if (!a.length) vazia('tire_menor'); const r = a[0], u = a.pop(); let c = 1; ocupa(-1); if (a.length) { let i = 0; for (;;) { let k = 2 * i + 1; if (k >= a.length) break; if (k + 1 < a.length && cmpH(a[k + 1], a[k]) < 0) k++; c += 4; if (cmpH(u, a[k]) <= 0) break; a[i] = a[k]; i = k; } a[i] = u; } tique(c); K.cont.ler++; return [r[0], r[1]]; },
    pedaco: (v, i, j) => { if (!Array.isArray(v) && typeof v !== 'string') errado('pedaco', v); if (j < i) { tique(1); return typeof v === 'string' ? '' : []; } indexar(v, i, K.lin); indexar(v, j, K.lin); tique(j - i + 2); ocupa(j - i + 1); if (K.tr && Array.isArray(v)) for (let k = i; k <= j; k++) toca(v, k, 0); return v.slice(i, j + 1); },
    copie: v => { const o = Array.isArray(v) ? v.slice() : v instanceof Registro ? new Registro({ ...v.c }) : v instanceof Mapa ? Object.assign(new Mapa(), { m: new Map(v.m) }) : v instanceof Conjunto ? Object.assign(new Conjunto(), { m: new Map(v.m) }) : v; const n = Array.isArray(v) ? v.length : v?.m?.size || 1; tique(n + 1); ocupa(n); return o; },
    ordenada: v => { const a = [...itens(v, 'ordenada')], n = a.length; tique(Math.ceil(n * Math.log2(Math.max(2, n))) + 1); ocupa(n); K.cont.cmp += Math.ceil(n * Math.log2(Math.max(2, n))); return a.sort((x, y) => { const r = ordem(x, y); if (r === undefined) errado('ordenada', x); return r; }); },
    invertida: v => { if (typeof v === 'string') { tique(v.length + 1); return [...v].reverse().join(''); } if (!Array.isArray(v)) errado('invertida', v); tique(v.length + 1); ocupa(v.length); return v.slice().reverse(); },
    minimo: (...a) => extremo('minimo', a, r => r < 0), maximo: (...a) => extremo('maximo', a, r => r > 0),
    soma: v => { let s = 0; const a = itens(v, 'soma'); tique(1); for (const x of a) { if (typeof x !== 'number') errado('soma', x); tique(1); s += x; } if (K.tr && Array.isArray(v)) v.forEach((_, i) => toca(v, i, 0)); return s; },
    abs: x => num1('abs', x, Math.abs), piso: x => num1('piso', x, Math.floor), teto: x => num1('teto', x, Math.ceil),
    log2: x => { if (typeof x === 'number' && x <= 0) falha('valor', 'O logaritmo só existe para números maiores que zero.', 'The logarithm only exists for numbers greater than zero.'); return num1('log2', x, Math.log2); },
    chaves: m => { if (!(m instanceof Mapa)) errado('chaves', m); tique(m.m.size + 1); ocupa(m.m.size); return [...m.m.values()].map(x => x[0]); },
    codigo: c => { if (typeof c !== 'string' || !c.length) errado('codigo', c); tique(1); return c.codePointAt(0); },
    texto: x => { tique(1); return typeof x === 'string' ? x : escrever(x); },
  };
  const num1 = (n, x, g) => { if (typeof x !== 'number') errado(n, x); tique(1); K.cont.conta++; return g(x); };
  function extremo(n, a, melhor) { const v = a.length === 1 ? [...itens(a[0], n)] : a; if (!v.length) { const [pt, en] = PRONTAS[n]; falha('indice', `\`${pt}\` de uma lista vazia não existe. Trate esse caso antes.`, `\`${en}\` of an empty list does not exist. Handle that case first.`); } let m = v[0]; tique(1); for (let i = 1; i < v.length; i++) { tique(1); K.cont.cmp++; const r = ordem(v[i], m); if (r === undefined) errado(n, v[i]); if (melhor(r)) m = v[i]; } if (K.tr && Array.isArray(a[0])) a[0].forEach((_, i) => toca(a[0], i, 0)); return m; }
  function itens(c, nome) { if (Array.isArray(c)) return c; if (typeof c === 'string') return [...c]; if (c instanceof Conjunto) return [...c.m.values()]; if (c instanceof Mapa) return [...c.m.values()].map(x => x[0]); if (c instanceof Fila) return c.a.slice(c.i); if (nome) errado(nome, c); return null; }

  // ---- comandos ---- (0 segue, 1 pare, 2 continue, 3 devolva)
  const bloco = (cs, S) => { const fs = cs.map(c => C(c, S)), n = fs.length; if (n === 1) return fs[0]; return f => { for (let i = 0; i < n; i++) { const r = fs[i](f); if (r) return r; } return 0; }; };
  const grava = (a, S) => {
    if (a.x === 'var') { const s = S.slot(a.n), nome = a.n; return s === undefined ? (f, v) => { globais.set(nome, v); } : (f, v) => { f[s] = v; }; }
    const o = E(a.a, S), lin = a.lin;
    if (a.x === 'campo') return (f, v) => { const r = o(f); if (!(r instanceof Registro)) { K.lin = lin; falha('valor', `Não há registro aqui para gravar \`.${a.n}\`.`, `There is no record here to store \`.${a.n}\` in.`); } tique(1); K.cont.gravar++; r.c[a.n] = v; };
    const i = E(a.i, S);
    return (f, v) => { const l = o(f), k0 = i(f), k = indexar(l, k0, lin, true); tique(1); K.cont.gravar++; if (l instanceof Mapa) { if (!l.m.has(k)) ocupa(1); l.m.set(k, [k0, v]); } else { l[k] = v; toca(l, k, 1); } };
  };
  function C(c, S) {
    const lin = c.lin;
    switch (c.c) {
      case 'funcao': return () => 0;
      case 'guarde': {
        const v = E(c.v, S);
        if (c.alvos.length === 1) { const g = grava(c.alvos[0], S); return f => { K.lin = lin; g(f, v(f)); foto(f, lin); return 0; }; }
        const gs = c.alvos.map(a => grava(a, S)), t = gs.length;
        const solta = c.v.solta && c.v.vs.length === t ? c.v.vs.map(x => E(x, S)) : null;
        return f => { K.lin = lin; let l; if (solta) l = solta.map(g => g(f)); else { l = v(f); if (!Array.isArray(l) || l.length !== t) falha('valor', `Há ${t} nomes à esquerda e ${Array.isArray(l) ? l.length : 1} ${Array.isArray(l) && l.length !== 1 ? 'valores' : 'valor'} à direita.`, `There are ${t} names on the left and ${Array.isArray(l) ? l.length : 1} ${Array.isArray(l) && l.length !== 1 ? 'values' : 'value'} on the right.`); } for (let i = 0; i < t; i++) gs[i](f, l[i]); foto(f, lin); return 0; };
      }
      case 'chame': { const v = E(c.v, S); return f => { K.lin = lin; v(f); foto(f, lin); return 0; }; }
      case 'mostre': { const vs = c.vs.map(v => E(v, S)); return f => { K.lin = lin; tique(1); if (K.saida.length < 200) K.saida.push(vs.map(g => { const x = g(f); return typeof x === 'string' ? x : escrever(x, opts.lang); }).join(' ')); else vs.forEach(g => g(f)); foto(f, lin); return 0; }; }
      case 'devolva': { const v = c.v ? E(c.v, S) : () => null; return f => { K.lin = lin; K.ret = v(f); foto(f, lin, { ret: true }); return 3; }; }
      case 'pare': return f => { foto(f, lin); return 1; };
      case 'continue': return f => { foto(f, lin); return 2; };
      case 'garanta': { const v = E(c.cond, S); return f => { K.lin = lin; const r = logico(v(f), lin); if (opts.garantas) opts.garantas.n++; foto(f, lin, { cond: r }); if (!r) falha('garanta', 'A condição do `garanta` deu falso aqui.', 'The `assert` condition was false here.', { locais: fotoVars(f, S) }); return 0; }; }
      case 'se': {
        const rs = c.ramos.map(r => ({ lin: r.lin, cond: E(r.cond, S), corpo: bloco(r.corpo, S) })), outro = c.outro ? bloco(c.outro, S) : null;
        return f => { for (const r of rs) { K.lin = r.lin; const v = logico(r.cond(f), r.lin); foto(f, r.lin, { cond: v }); if (v) return r.corpo(f); } return outro ? outro(f) : 0; };
      }
      case 'enquanto': {
        const cond = E(c.cond, S), corpo = bloco(c.corpo, S), olho = nomesDe(c.cond).filter(n => S.nomes.has(n) || !prog.funcoes.has(n));
        const ver = f => Object.fromEntries(olho.map(n => { const s = S.slot(n), v = s === undefined ? globais.get(n) : f[s]; return [n, Array.isArray(v) && v.length > 12 ? undefined : v === undefined ? undefined : escrever(v, opts.lang, 40)]; }).filter(x => x[1] !== undefined));
        return f => {
          const L = { lin, voltas: 0, antes: null, agora: () => ver(f) }; lacos.push(L);
          for (;;) {
            K.lin = lin; tique(1); const v = logico(cond(f), lin); foto(f, lin, { cond: v });
            if (!v) break;
            L.voltas++; if (K.ops > K.teto * .9 && !L.antes) L.antes = ver(f);
            const r = corpo(f); if (r === 1) break; if (r === 3) { lacos.pop(); return 3; }
          }
          lacos.pop(); return 0;
        };
      }
      case 'repita': { const n = E(c.n, S), corpo = bloco(c.corpo, S); return f => { K.lin = lin; const q = n(f); if (typeof q !== 'number') falha('valor', '`repita` precisa de um número de vezes.', '`repeat` needs a number of times.'); for (let i = 0; i < q; i++) { K.lin = lin; tique(1); foto(f, lin); const r = corpo(f); if (r === 1) break; if (r === 3) return 3; } return 0; }; }
      case 'para': {
        const de = E(c.de, S), ate = E(c.ate, S), passo = c.passo ? E(c.passo, S) : () => 1, g = grava({ x: 'var', n: c.v, lin }, S), corpo = bloco(c.corpo, S);
        return f => {
          K.lin = lin; const a = de(f), b = ate(f), d = passo(f); numeros(a, b, `${c.v}`, lin); numeros(d, 0, `${c.v}`, lin);
          if (d === 0) falha('valor', 'Com passo 0, o laço nunca sai do lugar.', 'With step 0, the loop never moves.');
          const L = { lin, voltas: 0, antes: null, agora: null }; lacos.push(L);
          for (let i = a; d > 0 ? i <= b : i >= b; i += d) { K.lin = lin; tique(1); L.voltas++; g(f, i); foto(f, lin); const r = corpo(f); if (r === 1) break; if (r === 3) { lacos.pop(); return 3; } }
          lacos.pop(); return 0;
        };
      }
      case 'cada': {
        const col = E(c.col, S), gs = c.vars.map(v => grava({ x: 'var', n: v, lin }, S)), corpo = bloco(c.corpo, S);
        return f => {
          K.lin = lin; const o = col(f), viva = Array.isArray(o), l = itens(o);
          if (!l) { const [a, b] = TIPO(o); falha('valor', `\`para cada\` percorre lista, texto, conjunto, mapa ou fila, e veio ${a}.`, `\`for each\` walks a list, text, set, map or queue, and we got ${b}.`); }
          const L = { lin, voltas: 0, antes: null, agora: null }; lacos.push(L);
          for (let i = 0; i < l.length; i++) {
            K.lin = lin; tique(1); L.voltas++; K.cont.ler++; if (viva) toca(o, i, 0); const x = l[i];
            if (gs.length === 1) gs[0](f, x); else { if (!Array.isArray(x) || x.length !== gs.length) falha('valor', `Cada item precisa ter ${gs.length} valores para caber em ${c.vars.join(', ')}.`, `Each item needs ${gs.length} values to fit in ${c.vars.join(', ')}.`); for (let k = 0; k < gs.length; k++) gs[k](f, x[k]); }
            foto(f, lin); const r = corpo(f); if (r === 1) break; if (r === 3) { lacos.pop(); return 3; }
          }
          lacos.pop(); return 0;
        };
      }
    }
    throw new Error('comando ' + c.c);
  }
  const nomesDe = e => { const s = new Set(); const a = o => { if (!o || typeof o !== 'object') return; if (o.x === 'var') s.add(o.n); if (Array.isArray(o)) o.forEach(a); else Object.values(o).forEach(a); }; a(e); return [...s]; };

  // ---- escopos ---- cada função guarda os seus nomes em gavetas numeradas; os do topo do programa valem para todas
  function escopo(ps, corpo) {
    const nomes = new Map(); const add = n => { if (!nomes.has(n)) nomes.set(n, nomes.size); };
    ps.forEach(add);
    const a = cs => cs.forEach(c => { if (c.c === 'guarde') c.alvos.forEach(x => x.x === 'var' && add(x.n)); if (c.c === 'para') add(c.v); if (c.c === 'cada') c.vars.forEach(add); if (c.corpo) a(c.corpo); if (c.ramos) c.ramos.forEach(r => a(r.corpo)); if (c.outro) a(c.outro); });
    a(corpo);
    return { nomes, slot: n => nomes.get(n) };
  }
  const TOPO = { nomes: new Map(), slot: () => undefined };
  for (const F of prog.funcoes.values()) { F.S = escopo(F.ps, F.corpo); }
  const corpos = new Map();
  const corpoDe = F => { let c = corpos.get(F.n); if (!c) corpos.set(F.n, c = bloco(F.corpo, F.S)); return c; };
  function invocar(F, a) {
    if (++K.prof > FUNDO) { K.prof = 0; falha('pilha', `\`${F.n}\` chamou a si mesma ${FUNDO} vezes sem voltar. O caso que para a recursão chega a acontecer?`, `\`${F.n}\` called itself ${FUNDO} times without returning. Does the case that stops the recursion ever happen?`); }
    tique(1);
    const f = new Array(F.S.nomes.size); for (let i = 0; i < a.length; i++) f[i] = a[i];
    if (K.tr) { K.pilha.push({ n: F.n, S: F.S, f, a: a.map(x => escrever(x, opts.lang, 24)) }); foto(f, F.lin, { entra: true }); }
    const marca = lacos.length;
    K.ret = null; const r = corpoDe(F)(f); const v = r === 3 ? K.ret : null;
    lacos.length = marca; K.prof--; if (K.tr) K.pilha.pop(); K.ret = null; return v;
  }

  // ---- o rastro: uma foto por linha executada ----
  const MAXI = 40;
  function retrato(v, d = 0) {
    if (v === undefined) return undefined;
    if (v === null || typeof v !== 'object') return typeof v === 'number' && !Number.isFinite(v) ? { t: 'inf', n: v < 0 } : v;
    if (Array.isArray(v)) return { t: 'lista', id: id(v), n: v.length, v: d > 3 ? [] : v.slice(0, MAXI).map(x => retrato(x, d + 1)) };
    if (v instanceof Registro) return { t: 'reg', id: id(v), v: d > 12 ? {} : Object.fromEntries(Object.entries(v.c).map(([k, x]) => [k, retrato(x, d + 1)])) };
    if (v instanceof Mapa) return { t: 'mapa', n: v.m.size, v: [...v.m.values()].slice(0, MAXI).map(([k, x]) => [retrato(k, d + 1), retrato(x, d + 1)]) };
    if (v instanceof Conjunto) return { t: 'conj', n: v.m.size, v: [...v.m.values()].slice(0, MAXI).map(x => retrato(x, d + 1)) };
    if (v instanceof Fila) return { t: 'fila', n: v.n, v: v.a.slice(v.i, v.i + MAXI).map(x => retrato(x, d + 1)) };
    return { t: 'heap', n: v.a.length, v: v.a.slice(0, MAXI).map(x => [retrato(x[0], d + 1), retrato(x[1], d + 1)]) };
  }
  const fotoVars = (f, S) => { const o = {}; for (const [n, s] of S.nomes) { const v = f[s]; if (v !== undefined) o[n] = escrever(v, opts.lang, 60); } return o; };
  function foto(f, lin, mais) {
    if (!K.tr) return;
    const q = K.pilha.at(-1), S = q ? q.S : null;
    if (K.tr.length >= opts.rastro) { K.cortado = true; K.toq = []; return; }
    const vars = {};
    if (S) for (const [n, s] of S.nomes) { const v = f[s]; if (v !== undefined) vars[n] = retrato(v); } else for (const [n, v] of globais) vars[n] = retrato(v);
    K.tr.push({ lin, ops: K.ops, vars, toq: K.toq, pilha: K.pilha.length > 1 ? K.pilha.map(x => `${x.n}(${x.a.join(', ')})`).slice(-7) : null, prof: K.pilha.length, ...(mais || {}), ...(mais?.ret ? { ret: retrato(K.ret) } : {}) });
    K.toq = [];
  }

  // o topo do programa roda uma vez, ao ligar a máquina
  const topo = bloco(prog.arvore, TOPO);
  for (const F of prog.funcoes.values()) corpoDe(F); // compila tudo já: um nome errado aparece mesmo no ramo que não rodou
  const protege = g => { try { return g(); } catch (e) { K.prof = 0; lacos = []; K.pilha = []; if (e instanceof RangeError) throw new Falha('pilha', K.lin, 'As chamadas se empilharam até acabar a memória. O caso que para a recursão chega a acontecer?', 'The calls piled up until memory ran out. Does the case that stops the recursion ever happen?'); throw e; } };
  protege(() => topo([]));
  return {
    K,
    zerar(teto) { K.ops = 0; K.cel = 0; K.pico = 0; K.prof = 0; if (teto) K.teto = teto; K.saida = []; K.cont = { cmp: 0, ler: 0, gravar: 0, conta: 0 }; },
    chamar(nome, args) { const F = prog.funcoes.get(nome); if (!F) throw new Falha('nome', 0, `Falta a função \`${nome}\`.`, `The function \`${nome}\` is missing.`); return protege(() => invocar(F, args)); },
    rastrear(nome, args) { K.tr = []; K.toq = []; K.cortado = false; try { return this.chamar(nome, args); } finally { this.rastro = K.tr; K.tr = null; } },
    avaliar(e) { return protege(() => E(e, TOPO)([])); },
  };
}

// Lê valores escritos pela pessoa: "[1, 2, 2], 5" vira [[1, 2, 2], 5]
export function lerValores(txt) {
  const e = ler(txt).soExpressao(), M = maquina({ arvore: [], funcoes: new Map(), usa: new Set() }, { teto: 1e5 });
  return e.solta ? e.vs.map(x => M.avaliar(x)) : [M.avaliar(e)];
}
// Lê uma chamada: "primeira([1, 2, 2], 2)" vira { n: 'primeira', args: [...] }
export function lerChamada(txt) {
  const e = ler(txt).soExpressao();
  if (e.x !== 'cham' || qualPronta(e.n) && !e.n) return null;
  const M = maquina({ arvore: [], funcoes: new Map(), usa: new Set() }, { teto: 1e5 });
  return { n: e.n, args: e.vs.map(x => M.avaliar(x)) };
}
