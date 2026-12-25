// Octópolis, as provas do conteúdo (sem navegador). Para cada etapa, em português e em inglês:
//   - a solução oficial e as outras soluções certas passam, com folga no limite de custo;
//   - o código de partida e cada erro típico são reprovados, e o retorno é o daquele erro;
//   - invariantes fracos são recusados; contraexemplos que não derrubam nada também;
//   - o que outra pessoa escreveria (octopolis_alternativas.mjs): certo passa, lento cai no custo, resposta fixa não engana;
//   - entrada absurda, laço infinito e erro de escrita dão mensagem com linha, nunca uma exceção do JavaScript.
// Uso: node testes/octopolis.mjs [a01 ...] [--custos]
import { readFileSync } from 'node:fs';
import { provar, rastrear, limiteDe } from '../js/octopolis/provas.js';
import { ALTERNATIVAS } from './octopolis_alternativas.mjs';
import { compilar, maquina, ler, Falha } from '../js/octopolis/lingua.js';

const ler_ = f => JSON.parse(readFileSync(new URL('../conteudo/avancado/' + f, import.meta.url), 'utf8'));
const pedidas = process.argv.slice(2).filter(a => /^a\d\d$/.test(a)), custos = process.argv.includes('--custos');
const I = ler_('indice.json'), LINGUAS = ['pt', 'en'], SEMENTES = [11, 222, 3333];
let oks = 0; const falhas = [];
const ok = (c, msg) => { if (c) oks++; else falhas.push(msg); };
const resumo = r => JSON.stringify({ fase: r.fase, falha: r.falha && [r.falha.linha, r.falha.pt, r.falha.extra], msg: r.msg?.pt, caso: r.caso, med: r.medida && r.medida.pontos, det: r.detalhe?.pt }).slice(0, 700);
const temDupla = (o, onde) => { if (!o || typeof o !== 'object') return; if ('pt' in o && 'en' in o) { ok(o.pt && o.en, `${onde}: texto vazio em uma das línguas`); return; } for (const [k, v] of Object.entries(o)) temDupla(v, `${onde}.${k}`); };

