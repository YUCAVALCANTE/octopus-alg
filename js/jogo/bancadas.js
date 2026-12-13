// Octopus.alg: as bancadas interativas das missões. Cada uma devolve { el, pronta() }:
// - pronta(): a meta da bancada foi cumprida (bancadas só de observar já nascem prontas);
// - ctx.aoMeta() é chamado quando a meta é cumprida pela primeira vez; ctx.aoErro(detalhe) a cada tentativa errada.
// Tudo funciona com teclado e leitor de tela: cada animação tem um texto equivalente e cor nunca é o único sinal.
import { t, tx, L, getLang } from './i18n.js';
import { h, s, anunciar, limpar, rico, tabelaDados } from './ui.js';
import { som } from './audio.js';
import * as M from './logica.js';

const f = (x, c = 0) => M.fmt(x, c, getLang());
let serial = 0;
const espera = ms => new Promise(r => setTimeout(r, document.documentElement.classList.contains('sem-movimento') ? 0 : ms));

// =====================================================================
// 1. Tabela (só leitura)
// =====================================================================
function tabela(def) {
  return { el: h('div', { class: 'bancada-tabela' }, tabelaDados(def)), pronta: () => true };
}

// =====================================================================
// 2. Classificar: cada item recebe uma categoria (botões de opção nativos)
// =====================================================================
function classificar(def, ctx) {
  const id = `cl${++serial}`;
  let feita = false;
  const linhas = def.itens.map((it, i) => {
    const nome = `${id}-${i}`;
    const fb = h('p', { class: 'cl-fb', 'aria-live': 'polite' });
    const fs = h('fieldset', { class: 'cl-item' },
      h('legend', {}, rico(it.texto, 'span')),
      h('div', { class: 'cl-opcoes' }, def.categorias.map(c => h('label', { class: 'cl-op' },
        h('input', { type: 'radio', name: nome, value: c.id, onchange: () => som('clique') }), h('span', {}, tx(c.texto))))),
      fb);
    return { it, fs, fb, nome };
  });
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' });
  const conferir = h('button', { class: 'btn alt', type: 'button', onclick: () => {
    let certas = 0, vazias = 0;
    linhas.forEach(({ it, fs, fb, nome }) => {
      const v = fs.querySelector(`input[name="${nome}"]:checked`)?.value;
      fs.classList.remove('certo', 'errado');
      fb.textContent = '';
      if (!v) { vazias++; return; }
      if (v === it.certa) { certas++; fs.classList.add('certo'); }
      else { fs.classList.add('errado'); fb.textContent = tx(it.fb) || L('Releia o caderno de palavras.', 'Reread the word notebook.'); }
    });
    const total = linhas.length;
    if (certas === total) {
      limpar(ret).append(h('p', { class: 'ok' }, L(`Todas as ${total} certas.`, `All ${total} correct.`)));
      if (!feita) { feita = true; ctx.aoMeta(); }
    } else {
      som('erro');
      const msg = vazias ? L(`${certas} de ${total} certas; faltam ${vazias} sem resposta.`, `${certas} of ${total} correct; ${vazias} still unanswered.`)
        : L(`${certas} de ${total} certas. As marcadas têm uma explicação embaixo.`, `${certas} of ${total} correct. The marked ones have an explanation underneath.`);
      limpar(ret).append(h('p', {}, msg));
      ctx.aoErro?.(`classificar:${certas}/${total}`);
    }
  } }, t('conferir'));
  return { el: h('div', { class: 'bancada-classificar' }, ...linhas.map(l => l.fs), h('div', { class: 'acoes esq' }, conferir), ret), pronta: () => feita };
}

