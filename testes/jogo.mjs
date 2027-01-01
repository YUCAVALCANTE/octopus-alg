// Octopus.alg · ponta a ponta: um navegador joga as 49 lições e os 12 desafios até o fim, com as respostas tiradas
// do próprio conteúdo, e confere: errar faz a pergunta voltar, XP e nível sobem, o mapa libera em ordem,
// caderno, coleção, revisão, diagnóstico e certificado abrem, métricas não saem em localhost e o console fica limpo.
// Uso: node testes/jogo.mjs http://localhost:8765/   (servidor na raiz do repositório)
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
const RAIZ = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const ler = f => JSON.parse(fs.readFileSync(path.join(RAIZ, f), 'utf8'));
const MUNDOS = ler('conteudo/mundos.json').mundos.filter(m => m.jogavel);
const IDS = MUNDOS.flatMap(m => [...m.licoes, m.desafio]);
const DEF = Object.fromEntries(IDS.map(id => [id, ler(`conteudo/licoes/${id}.json`)]));
const EX = Object.fromEntries(IDS.flatMap(id => DEF[id].exercicios.map(e => [e.id, e])));
const pt = o => (o && typeof o === 'object' ? o.pt : o);

let falhas = 0, oks = 0;
const ok = (cond, msg) => { if (cond) oks++; else { falhas++; console.log('  FALHOU:', msg); } };

const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'pt-BR' });
const p = await ctx.newPage();
const erros = [], envios = [];
// 404 só conta fora de /code-fauna/ (o ajudante do certificado mora no hub e não existe neste servidor local)
p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) erros.push(m.text()); });
p.on('response', r => { if (r.status() >= 400 && !new URL(r.url()).pathname.startsWith('/code-fauna/')) erros.push(`${r.status()} ${r.url()}`); });
p.on('pageerror', e => erros.push('PAGEERROR ' + e.message));
p.on('request', r => { if (/supabase\.co\/rest\/v1\/eventos/.test(r.url())) envios.push(r.url()); });

const btn = () => p.locator('.foco-btn');
const esperar = ms => p.waitForTimeout(ms);

