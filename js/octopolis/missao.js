// Octópolis: a oficina de uma missão. A planta (caso e explicação com exemplos que rodam) e as etapas, livres em
// qualquer ordem: escrever o programa, o invariante ou o contraexemplo, decidir e calcular.
import { L, tx, getLang } from '../jogo/i18n.js';
import { h, s, limpar, anunciar, retrato, nomeQuem, octoVivo, reagir } from '../jogo/ui.js';
import * as E from '../jogo/estado.js';
import { ordemNaTela } from '../jogo/ordem.js';
import { conferirNumero } from '../jogo/logica.js';
import { som } from '../jogo/audio.js';
import { predio, situacao, AGUAS } from './cidade.js';
import { editor, codigoLido, colorir, rola } from './editor.js';
import { tocador } from './rastro.js';
import { provar, rastrear, explicarLaco, custoPedido } from './provas.js';
import { paraPython } from './python.js';

const lerJSON = async (nome, v) => { const r = await fetch(new URL(`../../conteudo/avancado/${nome}.json${v ? `?v=${v}` : ''}`, import.meta.url)); if (!r.ok) throw new Error(nome); return r.json(); };
const cache = new Map(), pega = m => { if (!cache.has(m.id)) cache.set(m.id, lerJSON(m.id, m.v).catch(e => { cache.delete(m.id); throw e; })); return cache.get(m.id); };
const num = n => n.toLocaleString(L('pt-BR', 'en-US'));

// **negrito** e `código` (com cores); nada de HTML vindo do conteúdo
export function rico(o, tag = 'p', attrs = {}) {
  const el = h(tag, attrs);
  const poe = (pai, t) => t.split(/(`[^`]+`)/).forEach(p => { if (/^`[^`]+`$/.test(p)) pai.append(h('code', {}, colorir(p.slice(1, -1)))); else if (p) pai.append(p); });
  String(tx(o)).replace(/O\([^()]*\)/g, x => x.replaceAll(' ', '\u00a0')).split(/(\*\*(?:[^*]|\*(?!\*))+\*\*)/).forEach(p => { if (/^\*\*.+\*\*$/s.test(p)) { const b = h('strong'); poe(b, p.slice(2, -2)); el.append(b); } else if (p) poe(el, p); });
  return el;
}
const dizer = (quem, tipo, titulo, ...corpo) => h('div', { class: `veredito v-${tipo}` }, retrato(quem), h('div', {}, h('p', { class: 'visualmente-oculto' }, nomeQuem(quem)), h('p', { class: 'v-titulo' }, titulo), ...corpo));

// ---------- a missão ainda fechada: o que falta para abrir ----------
function fechada(m, I, raiz, X) {
  const mundo = X.mundo(m.mundo), prox = X.proximaDo(m.mundo), agua = aguaDe(m, I);
  limpar(raiz).append(h('div', { class: 'oficina fechada', style: `--agua:${agua}` }, h('div', { class: 'envelope fechada-duas' },
    h('div', {}, h('a', { class: 'voltar', href: '#/octopolis' }, '← ', L('Octópolis', 'Octopolis')),
      h('p', { class: 'kicker' }, L('Construção fechada', 'Building closed')), h('h1', { tabindex: '-1' }, tx(m.titulo)), rico(m.resumo, 'p', { class: 'lead' }),
      h('p', {}, L(`Esta construção usa o que se aprende no Mundo ${m.mundo}, ${tx(mundo.titulo)}. Ela abre quando você concluir esse mundo.`, `This building uses what you learn in World ${m.mundo}, ${tx(mundo.titulo)}. It opens when you complete that world.`)),
      h('p', { class: 'acoes' }, prox && X.liberada(prox) ? h('a', { class: 'btn primario', href: `#/licao/${prox}` }, L(`Continuar no Mundo ${m.mundo}`, `Continue in World ${m.mundo}`)) : h('a', { class: 'btn primario', href: '#/' }, L('Continuar a jornada', 'Continue the journey')), h('a', { class: 'btn alt', href: '#/diagnostico' }, L('Já sei: fazer o diagnóstico', 'I know this: placement test')))),
    h('div', { class: 'fechada-arte' }, predio(m.predio, 'fechada', agua, '', .3)))));
  return null;
}
const aguaDe = (m, I) => AGUAS[I.bairros.findIndex(b => b.missoes.includes(m.id))];