// =====================================================================
// 3. Ordenar (problema de Parsons): pôr cartões de instrução na ordem certa.
//    def.cartoes vem na ordem CERTA; def.embaralho é a ordem em que aparecem (índices).
//    Mover com os botões ↑ ↓ (teclado) ou arrastando com o dedo/mouse. Conferir marca cada cartão.
// =====================================================================
function ordenar(def, ctx) {
  let ordem = [...(def.embaralho || def.cartoes.map((_, i) => i).reverse())];
  let feita = false;
  const lista = h('ol', { class: 'cartoes' });
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' });
  const recuo = c => (c.recuo ? ` recuo-${c.recuo}` : '');

  function desenhar(focoIdx = null, focoDir = null) {
    limpar(lista).append(ordem.map((k, pos) => {
      const c = def.cartoes[k];
      const cima = h('button', { class: 'mover', type: 'button', 'aria-label': L(`Subir: ${tx(c.texto)}`, `Move up: ${tx(c.texto)}`), disabled: pos === 0 || feita ? true : null, onclick: () => trocar(pos, pos - 1, 'cima') }, '↑');
      const baixo = h('button', { class: 'mover', type: 'button', 'aria-label': L(`Descer: ${tx(c.texto)}`, `Move down: ${tx(c.texto)}`), disabled: pos === ordem.length - 1 || feita ? true : null, onclick: () => trocar(pos, pos + 1, 'baixo') }, '↓');
      const li = h('li', { class: `cartao-inst${recuo(c)}`, 'data-pos': pos, draggable: feita ? null : 'true' },
        h('span', { class: 'cartao-n', 'aria-hidden': 'true' }, pos + 1),
        h('span', { class: 'cartao-txt' }, rico(c.texto, 'span')),
        h('span', { class: 'cartao-mover' }, cima, baixo));
      arrastavel(li, pos);
      return li;
    }));
    if (focoIdx != null) lista.children[focoIdx]?.querySelector(focoDir === 'cima' ? '.mover' : '.mover:last-child')?.focus();
  }
  function trocar(a, b, dir) {
    if (b < 0 || b >= ordem.length) return;
    [ordem[a], ordem[b]] = [ordem[b], ordem[a]];
    som('mover');
    lista.querySelectorAll('.cartao-inst').forEach(x => x.classList.remove('certo', 'errado'));
    desenhar(b, dir === 'cima' && b === 0 ? 'baixo' : dir === 'baixo' && b === ordem.length - 1 ? 'cima' : dir);
    anunciar(L(`${tx(def.cartoes[ordem[b]].texto)}: agora na posição ${b + 1}.`, `${tx(def.cartoes[ordem[b]].texto)}: now in position ${b + 1}.`));
  }
  // arrastar (ponteiro): soltar sobre outro cartão troca de lugar
  let origem = null;
  function arrastavel(li, pos) {
    li.addEventListener('dragstart', e => { origem = pos; li.classList.add('arrastando'); e.dataTransfer?.setData('text/plain', String(pos)); });
    li.addEventListener('dragend', () => li.classList.remove('arrastando'));
    li.addEventListener('dragover', e => { e.preventDefault(); li.classList.add('alvo-drop'); });
    li.addEventListener('dragleave', () => li.classList.remove('alvo-drop'));
    li.addEventListener('drop', e => {
      e.preventDefault(); li.classList.remove('alvo-drop');
      if (origem == null || origem === pos) return;
      const [x] = ordem.splice(origem, 1);
      ordem.splice(pos, 0, x);
      origem = null; som('mover'); desenhar();
    });
  }
  const conferir = h('button', { class: 'btn alt', type: 'button', onclick: () => {
    const els = [...lista.children];
    let primeiroErro = -1;
    ordem.forEach((k, pos) => {
      const ok = def.cartoes[pos] && tx(def.cartoes[k].texto) === tx(def.cartoes[pos].texto); // cartões iguais podem trocar entre si
      els[pos].classList.toggle('certo', ok); els[pos].classList.toggle('errado', !ok);
      if (!ok && primeiroErro < 0) primeiroErro = pos;
    });
    if (primeiroErro < 0) {
      limpar(ret).append(h('p', { class: 'ok' }, L('A sequência funciona do começo ao fim.', 'The sequence works from start to finish.')));
      if (!feita) { feita = true; desenhar(); executar(); }
    } else {
      som('erro');
      const k = ordem[primeiroErro];
      const certos = ordem.filter((x, p) => tx(def.cartoes[x].texto) === tx(def.cartoes[p].texto)).length;
      limpar(ret).append(h('p', {}, L(`${certos} de ${ordem.length} no lugar certo. O cartão ${primeiroErro + 1} ainda não:`, `${certos} of ${ordem.length} in the right place. Card ${primeiroErro + 1} is not yet:`)),
        def.cartoes[k].fb ? rico(def.cartoes[k].fb, 'p', { class: 'small' }) : null);
      ctx.aoErro?.(`ordenar:${certos}/${ordem.length}`);
    }
  } }, L('Conferir a ordem', 'Check the order'));
  // depois de acertar, "executa" a sequência: cada cartão acende por vez
  async function executar() {
    conferir.hidden = true;
    const els = [...lista.children];
    for (const el of els) { el.classList.add('rodando'); som('passo'); await espera(260); el.classList.remove('rodando'); el.classList.add('feito'); }
    ctx.aoMeta();
  }
  desenhar();
  return { el: h('div', { class: 'bancada-ordenar' },
    h('p', { class: 'dica-teclado small' }, L('Use ↑ e ↓ em cada cartão, ou arraste. Depois confira.', 'Use ↑ and ↓ on each card, or drag. Then check.')),
    lista, h('div', { class: 'acoes esq' }, conferir), ret), pronta: () => feita };
}