// ---------- solucionadores das bancadas ----------
async function resolverBancada(ex) {
  const d = ex.bancada, area = p.locator('.bancada').last();
  if (d.tipo === 'ordenar') {
    const certos = d.cartoes.map(c => pt(c.texto));
    for (let pos = 0; pos < certos.length; pos++) {
      for (let g = 0; g < 20; g++) {
        const atuais = await area.locator('.cartao-txt').allInnerTexts();
        if (atuais[pos].trim() === certos[pos].replace(/\*\*/g, '')) break;
        const j = atuais.findIndex((t, k) => k > pos && t.trim() === certos[pos].replace(/\*\*/g, ''));
        await area.locator('.cartao-inst').nth(j).locator('.mover').first().click();
      }
    }
    await area.getByRole('button', { name: /Conferir a ordem/ }).click();
    await esperar(1800);
  } else if (d.tipo === 'classificar') {
    const fs_ = area.locator('.cl-item');
    for (let i = 0; i < d.itens.length; i++) await fs_.nth(i).locator(`input[value="${d.itens[i].certa}"]`).check();
    await area.locator('.acoes .btn').click();
  } else if (d.tipo === 'rastrear') {
    let k = 0;
    for (let g = 0; g < 80; g++) {
      if (await btn().textContent() === 'Continuar') break;
      const parada = area.locator('.parada:not([hidden])');
      if (await parada.count()) {
        const v = d.paradas[k++];
        await parada.locator('input').fill(String(v.valor));
        await parada.getByRole('button').click();
        await esperar(150);
        continue;
      }
      const prox = area.getByRole('button', { name: 'Próximo passo' });
      if (await prox.isDisabled()) break;
      await prox.click();
      await esperar(60);
    }
  } else if (d.tipo === 'contar') {
    for (const n of d.ns) {
      await area.locator('.chip', { hasText: new RegExp(`^${n}$|= ${n}$`) }).first().click();
      const rodar = area.getByRole('button', { name: 'Rodar e contar' });
      await rodar.click();
      await esperar(200);
      for (let g = 0; g < 100 && await rodar.isDisabled(); g++) await esperar(100);
    }
  } else if (d.tipo === 'crescimento') {
    const passos = d.passos || [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 100000, 1000000];
    for (const m of d.marcos) {
      await area.locator('input[type=range]').evaluate((el, v) => { el.value = String(v); el.dispatchEvent(new Event('input', { bubbles: true })); }, passos.indexOf(m));
      await esperar(80);
    }
  } else if (d.tipo === 'vetor') {
    for (let g = 0; g < 20; g++) {
      if (await btn().textContent() === 'Continuar') break;
      const tirar = area.locator('.acao-g.tirar'), colocar = area.locator('.acao-g.colocar');
      if (await tirar.count()) { await tirar.click(); continue; }
      if (await colocar.count()) { await colocar.click(); continue; }
      // o deslocamento certo é o que vai para uma gaveta vazia
      const gavs = area.locator('.gav');
      const n = await gavs.count();
      for (let i = 0; i < n; i++) {
        const viz = d.tarefa.op === 'inserir' ? i + 1 : i - 1;
        if (viz < 0 || viz >= n) continue;
        if (await gavs.nth(i).locator('.acao-g').count() && await gavs.nth(viz).evaluate(e => e.classList.contains('vazia'))) { await gavs.nth(i).locator('.acao-g').click(); break; }
      }
      await esperar(80);
    }
  } else if (d.tipo === 'lista') {
    for (const id of d.certa) {
      const a = d.acoes.find(x => x.id === id);
      await area.locator('.btn.ptr', { hasText: pt(a.texto).replace(/\*\*/g, '') }).click();
      await esperar(80);
    }
  } else if (d.tipo === 'pilha') {
    // simula: guarda até o próximo da meta aparecer na ponta, então tira
    const dentro = [], resto = [...d.chegada];
    for (const alvo of d.meta) {
      const ponta = () => (d.modo === 'fila' ? dentro[0] : dentro.at(-1));
      while (ponta() !== alvo) { dentro.push(resto.shift()); await area.locator('.acoes .btn').nth(0).click(); await esperar(30); }
      if (d.modo === 'fila') dentro.shift(); else dentro.pop();
      await area.locator('.acoes .btn').nth(1).click(); await esperar(30);
    }
  } else if (d.tipo === 'hash') {
    const ocup = Array.from({ length: d.baldes }, () => 0);
    for (const c of d.chaves) {
      let b = c.codigo % d.baldes;
      if (d.modo === 'sondar') while (ocup[b]) b = (b + 1) % d.baldes;
      ocup[b]++;
      await area.locator('.hs-btn').nth(b).click(); await esperar(30);
    }
  } else if (d.tipo === 'barras') {
    const v = [...d.valores];
    for (let i = 0; i < v.length; i++) {
      let j = i; for (let k = i; k < v.length; k++) if (v[k] < v[j]) j = k;
      if (j !== i) { [v[i], v[j]] = [v[j], v[i]]; await area.locator('.br-barra').nth(i).click(); await area.locator('.br-barra').nth(j).click(); await esperar(30); }
    }
  } else if (d.tipo === 'intercalar') {
    const a = [...d.a], b2 = [...d.b];
    while (a.length || b2.length) {
      const lado = !b2.length || (a.length && a[0] <= b2[0]) ? 0 : 1;
      (lado ? b2 : a).shift();
      await area.locator('.ic-col').nth(lado).locator('.btn').click(); await esperar(30);
    }
  } else if (d.tipo === 'percurso') {
    for (const id of d.ordem) { await area.getByRole('button', { name: `Nó ${id}`, exact: true }).click(); await esperar(30); }
  } else if (d.tipo === 'grade') {
    for (const [i, j] of d.ordem) { await area.locator(`.gr-gaveta[data-i="${i}"][data-j="${j}"]`).click(); await esperar(20); }
  } else if (d.tipo === 'mochila') {
    let melhor = { v: -1, m: 0 };
    for (let m = 0; m < 1 << d.itens.length; m++) {
      let p_ = 0, v = 0; d.itens.forEach((it, i) => { if (m >> i & 1) { p_ += it.peso; v += it.valor; } });
      if (p_ <= d.capacidade && v > melhor.v) melhor = { v, m };
    }
    for (let i = 0; i < d.itens.length; i++) if (melhor.m >> i & 1) await area.locator('.mc-item input').nth(i).check();
    await area.locator('.acoes .btn').click();
  } else if (d.tipo === 'busca') {
    if (d.modo === 'binaria') {
      for (let g = 0; g < 12; g++) { if (await btn().textContent() === 'Continuar') break; await area.getByRole('button', { name: 'Abrir a do meio' }).click(); await esperar(80); }
    } else {
      const i = d.valores.indexOf(d.alvo);
      for (let k = 0; k <= i; k++) { await area.locator('.gb button').nth(k).click(); await esperar(40); }
    }
  }
}