// ---------- a tela ----------
export async function abrirMissao(m, I, raiz, X) {
  if (!situacao(m, X).aberta) return fechada(m, I, raiz, X);
  const M = await pega(m); let fimParte = null;
  const nova = !E.avancado(m.id).vista; E.visitarAvancado(m.id);
  const ids = M.etapas.map(e => e.id), feita = id => !!E.avancado(m.id).etapas[id]?.ok;
  const n = I.missoes.indexOf(m) + 1, pedra = rola(h('ol', { class: 'pedras' })), palco = h('div', { class: 'of-palco' });
  let atual = nova ? 0 : Math.max(0, situacao(m, X).prox + 1); if (!nova && ids.every(feita)) atual = 0;
  function pedras() {
    pedra.replaceChildren(...[null, ...M.etapas].map((e, i) => h('li', {}, h('button', { type: 'button', class: `pedra ${e && feita(e.id) ? 'feita' : ''}`, 'aria-current': i === atual ? 'step' : null, onclick: () => ir(i) },
      h('span', { class: 'pedra-n', 'aria-hidden': 'true' }, e ? (feita(e.id) ? '✓' : String(i)) : s('svg', { viewBox: '0 0 24 24' }, s('path', { d: 'M4 5h7v14H4zM13 5h7v14h-7zM6 9h3M6 12h3M15 9h3M15 12h3', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8 }))),
      h('span', { class: 'pedra-t' }, e ? tx(e.titulo) : L('A planta', 'The plan')), e && feita(e.id) ? h('span', { class: 'visualmente-oculto' }, L(' (pronta)', ' (done)')) : null))));
    const el = pedra.children[atual]; if (el && pedra.scrollWidth > pedra.clientWidth) pedra.scrollLeft = el.offsetLeft - 40;
  }
  function ir(i, foco = true) {
    fimParte?.(); fimParte = null; atual = i; pedras();
    const parte = i ? etapa(M.etapas[i - 1], i) : planta(); limpar(palco).append(parte.el); fimParte = parte.fim || null; parte.pronto?.();
    if (foco) { scrollTo(0, 0); palco.querySelector('h2')?.focus({ preventScroll: true }); }
  }
  const venceu = (id, dicas) => {
    const r = E.vencerEtapa(m.id, id, dicas, ids); if (r.nova) E.ganharXP(15); som(r.pronta ? 'fim' : 'ok'); pedras(); X.aoSalvar?.();
    return r;
  };

  // ---------- a planta: caso, explicação e exemplos ----------
  function planta() {
    const el = h('article', { class: 'planta' },
      h('div', { class: 'planta-caso' }, h('div', { class: 'planta-txt' }, h('h2', { tabindex: '-1' }, L('O caso', 'The case')), M.caso.map(p => rico(p))),
        h('div', { class: 'planta-arte', 'aria-hidden': 'true' }, predio(M.predio, situacao(m, X).estado === 'pronta' ? 'pronta' : 'aberta', aguaDe(m, I)))));
    const paradas = [];
    for (const b of M.guia) {
      if (b.b === 'titulo') el.append(rico(b.texto, 'h3'));
      else if (b.b === 'texto') el.append(rico(b.texto));
      else if (b.b === 'nota') el.append(h('aside', { class: 'nota' }, retrato('mora'), rico(b.texto)));
      else if (b.b === 'tabela') el.append(h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': tx(b.legenda) }, h('table', { class: 'tab-dados' }, rico(b.legenda, 'caption'), h('thead', {}, h('tr', {}, b.colunas.map(c => rico(c, 'th', { scope: 'col' })))), h('tbody', {}, b.linhas.map(l => h('tr', {}, l.map((c, i) => rico(c, i ? 'td' : 'th', i ? {} : { scope: 'row' }))))))));
      else if (b.b === 'codigo') el.append(codigoLido(tx(b.codigo)).el, b.legenda ? rico(b.legenda, 'p', { class: 'small' }) : '');
      else if (b.b === 'exemplo') { const x = exemplo(b); paradas.push(x.fim); el.append(x.el); }
    }
    el.append(h('p', { class: 'acoes' }, h('button', { class: 'btn primario', type: 'button', onclick: () => ir(1) }, L('Ir para a primeira etapa', 'Go to the first stage')), ajudaLingua()));
    if (ids.every(feita)) el.append(fimMissao());
    return { el, fim: () => paradas.forEach(f => f()) };
  }
  // programa pronto, que a pessoa pode mudar e acompanhar
  function exemplo(b) {
    const lang = getLang(), saida = h('div', { class: 'ex-rastro' }), chamada = h('input', { class: 'campo-ch', value: tx(b.chamada), spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off', 'aria-label': L('Chamada do exemplo', 'Example call'), onkeydown: e => { if (e.key === 'Enter') rodar(); } });
    const ed = editor({ valor: tx(b.codigo), rotulo: L('Programa de exemplo (pode mudar)', 'Example program (you can change it)'), linhas: 1, aoConferir: () => rodar() }); let tk = null;
    function rodar(primeira) {
      tk?.parar(); const r = rastrear(ed.valor(), chamada.value, lang);
      tk = r.passos.length ? tocador(r, { codigo: ed.valor(), des: b.desenho && { tipo: b.desenho.tipo, de: tx(b.desenho.de), marca: b.desenho.marca && tx(b.desenho.marca) }, aoLinha: l => ed.marcar(l) }) : null;
      saida.replaceChildren(tk ? tk.el : '', resultado(r)); if (!primeira) anunciar(r.falha ? tx(r.falha) : L(`Devolveu ${r.veio}`, `Returned ${r.veio}`));
      if (r.falha && !tk) ed.marcar(r.falha.linha, 'erro');
    }
    rodar(true);
    return { el: h('section', { class: 'exemplo', 'aria-label': L('Exemplo que roda', 'Runnable example') }, rico(b.legenda, 'p', { class: 'ex-leg' }), h('div', { class: 'ex-duas' }, h('div', {}, ed.el, h('div', { class: 'linha-ch' }, chamada, h('button', { type: 'button', class: 'btn alt mini', onclick: () => rodar() }, L('Rodar', 'Run')))), saida)), fim: () => tk?.parar() };
  }
  const resultado = r => r.falha ? h('p', { class: 'r-fim erro' }, r.falha.linha ? h('b', {}, L(`Linha ${r.falha.linha}. `, `Line ${r.falha.linha}. `)) : null, rico(r.falha.tipo === 'laco' ? explicarLaco(r.falha) : r.falha, 'span')) : h('p', { class: 'r-fim' }, L('Devolveu ', 'Returned '), h('code', {}, colorir(r.veio)), r.ops === 1 ? L(' em 1 operação.', ' in 1 operation.') : L(` em ${num(r.ops)} operações.`, ` in ${num(r.ops)} operations.`), r.saida.length ? h('span', { class: 'r-saida' }, L('Mostrou: ', 'Showed: '), r.saida.join(' · ')) : null);

  // ---------- uma etapa ----------
  function etapa(e, i) {
    const cab = [h('p', { class: 'kicker' }, L(`Etapa ${i} de ${ids.length}`, `Stage ${i} of ${ids.length}`), ' · ', { programa: L('escreva o programa', 'write the program'), invariante: L('prove que está certo', 'prove it right'), contraexemplo: L('ache a entrada que quebra', 'find the input that breaks it'), decisao: L('decida', 'decide'), conta: L('faça a conta', 'work it out') }[e.tipo]), h('h2', { tabindex: '-1' }, tx(e.titulo)), rico(e.pede, 'div', { class: 'pede' }), e.grande ? h('p', { class: 'medem' }, h('b', {}, L('O custo também conta:', 'The cost counts too:')), ' ', rico({ pt: custoPedido(e).pt.replace('T', 't'), en: custoPedido(e).en }, 'span'), e.grande.onde ? [' (', rico(e.grande.onde, 'span'), ')'] : null, '.') : null];
    return e.tipo === 'decisao' || e.tipo === 'conta' ? pergunta(e, i, cab) : codigo(e, i, cab);
  }
  function seguir(i, r) {
    const prox = M.etapas.findIndex((x, k) => k >= i && !feita(x.id)), falta = prox < 0 ? M.etapas.findIndex(x => !feita(x.id)) : prox;
    if (falta < 0) return r ? fimMissao(r) : null;
    return h('p', { class: 'acoes' }, h('button', { class: 'btn primario', type: 'button', onclick: () => ir(falta + 1) }, L(`Etapa ${falta + 1}: `, `Stage ${falta + 1}: `), tx(M.etapas[falta].titulo)));
  }
  function fimMissao(r) {
    const k = I.missoes.indexOf(m), outra = [...I.missoes.slice(k + 1), ...I.missoes.slice(0, k)].find(x => { const q = situacao(x, X); return q.aberta && q.estado !== 'pronta'; }), total = I.missoes.filter(x => situacao(x, X).estado === 'pronta').length;
    return h('section', { class: `fim-obra ${r?.pronta ? 'agora' : ''}`, 'aria-label': L('Construção pronta', 'Building finished') }, h('div', { class: 'fim-arte', 'aria-hidden': 'true' }, predio(M.predio, 'pronta', aguaDe(m, I))),
      h('div', {}, h('h3', {}, L('Construção acesa', 'Building lit')), h('p', {}, L(`${total} de ${I.missoes.length} em Octópolis. `, `${total} of ${I.missoes.length} in Octopolis. `)),
        h('h4', {}, L('Onde esta ideia para de servir', 'Where this idea stops working')), rico(M.limites), h('h4', {}, L('No trabalho', 'At work')), rico(M.trabalho),
        M.pontes.length ? h('p', {}, h('b', {}, L('Para ligar: ', 'Connect it: ')), M.pontes.map((p, j) => [j ? ' · ' : '', h('a', { href: p.url }, tx(p.texto))])) : null,
        M.fontes.length ? h('p', { class: 'small' }, L('Fonte: ', 'Source: '), M.fontes.map((p, j) => [j ? ' · ' : '', h('a', { href: p.url, rel: 'noopener' }, p.texto)])) : null,
        h('p', { class: 'acoes' }, outra ? h('a', { class: 'btn primario', href: `#/octopolis/${outra.id}` }, L('Próxima construção: ', 'Next building: '), tx(outra.titulo)) : null, h('a', { class: 'btn alt', href: '#/octopolis' }, L('Ver a cidade', 'See the city')))));
  }
  // dicas em degraus; a solução só aparece depois da última
  function escada(e, estado, aoSolucao) {
    const lista = h('ol', { class: 'dicas' }), bot = h('button', { type: 'button', class: 'btn alt mini', onclick: () => {
      if (estado.dicas < e.dicas.length) { const d = rico(e.dicas[estado.dicas], 'li', { tabindex: '-1' }); lista.append(d); estado.dicas++; d.focus({ preventScroll: true }); anunciar(d.textContent); }
      else if (aoSolucao) { aoSolucao(); bot.hidden = true; }
      rot();
    } });
    const rot = () => { bot.textContent = estado.dicas < e.dicas.length ? (estado.dicas ? L(`Mais uma dica (${estado.dicas + 1} de ${e.dicas.length})`, `One more hint (${estado.dicas + 1} of ${e.dicas.length})`) : L('Quero uma dica', 'Give me a hint')) : L('Ver uma solução', 'See a solution'); if (estado.dicas >= e.dicas.length && !aoSolucao) bot.hidden = true; };
    bot.classList.add('b-dica'); rot(); return { lista, bot };
  }

  function pergunta(e, i, cab) {
    const est = { dicas: 0 }, dica = escada(e, est), area = h('div', { class: 'provas', 'aria-live': 'polite' }), octo = octoVivo('of-octo');
    const passou = (fb) => { const r = venceu(e.id, est.dicas); reagir(octo, 'feliz'); area.replaceChildren(dizer(M.quem, 'ok', L('Isso!', 'That\'s it!'), fb ? rico(fb) : null, rico(e.explica)), seguir(i, r)); };
    const errou = fb => { som('nao'); reagir(octo, 'pensa'); area.replaceChildren(dizer(M.quem, 'nao', L('Ainda não', 'Not yet'), rico(fb))); };
    let campo;
    if (e.tipo === 'decisao') campo = h('div', { class: 'opcoes of-op', role: 'group', 'aria-label': tx(e.titulo) }, ordemNaTela(e.opcoes).map((k, pos) => { const o = e.opcoes[k], b = h('button', { type: 'button', class: 'opcao', 'data-op': k, onclick: () => { b.classList.remove('certa', 'errada'); void b.offsetWidth; b.classList.add(o.ok ? 'certa' : 'errada'); if (o.ok) passou(o.fb); else errou(o.fb); } }, h('span', { class: 'opcao-letra', 'aria-hidden': 'true' }, 'ABCD'[pos]), rico(o.texto, 'span')); return b; }));
    else {
      const inp = h('input', { class: 'campo-num', inputmode: 'decimal', autocomplete: 'off', id: 'of-num', onkeydown: x => { if (x.key === 'Enter') ver(); } });
      const ver = () => { const c = conferirNumero(inp.value, e); inp.setAttribute('aria-invalid', String(!c.ok)); if (c.ok) passou(); else errou(c.motivo === 'invalido' ? { pt: 'Escreva um número, como 12 ou 1.000.', en: 'Type a number, such as 12 or 1,000.' } : c.erro ? c.erro.fb : { pt: 'Não é esse valor. Refaça a conta por partes, ou abra uma dica.', en: 'That is not the value. Redo the sum in parts, or open a hint.' }); };
      campo = h('div', { class: 'of-conta' }, h('label', { for: 'of-num' }, L('Sua resposta', 'Your answer')), h('div', { class: 'linha-ch' }, inp, h('button', { type: 'button', class: 'btn primario', onclick: ver }, L('Conferir', 'Check'))));
    }
    if (feita(e.id)) area.append(dizer(M.quem, 'ok', L('Você já resolveu esta', 'You already solved this one'), rico(e.explica)), seguir(i) || '');
    else area.append(h('p', { class: 'espera' }, retrato(M.quem), h('span', {}, e.tipo === 'conta' ? L('Faça a conta no papel antes de digitar. Um palpite quase certo também ensina: cada engano comum tem a sua explicação.', 'Work it out on paper before typing. A near miss teaches too: each common slip has its own explanation.') : L('Pense no que acontece com muitos dados antes de escolher. Pode tentar de novo quantas vezes quiser.', 'Think about what happens with a lot of data before choosing. You can try again as often as you like.'))));
    return { el: h('article', { class: 'etapa etapa-cod etapa-solo' }, h('div', { class: 'et-esq' }, h('div', { class: 'et-pede' }, cab), e.codigo ? codigoLido(tx(e.codigo)).el : null, campo, h('div', { class: 'et-botoes' }, dica.bot), dica.lista), h('div', { class: 'et-dir' }, area), h('div', { class: 'of-canto', 'aria-hidden': 'true' }, octo)) };
  }

  // ---------- etapas de escrever ----------
  function codigo(e, i, cab) {
    const lang = getLang(), chave = `${e.id}:${lang}`, prog = e.tipo === 'programa', inv = e.tipo === 'invariante', est = { dicas: 0 };
    const base = prog ? tx(e.base) : inv ? '' : tx(e.base) || '', salvo = E.rascunho(chave); let tk = null, tGuarda = 0;
    const des = e.desenho && { tipo: e.desenho.tipo, de: tx(e.desenho.de), marca: e.desenho.marca && tx(e.desenho.marca) };
    const provas = h('div', { class: 'provas', 'aria-live': 'polite' }), rastro = h('div', { class: 'rastro' }), aviso = h('span', { class: 'ed-aviso', id: 'ed-aj' }, prog ? L('Tab recua. Para sair do editor pelo teclado, aperte Esc e depois Tab. Ctrl + Enter confere.', 'Tab indents. To leave the editor with the keyboard, press Esc and then Tab. Ctrl + Enter checks.') : L('Ctrl + Enter confere.', 'Ctrl + Enter checks.'));
    const ed = editor({ valor: salvo ?? base, simples: !prog, linhas: prog ? 9 : inv ? 2 : e.quantas > 1 ? 4 : 2, descrito: 'ed-aj', rotulo: prog ? L('Seu programa', 'Your program') : inv ? L('Sua condição', 'Your condition') : L('Sua entrada', 'Your input'), aoConferir: () => conferir(),
      aoMudar: v => { clearTimeout(tGuarda); tGuarda = setTimeout(() => E.rascunho(chave, v === base ? null : v), 300); } });
    const guardar = () => { clearTimeout(tGuarda); E.rascunho(chave, ed.valor() === base ? null : ed.valor()); };
    // o programa que aparece pronto ao lado (invariante e contraexemplo)
    const molde = inv ? codigoLido(tx(e.codigo)) : null, alvos = e.tipo === 'contraexemplo' ? e.programas : null; let escolhido = 0;
    const chamada = prog || inv ? h('input', { class: 'campo-ch', id: 'of-ch', value: prog ? tx(e.exemplo) : tx(e.exemplo) || `${tx(e.chama)}(${tx(e.casos[0].args)})`, spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off', onkeydown: x => { if (x.key === 'Enter') rodar(); } }) : null;

    function mostrar(r, cod, titulo, marcar, noFim) {
      tk?.parar(); tk = r.passos.length ? tocador(r, { codigo: cod, des, aoLinha: marcar }) : null;
      rastro.replaceChildren(h('h3', {}, L('Passo a passo', 'Step by step')), titulo ? h('p', { class: 'r-tit' }, h('code', {}, colorir(titulo))) : '', resultado(r), tk ? tk.el : '');
      if (noFim) tk?.fim(); if (r.falha && !tk && r.falha.linha) marcar?.(r.falha.linha, 'erro');
    }
    const comCondicao = () => { const t = ed.valor().replace(/#.*/g, '').trim().replace(/\n/g, ' '); return tx(e.codigo).replaceAll('___', t ? `(${t})` : L('verdadeiro', 'true')); };
    function rodar() {
      guardar(); provas.querySelector('.espera')?.remove();
      if (prog) { const r = rastrear(ed.valor(), chamada.value, lang); mostrar(r, ed.valor(), null, (l, t) => ed.marcar(l, t)); anunciar(r.falha ? tx(r.falha) : L(`Devolveu ${r.veio}`, `Returned ${r.veio}`)); }
      else if (inv) { const c = comCondicao(), r = rastrear(c, chamada.value, lang); mostrar(r, c, null, l => molde.marcar(l)); }
      else { const l = ed.valor().split('\n').map(x => x.trim()).filter(Boolean)[0] || '', c = tx(alvos[escolhido].codigo), nome = tx(e.chama), r = rastrear(c, l.startsWith(nome + '(') ? l : `${nome}(${l})`, lang); mostrar(r, c, `${nome}(${l})`, x => lidos[escolhido].marcar(x)); }
      if (matchMedia('(max-width: 999px)').matches) rastro.scrollIntoView({ block: 'nearest', behavior: document.documentElement.classList.contains('sem-movimento') ? 'auto' : 'smooth' });
    }
    const octo = octoVivo('of-octo');
    let vez = 0;
    function conferir() {
      guardar(); ed.marcar(0); const eu = ++vez; bConf.disabled = true; provas.classList.add('rodando');
      setTimeout(() => { // deixa o botão responder antes das provas
        if (eu !== vez || !provas.isConnected) return;
        const r = provar(e, ed.valor(), lang); bConf.disabled = false; provas.classList.remove('rodando');
        const fim = r.ok ? venceu(e.id, est.dicas) : null; if (!r.ok) som('nao'); reagir(octo, r.ok ? (fim.pronta ? 'festa' : 'feliz') : 'pensa');
        provas.replaceChildren(...veredito(e, r, i, fim).filter(Boolean));
        const cs = r.caso;
        if (!r.ok && r.falha?.linha && r.fase !== 'grande') ed.marcar(prog ? r.falha.linha : 0, 'erro');
        if (!r.ok && cs) {
          if (prog && cs.args) { const x = rastrear(ed.valor(), tx(e.prova || e.chama), lang, { motor: e.motor && tx(e.motor), args: cs.args }); mostrar(x, ed.valor(), cs.chamada, (l, t) => ed.marcar(l, t), !!x.falha); if (r.falha?.linha) ed.marcar(r.falha.linha, 'erro'); }
          else if (inv) { const c = comCondicao(); mostrar(rastrear(c, tx(e.chama), lang, { args: cs.args }), c, cs.chamada, l => molde.marcar(l), true); }
        }
        if (alvos && cs) { const q = r.ok ? 0 : Math.max(0, alvos.findIndex(p => p.nome.pt === r.solto?.pt)); escolher(q); mostrar(rastrear(tx(alvos[q].codigo), tx(e.chama), lang, { args: cs.args }), tx(alvos[q].codigo), cs.chamada, x => lidos[q].marcar(x)); }
        if (provas.getBoundingClientRect().top > innerHeight - 160 || provas.getBoundingClientRect().top < 60) provas.scrollIntoView({ block: 'start', behavior: document.documentElement.classList.contains('sem-movimento') ? 'auto' : 'smooth' });
      }, 30);
    }
    const bConf = h('button', { type: 'button', class: 'btn primario', onclick: conferir }, L('Conferir', 'Check'));
    const voltar = h('button', { type: 'button', class: 'btn-txt', onclick: () => ed.por(base) }, L('Recomeçar', 'Start over'));
    const lidos = alvos ? alvos.map(p => codigoLido(tx(p.codigo), tx(p.nome))) : null, caixa = alvos ? h('div', {}) : null, abas = alvos && alvos.length > 1 ? h('div', { class: 'abas', role: 'group', 'aria-label': L('Programas para derrubar', 'Programs to bring down') }, alvos.map((p, k) => h('button', { type: 'button', class: 'aba', onclick: () => escolher(k) }, tx(p.nome)))) : null;
    function escolher(k) { escolhido = k; caixa.replaceChildren(lidos[k].el); if (abas) [...abas.children].forEach((b, j) => b.setAttribute('aria-pressed', String(j === k))); }
    if (alvos) escolher(0);
    const sol = h('div', { class: 'solucao' });
    const abrirSol = () => { const t = tx(e.solucao), lido = codigoLido(t, L('Uma solução', 'A solution'), prog); sol.replaceChildren(h('h3', { tabindex: '-1' }, L('Uma solução', 'A solution')), h('p', {}, L('Leia, feche e escreva a sua. Se preferir, traga para o editor e rode passo a passo.', 'Read it, put it away and write your own. If you prefer, bring it into the editor and run it step by step.')), lido.el, h('button', { type: 'button', class: 'btn alt mini', onclick: () => ed.por(t) }, L('Trazer para o editor', 'Bring into the editor'))); sol.querySelector('h3').focus(); };
    if (feita(e.id)) provas.append(dizer(M.quem, 'ok', L('Você já venceu esta etapa', 'You have already passed this stage'), rico(e.explica)), seguir(i) || ''); else provas.append(h('p', { class: 'espera' }, retrato(M.quem), h('span', {}, prog ? L('Rode com a sua entrada para ver cada passo. Quando achar que está certo, confira: o programa enfrenta casos de borda, entradas sorteadas e, em algumas etapas, listas grandes.', 'Run it with your own input to see every step. When you think it is right, check it: the program faces edge cases, random inputs and, in some stages, large lists.') : inv ? L('A condição entra no lugar de ___ e é testada em toda volta do laço.', 'The condition goes in place of ___ and is tested on every pass of the loop.') : L('Sua entrada roda no programa com defeito e no programa certo. Se as respostas forem diferentes, você achou o defeito.', 'Your input runs on the faulty program and on the correct one. If the answers differ, you found the flaw.'))));
    const dica = escada(e, est, abrirSol);
    const esq = h('div', { class: 'et-esq' }, h('div', { class: 'et-pede' }, cab),
      molde ? molde.el : null, abas, caixa, e.forma ? rico(e.forma, 'p', { class: 'small' }) : null,
      ed.el, h('div', { class: 'ed-nota' }, h('p', { class: 'small' }, aviso), ajudaLingua()),
      h('div', { class: 'et-botoes' }, bConf, h('button', { type: 'button', class: 'btn alt', onclick: rodar }, prog ? L('Rodar passo a passo', 'Run step by step') : L('Ver passo a passo', 'See step by step')), dica.bot, voltar), dica.lista, sol,
      chamada ? h('div', { class: 'linha-ch com-rot' }, h('label', { for: 'of-ch' }, L('Rodar com', 'Run with')), chamada) : null);
    const dir = h('div', { class: 'et-dir' }, provas, rastro);
    return { el: h('article', { class: 'etapa etapa-cod' }, esq, dir, h('div', { class: 'of-canto', 'aria-hidden': 'true' }, octo)), fim: () => { tk?.parar(); guardar(); } };
  }

  const itens = l => l?.length ? h('ul', { class: 'casos' }, l.map(x => h('li', { class: x.ok ? 'ok' : x.ok === false ? 'nao' : 'nd' }, h('i', { 'aria-hidden': 'true' }, x.ok ? '✓' : x.ok === false ? '✕' : '·'), h('span', {}, rico(x.nome, 'span'), h('span', { class: 'visualmente-oculto' }, x.ok ? L(': passou', ': passed') : x.ok === false ? L(': não passou', ': did not pass') : L(': não chegou a rodar', ': did not get to run')), x.nota ? rico(x.nota, 'span', { class: 'caso-nota' }) : null)))) : null;
  // quanto trabalho, em três tamanhos: a barra cheia é o limite
  function custo(med) {
    if (!med) return null;
    return h('div', { class: 'custo' }, h('p', {}, h('b', {}, L('Trabalho medido', 'Work measured')), ' ', med.ritmo ? L(`Quando a entrada dobra, o trabalho fica ${num(med.ritmo.dobra)} vezes maior: ${med.ritmo.pt}.`, `When the input doubles, the work becomes ${num(med.ritmo.dobra)} times larger: ${med.ritmo.en}.`) : ''),
      h('ul', {}, med.pontos.map(p => { const f = p.ops / p.lim; return h('li', { class: p.parou || f > 1 ? 'passou' : '' }, h('span', { class: 'custo-n' }, `${med.eixo ? tx(med.eixo) : 'n'} = ${num(p.n)}`), h('span', { class: 'custo-b', 'aria-hidden': 'true' }, h('i', { style: `width:${Math.min(100, Math.max(1.5, f * 100 / (f > 1 ? f : 1)))}%` }), f > 1 ? h('em', { style: `left:${100 / f}%` }) : null), h('span', { class: 'custo-t' }, p.parou ? L(`parado em ${num(p.ops)}`, `stopped at ${num(p.ops)}`) : num(p.ops), L(` de ${num(p.lim)}`, ` of ${num(p.lim)}`))); })));
  }
  function veredito(e, r, i, fim) {
    if (r.ok) {
      let py = null; if (e.tipo === 'programa') { try { const cod = E.rascunho(`${e.id}:${getLang()}`) || tx(e.solucao); py = h('details', { class: 'py' }, h('summary', {}, L('O mesmo em Python', 'The same in Python')), h('pre', { class: 'codigo sem-n', tabindex: '0', role: 'region', 'aria-label': 'Python' }, h('code', {}, paraPython(cod))), h('p', { class: 'small' }, L('Traduzido do seu programa. ', 'Translated from your program. '), h('a', { href: '/coral-py/' }, L('Coral.py ensina a linguagem.', 'Coral.py teaches the language.')))); } catch { py = null; } }
      return [dizer(M.quem, 'ok', fim.pronta ? L('Construção pronta!', 'Building finished!') : e.tipo === 'contraexemplo' ? L('Você achou o defeito', 'You found the flaw') : e.tipo === 'invariante' ? L('Está provado', 'Proved') : L('Passou em todas as provas', 'It passed every test'), rico(e.explica)), itens(r.lista), custo(r.medida), py, seguir(i, fim)];
    }
    const cs = r.caso, f = r.falha, linha = f?.linha ? L(`Linha ${f.linha}: `, `Line ${f.linha}: `) : '', corpo = []; let tit = L('Ainda não', 'Not yet');
    const quadro = cs && 'certo' in cs ? h('dl', { class: 'confronto' }, h('div', {}, h('dt', {}, cs.nome ? tx(cs.nome) : L('Entrada', 'Input')), h('dd', {}, h('code', {}, colorir(cs.chamada)))), r.proprio ? null : [cs.veio != null ? h('div', { class: 'veio' }, h('dt', {}, e.tipo === 'contraexemplo' ? L('O programa com defeito', 'The faulty program') : L('Veio', 'Got')), h('dd', {}, h('code', {}, colorir(cs.veio)))) : null, h('div', { class: 'certo' }, h('dt', {}, e.tipo === 'contraexemplo' ? L('O programa certo', 'The correct program') : L('Esperado', 'Expected')), h('dd', {}, h('code', {}, colorir(cs.certo))))]) : null;
    const p = o => corpo.push(rico(o));
    switch (r.fase) {
      case 'escrita': tit = L('Não consegui ler o programa', 'I couldn\'t read the program'); if (e.tipo !== 'programa') tit = L('Não consegui ler a resposta', 'I couldn\'t read the answer'); p({ pt: linha + f.pt, en: linha + f.en }); break;
      case 'forma': case 'regra': p(r.msg); break;
      case 'falha': tit = f.extra?.casas ? L('Pediu espaço demais', 'It asked for too much room') : f.tipo === 'laco' ? L('Não termina', 'It never ends') : L('Parou no meio', 'It stopped halfway'); if (r.conhecido) p(r.conhecido); p(f.tipo === 'laco' ? explicarLaco(f) : { pt: linha + f.pt, en: linha + f.en }); break;
      case 'resposta': if (r.conhecido) p(r.conhecido); if (r.detalhe) p(r.detalhe); if (!r.conhecido && !r.detalhe) p({ pt: 'Uma das entradas deu resposta errada. Siga o passo a passo dela e procure a primeira linha em que um valor não é o que você esperava.', en: 'One of the inputs gave a wrong answer. Follow it step by step and look for the first line where a value is not what you expected.' }); break;
      case 'mexeu': p({ pt: 'A resposta está certa, mas o programa mudou a lista que recebeu. Quem chamou ainda precisa dela: trabalhe numa cópia, com `copie`.', en: 'The answer is right, but the program changed the list it was given. The caller still needs it: work on a copy, with `copy`.' }); break;
      case 'estado': tit = L('Certo na primeira vez, errado depois', 'Right the first time, wrong later'); p({ pt: 'Este mesmo caso passa quando a função roda sozinha e falha depois de outras chamadas. Alguma coisa criada **fora** da função guarda valores de uma chamada para a outra. Crie-a dentro da função.', en: 'This same case passes when the function runs alone and fails after other calls. Something created **outside** the function keeps values from one call to the next. Create it inside the function.' }); break;
      case 'custo': tit = L('Certo, mas faz trabalho demais', 'Right, but it does too much work'); if (r.conhecido) p(r.conhecido); p({ pt: `Com ${eixo(r).pt} = ${num(r.medida.estourou.n)}, o limite era ${num(r.medida.estourou.lim)} operações, o bastante para ${r.medida.pedido.pt} com folga.`, en: `With ${eixo(r).en} = ${num(r.medida.estourou.n)}, the limit was ${num(r.medida.estourou.lim)} operations, enough for ${r.medida.pedido.en} with room to spare.` }); break;
      case 'memoria': tit = L('Certo, mas guarda demais', 'Right, but it stores too much'); if (r.conhecido) p(r.conhecido); p(r.medida.estourou.limCel ? { pt: `Com n = ${num(r.medida.estourou.n)}, o programa chegou a ocupar ${num(r.medida.estourou.cel)} casas de memória. O limite era ${num(r.medida.estourou.limCel)}.`, en: `With n = ${num(r.medida.estourou.n)}, the program took up to ${num(r.medida.estourou.cel)} memory slots. The limit was ${num(r.medida.estourou.limCel)}.` } : { pt: 'Numa entrada grande, o programa pediu memória demais e foi parado.', en: 'On a large input, the program asked for too much memory and was stopped.' }); break;
      case 'fundo': tit = L('Recursão funda demais', 'Recursion too deep'); if (r.conhecido) p(r.conhecido); p({ pt: 'Numa entrada grande, as chamadas se empilham mais de 900 vezes. Troque a recursão por um laço, ou faça cada chamada resolver metade do problema.', en: 'On a large input, the calls pile up more than 900 deep. Swap the recursion for a loop, or make each call solve half of the problem.' }); break;
      case 'grande': p(f ? { pt: `Nos casos pequenos deu certo. Numa entrada grande, parou na linha ${f.linha}: ${f.pt}`, en: `It worked on the small cases. On a large input, it stopped on line ${f.linha}: ${f.en}` } : { pt: 'Nos casos pequenos deu certo, e numa entrada grande a resposta veio errada. Confira o que muda quando há milhares de itens ou muitos valores iguais.', en: 'It worked on the small cases, and on a large input the answer was wrong. Check what changes with thousands of items or many equal values.' }); break;
      case 'inv-inicio': tit = L('Falha antes da primeira volta', 'It fails before the first pass'); p({ pt: 'O invariante precisa valer também quando nada foi feito ainda. Veja os valores no começo do laço e pense no caso vazio.', en: 'The invariant must also hold when nothing has been done yet. Look at the values at the start of the loop and think of the empty case.' }); break;
      case 'inv-volta': tit = L('Deixa de valer no caminho', 'It stops holding along the way'); p({ pt: `Na passagem ${cs.volta}, a condição deu falso, e o programa está certo. A sua frase diz mais do que se pode garantir ali.`, en: `On check ${cs.volta}, the condition was false, and the program is right. Your sentence claims more than can be guaranteed there.` }); break;
      case 'inv-fraca': tit = L('Verdade, mas diz pouco', 'True, but it says too little'); p({ pt: `A condição vale sempre e não prova o programa: ela deixa passar ${r.escapou.pt}. O que precisa ser verdade para a resposta final estar certa?`, en: `The condition always holds and doesn't prove the program: it lets through ${r.escapou.en}. What must be true for the final answer to be right?` }); break;
      case 'sobrou': p(alvoUnico(e) ? { pt: 'Com essa entrada, os dois programas respondem igual. O defeito existe e não apareceu aqui.', en: 'With this input, both programs give the same answer. The flaw exists and did not show up here.' } : { pt: `Ainda de pé: ${r.solto.pt}. Que tipo de entrada ela não testou?`, en: `Still standing: ${r.solto.en}. What kind of input did they not test?` }); break;
      default: p({ pt: 'Algo não saiu como esperado.', en: 'Something didn\'t go as expected.' });
    }
    if (cs && !quadro) corpo.push(h('p', {}, h('code', {}, colorir(cs.chamada))));
    if (r.fase === 'falha' && f.extra?.locais) corpo.push(h('p', { class: 'small' }, Object.entries(f.extra.locais).map(([k, v]) => `${k} = ${v}`).join(' · ')));
    return [dizer(M.quem, 'nao', tit, ...corpo), quadro, itens(r.lista), custo(r.medida)];
  }
  const eixo = r => r.medida.eixo || { pt: 'n', en: 'n' };
  const alvoUnico = e => e.programas.length === 1;

  const topo = h('header', { class: 'of-topo' }, h('div', { class: 'of-envelope of-linha' },
    h('a', { class: 'botao-icone of-x', href: '#/octopolis', 'aria-label': L('Voltar para Octópolis (o progresso fica salvo)', 'Back to Octopolis (progress is saved)') }, '✕'),
    h('h1', { class: 'of-titulo', tabindex: '-1' }, h('span', {}, L(`Missão ${n}`, `Mission ${n}`)), ' ', tx(M.titulo)), h('nav', { 'aria-label': L('Etapas da missão', 'Mission stages') }, pedra)));
  document.body.classList.add('em-foco', 'na-oficina');
  limpar(raiz).append(h('div', { class: 'oficina', style: `--agua:${aguaDe(m, I)}` }, topo, h('div', { class: 'of-envelope' }, palco)));
  ir(atual, false);
  return () => { fimParte?.(); document.body.classList.remove('em-foco', 'na-oficina'); };
}

// ---------- a língua do arquivo ----------
const LINGUA = [
  [['x ← 5', 'x ← 5'], ['guarda 5 em x (também serve `<-` ou `=`)', 'stores 5 in x (`<-` or `=` also work)']],
  [['se x > 3: … senão se … senão: …', 'if x > 3: … else if … else: …'], ['escolhe um caminho; o bloco de dentro fica recuado', 'picks a path; the inner block is indented']],
  [['enquanto i < n:', 'while i < n:'], ['repete enquanto a condição valer', 'repeats while the condition holds']],
  [['para i de 0 até n - 1:', 'for i from 0 to n - 1:'], ['conta de 0 até n - 1, **incluindo** o fim; `passo -1` conta para trás', 'counts from 0 to n - 1, end **included**; `step -1` counts down']],
  [['para cada x em v:', 'for each x in v:'], ['percorre lista, texto, conjunto, fila ou as chaves de um mapa', 'walks a list, text, set, queue or the keys of a map']],
  [['repita n vezes:', 'repeat n times:'], ['repete sem contador', 'repeats with no counter']],
  [['pare   continue   devolva x', 'break   continue   return x'], ['sai do laço, pula para a próxima volta, termina a função', 'leaves the loop, skips to the next pass, ends the function']],
  [['= ≠ < ≤ > ≥   e   ou   não   em', '= ≠ < ≤ > ≥   and   or   not   in'], ['comparações e perguntas', 'comparisons and questions']],
  [['+ - × /   div   mod', '+ - × /   div   mod'], ['`7 div 2` é 3 e `7 mod 2` é 1', '`7 div 2` is 3 and `7 mod 2` is 1']],
  [['v[0]   tamanho(v)', 'v[0]   size(v)'], ['a primeira posição é 0; a última é `tamanho(v) - 1`', 'the first position is 0; the last is `size(v) - 1`']],
  [['acrescente(v, x)   retire(v)', 'append(v, x)   pop(v)'], ['põe no fim, tira do fim', 'adds at the end, takes from the end']],
  [['insira(v, i, x)   retire_frente(v)', 'insert(v, i, x)   pop_front(v)'], ['numa lista, empurram todo mundo; `retire_frente` numa fila custa 1', 'on a list, they push everyone along; `pop_front` on a queue costs 1']],
  [['troque(v, i, j)   copie(v)   pedaço(v, i, j)', 'swap(v, i, j)   copy(v)   slice(v, i, j)'], ['`pedaço` inclui as duas pontas', '`slice` includes both ends']],
  [['lista(n, 0)   tabela(l, c, 0)', 'list(n, 0)   table(r, c, 0)'], ['n casas com 0; l linhas de c colunas', 'n slots holding 0; r rows of c columns']],
  [['mapa()   conjunto()   fila()   heap()', 'map()   set()   queue()   heap()'], ['`m[chave] ← valor`, `x em m`, `remova(m, chave)`, `ponha(h, prioridade, item)`, `tire_menor(h)`', '`m[key] ← value`, `x in m`, `remove(m, key)`, `push(h, priority, item)`, `pop_min(h)`']],
  [['f[0]   h[0]', 'f[0]   h[0]'], ['olham a frente da fila e o par `[prioridade, item]` do menor do heap, sem tirar', 'look at the front of the queue and at the heap\'s smallest `[priority, item]` pair, without taking them out']],
  [['mínimo máximo soma abs piso teto', 'min max sum abs floor ceil'], ['e também `ordenada(v)` e `invertida(v)`, que devolvem uma lista nova', 'and also `sorted(v)` and `reversed(v)`, which return a new list']],
];
function ajudaLingua() {
  return h('button', { type: 'button', class: 'btn-txt', onclick: () => {
    const volta = document.activeElement, fechar = () => { d.close(); d.remove(); volta?.focus?.(); };
    const d = h('dialog', { class: 'ajustes lingua', 'aria-labelledby': 'lg-t' }, h('div', { class: 'aj-cab' }, h('h2', { id: 'lg-t' }, L('A língua do arquivo', 'The archive\'s language')), h('button', { class: 'botao-icone', type: 'button', 'aria-label': L('Fechar', 'Close'), onclick: fechar }, '✕')),
      h('p', {}, L('É o pseudocódigo do curso, agora executável. Vale escrever com ou sem acento, em português ou inglês. O que vem depois de # é comentário.', 'It is the course\'s pseudocode, now runnable. You can write it in Portuguese or English. Anything after # is a comment.')),
      h('dl', {}, LINGUA.map(([c, t]) => h('div', {}, h('dt', {}, h('code', {}, colorir(L(...c)))), rico({ pt: t[0], en: t[1] }, 'dd')))));
    d.addEventListener('cancel', e => { e.preventDefault(); fechar(); }); document.body.append(d); d.showModal();
  } }, L('A língua do arquivo', 'The archive\'s language'));
}