// =====================================================================
// 4. Rastrear: pseudocódigo passo a passo com a tabela de variáveis.
//    def.codigo: linhas (texto, recuo); def.passos: [{ linha, vars: {nome: valor}, nota }] (gerados no Python);
//    def.paradas: [{ passo, var, valor, fb }]: antes de mostrar aquele passo, a pessoa prevê o valor.
// =====================================================================
function rastrear(def, ctx) {
  const nomes = def.variaveis;
  let i = -1, feita = false, parada = null;
  const linhas = def.codigo.map((c, k) => h('li', { class: `ln recuo-${c.recuo || 0}` }, h('span', { class: 'ln-n', 'aria-hidden': 'true' }, k + 1), h('code', {}, tx(c.texto))));
  const codigo = h('ol', { class: 'pseudo', 'aria-label': L('Pseudocódigo', 'Pseudocode') }, linhas);
  const celulas = Object.fromEntries(nomes.map(n => [n, h('td', { class: 'var-v' }, '—')]));
  const tabelaVars = h('table', { class: 'vars' }, h('caption', {}, L('Variáveis agora', 'Variables now')),
    h('tbody', {}, nomes.map(n => h('tr', {}, h('th', { scope: 'row' }, h('code', {}, n)), celulas[n]))));
  const historico = h('ol', { class: 'hist-rastro', 'aria-label': L('Rastro dos passos', 'Trace of the steps') });
  const nota = h('p', { class: 'nota-passo', 'aria-live': 'polite' }, L('Aperte “Próximo passo” para começar.', 'Press “Next step” to start.'));
  const caixaParada = h('div', { class: 'parada', hidden: true });
  const proximo = h('button', { class: 'btn primario', type: 'button', onclick: () => avancar() }, L('Próximo passo', 'Next step'));
  const recomecar = h('button', { class: 'btn alt mini', type: 'button', onclick: () => { i = -1; limpar(historico); mostrar(); proximo.disabled = false; proximo.focus(); } }, L('Recomeçar', 'Restart'));
  const contador = h('span', { class: 'contador-passos' }, '0');

  function mostrar() {
    linhas.forEach((l, k) => l.classList.toggle('atual', i >= 0 && def.passos[i].linha === k));
    nomes.forEach(n => {
      const v = i >= 0 ? def.passos[i].vars[n] : undefined;
      const antes = celulas[n].textContent;
      const txt = v === undefined || v === null ? '—' : Array.isArray(v) ? `[${v.join(', ')}]` : String(v);
      celulas[n].textContent = txt;
      if (antes !== txt && i >= 0) { celulas[n].classList.remove('mudou'); void celulas[n].offsetWidth; celulas[n].classList.add('mudou'); }
    });
    contador.textContent = String(i + 1);
    if (i >= 0) nota.textContent = `${L('Linha', 'Line')} ${def.passos[i].linha + 1}: ${tx(def.passos[i].nota)}`;
  }
  function avancar() {
    if (parada) return;
    const prox = i + 1;
    if (prox >= def.passos.length) return;
    const p = (def.paradas || []).find(x => x.passo === prox && !x.feita);
    if (p) { pedirPrevisao(p); return; }
    i = prox; som('passo'); mostrar();
    const ps = def.passos[i];
    historico.append(h('li', {}, `${L('linha', 'line')} ${ps.linha + 1} · ${nomes.map(n => ps.vars[n] === undefined ? null : `${n} = ${Array.isArray(ps.vars[n]) ? `[${ps.vars[n].join(', ')}]` : ps.vars[n]}`).filter(Boolean).join(', ')}`));
    historico.scrollTop = historico.scrollHeight;
    if (i === def.passos.length - 1) {
      proximo.disabled = true;
      nota.textContent += ' ' + L('Fim do algoritmo.', 'End of the algorithm.');
      if (!feita) { feita = true; ctx.aoMeta(); }
    }
  }
  function pedirPrevisao(p) {
    parada = p;
    proximo.disabled = true;
    const inp = h('input', { type: 'text', inputmode: 'numeric', autocomplete: 'off', class: 'campo-num', id: `par-${++serial}` });
    const fb = h('p', { class: 'small', 'aria-live': 'polite' });
    const enviar = () => {
      const x = M.lerNumero(inp.value);
      if (x == null) { fb.textContent = L('Digite um número.', 'Type a number.'); inp.focus(); return; }
      if (Math.abs(x - p.valor) < 1e-9) {
        som('ok'); p.feita = true; parada = null; caixaParada.hidden = true; proximo.disabled = false;
        anunciar(L(`Isso: ${p.var} = ${p.valor}.`, `Right: ${p.var} = ${p.valor}.`));
        avancar(); proximo.focus();
      } else {
        som('erro'); ctx.aoErro?.(`rastrear:${p.var}`);
        fb.textContent = tx(p.fb) || L(`Ainda não. Volte uma linha e refaça a conta de ${p.var}.`, `Not yet. Go back one line and redo ${p.var}.`);
        inp.focus();
      }
    };
    inp.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); enviar(); } });
    limpar(caixaParada).append(h('p', { class: 'parada-tit' }, '✋ ', L('Pare e preveja', 'Stop and predict')),
      h('p', { class: 'campo' }, h('label', { for: inp.id }, L(`Depois do próximo passo, quanto vale `, `After the next step, what is `), h('code', {}, p.var), '?'), inp,
        h('button', { class: 'btn primario mini', type: 'button', onclick: enviar }, t('responder'))), fb);
    caixaParada.hidden = false;
    inp.focus();
  }
  mostrar();
  return { el: h('div', { class: 'bancada-rastrear' },
    h('div', { class: 'rastro-grade' }, h('div', { class: 'rastro-codigo' }, codigo), h('div', { class: 'rastro-lado' }, tabelaVars,
      h('p', { class: 'small' }, L('Passos executados: ', 'Steps executed: '), contador))),
    nota, caixaParada, h('div', { class: 'acoes esq' }, proximo, recomecar),
    h('details', { class: 'rastro-det' }, h('summary', {}, L('Ver o rastro completo', 'See the full trace')), historico)), pronta: () => feita };
}

