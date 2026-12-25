// Octópolis no navegador: joga as 15 missões com a solução de cada etapa (as ímpares em português, as pares em
// inglês), erra de propósito a primeira de cada uma, e confere o que não pode mudar: progresso antigo, contagens,
// certificado e conta. No fim, teclado, rascunho, dicas e acessibilidade (axe, 320 px) nas telas novas.
// Uso: node testes/octopolis_tela.mjs http://localhost:8765/   (servidor na raiz do repositório)
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
const { chromium, devices } = require('playwright');
const AXE = readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
const ler = f => JSON.parse(readFileSync(new URL('../conteudo/' + f, import.meta.url), 'utf8'));
const MUNDOS = ler('mundos.json').mundos, IDS = MUNDOS.flatMap(m => [...m.licoes, m.desafio]), I = ler('avancado/indice.json');
const MIS = Object.fromEntries(I.missoes.map(m => [m.id, ler(`avancado/${m.id}.json`)]));
let falhas = 0, oks = 0;
const ok = (c, msg) => { if (c) oks++; else { falhas++; console.log('  FALHOU:', msg); } };
const CH = 'octopus-alg:v1', dia = Math.floor(Date.now() / 864e5);
// estado como o jogo gravava antes de Octópolis existir: sem o campo "avancado"
const antigo = (ate, extra = {}) => ({ v: 1, ajustes: { idioma: 'pt', sons: false, metricas: false }, licoes: { ...Object.fromEntries(IDS.slice(0, ate).map(i => [i, { concluida: true, concluidaEm: Date.now() - 3 * 864e5, passo: 0 }])), ...extra }, xp: 20 * ate, dias: [dia - 1, dia], meta: { porSemana: 3 }, revisao: {}, revisoes: [], previsoes: [{ id: 'x', conf: 3, certa: false }], diagnostico: null, antesVisto: true });
const doCurso = e => JSON.stringify({ licoes: e.licoes, revisao: e.revisao, revisoes: e.revisoes, previsoes: e.previsoes, meta: e.meta, diagnostico: e.diagnostico });

const b = await chromium.launch();
async function pagina(estado, opts = {}) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'pt-BR', ...opts });
  const p = await ctx.newPage(); p.erros = [];
  p.on('pageerror', e => p.erros.push(e.message)); p.on('console', m => m.type() === 'error' && !/Failed to load resource/.test(m.text()) && p.erros.push(m.text()));
  p.on('response', r => { if (r.status() >= 400 && !new URL(r.url()).pathname.startsWith('/code-fauna/')) p.erros.push(`${r.status()} ${r.url()}`); });
  if (estado) await p.addInitScript(([k, v]) => { if (location.protocol !== 'about:' && !localStorage.getItem(k)) localStorage.setItem(k, v); }, [CH, JSON.stringify(estado)]);
  p.lido = () => p.evaluate(k => JSON.parse(localStorage.getItem(k)), CH);
  p.ir = async (rota, lang = 'pt') => { await p.goto('about:blank'); await p.goto(`${BASE}?lang=${lang}${rota}`); await p.waitForSelector('#app > *:not(.carregando)'); };
  p.fechar = nome => { ok(!p.erros.length, `${nome}: console limpo (${p.erros.slice(0, 3).join(' | ')})`); return ctx.close(); };
  return p;
}
const veredito = async (p, tipo) => { await p.waitForFunction(() => !document.querySelector('.provas.rodando')); return p.locator(`.veredito.v-${tipo}`).waitFor({ timeout: 60000 }).then(() => true, () => false); };
async function responder(p, e, certo, lang) {
  if (e.tipo === 'decisao') return p.locator(`.opcao[data-op="${e.opcoes.findIndex(o => !!o.ok === certo)}"]`).click();
  if (e.tipo === 'conta') { await p.fill('.campo-num', String(certo ? e.valor : e.valor + 1234)); return p.locator('.of-conta .btn').click(); }
  const errada = e.tipo === 'programa' ? e.base[lang] : e.tipo === 'invariante' ? { pt: 'falso', en: 'false' }[lang] : 'x x';
  await p.fill('.ed-txt', certo ? e.solucao[lang] : errada); await p.locator('.et-botoes .btn').first().click();
}

