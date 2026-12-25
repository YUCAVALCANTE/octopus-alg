// Octópolis: as provas. O código da pessoa roda contra casos com nome, entradas sorteadas na hora e entradas grandes,
// sempre comparado com a solução oficial rodando nas mesmas entradas: resposta fixa não passa. O custo é a contagem de
// operações da máquina (lingua.js) em tamanhos crescentes. O tipo de erro sai do comportamento: se o programa responde
// igual a um erro conhecido em todas as entradas de teste, o retorno é o daquele erro.
import { compilar, maquina, Falha, lerValores, lerChamada, iguais, copiar, escrever, ler, qualPronta, PRONTAS, Registro, Mapa } from './lingua.js';
import { GERADORES, CONFERENTES, REGRAS, sorteador } from './geradores.js';

const D = (pt, en) => ({ pt, en });
const cresce = { 1: () => 1, log: t => Math.log2(t + 2), n: t => t + 1, nlog: t => (t + 1) * Math.log2(t + 2), n2: t => t * t + 1, n3: t => t ** 3 + 1 };
export const NOME_CUSTO = { 1: D('constante', 'constant'), log: D('O(log n)', 'O(log n)'), n: D('O(n)', 'O(n)'), nlog: D('O(n log n)', 'O(n log n)'), n2: D('O(n²)', 'O(n²)'), n3: D('O(n³)', 'O(n³)') };
export const limiteDe = ([f, c], t) => Math.round(c * cresce[f](t) + 40);
const TETO = 60000;

// troca os nomes dos campos dos registros entre o português dos geradores e a língua do código
function campos(v, dic) {
  if (!dic) return v;
  if (Array.isArray(v)) return v.map(x => campos(x, dic));
  if (v instanceof Registro) return new Registro(Object.fromEntries(Object.entries(v.c).map(([k, x]) => [dic[k] || k, campos(x, dic)])));
  if (v instanceof Mapa) { const o = new Mapa(); for (const [k, [a, b]] of v.m) o.m.set(k, [a, campos(b, dic)]); return o; }
  return v;
}

// Liga uma máquina com o código e, se houver, o motor da prova (funções que chamam as da pessoa)
function ligar(ex, codigo, lang, teto, mais) {
  const motor = ex.motor ? '\n' + ex.motor[lang] : '';
  return maquina(compilar(codigo + motor), { teto, lang, ...mais });
}
const alvoDe = (ex, lang) => (ex.prova || ex.chama)[lang];

// Roda uma chamada e devolve { v, depois, ops, cel } ou { falha }
function rodar(m, nome, args, teto) {
  const a = copiar(args); m.zerar(teto);
  try { const v = m.chamar(nome, a); return { v: copiar(v), depois: copiar(a), ops: m.K.ops, cel: m.K.pico }; }
  catch (e) { return { falha: comoFalha(e), ops: m.K.ops }; }
}
// Uma lista guardada dentro dela mesma não tem fim para copiar nem comparar, e o JavaScript estoura a pilha
function comoFalha(e) {
  if (e instanceof Falha) return e;
  if (e instanceof RangeError) return new Falha('valor', 0, 'Uma lista foi guardada dentro dela mesma, e assim ela nunca acaba. Para guardar uma foto dela, use `copie`.', 'A list was stored inside itself, so it never ends. To store a snapshot of it, use `copy`.');
  throw e;
}
const olhar = (ex, r) => (ex.olha === 'arg0' ? r.depois[0] : r.v);
function comparar(ex, args, r, certo) {
  if (r.falha) return { falha: r.falha };
  if (ex.confere) return CONFERENTES[ex.confere]({ args, veio: olhar(ex, r), certo: olhar(ex, certo), depois: r.depois });
  return iguais(olhar(ex, r), olhar(ex, certo)) ? null : {};
}
// Duas paradas contam como iguais quando a máquina diria a mesma coisa; nas que estouram um limite, basta o tipo
const LIMITES = ['laco', 'pilha', 'memoria'];
const mesma = (a, b) => (a.falha ? !!b.falha && a.falha.tipo === b.falha.tipo && (LIMITES.includes(a.falha.tipo) || a.falha.pt === b.falha.pt) : !b.falha && iguais(a.v, b.v) && iguais(a.depois, b.depois));