// =====================================================================
// 5. Contar: rodar uma rotina para vários tamanhos e ver o contador de operações subir.
//    def.rotinas: [{ nome, formula: 'n'|'n2'|'npares'|'log'|'1'|'nlog', cor }]; def.ns: tamanhos; meta: rodar todos.
//    A grade mostra cada operação como um quadradinho (até 16 × 16).
// =====================================================================
function contar(def, ctx) {
  const vistos = new Set();
  let n = def.ns[0], feita = false, rodando = false;
  const grade = h('div', { class: 'grade-ops', 'aria-hidden': 'true' });
  const placar = h('div', { class: 'placar-ops' });
  const tabelaRes = h('tbody', {});
  const botoesN = h('div', { class: 'seletor-n', role: 'radiogroup', 'aria-label': L('Quantidade de registros (n)', 'Number of records (n)') },
    def.ns.map(v => h('button', { class: 'chip', type: 'button', role: 'radio', 'aria-checked': String(v === n), onclick: e => {
      n = v; botoesN.querySelectorAll('button').forEach(b => b.setAttribute('aria-checked', String(b === e.currentTarget))); som('clique');
    } }, `n = ${v}`)));
  async function rodar() {
    if (rodando) return;
    rodando = true; rodarBtn.disabled = true;
    limpar(grade); limpar(placar);
    for (const r of def.rotinas) {
      const total = M.operacoes(r.formula, n);
      const linha = h('div', { class: `grade-linha cor-${r.cor || 'rosa'}` }, h('p', { class: 'grade-nome' }, tx(r.nome)));
      const caixas = h('div', { class: 'caixas' });
      linha.append(caixas);
      grade.append(linha);
      const cont = h('strong', {}, '0');
      placar.append(h('p', { class: `po cor-${r.cor || 'rosa'}` }, h('span', {}, tx(r.nome)), cont, h('span', { class: 'small' }, L(' operações', ' operations'))));
      const mostrar = Math.min(total, 256);
      const lote = Math.max(1, Math.ceil(mostrar / 24));
      for (let k = 0; k < mostrar; k += lote) {
        for (let j = k; j < Math.min(k + lote, mostrar); j++) caixas.append(h('i', {}));
        cont.textContent = f(Math.round(total * Math.min(1, (k + lote) / mostrar)));
        som('tique');
        await espera(28);
      }
      if (total > mostrar) caixas.append(h('span', { class: 'mais' }, L(`+${f(total - mostrar)} não desenhadas`, `+${f(total - mostrar)} not drawn`)));
      cont.textContent = f(total);
    }
    if (!vistos.has(n)) {
      vistos.add(n);
      tabelaRes.append(h('tr', {}, h('th', { scope: 'row' }, `n = ${n}`), def.rotinas.map(r => h('td', { class: 'num' }, f(M.operacoes(r.formula, n))))));
    }
    anunciar(def.rotinas.map(r => `${tx(r.nome)}: ${f(M.operacoes(r.formula, n))}`).join('; '));
    rodando = false; rodarBtn.disabled = false;
    if (!feita && def.ns.every(v => vistos.has(v))) { feita = true; ctx.aoMeta(); }
    else if (!feita) metaTxt.textContent = L(`Rode também com ${def.ns.filter(v => !vistos.has(v)).map(v => `n = ${v}`).join(' e ')}.`, `Also run with ${def.ns.filter(v => !vistos.has(v)).map(v => `n = ${v}`).join(' and ')}.`);
  }
  const rodarBtn = h('button', { class: 'btn primario', type: 'button', onclick: rodar }, L('Rodar e contar', 'Run and count'));
  const metaTxt = h('p', { class: 'small', 'aria-live': 'polite' }, L(`Meta: rodar com ${def.ns.map(v => `n = ${v}`).join(', ')}.`, `Goal: run with ${def.ns.map(v => `n = ${v}`).join(', ')}.`));
  return { el: h('div', { class: 'bancada-contar' },
    def.codigo ? h('div', { class: 'rotinas-cod' }, def.codigo.map(c => h('div', { class: `rot-cod cor-${c.cor || 'rosa'}` }, h('p', { class: 'rot-nome' }, tx(c.nome)),
      h('pre', {}, h('code', {}, tx(c.texto)))))) : null,
    botoesN, h('div', { class: 'acoes esq' }, rodarBtn), metaTxt, placar, grade,
    h('table', { class: 'tab-dados tab-mini' }, h('caption', {}, L('Operações contadas', 'Operations counted')),
      h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, 'n'), def.rotinas.map(r => h('th', { scope: 'col' }, tx(r.nome))))), tabelaRes)), pronta: () => feita };
}