// ---------- joga uma lição inteira ----------
async function jogar(id, { errarPrimeira = false } = {}) {
  await p.goto(`${BASE}?lang=pt#/licao/${id}`);
  await p.waitForSelector('.foco-btn');
  let errou = !errarPrimeira, viuRepetida = false, vezes = {};
  for (let g = 0; g < 120; g++) {
    if (await p.locator('.fim-licao').count()) return { viuRepetida };
    const t = (await btn().textContent()).trim();
    if (t === 'Entendi' || t === 'Continuar') { await btn().click(); await esperar(60); continue; }
    const exId = await p.locator('.exercicio').getAttribute('data-ex');
    const ex = EX[exId];
    vezes[exId] = (vezes[exId] || 0) + 1;
    if (vezes[exId] > 1) viuRepetida = true;
    if (ex.tipo === 'escolha') {
      let k = ex.opcoes.findIndex(o => o.ok);
      if (!errou) { k = ex.opcoes.findIndex(o => !o.ok); errou = true; }
      await p.locator(`.opcao[data-op="${k}"]`).click();
      await btn().click();
    } else if (ex.tipo === 'numero') {
      await p.locator('.campo-num').fill(String(ex.valor).replace('.', ','));
      await btn().click();
    } else if (ex.tipo === 'bancada') {
      if (ex.previsao) {
        await p.locator(`.pv-op input[value="${ex.previsao.certa}"]`).check();
        await p.locator('.pv-conf input').nth(1).check();
        await btn().click();
        await p.waitForSelector('.bancada');
      }
      await resolverBancada(ex);
      await esperar(150);
      const t2 = (await btn().textContent()).trim();
      ok(t2 === 'Continuar', `${id} / ${exId} (${ex.bancada.tipo}): a bancada não liberou o Continuar (botão: "${t2}")`);
      if (t2 !== 'Continuar') return { travou: true };
    }
    await esperar(60);
  }
  ok(false, `${id}: a lição não terminou`);
  return {};
}

// 1. início
await p.goto(`${BASE}?lang=pt`);
await p.waitForSelector('.cartao-jornada');
ok(await p.locator('.voltar-cf').count() === 1, 'falta o botão "< Code Fauna" no topo');
ok(/Começar a jornada/.test(await p.locator('.cartao-jornada .btn').textContent()), 'cartão sem "Começar a jornada"');
ok(await p.locator('.lista-mundos > li').count() === 12, 'o mapa não mostra os 12 mundos');
ok(await p.locator('.trilha-trancada').count() >= 4, 'as lições seguintes deveriam estar travadas');
await p.goto(`${BASE}?lang=pt#/licao/${IDS[1]}`); await esperar(300);
ok(!(await p.locator('.foco').count()), 'abriu uma lição travada pelo endereço');

// 2. joga tudo
for (const [k, id] of IDS.entries()) {
  const r = await jogar(id, { errarPrimeira: k === 0 });
  if (k === 0) ok(r.viuRepetida, 'a pergunta errada não voltou no fim da lição');
  if (r.travou) break;
  process.stdout.write(`  ✓ ${id}\n`);
}
const st = await p.evaluate(() => JSON.parse(localStorage.getItem('octopus-alg:v1')));
const concl = IDS.filter(id => st.licoes[id]?.concluida).length;
ok(concl === IDS.length, `concluídas ${concl} de ${IDS.length}`);
ok(st.xp >= IDS.length * 20, `XP baixo: ${st.xp}`);
ok((st.previsoes || []).length > 0, 'nenhuma previsão registrada');