export function entradas(ex, lang, semente) {
  const dic = lang === 'en' ? ex.campos : null, fixos = ex.casos.map(c => ({ nome: c.nome, args: lerValores(c.args[lang]) }));
  const soltos = [];
  if (ex.sorteio) { const { g, n, vezes = 40 } = ex.sorteio, r = sorteador(semente); for (let k = 0; k < vezes; k++) { const t = n[0] + Math.floor(r() * (n[1] - n[0] + 1)); soltos.push({ args: campos(GERADORES[g](t, r).args, dic) }); } }
  return { fixos, soltos };
}

// confere se a função existe e tem a forma pedida
function forma(ex, codigo, lang) {
  let p; try { p = compilar(codigo); } catch (e) { if (e instanceof Falha) return { fase: 'escrita', falha: e }; throw e; }
  const nome = ex.chama[lang], F = p.funcoes.get(nome), S = compilar(ex.solucao[lang]).funcoes.get(nome);
  if (!F) return { fase: 'forma', msg: D(`Não achei a função \`${nome}\`. As provas chamam por esse nome: mantenha a linha \`função ${nome}(${S.ps.join(', ')}):\`.`, `I couldn't find the function \`${nome}\`. The tests call it by that name: keep the line \`function ${nome}(${S.ps.join(', ')}):\`.`) };
  if (F.ps.length !== S.ps.length) return { fase: 'forma', msg: D(`\`${nome}\` precisa receber ${S.ps.length} ${S.ps.length === 1 ? 'valor' : 'valores'}: \`${S.ps.join(', ')}\`.`, `\`${nome}\` must take ${S.ps.length} ${S.ps.length === 1 ? 'value' : 'values'}: \`${S.ps.join(', ')}\`.`) };
  const proibida = (ex.proibe || []).find(x => p.usa.has(x));
  if (proibida) return { fase: 'forma', msg: D(`Aqui a graça é fazer sem \`${PRONTAS[proibida][0]}\`: escreva você essa parte.`, `The point here is to do it without \`${PRONTAS[proibida][1]}\`: write that part yourself.`) };
  return null;
}

// Explica um laço que não terminou com o que se viu na máquina
export function explicarLaco(f) {
  const x = f.extra; if (x?.casas) return D(`A linha ${f.linha} cria ${x.casas} casas de uma vez, e isso não cabe nesta etapa. Que lista menor resolveria?`, `Line ${f.linha} creates ${x.casas} slots at once, and that does not fit in this stage. Which smaller list would do?`); if (!x || !x.lin) return D('O programa fez operações demais e foi parado antes do fim.', 'The program did too many operations and was stopped before the end.');
  const par = o => Object.entries(o || {}).map(([k, v]) => `\`${k} = ${v}\``).join(', ');
  if (x.antes && x.agora && Object.keys(x.agora).length && JSON.stringify(x.antes) === JSON.stringify(x.agora)) return D(`O laço da linha ${x.lin} não termina: ${par(x.agora)}, e nenhum desses valores muda mais. O que deveria mudar a cada volta?`, `The loop on line ${x.lin} never ends: ${par(x.agora)}, and none of these values changes any more. What should change on every pass?`);
  if (x.agora && Object.keys(x.agora).length) return D(`O laço da linha ${x.lin} deu ${x.voltas} voltas e foi parado, com ${par(x.agora)}. Esses valores caminham para o lado que faz a condição ficar falsa?`, `The loop on line ${x.lin} ran ${x.voltas} times and was stopped, with ${par(x.agora)}. Are these values moving towards making the condition false?`);
  return D(`O laço da linha ${x.lin} deu ${x.voltas} voltas e foi parado. O programa faz trabalho demais para uma entrada tão pequena.`, `The loop on line ${x.lin} ran ${x.voltas} times and was stopped. The program does too much work for such a small input.`);
}