for (const item of I.missoes) {
  if (pedidas.length && !pedidas.includes(item.id)) continue;
  const M = ler_(item.id + '.json'); temDupla(M, M.id);
  ok(M.etapas.length >= 3 && M.etapas.length <= 6, `${M.id}: ${M.etapas.length} etapas`);
  ok(M.etapas.filter(e => ['programa', 'invariante', 'contraexemplo'].includes(e.tipo)).length * 2 > M.etapas.length, `${M.id}: a prática precisa ser a maioria`);
  ok(['programa', 'contraexemplo'].includes(M.etapas.at(-1).tipo) || M.id === 'a15', `${M.id}: a última etapa precisa ser de construir`);
  for (const lang of LINGUAS) {
    for (const b of M.guia) if (b.b === 'exemplo') { const r = rastrear(b.codigo[lang], b.chamada[lang], lang); ok(!r.falha && r.passos.length > 3 && !r.cortado, `${M.id} guia ${lang}: o exemplo não roda (${r.falha?.pt || r.passos.length})`); }
    for (const e of M.etapas) {
      const q = `${e.id} ${lang}`;
      ok(e.dicas.length === 3, `${q}: ${e.dicas.length} dicas`);
      if (e.tipo === 'decisao' || e.tipo === 'conta') continue;
      const certa = e.solucao[lang];
      for (const s of SEMENTES) { const r = provar(e, certa, lang, s); ok(r.ok, `${q}: a solução oficial não passa: ${resumo(r)}`); if (r.medida && s === 11) { const p = r.medida.pontos.at(-1), f = p.ops / p.lim; ok(f < .67, `${q}: a solução oficial gasta ${Math.round(f * 100)}% do limite`); if (custos && lang === 'pt') console.log(`  ${e.id} ${r.medida.pontos.map(x => `${x.n}:${x.ops}/${x.lim}${x.cel ? ` (${x.cel} cel)` : ''}`).join('  ')}  dobra ×${r.medida.ritmo?.dobra}`); } }
      for (const o of e.outras || []) { const r = provar(e, o[lang], lang, 5); ok(r.ok, `${q}: outra solução certa não passa: ${resumo(r)}`); }
      if (e.tipo === 'programa') {
        ok(!provar(e, e.base[lang], lang, 7).ok, `${q}: o código de partida já passa`);
        if (e.exemplo) { const r = rastrear(e.solucao[lang], e.exemplo[lang], lang); ok(!r.falha && r.passos.length, `${q}: o exemplo não roda na solução: ${r.falha?.pt}`); }
        for (const [k, x] of (e.erradas || []).entries()) {
          const r = provar(e, x.codigo[lang], lang, 77);
          ok(!r.ok, `${q}: o erro ${k + 1} passou`);
          ok(!r.ok && r.fase !== 'escrita' && r.conhecido?.pt === x.fb.pt, `${q}: o erro ${k + 1} não recebeu o próprio retorno (${r.conhecido?.pt?.slice(0, 40)}) ${resumo(r)}`);
          if (x.lenta) ok(['custo', 'memoria', 'fundo'].includes(r.fase), `${q}: o erro lento ${k + 1} caiu por outro motivo: ${resumo(r)}`);
        }
      }
      if (lang === 'pt') {
        const A = ALTERNATIVAS[e.id] || {}, custo = r => ['custo', 'memoria', 'fundo'].includes(r.fase) || !!r.falha?.extra?.casas;
        for (const [k, s] of (A.passa || []).entries()) for (const sem of SEMENTES) { const r = provar(e, s, lang, sem); ok(r.ok, `${q}: a alternativa ${k + 1} não passa: ${resumo(r)}`); }
        for (const [k, s] of (A.cai || []).entries()) { const r = provar(e, s, lang, 5); ok(!r.ok && custo(r), `${q}: a alternativa lenta ${k + 1} não caiu no custo: ${resumo(r)}`); }
        for (const s of A.vale || []) { const r = provar(e, s, lang, 5); ok(r.ok, `${q}: o invariante equivalente \`${s}\` não passa: ${resumo(r)}`); }
        for (const s of A.fraco || []) ok(provar(e, s, lang, 5).fase === 'inv-fraca', `${q}: o invariante fraco \`${s}\` passou`);
      }
      // resposta fixa e entrada absurda: reprova com mensagem, e nunca com exceção do JavaScript
      const ruins = ['', '   ', '🦑', 'função', '(('.repeat(9000), 'não '.repeat(9000) + 'verdadeiro', '- '.repeat(9000) + '1', '"aberta', '__proto__', 'infinito', '#', '[[1], {a: 1}]'];
      if (e.tipo === 'programa') {
        const [cab] = e.solucao[lang].match(new RegExp(`(função|function) ${e.chama[lang]}\\([^)]*\\):`)), corpo = c => `${cab}\n${c}`;
        for (const v of ['nada', '0', '1', '-1', '[]', '[0]', 'verdadeiro', 'falso', 'infinito', 'mapa()', '""', cab.slice(cab.indexOf(' ') + 1, -1)]) ruins.push(corpo(`  devolva ${v}`));
        ruins.push(corpo('  x ← []; acrescente(x, x)\n  devolva x'), corpo('  s ← "a"\n  enquanto verdadeiro: s ← s + s'), corpo('  x ← []\n  enquanto verdadeiro: acrescente(x, [x])'));
      }
      for (const s of ruins) { let r; try { r = provar(e, s, lang, 3); } catch (x) { ok(false, `${q}: ${s.slice(0, 60)} deu exceção: ${x.message}`); continue; } ok(!r.ok && (r.msg || r.falha || r.caso || r.escapou || r.medida), `${q}: ${s.slice(0, 80)} passou ou ficou sem explicação`); }
      if (e.tipo === 'invariante') for (const f of e.fracas) { const r = provar(e, f[lang], lang, 9); ok(!r.ok && r.fase !== 'escrita', `${q}: o invariante fraco \`${f[lang]}\` passou`); }
      if (e.tipo === 'contraexemplo') { for (const f of e.fracas || []) { const r = provar(e, f[lang], lang); ok(!r.ok && r.fase !== 'escrita', `${q}: a entrada \`${f[lang]}\` não devia bastar`); } }
    }
  }
}