// =====================================================================
// 6. Crescimento: arrastar n e ver as barras de operações (escala logarítmica) e quem vence.
//    def.rotinas: [{ nome, formula, k (fator), cor }]; def.marcos: tamanhos que precisam ser visitados (meta).
// =====================================================================
function crescimento(def, ctx) {
  const id = `cr${++serial}`;
  const passos = def.passos || [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 100000, 1000000];
  let idx = passos.indexOf(def.inicio || 10); if (idx < 0) idx = 3;
  const visitados = new Set();
  let feita = false;
  const valor = r => (r.k || 1) * M.operacoes(r.formula, passos[idx]);
  const maxLog = Math.log10(Math.max(...def.rotinas.map(r => (r.k || 1) * M.operacoes(r.formula, passos[passos.length - 1])), 10));
  const barras = def.rotinas.map(r => {
    const barra = h('span', { class: 'cr-barra' });
    const num = h('span', { class: 'cr-num' });
    const coroa = h('span', { class: 'cr-coroa', 'aria-hidden': 'true' }, '★');
    const linha = h('li', { class: `cr-linha cor-${r.cor || 'rosa'}` }, h('span', { class: 'cr-nome' }, tx(r.nome)), h('span', { class: 'cr-trilho' }, barra), num, coroa);
    return { r, barra, num, coroa, linha };
  });
  const out = h('output', { for: id, class: 'cr-n' });
  const msg = h('p', { class: 'cr-msg', 'aria-live': 'polite' });
  const metaTxt = h('p', { class: 'small' });
  const range = h('input', { type: 'range', id, min: 0, max: passos.length - 1, step: 1, value: idx, 'aria-valuetext': `n = ${passos[idx]}`,
    oninput: e => { idx = Number(e.target.value); atualizar(); som('tique'); } });
  function atualizar() {
    const n = passos[idx];
    out.textContent = `n = ${f(n)}`;
    range.setAttribute('aria-valuetext', `n = ${f(n)}`);
    const vals = barras.map(b => valor(b.r));
    const menor = Math.min(...vals);
    barras.forEach((b, k) => {
      const v = vals[k];
      b.barra.style.width = `${Math.max(1.5, (Math.log10(Math.max(v, 1)) / maxLog) * 100)}%`;
      b.num.textContent = f(Math.round(v));
      b.linha.classList.toggle('vence', v === menor);
    });
    const venc = barras.filter((b, k) => vals[k] === menor).map(b => tx(b.r.nome)).join(L(' e ', ' and '));
    msg.textContent = L(`Com ${f(n)} registros, quem faz menos operações: ${venc}.`, `With ${f(n)} records, fewest operations: ${venc}.`);
    if ((def.marcos || []).includes(n)) visitados.add(n);
    const faltam = (def.marcos || []).filter(m => !visitados.has(m));
    metaTxt.textContent = faltam.length ? L(`Meta: olhar n = ${faltam.map(x => f(x)).join(', ')}.`, `Goal: look at n = ${faltam.map(x => f(x)).join(', ')}.`) : L('Meta cumprida: você viu os tamanhos pedidos.', 'Goal met: you looked at the requested sizes.');
    if (!feita && def.marcos && !faltam.length) { feita = true; ctx.aoMeta(); }
  }
  atualizar();
  return { el: h('div', { class: 'bancada-crescimento' },
    h('p', { class: 'campo cr-controle' }, h('label', { for: id }, L('Tamanho do acervo', 'Archive size')), range, out),
    h('ol', { class: 'cr-lista' }, barras.map(b => b.linha)),
    h('p', { class: 'small cr-escala' }, L('Escala logarítmica: cada marca é 10 vezes a anterior. ★ = menos operações.', 'Logarithmic scale: each mark is 10 times the previous one. ★ = fewest operations.')),
    msg, metaTxt), pronta: () => feita || !def.marcos };
}