// 3. telas
await p.goto(`${BASE}?lang=pt#/`); await p.waitForSelector('.cartao-jornada');
ok(await p.locator('.faixa-cert').count() === 1, 'faltou o aviso do certificado no início');
for (const [rota, sel] of [['caderno', '.termos'], ['colecao', '.conq-lista'], ['certificado', '.certificado'], ['diagnostico', '.diag-lista']]) {
  await p.goto(`${BASE}?lang=pt#/${rota}`); await esperar(400);
  ok(await p.locator(sel).count() > 0, `a tela ${rota} não mostrou ${sel}`);
}
// revisão (treino livre, já que nada vence hoje)
await p.goto(`${BASE}?lang=pt#/revisao`); await p.waitForSelector('.foco-btn');
ok(await p.locator('.exercicio').count() === 1, 'a revisão não abriu perguntas');
// diagnóstico num navegador limpo
const p2 = await (await b.newContext({ locale: 'pt-BR' })).newPage();
p2.on('pageerror', e => erros.push('PAGEERROR(diag) ' + e.message));
await p2.goto(`${BASE}?lang=pt#/diagnostico/02`); await p2.waitForSelector('.foco-btn');
for (let g = 0; g < 10; g++) {
  if (await p2.locator('.fim-licao').count()) break;
  const exId = await p2.locator('.exercicio').getAttribute('data-ex');
  const ex = EX[exId];
  if (ex.tipo === 'escolha') await p2.locator(`.opcao[data-op="${ex.opcoes.findIndex(o => o.ok)}"]`).click();
  else await p2.locator('.campo-num').fill(String(ex.valor));
  await p2.locator('.foco-btn').click(); await esperar(60);
  await p2.locator('.foco-btn').click(); await esperar(60);
}
const st2 = await p2.evaluate(() => JSON.parse(localStorage.getItem('octopus-alg:v1')));
ok(MUNDOS[0].licoes.every(id => st2.licoes[id]?.concluida), 'o diagnóstico não liberou o Mundo 01');
// aluno antigo: tinha tudo antes da missão extra entrar; o curso não volta atrás e o certificado continua liberado
const EXTRAS = IDS.filter(id => DEF[id].extra);
ok(EXTRAS.length > 0, 'nenhuma lição marcada como extra');
const p3 = await (await b.newContext({ locale: 'pt-BR', viewport: { width: 1280, height: 900 } })).newPage();
p3.on('pageerror', e => erros.push('PAGEERROR(antigo) ' + e.message));
await p3.goto(`${BASE}?lang=pt`);
await p3.evaluate(([ids, extras]) => {
  const licoes = {}; ids.filter(id => !extras.includes(id)).forEach(id => { licoes[id] = { concluida: true, concluidaEm: Date.now() - 864e5, passo: 0 }; });
  localStorage.setItem('octopus-alg:v1', JSON.stringify({ v: 1, ajustes: { idioma: 'pt', sons: false, metricas: false }, licoes, xp: 2000, dias: [], meta: { porSemana: 3 }, revisao: {}, revisoes: [], previsoes: [], diagnostico: null, antesVisto: true }));
}, [IDS, EXTRAS]);
await p3.goto('about:blank'); await p3.goto(`${BASE}?lang=pt#/`); await p3.waitForSelector('.cartao-jornada');
ok(await p3.locator('.faixa-cert').count() === 1, 'aluno antigo: sumiu o aviso do certificado');
ok(await p3.locator('.cartao-jornada a[href="#/certificado"]').count() === 1, 'aluno antigo: a jornada voltou atrás em vez de mostrar o certificado');
ok(await p3.locator(`.extra-nova a[href="#/licao/${EXTRAS[0]}"]`).count() === 1, 'aluno antigo: a missão nova não foi anunciada');
ok(await p3.locator('.lista-mundos .mundo.aqui').count() === 0, 'aluno antigo: o mapa puxou o mergulho de volta para um mundo antigo');
const desafio03 = MUNDOS.find(m => m.licoes.includes(EXTRAS[0])).desafio;
ok(await p3.locator(`a[href="#/licao/${desafio03}"]`).count() === 1, 'aluno antigo: o desafio já feito ficou trancado');
await p3.goto(`${BASE}?lang=pt#/certificado`); await p3.waitForTimeout(400);
ok(await p3.locator('.certificado').count() === 1, 'aluno antigo: a tela do certificado recusou');

// inglês
await p.goto(`${BASE}?lang=en#/`); await p.waitForSelector('.cartao-jornada');
ok(/World 01/.test(await p.locator('.lista-mundos').textContent()), 'a versão em inglês não traduziu o mapa');

ok(envios.length === 0, 'métricas foram enviadas em localhost');
ok(erros.length === 0, 'erros no console:\n    ' + erros.join('\n    '));
await b.close();
console.log(`\n${oks} conferências ok, ${falhas} falharam`);
process.exit(falhas ? 1 : 0);