// Qual dos erros conhecidos se comporta igual ao programa da pessoa? (feitas: [{ args, r }])
function reconhecer(ex, feitas, lang) {
  for (const e of ex.erradas || []) {
    if (e.lenta) continue;
    let m; try { m = ligar(ex, e.codigo[lang], lang, TETO); } catch { continue; }
    if (feitas.every(({ args, r }) => mesma(r, rodar(m, alvoDe(ex, lang), args, TETO)))) return e.fb;
  }
  return null;
}

// O programa certo e lento da pessoa trabalha como um dos lentos conhecidos? Compara o motivo, o ritmo e o tanto de trabalho
// nos mesmos tamanhos. Se não parece com nenhum, a tela mostra só os números medidos, sem adivinhar a causa.
function reconhecerLento(ex, med, nome, lang, semente) {
  for (const e of ex.erradas || []) {
    if (!e.lenta) continue;
    let x; try { x = medir(ex, ligar(ex, e.codigo[lang], lang, TETO), nome, lang, semente); } catch { continue; }
    if (x.fase !== med.fase || (med.ritmo && x.ritmo && Math.abs(med.ritmo.k - x.ritmo.k) > .4)) continue;
    const i = Math.min(med.pontos.length, x.pontos.length) - 1, a = med.pontos[i], b = x.pontos[i], r = a.ops / b.ops;
    if (a.parou === b.parou && (a.parou || (r > 1 / 3 && r < 3))) return e.fb;
  }
  return null;
}

// ---------- escrever um programa ----------
function provarPrograma(ex, codigo, lang, semente) {
  const f = forma(ex, codigo, lang); if (f) return { ok: false, ...f };
  const nome = alvoDe(ex, lang), { fixos, soltos } = entradas(ex, lang, semente), lista = [];
  let m; try { m = ligar(ex, codigo, lang, TETO); } catch (e) { if (e instanceof Falha) return { ok: false, fase: 'escrita', falha: e }; throw e; }
  const S = ligar(ex, ex.solucao[lang], lang, 4e6), feitas = [];
  let ruim = null;
  const todos = [...fixos, ...soltos];
  for (const c of todos) {
    const certo = rodar(S, nome, c.args, 4e6), r = rodar(m, nome, c.args, Math.max(TETO, certo.ops * 200)), d = comparar(ex, c.args, r, certo);
    feitas.push({ args: c.args, r });
    if (d && !ruim) ruim = { c, r, certo, d };
    if (!d && ex.intacta && !ruim && !iguais(r.depois, c.args)) ruim = { c, r, certo, d: { mexeu: true } };
    if (c.nome) lista.push({ nome: c.nome, ok: !ruim || ruim.c !== c ? (d ? false : ruim ? null : true) : false });
    if (ruim && (r.falha?.tipo === 'laco' || feitas.length > fixos.length + 14)) break;
  }
  const nS = soltos.length;
  if (nS) lista.push({ nome: D(`${nS} entradas sorteadas agora`, `${nS} inputs drawn just now`), ok: ruim ? (ruim.c.nome ? null : false) : true });
  if (ex.intacta) lista.push({ nome: D('A lista recebida sai como entrou', 'The list you get is left as it was'), ok: ruim?.d.mexeu ? false : ruim ? null : true });
  if (ex.grande) lista.push({ nome: custoPedido(ex), ok: null });
  if (ruim) {
    const { c, r, certo, d } = ruim;
    // certo sozinho e errado depois de outras chamadas: alguma coisa ficou guardada fora da função
    let estado = false;
    if (!d.mexeu) { const limpa = rodar(ligar(ex, codigo, lang, TETO), nome, c.args, TETO); estado = !comparar(ex, c.args, limpa, certo); }
    return {
      ok: false, fase: estado ? 'estado' : d.mexeu ? 'mexeu' : r.falha ? 'falha' : 'resposta', falha: r.falha || null, lista,
      caso: { nome: c.nome || null, chamada: `${nome}(${c.args.map(a => escrever(a, lang)).join(', ')})`, args: c.args, veio: r.falha ? null : escrever(olhar(ex, r), lang), certo: escrever(olhar(ex, certo), lang) },
      detalhe: d.pt ? d : null, conhecido: estado || d.mexeu ? null : reconhecer(ex, feitas, lang), proprio: !!ex.prova,
    };
  }
  if (!ex.grande) return { ok: true, lista };
  const med = medir(ex, m, nome, lang, semente);
  if (!med.ok) lista.at(-1).ok = false; else lista.at(-1).ok = true;
  return { ok: med.ok, fase: med.ok ? null : med.fase, falha: med.falha || null, lista, medida: med, conhecido: med.ok || med.fase === 'grande' ? null : reconhecerLento(ex, med, nome, lang, semente) };
}
// O nome do custo vem da família do limite, ou do conteúdo quando o tamanho não é um n só: O(n × m), O(k)...
const nomeTrabalho = ex => ex.grande.nome || NOME_CUSTO[ex.grande.lim[0]], nomeMemoria = ex => ex.grande.nome_cel || NOME_CUSTO[ex.grande.cel[0]];
export const custoPedido = ex => { const o = nomeTrabalho(ex); return ex.grande.cel ? D(`Trabalho ${o.pt} e memória ${nomeMemoria(ex).pt}`, `${o.en} work and ${nomeMemoria(ex).en} memory`) : D(`Trabalho ${o.pt}`, `${o.en} work`); };