// 1) as 15 missões, do começo ao fim, sobre um curso já concluído
{
  const p = await pagina(antigo(IDS.length)); await p.ir('#/');
  const antes = await p.lido(); await p.ir('#/colecao'); const conq = await p.locator('.conq-cab .small').textContent();
  await p.ir('#/certificado'); const cert = await p.locator('#app').innerText();
  for (const [k, m] of I.missoes.entries()) {
    const lang = k % 2 ? 'en' : 'pt', M = MIS[m.id]; await p.ir(`#/octopolis/${m.id}`, lang);
    ok(await p.locator('.planta h2').count() === 1, `${m.id} abre na planta`);
    ok(await p.locator('.exemplo .tocador').count() === M.guia.filter(x => x.b === 'exemplo').length, `${m.id}: todo exemplo da planta roda`);
    ok(await p.locator('.exemplo .r-fim.erro').count() === 0 || m.id === 'a04', `${m.id}: exemplo sem erro`);
    for (const [j, e] of M.etapas.entries()) {
      await p.locator('.pedra').nth(j + 1).click();
      if (!j) { await responder(p, e, false, lang); ok(await veredito(p, 'nao'), `${e.id}: errar traz retorno`); ok(!(await p.lido()).avancado[m.id]?.etapas?.[e.id]?.ok, `${e.id}: errar não vence a etapa`); }
      await responder(p, e, true, lang); ok(await veredito(p, 'ok'), `${e.id} (${lang}): a solução passa na tela`);
      ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${e.id}: sem rolagem lateral`);
    }
    ok(await p.locator('.fim-obra').count() === 1, `${m.id}: a última etapa mostra a construção pronta`);
    console.log(`  ${m.id} ok`);
  }
  await p.waitForTimeout(400); const depois = await p.lido(), total = I.missoes.reduce((s, m) => s + m.etapas.length, 0);
  ok(doCurso(antes) === doCurso(depois), 'jogar Octópolis não mexe no progresso do curso');
  ok(depois.xp === antes.xp + 15 * total, `XP: 15 por etapa nova (${depois.xp - antes.xp} de ${15 * total})`);
  ok(I.missoes.every(m => depois.avancado[m.id].concluida), 'as 15 ficam gravadas como prontas');
  await p.ir('#/octopolis'); ok(await p.locator('.casa.pronta').count() === 15, 'a cidade mostra as 15 acesas');
  await p.ir('#/octopolis/a01'); await p.locator('.pedra').nth(1).click(); await p.locator('.et-botoes .btn').first().click(); await veredito(p, 'ok'); await p.waitForTimeout(300); ok((await p.lido()).xp === depois.xp, 'repetir uma etapa não dá XP outra vez');
  await p.ir('#/colecao'); ok(await p.locator('.conq-cab .small').textContent() === conq, 'as conquistas do curso têm a mesma contagem'); ok(await p.locator('.cc-rua.toda li').count() === 15, 'a Coleção mostra o nível avançado à parte');
  await p.ir('#/certificado'); ok(await p.locator('#app').innerText() === cert, 'o certificado é o mesmo antes e depois'); await p.fechar('missões');
}

// 2) progresso antigo: zerado, no meio e completo
for (const [nome, est, abertas] of [['zerado', antigo(0), 0], ['no meio', antigo(IDS.indexOf(MUNDOS[7].licoes[1]), { [MUNDOS[7].licoes[1]]: { concluida: false, passo: 2 } }), I.missoes.filter(m => +m.mundo <= 7).length], ['completo', antigo(IDS.length), 15]]) {
  const p = await pagina(est); await p.ir('#/'); ok(await p.locator('.faixa-cidade a').count() === 1, `${nome}: a entrada aparece no início`);
  const jornada = await p.locator('.cartao-jornada').innerText(); await p.ir('#/octopolis'); ok(await p.locator('.casa').count() === 15, `${nome}: a cidade abre com 15 construções`);
  ok(await p.locator('.casa:not(.fechada)').count() === abertas, `${nome}: ${abertas} abertas`);
  const e = await p.lido(); ok(doCurso(e) === doCurso(est) && e.xp === est.xp, `${nome}: o progresso antigo fica igual`);
  await p.ir('#/octopolis/a15'); if (abertas < 15) { ok(await p.locator('.oficina.fechada .btn.primario').count() === 1 && await p.locator('.ed').count() === 0, `${nome}: missão fechada diz o que falta e leva ao curso`); }
  else ok(await p.locator('.planta').count() === 1, `${nome}: o projeto final abre`);
  await p.ir('#/'); ok(await p.locator('.cartao-jornada').innerText() === jornada, `${nome}: nível, XP e próxima lição iguais`); await p.fechar(nome);
}

// 3) conta: o que está na nuvem e o que está no aparelho se somam (Supabase simulado)
{
  const agora = Math.floor(Date.now() / 1000), b64 = o => Buffer.from(JSON.stringify(o)).toString('base64url'), user = { id: '00000000-0000-4000-8000-000000000001', aud: 'authenticated', role: 'authenticated', email: 'teste@example.com', user_metadata: {}, app_metadata: { provider: 'github' } };
  const sessao = { access_token: `${b64({ alg: 'HS256', typ: 'JWT' })}.${b64({ sub: user.id, role: 'authenticated', exp: agora + 3600 })}.teste`, refresh_token: 'teste', token_type: 'bearer', expires_in: 3600, expires_at: agora + 3600, user };
  const et = id => ({ ok: true, em: Date.now(), dicas: 0 }), local = { ...antigo(IDS.length), avancado: { a01: { etapas: { 'a01.1': et() } } } }, nuvem = { ...antigo(10), avancado: { a01: { etapas: { 'a01.2': et() } }, a02: { etapas: { 'a02.1': et() } } } };
  for (const [nome, dados, quer] of [['nuvem com Octópolis', nuvem, ['a01.1', 'a01.2', 'a02.1']], ['nuvem antiga, sem o campo', antigo(10), ['a01.1']]]) {
    const p = await pagina(local); let gravado = null;
    await p.addInitScript(s => location.protocol !== 'about:' && localStorage.setItem('sb-mssudkzjvzbbdnlwnxso-auth-token', s), JSON.stringify(sessao));
    await p.context().route('https://mssudkzjvzbbdnlwnxso.supabase.co/**', r => { const q = r.request(), cors = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*' }; if (q.method() === 'OPTIONS') return r.fulfill({ status: 204, headers: cors }); if (q.url().includes('/rest/v1/progresso_alg')) { if (q.method() === 'GET') return r.fulfill({ headers: cors, json: [{ dados }] }); gravado = JSON.parse(q.postData()); return r.fulfill({ status: 201, headers: cors }); } return r.fulfill({ headers: cors, json: {} }); });
    await p.ir('#/'); await p.locator('.conta-btn.dentro').first().waitFor({ timeout: 10000 }); await p.waitForTimeout(500);
    const vistas = e => Object.values(e?.avancado || {}).flatMap(a => Object.keys(a.etapas)).sort().join();
    ok(vistas(await p.lido()) === quer.join(), `${nome}: as etapas se somam no aparelho (${vistas(await p.lido())})`);
    const g = Array.isArray(gravado) ? gravado[0] : gravado; ok(vistas(g?.dados) === quer.join(), `${nome}: e vão inteiras para a nuvem`); ok(Object.values(g?.dados.licoes || {}).filter(l => l.concluida).length === IDS.length, `${nome}: o curso concluído continua`); await p.fechar(nome);
  }
}

// 4) teclado, rascunho e dicas
{
  const p = await pagina(antigo(IDS.length)); await p.ir('#/octopolis/a01'); await p.locator('.pedra').nth(1).press('Enter');
  const ed = p.locator('.ed-txt'), e = MIS.a01.etapas[0]; await ed.fill('função f(v):'); await ed.press('End'); await ed.press('Enter');
  ok((await ed.inputValue()).endsWith('\n  '), 'Enter depois de dois-pontos recua'); await ed.press('Tab'); ok((await ed.inputValue()).endsWith('\n    '), 'Tab recua');
  await ed.press('Escape'); await ed.press('Tab'); ok(await p.evaluate(() => !document.activeElement.classList.contains('ed-txt')), 'Esc e Tab saem do editor');
  await ed.fill(e.solucao.pt); await p.waitForTimeout(500); await p.ir('#/octopolis/a01'); await p.locator('.pedra').nth(1).click(); ok(await ed.inputValue() === e.solucao.pt, 'o rascunho volta depois de recarregar');
  for (let i = 0; i < 3; i++) await p.locator('.b-dica').click(); ok(await p.locator('.dicas li').count() === 3 && await p.locator('.solucao h3').count() === 0, 'três dicas antes da solução');
  await p.locator('.b-dica').click(); ok(await p.locator('.solucao h3').count() === 1, 'depois das dicas, a solução');
  await ed.press('Control+Enter'); ok(await veredito(p, 'ok'), 'Ctrl + Enter confere'); ok(await p.locator('.py pre').count() === 1, 'o mesmo programa em Python');
  await p.locator('.et-botoes .btn').nth(1).click(); const c = () => p.locator('.r-cont').textContent(), a = await c(); await p.locator('.r-bot').nth(3).click(); ok(await c() !== a, 'o rastro anda um passo'); await p.locator('.r-cursor').press('End'); ok(/^(\d+)\/\1$/.test(await c()), 'o cursor vai ao fim pelo teclado');
  await p.fill('.ed-txt', 'função primeira(v, alvo):\n  enquanto verdadeiro:\n    x ← 1'); await p.locator('.et-botoes .btn').first().click(); ok(await veredito(p, 'nao') && /Não termina/.test(await p.locator('.v-titulo').textContent()), 'laço sem fim é parado e explicado');
  await p.fill('.ed-txt', 'função primeira(v, alvo\n  devolva 1'); await p.locator('.et-botoes .btn').first().click(); await p.waitForTimeout(400); ok(/Linha 1/.test(await p.locator('.veredito').innerText()), 'erro de escrita aponta a linha');
  await p.locator('.of-x').click(); await p.locator('.casa').first().waitFor(); ok(await p.evaluate(() => !document.body.classList.contains('em-foco')), 'sair devolve a barra do topo'); await p.fechar('teclado');
}

// 5) acessibilidade nas telas novas
for (const [modo, opts] of [['computador', { viewport: { width: 1280, height: 900 } }], ['celular', devices['iPhone 13']], ['320 px', { viewport: { width: 320, height: 640 }, hasTouch: true }]]) {
  const meio = { ...antigo(IDS.length), avancado: { a01: { etapas: Object.fromEntries(MIS.a01.etapas.map(e => [e.id, { ok: true }])), concluida: true }, a02: { etapas: { 'a02.1': { ok: true } } } } };
  const p = await pagina(meio, { ...opts, bypassCSP: true });
  const auditar = async nome => {
    await p.waitForTimeout(300); await p.addScriptTag({ content: AXE });
    const v = await p.evaluate(async () => (await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] } })).violations.map(x => `${x.id}: ${x.nodes.slice(0, 3).map(n => n.target.join(' ') + ' ' + (n.any[0]?.message || '')).join(', ')}`));
    const sobra = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    const miudos = await p.evaluate(() => [...document.querySelectorAll('.oficina button, .oficina input, .oficina summary, .cidade a, .colecao-cidade a')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.width < 24 || r.height < 24); }).length);
    ok(!v.length && sobra <= 0 && !miudos, `${modo}, ${nome}: ${v.join(' | ')}${sobra > 0 ? ` rolagem de ${sobra}px` : ''}${miudos ? ` ${miudos} alvos pequenos` : ''}`);
  };
  await p.ir('#/octopolis'); await auditar('cidade'); await p.ir('#/colecao'); await auditar('coleção');
  await p.ir('#/octopolis/a01'); await auditar('planta e construção pronta'); await p.locator('.planta .btn-txt').click(); await auditar('a língua do arquivo'); await p.keyboard.press('Escape');
  for (const [mis, k, certo] of [['a02', 1, true], ['a02', 1, false], ['a01', 2, false], ['a01', 2, true], ['a04', 1, true], ['a03', 4, false], ['a03', 4, true], ['a13', 1, false], ['a06', 4, true], ['a10', 1, true], ['a11', 2, true], ['a09', 1, true], ['a05', 1, true], ['a13', 2, true]]) {
    await p.ir(`#/octopolis/${mis}`); await p.locator('.pedra').nth(k).click(); const e = MIS[mis].etapas[k - 1]; await responder(p, e, certo, 'pt'); await veredito(p, certo ? 'ok' : 'nao');
    if (['programa', 'invariante', 'contraexemplo'].includes(e.tipo)) { await p.locator('.et-botoes .btn').nth(1).click(); if (await p.locator('.r-bot').count()) for (let i = 0; i < 4; i++) await p.locator('.r-bot').nth(3).click(); await p.locator('.b-dica').click(); }
    await auditar(`${mis}.${k} ${certo ? 'certa' : 'errada'}`);
  }
  await p.fechar(modo); console.log(`  acessibilidade: ${modo}`);
}
{
  const p = await pagina(antigo(0), { viewport: { width: 320, height: 640 }, bypassCSP: true }); await p.ir('#/octopolis/a05'); ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), '320 px: missão fechada sem rolagem lateral'); await p.addScriptTag({ content: AXE });
  const v = await p.evaluate(async () => (await axe.run(document)).violations.map(x => x.id)); ok(!v.length, `missão fechada: ${v.join()}`); await p.fechar('fechada');
}
// a dica e a ajuda da língua ficam junto do editor; no celular, o nome do jogo e todas as etapas cabem, e o corte avisa
{
  const caixa = (p, q) => p.locator(q).first().boundingBox();
  const pc = await pagina(antigo(IDS.length), { viewport: { width: 1440, height: 900 } }); await pc.ir('#/octopolis/a10'); await pc.locator('.pedra').nth(2).click();
  const ed = await caixa(pc, '.ed'); for (const q of ['.b-dica', '.ed-nota .btn-txt']) { const c = await caixa(pc, q); ok(c.y - (ed.y + ed.height) < 110 && c.x < ed.x + ed.width, `${q} fica junto do editor`); }
  await pc.fechar('computador');
  const cel = await pagina(antigo(IDS.length), { viewport: { width: 390, height: 844 } }); await cel.ir('#/'); const nome = await caixa(cel, '.marca-txt'), idioma = await caixa(cel, '.idioma'); ok(nome?.width > 60 && idioma.x + idioma.width <= 390, 'o nome do jogo cabe no topo do celular');
  await cel.locator('.idioma button:visible').click(); ok(await cel.evaluate(() => document.documentElement.lang) === 'en', 'no celular, o botão único troca a língua');
  await cel.ir('#/octopolis/a15'); await cel.locator('.pedra').nth(4).click(); const fim = await cel.locator('.pedra').last().boundingBox(); ok(fim.x + fim.width <= 390, 'todas as etapas cabem na barra do celular');
  await cel.fill('.ed-txt', MIS.a15.etapas[3].solucao.pt); await cel.waitForTimeout(200); const rola = () => cel.locator('.ed-area').getAttribute('data-rola');
  ok(await rola() === 'd', 'linha comprida esmaece à direita'); await cel.locator('.ed-area').evaluate(e => { e.scrollLeft = 9999; }); await cel.waitForTimeout(200); ok(await rola() === 'e', 'no fim da linha, o aviso muda de lado');
  await cel.fechar('celular');
}
await b.close();
console.log(`octópolis na tela: ${oks} verificações certas, ${falhas} falhas`);
process.exit(falhas ? 1 : 0);