// =====================================================================
// 7. Vetor: gavetas numeradas a partir de 0. Inserir exige abrir a vaga deslocando à direita, começando pela última;
//    remover exige fechar o buraco deslocando à esquerda. def.tarefa: { op: 'inserir'|'remover'|'acessar', pos, valor }.
// =====================================================================
function vetor(def, ctx) {
  const cap = def.capacidade || def.valores.length + 1;
  let v = [...def.valores, ...Array(cap - def.valores.length).fill(null)];
  const tarefa = def.tarefa;
  let movimentos = 0, feita = false, buraco = null, fase = tarefa.op;
  const caixa = h('ol', { class: 'vetor', 'aria-label': L('Prateleira de gavetas (vetor)', 'Shelf of drawers (array)') });
  const cont = h('strong', {}, '0');
  const ret = h('p', { class: 'small', 'aria-live': 'polite' });
  const alvo = tarefa.op === 'inserir' ? tarefa.pos : null;

  function desenhar(anim = {}) {
    limpar(caixa).append(v.map((x, i) => {
      const vazio = x == null;
      const acoes = [];
      if (!feita && fase === 'inserir' && !vazio && i + 1 < cap && i >= alvo) acoes.push(h('button', { class: 'acao-g', type: 'button', onclick: () => moverDireita(i), 'aria-label': L(`Mover ${x} da gaveta ${i} para a ${i + 1}`, `Move ${x} from drawer ${i} to ${i + 1}`) }, '→'));
      if (!feita && fase === 'fechar' && !vazio && i - 1 >= 0 && i > buraco - 1) acoes.push(h('button', { class: 'acao-g', type: 'button', onclick: () => moverEsquerda(i), 'aria-label': L(`Mover ${x} da gaveta ${i} para a ${i - 1}`, `Move ${x} from drawer ${i} to ${i - 1}`) }, '←'));
      if (!feita && fase === 'inserir' && vazio && i === alvo) acoes.push(h('button', { class: 'acao-g colocar', type: 'button', onclick: () => colocar(), 'aria-label': L(`Guardar ${tarefa.valor} na gaveta ${i}`, `Store ${tarefa.valor} in drawer ${i}`) }, L('guardar', 'store')));
      if (!feita && fase === 'remover' && !vazio && i === tarefa.pos) acoes.push(h('button', { class: 'acao-g tirar', type: 'button', onclick: () => tirar(), 'aria-label': L(`Tirar ${x} da gaveta ${i}`, `Take ${x} out of drawer ${i}`) }, L('tirar', 'take out')));
      return h('li', { class: `gav${vazio ? ' vazia' : ''}${anim[i] ? ` ${anim[i]}` : ''}${i === alvo && fase === 'inserir' ? ' alvo' : ''}` },
        h('span', { class: 'gav-ind' }, i), h('span', { class: 'gav-val' }, vazio ? h('span', { class: 'visualmente-oculto' }, L('vazia', 'empty')) : x), h('span', { class: 'gav-acoes' }, acoes));
    }));
    cont.textContent = String(movimentos);
  }
  function moverDireita(i) {
    if (v[i + 1] != null) { som('erro'); ret.textContent = L(`A gaveta ${i + 1} está ocupada. Comece pela última: só dá para mover para uma gaveta vazia.`, `Drawer ${i + 1} is occupied. Start with the last one: you can only move into an empty drawer.`); ctx.aoErro?.('vetor:ocupada'); return; }
    v[i + 1] = v[i]; v[i] = null; movimentos++; som('mover');
    ret.textContent = L(`${v[i + 1]} foi para a gaveta ${i + 1}.`, `${v[i + 1]} moved to drawer ${i + 1}.`);
    desenhar({ [i + 1]: 'chegou-dir' });
    caixa.querySelector('.acao-g')?.focus();
  }
  function moverEsquerda(i) {
    if (v[i - 1] != null) { som('erro'); ret.textContent = L(`A gaveta ${i - 1} está ocupada. Feche o buraco a partir dele, da esquerda para a direita.`, `Drawer ${i - 1} is occupied. Close the gap starting from it, left to right.`); ctx.aoErro?.('vetor:ocupada'); return; }
    v[i - 1] = v[i]; v[i] = null; movimentos++; som('mover');
    ret.textContent = L(`${v[i - 1]} foi para a gaveta ${i - 1}.`, `${v[i - 1]} moved to drawer ${i - 1}.`);
    buraco = i;
    const ultimo = v.reduce((m, x, k) => (x != null ? k : m), -1);
    if (ultimo < i) { fase = 'pronto'; terminar(); return; }
    desenhar({ [i - 1]: 'chegou-esq' });
    caixa.querySelector('.acao-g')?.focus();
  }
  function colocar() { v[alvo] = tarefa.valor; som('gaveta'); fase = 'pronto'; desenhar({ [alvo]: 'chegou-cima' }); terminar(); }
  function tirar() {
    const x = v[tarefa.pos]; v[tarefa.pos] = null; buraco = tarefa.pos; som('gaveta');
    const temDepois = v.some((y, k) => k > tarefa.pos && y != null);
    ret.textContent = temDepois ? L(`${x} saiu. Ficou um buraco na gaveta ${tarefa.pos}: um vetor não pode ter buracos no meio. Feche deslocando os da direita.`, `${x} is out. There is a gap in drawer ${tarefa.pos}: an array cannot have gaps in the middle. Close it by shifting the ones on the right.`)
      : L(`${x} saiu.`, `${x} is out.`);
    fase = temDepois ? 'fechar' : 'pronto';
    if (!temDepois) { terminar(); return; }
    desenhar({ [tarefa.pos]: 'saiu' });
    caixa.querySelector('.acao-g')?.focus();
  }
  function terminar() {
    feita = true; desenhar();
    ret.textContent = L(`Pronto, com ${movimentos} ${movimentos === 1 ? 'deslocamento' : 'deslocamentos'}.`, `Done, with ${movimentos} ${movimentos === 1 ? 'shift' : 'shifts'}.`);
    ctx.aoMeta();
  }
  const pedido = tarefa.op === 'inserir'
    ? L(`Guardar **${tarefa.valor}** na gaveta **${tarefa.pos}** sem perder a ordem.`, `Store **${tarefa.valor}** in drawer **${tarefa.pos}** without breaking the order.`)
    : L(`Tirar o registro da gaveta **${tarefa.pos}** e não deixar buraco.`, `Take the record out of drawer **${tarefa.pos}** and leave no gap.`);
  desenhar();
  return { el: h('div', { class: 'bancada-vetor' }, rico(pedido, 'p', { class: 'pedido' }), h('div', { class: 'vetor-moldura', tabindex: '0', role: 'region', 'aria-label': L('Prateleira', 'Shelf') }, caixa),
    h('p', { class: 'placar-mov' }, L('Deslocamentos: ', 'Shifts: '), cont), ret), pronta: () => feita };
}