function medir(ex, m, nome, lang, semente) {
  const { g, ns, lim, cel } = ex.grande, r = sorteador(semente + 9), dic = lang === 'en' ? ex.campos : null, S = ligar(ex, ex.solucao[lang], lang, 2e7), pontos = [];
  let fase = null, falha = null, estourou = null;
  for (const n of ns) {
    const e = GERADORES[g](n, r), args = campos(e.args, dic), t = e.t ?? n, L = limiteDe(lim, t), certo = rodar(S, nome, args, 2e7), x = rodar(m, nome, args, Math.min(6e6, Math.max(L * 12, 3e5)));
    const casas = x.falha?.extra?.casas, parou = x.falha?.tipo === 'laco' && !casas;
    pontos.push({ n: t, ops: x.ops, lim: L, parou, cel: x.cel });
    if (x.falha && !parou && !casas && x.falha.tipo !== 'memoria' && x.falha.tipo !== 'pilha') { fase = 'grande'; falha = x.falha; break; }
    if (x.falha?.tipo === 'pilha') { fase = 'fundo'; falha = x.falha; break; }
    if (casas || x.falha?.tipo === 'memoria') { fase = 'memoria'; estourou = pontos.at(-1); break; }
    if (parou || x.ops > L) { fase = 'custo'; estourou = pontos.at(-1); if (parou) break; continue; }
    const d = comparar(ex, args, x, certo); if (d) { fase = 'grande'; break; }
    if (cel && x.cel > limiteDe(cel, t)) { fase = 'memoria'; estourou = { ...pontos.at(-1), limCel: limiteDe(cel, t) }; break; }
  }
  return { ok: !fase, fase, falha, pontos, estourou, pedido: nomeTrabalho(ex), eixo: ex.grande.eixo || null, ritmo: ritmo(pontos) };
}
// Quanto o trabalho cresce quando o tamanho dobra, visto nos dois últimos tamanhos que chegaram ao fim
export function ritmo(pontos) {
  const ps = pontos.filter(p => !p.parou && p.n > 0); if (ps.length < 2) return null;
  const a = ps.at(-2), b = ps.at(-1), k = Math.log(b.ops / a.ops) / Math.log(b.n / a.n), dobra = 2 ** k;
  const [pt, en] = k < .3 ? ['quase não cresce', 'barely grows'] : k < 1.32 ? ['cresce junto com n', 'grows along with n'] : k < 1.75 ? ['cresce mais rápido que n', 'grows faster than n'] : k < 2.4 ? ['é quadrático', 'is quadratic'] : k < 3.4 ? ['é cúbico', 'is cubic'] : ['explode', 'explodes'];
  return { k, dobra: Math.round(dobra * 10) / 10, pt, en };
}