// a máquina: respostas claras para o que costuma dar errado
if (!pedidas.length) {
  const erro = (cod, f, args, tipo, linha) => { let e = null; try { const m = maquina(compilar(cod), { teto: 5e4 }); m.chamar(f, args); } catch (x) { e = x; } ok(e instanceof Falha && e.tipo === tipo && (!linha || e.linha === linha) && e.pt && e.en, `máquina: esperava ${tipo} na linha ${linha} e veio ${e?.tipo} ${e?.linha} ${e?.message}`); };
  erro('função f(n):\n  enquanto verdadeiro:\n    n ← n + 1', 'f', [1], 'laco');
  erro('função f(n):\n  devolva f(n)', 'f', [1], 'pilha', 2);
  erro('função f(n)\n  devolva 1', 'f', [1], 'escrita', 1);
  erro('função f(n):\ndevolva 1', 'f', [1], 'escrita', 1);
  erro('função f(n):\n  devolva (n + 1', 'f', [1], 'escrita', 2);
  erro('função f(n):\n  x n', 'f', [1], 'escrita', 2);
  erro('função f(n):\n  se n <- 1: devolva 1', 'f', [1], 'escrita', 2);
  erro('função f(v):\n  devolva v[3]', 'f', [[1, 2, 3]], 'indice', 2);
  erro('função f(v):\n  devolva v[-1]', 'f', [[1, 2, 3]], 'indice', 2);
  erro('função f(v):\n  devolva v[3 / 2]', 'f', [[1, 2, 3]], 'indice', 2);
  erro('função f(v):\n  devolva totl', 'f', [1], 'nome', 2);
  erro('função f(v):\n  devolva tamnho(v)', 'f', [1], 'nome', 2);
  erro('função f(v):\n  devolva v + nada', 'f', [1], 'valor', 2);
  erro('função f(v):\n  devolva v mod 0', 'f', [1], 'divisao', 2);
  erro('função f(v):\n  devolva lista(1000000000, 0)', 'f', [1], 'laco', 2);
  erro('função f(v):\n  devolva v.chave', 'f', [null], 'valor', 2);
  const vale = (cod, args, certo) => { const m = maquina(compilar(cod), { teto: 5e4 }); const v = m.chamar('f', args); ok(JSON.stringify(v) === JSON.stringify(certo), `máquina: ${cod} deu ${JSON.stringify(v)}, esperava ${JSON.stringify(certo)}`); };
  vale('function f(n):\n    if n <= 1: return n\n    return f(n - 1) + f(n - 2)', [10], 55);
  vale('funcao f(n):\n  t = 0\n  para i de n ate 1 passo -1: t <- t + i\n  devolva t', [4], 10);
  vale('função f(v):\n  v[0], v[1] ← v[1], v[0]\n  devolva v', [[1, 2]], [2, 1]);
  vale('função f(v):\n  devolva -7 div 2, -7 mod 2, 1 ≤ v < 3', [2], [-4, 1, true]);
  vale('função f(e):\n  se e = 1 e e ≠ 2 ou falso: devolva e\n  senão, se e = 2: devolva 5', [1], 1);
  vale('função f(v):\n  devolva 0 ≤ v ≤ 3 < 4, 0 ≤ v < 2 < 9', [3], [true, false]);
  vale('função f(v):\n  x ← 1 ≤ retire(v) < 9\n  devolva v', [[7, 5]], [7]); // o meio da cadeia roda uma vez só
  vale('função f(v):\n  se [1, 2] em v: devolva 1\n  devolva 0', [[[1, 2]]], 1);
  vale('função f(v):\n  q ← fila(v); h ← heap(); ponha(h, 3, "b"); ponha(h, 2, "a")\n  devolva q[0], h[0], tamanho(q), tamanho(h)', [[7, 5]], [7, [2, 'a'], 2, 2]);
  vale('função f(v):\n  c ← conjunto(); acrescente(c, [[1, 2]]); acrescente(c, [[1], 2])\n  devolva tamanho(c)', [0], 2);
  erro('função f(v):\n  q ← fila(v)\n  devolva q[1]', 'f', [[1, 2]], 'indice', 3);
  erro('função f(v):\n  h ← heap()\n  devolva h[0]', 'f', [0], 'indice', 3);
  vale('função f(n):\n  t ← lista(2, lista(2, 0)); t[0][0] ← 1\n  devolva t', [0], [[1, 0], [1, 0]]);
}
if (falhas.length) { console.log(falhas.map(f => '✗ ' + f).join('\n')); console.log(`\n${falhas.length} falhas, ${oks} conferências ok`); process.exit(1); }
console.log(`Octópolis: ${oks} conferências ok`);
void ler; void limiteDe;