// =====================================================================
// 8. Lista encadeada: nós com setas "próximo". A tarefa é uma sequência de mudanças de ponteiro.
//    def.nos: ['A','B',...] (na ordem da lista); def.novo: nó a inserir (opcional);
//    def.acoes: [{ id, de, para, texto }] (botões); def.certa: ids na ordem certa.
//    Mudar um ponteiro na ordem errada "perde" o resto da lista (aparece apagado) e dá para desfazer.
// =====================================================================
function lista(def, ctx) {
  let prox = {}, feita = false, feitas = [], perdida = false;
  const reset = () => {
    prox = {};
    def.nos.forEach((n, i) => { prox[n] = def.nos[i + 1] || null; });
    if (def.novo) prox[def.novo] = null;
    feitas = []; perdida = false;
  };
  reset();
  const desenho = h('div', { class: 'lista-desenho', tabindex: '0', role: 'region', 'aria-label': L('Desenho da lista encadeada', 'Linked list drawing') });
  const ret = h('div', { class: 'small', 'aria-live': 'polite' });
  const contTxt = h('p', { class: 'small lista-texto' });
  const botoes = h('div', { class: 'lista-acoes' });

  function alcancaveis() {
    const vistos = []; let n = def.cabeca || def.nos[0];
    while (n && !vistos.includes(n) && vistos.length < 20) { vistos.push(n); n = prox[n]; }
    return vistos;
  }
  function desenhar() {
    const alc = alcancaveis();
    const todos = [...def.nos, ...(def.novo ? [def.novo] : [])];
    const soltos = todos.filter(n => !alc.includes(n));
    const linha = alc.map((n, k) => [
      h('span', { class: `no-lista${n === def.novo ? ' novo' : ''}`, 'data-no': n }, h('b', {}, n), h('span', { class: 'no-ptr', 'aria-hidden': 'true' }, prox[n] ? '' : '∅')),
      k < alc.length - 1 ? h('span', { class: 'seta', 'aria-hidden': 'true' }, '→') : null]);
    limpar(desenho).append(h('div', { class: 'lista-linha' }, h('span', { class: 'cabeca-rot' }, L('início', 'head')), h('span', { class: 'seta', 'aria-hidden': 'true' }, '→'), linha),
      soltos.length ? h('div', { class: 'lista-soltos' }, h('span', { class: 'small' }, L('Fora da lista: ', 'Outside the list: ')),
        soltos.map(n => h('span', { class: `no-lista solto${n === def.novo ? ' novo' : ' perdido'}` }, h('b', {}, n), h('span', { class: 'no-ptr', 'aria-hidden': 'true' }, prox[n] ? `→ ${prox[n]}` : '∅')))) : null);
    contTxt.textContent = L(`Seguindo os ponteiros a partir do início: ${alc.join(' → ')}${soltos.length ? `. Fora da lista: ${soltos.map(n => `${n}${prox[n] ? ` (aponta para ${prox[n]})` : ''}`).join(', ')}` : ''}.`,
      `Following the pointers from the head: ${alc.join(' → ')}${soltos.length ? `. Outside the list: ${soltos.map(n => `${n}${prox[n] ? ` (points to ${prox[n]})` : ''}`).join(', ')}` : ''}.`);
    limpar(botoes).append(def.acoes.map(a => h('button', { class: 'btn alt ptr', type: 'button', disabled: feita || feitas.includes(a.id) || perdida ? true : null, onclick: () => fazer(a) }, rico(a.texto, 'span'))),
      perdida ? h('button', { class: 'btn primario mini', type: 'button', onclick: () => { reset(); limpar(ret); desenhar(); botoes.querySelector('button')?.focus(); } }, L('Desfazer tudo', 'Undo everything')) : null);
  }
  function fazer(a) {
    prox[a.de] = a.para; feitas.push(a.id); som('ponteiro');
    const esperado = def.certa[feitas.length - 1];
    if (a.id !== esperado) {
      // ordem errada ou ação desnecessária: mostra o que se perdeu
      perdida = true; som('erro'); ctx.aoErro?.(`lista:${a.id}`);
      limpar(ret).append(rico(a.fb || L('Opa: com essa mudança, parte da lista ficou inalcançável. Desfaça e pense na ordem.', 'Oops: with that change, part of the list became unreachable. Undo and think about the order.'), 'p', { class: 'erro-txt' }));
      desenhar(); botoes.querySelector('.btn.primario')?.focus();
      return;
    }
    limpar(ret).append(rico(a.ok || L('Ponteiro trocado.', 'Pointer changed.'), 'p'));
    if (feitas.length === def.certa.length) {
      feita = true; desenhar();
      const alc = alcancaveis();
      ret.append(h('p', { class: 'ok' }, L(`Lista final: ${alc.join(' → ')}. Só ${def.certa.length} ${def.certa.length === 1 ? 'ponteiro mudou' : 'ponteiros mudaram'}; ninguém precisou se deslocar.`, `Final list: ${alc.join(' → ')}. Only ${def.certa.length} ${def.certa.length === 1 ? 'pointer changed' : 'pointers changed'}; nobody had to shift.`)));
      ctx.aoMeta();
      return;
    }
    desenhar(); botoes.querySelector('button:not([disabled])')?.focus();
  }
  desenhar();
  return { el: h('div', { class: 'bancada-lista' }, desenho, contTxt, h('p', { class: 'small' }, L('Escolha as mudanças de ponteiro, uma de cada vez:', 'Choose the pointer changes, one at a time:')), botoes, ret), pronta: () => feita };
}