// ---------- escrever um invariante ----------
function provarInvariante(ex, texto, lang, semente) {
  const t = texto.replace(/#.*/g, '').trim();
  if (!t) return { ok: false, fase: 'escrita', falha: new Falha('escrita', 0, 'Escreva a condição que vale em toda volta.', 'Write the condition that holds on every pass.') };
  try { const e = ler(t).soExpressao(); if (e.solta) throw new Falha('escrita', 0, 'A condição é uma só. Junte as partes com `e`.', 'There is a single condition. Join the parts with `and`.'); }
  catch (e) { if (e instanceof Falha) { e.linha = 0; return { ok: false, fase: 'escrita', falha: e }; } throw e; }
  const nome = ex.chama[lang], poe = c => c[lang].replaceAll('___', `(${t.replace(/\n/g, ' ')})`), { fixos, soltos } = entradas(ex, lang, semente), todos = [...fixos, ...soltos], lista = [];
  const roda = (cod, c) => { const garantas = { n: 0 }; let m; try { m = maquina(compilar(cod), { teto: TETO, lang, garantas }); } catch (e) { if (e instanceof Falha) return { falha: e, escrita: true }; throw e; } const r = rodar(m, nome, c.args, TETO); return { ...r, volta: garantas.n }; };
  let ruim = null;
  for (const c of todos) { const r = roda(poe(ex.codigo), c); if (r.falha) { if (r.escrita) return { ok: false, fase: 'escrita', falha: Object.assign(r.falha, { linha: 0 }) }; ruim = { c, r }; break; } }
  lista.push({ nome: D('Vale quando o laço começa', 'It holds when the loop starts'), ok: ruim && ruim.r.volta === 1 ? false : true }, { nome: D('Continua valendo a cada volta e no fim', 'It keeps holding on every pass and at the end'), ok: ruim ? (ruim.r.volta === 1 ? null : false) : true });
  let escapou = null;
  for (const x of ex.mutantes) {
    let pego = false; if (!ruim) for (const c of todos) { const r = roda(poe(x.codigo), c); if (r.falha?.tipo === 'garanta' || (r.falha && r.falha.tipo === 'indice')) { pego = true; break; } }
    lista.push({ nome: D(`Denuncia ${x.fb.pt}`, `Exposes ${x.fb.en}`), ok: ruim ? null : pego }); if (!pego && !ruim && !escapou) escapou = x;
  }
  if (ruim) return { ok: false, fase: ruim.r.falha.tipo === 'garanta' ? (ruim.r.volta === 1 ? 'inv-inicio' : 'inv-volta') : 'falha', falha: ruim.r.falha, lista, caso: { nome: ruim.c.nome || null, chamada: `${nome}(${ruim.c.args.map(a => escrever(a, lang)).join(', ')})`, args: ruim.c.args, volta: ruim.r.volta, locais: ruim.r.falha.extra?.locais || null } };
  if (escapou) return { ok: false, fase: 'inv-fraca', lista, escapou: escapou.fb };
  return { ok: true, lista };
}

// ---------- escrever uma entrada que derruba um programa ----------
function provarContraexemplo(ex, texto, lang) {
  const linhas = texto.split('\n').map(l => l.replace(/#.*/, '').trim()).filter(Boolean), nome = ex.chama[lang];
  if (!linhas.length) return { ok: false, fase: 'escrita', falha: new Falha('escrita', 0, 'Escreva uma entrada.', 'Write an input.') };
  if (linhas.length > ex.quantas) return { ok: false, fase: 'escrita', falha: new Falha('escrita', 0, ex.quantas === 1 ? 'Aqui cabe uma entrada só, em uma linha.' : `Cabem no máximo ${ex.quantas} entradas, uma por linha.`, ex.quantas === 1 ? 'Only one input fits here, on a single line.' : `At most ${ex.quantas} inputs fit, one per line.`) };
  const S = maquina(compilar(ex.certo[lang]), { teto: 4e6, lang }), pede = compilar(ex.certo[lang]).funcoes.get(nome).ps, casos = [];
  for (const [k, l] of linhas.entries()) {
    let args; const lin = linhas.length > 1 ? k + 1 : 0;
    try { const ch = /^[\p{L}_][\p{L}\p{N}_]*\s*\(/u.test(l) ? lerChamada(l) : null; args = ch && ch.n === nome ? ch.args : lerValores(l); } catch (e) { if (e instanceof Falha) { e.linha = lin; return { ok: false, fase: 'escrita', falha: e }; } throw e; }
    if (args.length !== pede.length) return { ok: false, fase: 'escrita', falha: new Falha('escrita', lin, `\`${nome}\` recebe ${pede.length} ${pede.length === 1 ? 'valor' : 'valores'} (${pede.join(', ')}), e aqui ${args.length === 1 ? 'há 1' : `há ${args.length}`}.`, `\`${nome}\` takes ${pede.length} ${pede.length === 1 ? 'value' : 'values'} (${pede.join(', ')}), and here there ${args.length === 1 ? 'is 1' : `are ${args.length}`}.`) };
    const v = REGRAS[ex.valida](args); if (v) return { ok: false, fase: 'regra', msg: v };
    const certo = rodar(S, nome, args, 4e6); if (certo.falha) return { ok: false, fase: 'regra', msg: D(`O próprio programa certo não aceita essa entrada: ${certo.falha.pt}`, `Even the correct program does not accept this input: ${certo.falha.en}`) };
    casos.push({ args, certo, chamada: `${nome}(${args.map(a => escrever(a, lang)).join(', ')})` });
  }
  const placar = ex.programas.map(p => {
    const m = maquina(compilar(p.codigo[lang]), { teto: TETO, lang });
    for (const c of casos) { const r = rodar(m, nome, c.args, TETO); if (r.falha || comparar(ex, c.args, r, c.certo)) return { p, caso: c, veio: r.falha ? r.falha : escrever(r.v, lang), pegou: true }; }
    return { p, pegou: false, caso: casos[0], veio: escrever(rodar(m, nome, casos[0].args, TETO).v, lang) };
  });
  const lista = placar.map(x => ({ nome: x.p.nome, ok: x.pegou, nota: x.pegou ? x.p.fb : null })), solto = placar.find(x => !x.pegou), y = solto || placar[0];
  return { ok: !solto, fase: solto ? 'sobrou' : null, lista, caso: { chamada: y.caso.chamada, args: y.caso.args, veio: typeof y.veio === 'string' ? y.veio : null, falhou: typeof y.veio === 'string' ? null : { pt: y.veio.pt, en: y.veio.en }, certo: escrever(y.caso.certo.v, lang) }, solto: solto ? solto.p.nome : null };
}

export function provar(ex, resposta, lang = 'pt', semente = (Math.random() * 2 ** 31) | 0) {
  return ex.tipo === 'programa' ? provarPrograma(ex, resposta, lang, semente) : ex.tipo === 'invariante' ? provarInvariante(ex, resposta, lang, semente) : provarContraexemplo(ex, resposta, lang);
}

// ---------- rodar com rastro ----------
const PASSOS = 700;
export function rastrear(codigo, chamada, lang, { motor, args } = {}) {
  let ch;
  try { ch = args ? { n: chamada, args } : lerChamada(chamada); if (!ch) throw new Falha('escrita', 0, 'Escreva uma chamada, como `nome([1, 2, 3], 2)`.', 'Write a call, such as `name([1, 2, 3], 2)`.'); } catch (e) { if (e instanceof Falha) { e.naChamada = true; return { falha: e, passos: [] }; } throw e; }
  let m; try { m = maquina(compilar(codigo + (motor ? '\n' + motor : '')), { teto: 4e5, lang, rastro: PASSOS }); if (!m) return null; } catch (e) { if (e instanceof Falha) return { falha: e, passos: [] }; throw e; }
  const p = compilar(codigo), saida = m.K.saida.slice(); m.zerar(); let v, falha = null;
  let veio = null; try { v = m.rastrear(ch.n, copiar(ch.args)); veio = escrever(v, lang); } catch (e) { falha = comoFalha(e); }
  return { passos: m.rastro || [], cortado: m.K.cortado, falha, veio, saida: [...saida, ...m.K.saida], ops: m.K.ops, cont: m.K.cont, ponteiros: p.ponteiros };
}
export { qualPronta };