// =====================================================================
// 9. Busca: gavetas fechadas com códigos; achar o alvo abrindo o mínimo.
//    def.modo: 'linear' (abrir em qualquer ordem, só conta) | 'binaria' (mostra descartes e o botão "abrir a do meio");
//    def.valores (na ordem das gavetas), def.alvo, def.limite (meta: achar com no máximo isso);
//    def.soMeio: só o botão "abrir a do meio" (para mostrar a estratégia falhando sem ordem); meta: o processo terminar.
// =====================================================================
function busca(def, ctx) {
  const N = def.valores.length;
  let lo = 0, hi = N - 1, abertas = [], fim = false, achou = false, feita = false;
  const binaria = def.modo === 'binaria';
  const caixa = h('ol', { class: `gavetas-busca${N > 16 ? ' muitas' : ''}`, 'aria-label': L('Gavetas do acervo', 'Archive drawers') });
  const cont = h('strong', {}, '0'), restam = h('strong', {}, String(N));
  const msg = h('p', { class: 'busca-msg', 'aria-live': 'polite' }, binaria ? L('Abra uma gaveta. Cada uma diz se o código está à esquerda ou à direita.', 'Open a drawer. Each one tells you whether the code is to the left or right.') : L('Abra as gavetas até achar o código.', 'Open drawers until you find the code.'));
  function desenhar() {
    limpar(caixa).append(def.valores.map((x, i) => {
      const aberta = abertas.includes(i), fora = binaria && (i < lo || i > hi) && !(achou && i === lo);
      return h('li', { class: `gb${aberta ? ' aberta' : ''}${fora ? ' fora' : ''}${aberta && x === def.alvo ? ' achou' : ''}` },
        h('button', { type: 'button', disabled: fim || def.soMeio ? true : null, onclick: () => abrir(i),
          'aria-label': `${L('Gaveta', 'Drawer')} ${i}${aberta ? `, ${L('código', 'code')} ${x}` : `, ${L('fechada', 'closed')}`}${fora ? `, ${L('descartada', 'discarded')}` : ''}` }, aberta ? x : ''),
        h('span', { class: 'gb-ind', 'aria-hidden': 'true' }, i));
    }));
    cont.textContent = String(abertas.length);
    restam.textContent = String(binaria ? (fim && !achou ? 0 : Math.max(0, hi - lo + 1)) : N - abertas.length);
  }
  function abrir(i) {
    if (fim) return;
    if (binaria && (i < lo || i > hi)) { msg.textContent = L('Essa gaveta já foi descartada: o código não pode estar lá (se as gavetas estiverem em ordem).', 'That drawer was already discarded: the code cannot be there (if the drawers are in order).'); return; }
    if (!abertas.includes(i)) abertas.push(i);
    som('gaveta');
    const x = def.valores[i];
    if (x === def.alvo) { fim = true; achou = true; lo = hi = i; }
    else if (binaria) {
      if (x < def.alvo) { lo = i + 1; msg.innerHTML = ''; msg.append(L(`Saiu ${x}, menor que ${def.alvo}: descarte a gaveta ${i} e tudo à esquerda.`, `Got ${x}, smaller than ${def.alvo}: discard drawer ${i} and everything to its left.`)); }
      else { hi = i - 1; msg.textContent = L(`Saiu ${x}, maior que ${def.alvo}: descarte a gaveta ${i} e tudo à direita.`, `Got ${x}, larger than ${def.alvo}: discard drawer ${i} and everything to its right.`); }
      if (lo > hi) fim = true;
    } else msg.textContent = L(`Saiu ${x}. Ainda não é o ${def.alvo}.`, `Got ${x}. Not ${def.alvo} yet.`);
    desenhar();
    if (achou) {
      const dentro = !def.limite || abertas.length <= def.limite;
      msg.textContent = L(`Achou o ${def.alvo} na gaveta ${i}, abrindo ${abertas.length} ${abertas.length === 1 ? 'gaveta' : 'gavetas'}.`, `Found ${def.alvo} in drawer ${i}, opening ${abertas.length} ${abertas.length === 1 ? 'drawer' : 'drawers'}.`)
        + (dentro ? '' : L(` A meta era no máximo ${def.limite}. Tente de novo abrindo sempre a do meio do que sobrou.`, ` The goal was at most ${def.limite}. Try again, always opening the middle one of what is left.`));
      if (dentro) { som('ok'); if (!feita) { feita = true; ctx.aoMeta(); } }
      else { som('erro'); ctx.aoErro?.(`busca:${abertas.length}>${def.limite}`); repetir.hidden = false; }
    } else if (fim) {
      som('erro');
      msg.textContent = L(`Não sobrou nenhuma gaveta possível depois de ${abertas.length} aberturas, mas o ${def.alvo} está lá! A estratégia de descartar metades supôs que as gavetas estavam em ordem.`, `No possible drawer left after ${abertas.length} openings, but ${def.alvo} is in there! The halving strategy assumed the drawers were in order.`);
      if (def.soMeio && !feita) { feita = true; ctx.aoMeta(); } else if (!def.soMeio) { repetir.hidden = false; ctx.aoErro?.('busca:perdeu'); }
    }
    if (!fim) caixa.querySelectorAll('button')[i]?.focus();
  }
  const meio = h('button', { class: 'btn primario', type: 'button', hidden: !binaria, onclick: () => abrir(Math.floor((lo + hi) / 2)) }, L('Abrir a do meio', 'Open the middle one'));
  const repetir = h('button', { class: 'btn alt', type: 'button', hidden: true, onclick: () => { lo = 0; hi = N - 1; abertas = []; fim = false; achou = false; repetir.hidden = true; msg.textContent = L('De novo: a meta é achar com poucas aberturas.', 'Again: the goal is to find it with few openings.'); desenhar(); } }, L('Tentar de novo', 'Try again'));
  desenhar();
  return { el: h('div', { class: 'bancada-busca' },
    h('p', { class: 'alvo-busca' }, L('Procure o código ', 'Look for code '), h('strong', {}, def.alvo), def.limite ? h('span', { class: 'small' }, L(` · meta: no máximo ${def.limite} aberturas`, ` · goal: at most ${def.limite} openings`)) : null),
    h('div', { class: 'busca-moldura', tabindex: '0', role: 'region', 'aria-label': L('Gavetas', 'Drawers') }, caixa),
    h('div', { class: 'placar-busca' }, h('p', {}, cont, h('span', {}, L(' abertas', ' opened'))), h('p', {}, restam, h('span', {}, binaria ? L(' ainda possíveis', ' still possible') : L(' fechadas', ' closed')))),
    msg, h('div', { class: 'acoes esq' }, meio, repetir)), pronta: () => feita };
}

const TIPOS = { tabela, classificar, ordenar, rastrear, contar, crescimento, vetor, lista, busca };
export const tiposBancada = Object.keys(TIPOS);

export function criarBancada(def, ctx = {}) {
  const fn = TIPOS[def.tipo];
  if (!fn) throw new Error(`bancada desconhecida: ${def.tipo}`);
  const b = fn(def, { aoMeta: () => {}, ...ctx });
  b.el.classList.add('bancada-corpo');
  return b;
}
