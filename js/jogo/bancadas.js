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

// =====================================================================
// 10. Pilha ou fila: os itens chegam numa ordem; a pessoa decide quando guardar o próximo e quando tirar.
//     def.modo: 'pilha' (tira do topo) | 'fila' (tira da frente); def.chegada: itens na ordem em que chegam;
//     def.meta: a ordem de saída pedida. Tirar um item fora da meta mostra o erro e oferece recomeçar.
// =====================================================================
function pilha(def, ctx) {
  const fila = def.modo === 'fila';
  let resto = [], dentro = [], saida = [], feita = false, errou = false;
  const reset = () => { resto = [...def.chegada]; dentro = []; saida = []; errou = false; };
  reset();
  const caixa = h('ol', { class: `pf-caixa ${fila ? 'pf-fila' : 'pf-pilha'}`, 'aria-label': fila ? L('Fila (a frente fica à esquerda)', 'Queue (the front is on the left)') : L('Pilha (o topo fica em cima)', 'Stack (the top is up)') });
  const chegando = h('p', { class: 'pf-chegando' });
  const saiu = h('p', { class: 'pf-saida' });
  const ret = h('p', { class: 'small', 'aria-live': 'polite' });
  const bGuardar = h('button', { class: 'btn alt', type: 'button', onclick: () => guardar() });
  const bTirar = h('button', { class: 'btn alt', type: 'button', onclick: () => tirar() });
  const bDe = h('button', { class: 'btn primario mini', type: 'button', hidden: true, onclick: () => { reset(); limpar(ret); bDe.hidden = true; desenhar(); bGuardar.focus(); } }, L('Recomeçar', 'Start over'));
  function desenhar() {
    const itens = fila ? dentro : [...dentro].reverse();
    limpar(caixa).append(itens.length ? itens.map((x, k) => h('li', { class: `pf-item${k === 0 ? ' pf-ponta' : ''}` }, x,
      k === 0 ? h('span', { class: 'pf-rot' }, fila ? L(' · frente', ' · front') : L(' · topo', ' · top')) : null))
      : h('li', { class: 'pf-vazio' }, L('vazia', 'empty')));
    limpar(chegando).append(L('Ainda vão chegar: ', 'Still to arrive: '), h('strong', {}, resto.length ? resto.join(', ') : L('ninguém', 'nobody')));
    limpar(saiu).append(L('Saíram, em ordem: ', 'Left, in order: '), h('strong', {}, saida.length ? saida.join(', ') : '—'), h('span', { class: 'small' }, L(` · meta: ${def.meta.join(', ')}`, ` · goal: ${def.meta.join(', ')}`)));
    bGuardar.textContent = resto.length ? (fila ? L(`Enfileirar ${resto[0]}`, `Enqueue ${resto[0]}`) : L(`Empilhar ${resto[0]}`, `Push ${resto[0]}`)) : L('Ninguém para guardar', 'Nothing to store');
    bTirar.textContent = dentro.length ? (fila ? L(`Atender ${dentro[0]}`, `Dequeue ${dentro[0]}`) : L(`Desempilhar ${dentro.at(-1)}`, `Pop ${dentro.at(-1)}`)) : L('Nada para tirar', 'Nothing to take out');
    bGuardar.disabled = feita || errou || !resto.length;
    bTirar.disabled = feita || errou || !dentro.length;
  }
  function guardar() { dentro.push(resto.shift()); som('gaveta'); ret.textContent = fila ? L(`${dentro.at(-1)} entrou no fim da fila.`, `${dentro.at(-1)} joined the back of the queue.`) : L(`${dentro.at(-1)} foi para o topo.`, `${dentro.at(-1)} went on top.`); desenhar(); (bGuardar.disabled ? bTirar : bGuardar).focus(); }
  function tirar() {
    const x = fila ? dentro.shift() : dentro.pop();
    saida.push(x);
    const esperado = def.meta[saida.length - 1];
    if (x !== esperado) {
      errou = true; som('erro'); ctx.aoErro?.(`${def.modo}:${x}`);
      ret.textContent = L(`Saiu ${x}, mas a meta pedia ${esperado} agora. ${fila ? 'Na fila só sai quem está na frente.' : 'Na pilha só sai quem está no topo.'} Recomece e pense em quando guardar.`, `${x} came out, but the goal asked for ${esperado} now. ${fila ? 'In a queue only the front can leave.' : 'In a stack only the top can leave.'} Start over and think about when to store.`);
      bDe.hidden = false; desenhar(); bDe.focus(); return;
    }
    som('mover');
    if (saida.length === def.meta.length) {
      feita = true; desenhar(); som('ok');
      ret.textContent = L(`Saíram ${saida.join(', ')}: exatamente a meta.`, `Out came ${saida.join(', ')}: exactly the goal.`);
      ctx.aoMeta(); return;
    }
    ret.textContent = L(`Saiu ${x}.`, `${x} is out.`);
    desenhar(); (bTirar.disabled ? bGuardar : bTirar).focus();
  }
  desenhar();
  return { el: h('div', { class: 'bancada-pf' }, chegando, h('div', { class: 'pf-moldura', role: 'region', tabindex: '0', 'aria-label': fila ? L('Fila', 'Queue') : L('Pilha', 'Stack') }, caixa),
    h('div', { class: 'acoes esq' }, bGuardar, bTirar, bDe), saiu, ret), pronta: () => feita };
}

// =====================================================================
// 11. Hash: cada etiqueta tem um código; o balde é código mod m. A pessoa calcula e escolhe o balde.
//     def.baldes: m; def.chaves: [{ nome, codigo }]; def.modo: 'encadear' (o balde vira uma corrente)
//     | 'sondar' (balde ocupado → o próximo livre, dando a volta no fim).
// =====================================================================
function hash(def, ctx) {
  const m = def.baldes, sondar = def.modo === 'sondar';
  const baldes = Array.from({ length: m }, () => []);
  let k = 0, feita = false, tentativas = 0;
  const certo = c => {
    let b = c.codigo % m;
    if (sondar) while (baldes[b].length) b = (b + 1) % m;
    return b;
  };
  const grade = h('ol', { class: 'hs-baldes', start: '0', 'aria-label': L('Baldes da tabela', 'Table buckets') });
  const pedido = h('p', { class: 'hs-pedido', 'aria-live': 'polite' });
  const ret = h('p', { class: 'small', 'aria-live': 'polite' });
  const cont = h('strong', {}, '0');
  function desenhar() {
    limpar(grade).append(baldes.map((b, i) => h('li', { class: `hs-balde${b.length > 1 ? ' colidiu' : ''}` },
      h('button', { type: 'button', class: 'hs-btn', disabled: feita ? true : null, onclick: () => escolher(i),
        'aria-label': L(`Balde ${i}${b.length ? `, já tem ${b.join(', ')}` : ', vazio'}`, `Bucket ${i}${b.length ? `, already has ${b.join(', ')}` : ', empty'}`) }, h('span', { class: 'hs-n' }, i)),
      h('span', { class: 'hs-cont' }, b.length ? b.map((x, j) => [j ? h('span', { class: 'hs-elo', 'aria-hidden': 'true' }, '→') : null, h('span', { class: 'hs-chave' }, x)]) : h('span', { class: 'hs-vazio' }, '—')))));
    if (k < def.chaves.length) {
      const c = def.chaves[k];
      limpar(pedido).append(L('Guardar ', 'Store '), h('strong', {}, c.nome), L(` (código ${c.codigo}). Em que balde? `, ` (code ${c.codigo}). Which bucket? `), h('span', { class: 'small' }, L(`balde = código mod ${m}`, `bucket = code mod ${m}`)));
    }
    cont.textContent = String(tentativas);
  }
  function escolher(i) {
    const c = def.chaves[k], b = certo(c);
    tentativas++;
    if (i !== b) {
      som('erro'); ctx.aoErro?.(`hash:${c.nome}`);
      const base = c.codigo % m;
      ret.textContent = sondar && base !== b && i === base ? L(`${c.codigo} mod ${m} = ${base}, mas esse balde já está ocupado. Na sondagem, tente o próximo (dando a volta no fim).`, `${c.codigo} mod ${m} = ${base}, but that bucket is taken. With probing, try the next one (wrapping around at the end).`)
        : L(`Não é o ${i}. Divida ${c.codigo} por ${m} e veja o resto.`, `Not ${i}. Divide ${c.codigo} by ${m} and look at the remainder.`);
      desenhar(); return;
    }
    baldes[i].push(c.nome); som('gaveta');
    const colisao = baldes[i].length > 1 || (sondar && i !== c.codigo % m);
    ret.textContent = colisao ? (sondar ? L(`${c.nome} foi para o balde ${i}: o ${c.codigo % m} estava ocupado. Colisão resolvida sondando.`, `${c.nome} went to bucket ${i}: ${c.codigo % m} was taken. Collision solved by probing.`)
      : L(`Colisão! ${c.nome} entrou na corrente do balde ${i}, depois de ${baldes[i].slice(0, -1).join(', ')}.`, `Collision! ${c.nome} joined bucket ${i}'s chain, after ${baldes[i].slice(0, -1).join(', ')}.`))
      : L(`${c.codigo} mod ${m} = ${i}: ${c.nome} foi para o balde ${i}.`, `${c.codigo} mod ${m} = ${i}: ${c.nome} went to bucket ${i}.`);
    k++;
    if (k === def.chaves.length) {
      feita = true; limpar(pedido).append(L('Todas as etiquetas guardadas.', 'All labels stored.')); som('ok'); desenhar(); ctx.aoMeta(); return;
    }
    desenhar(); grade.querySelectorAll('button')[0]?.focus();
  }
  desenhar();
  return { el: h('div', { class: 'bancada-hash' }, pedido, h('div', { class: 'hs-moldura', role: 'region', tabindex: '0', 'aria-label': L('Tabela hash', 'Hash table') }, grade),
    h('p', { class: 'small' }, L('Cliques: ', 'Clicks: '), cont), ret), pronta: () => feita };
}

// =====================================================================
// 12. Barras: ordenar trocando duas barras de lugar. def.valores; def.limite (máximo de trocas, opcional).
//     Seleção: o primeiro toque marca, o segundo troca. Meta: crescente dentro do limite.
// =====================================================================
function barras(def, ctx) {
  let v = [...def.valores], sel = null, trocas = 0, feita = false;
  const max = Math.max(...v);
  const caixa = h('ol', { class: 'br-caixa', 'aria-label': L('Barras para ordenar', 'Bars to sort') });
  const cont = h('strong', {}, '0');
  const ret = h('p', { class: 'small', 'aria-live': 'polite' });
  const bDe = h('button', { class: 'btn alt mini', type: 'button', onclick: () => { v = [...def.valores]; sel = null; trocas = 0; limpar(ret); desenhar(); } }, L('Recomeçar', 'Start over'));
  const ordenada = () => v.every((x, i) => i === 0 || v[i - 1] <= x);
  function desenhar(foco = null) {
    limpar(caixa).append(v.map((x, i) => h('li', { class: 'br-col' },
      h('button', { type: 'button', class: `br-barra${sel === i ? ' sel' : ''}`, 'aria-pressed': sel === i ? 'true' : 'false', disabled: feita ? true : null, onclick: () => tocar(i),
        'aria-label': L(`Posição ${i}, valor ${x}`, `Position ${i}, value ${x}`) },
        h('span', { class: 'br-fill', style: `height:${Math.round(18 + 82 * x / max)}%` }), h('span', { class: 'br-v' }, x)))));
    cont.textContent = String(trocas);
    if (foco != null) caixa.querySelectorAll('button')[foco]?.focus();
  }
  function tocar(i) {
    if (sel === null) { sel = i; som('clique'); ret.textContent = L(`Marcada a posição ${i} (${v[i]}). Escolha com quem trocar.`, `Position ${i} (${v[i]}) marked. Pick who to swap with.`); desenhar(i); return; }
    if (sel === i) { sel = null; ret.textContent = L('Desmarcada.', 'Unmarked.'); desenhar(i); return; }
    [v[sel], v[i]] = [v[i], v[sel]]; trocas++; som('mover');
    ret.textContent = L(`Trocou as posições ${sel} e ${i}: ${v.join(', ')}.`, `Swapped positions ${sel} and ${i}: ${v.join(', ')}.`);
    sel = null;
    if (ordenada()) {
      if (!def.limite || trocas <= def.limite) { feita = true; som('ok'); ret.textContent = L(`Em ordem com ${trocas} ${trocas === 1 ? 'troca' : 'trocas'}.`, `Sorted with ${trocas} ${trocas === 1 ? 'swap' : 'swaps'}.`); desenhar(); ctx.aoMeta(); return; }
      som('erro'); ctx.aoErro?.(`barras:${trocas}`);
      ret.textContent = L(`Em ordem, mas com ${trocas} trocas; a meta é no máximo ${def.limite}. Dica: leve o menor de todos direto para a primeira posição, depois o segundo menor…`, `Sorted, but with ${trocas} swaps; the goal is at most ${def.limite}. Tip: move the smallest straight to the first position, then the second smallest…`);
    }
    desenhar(i);
  }
  desenhar();
  return { el: h('div', { class: 'bancada-barras' },
    h('p', { class: 'small' }, L('Toque numa barra e depois em outra para trocá-las de lugar. ', 'Tap one bar and then another to swap them. '), def.limite ? h('strong', {}, L(`Meta: em ordem crescente com no máximo ${def.limite} trocas.`, `Goal: ascending order with at most ${def.limite} swaps.`)) : null),
    h('div', { class: 'br-moldura', role: 'region', tabindex: '0', 'aria-label': L('Barras', 'Bars') }, caixa),
    h('p', { class: 'placar-mov' }, L('Trocas: ', 'Swaps: '), cont, ' ', bDe), ret), pronta: () => feita };
}

// =====================================================================
// 13. Intercalar: duas pilhas já ordenadas; tirar sempre o menor da frente (o passo do merge sort).
//     def.a, def.b: listas crescentes. Pegar o maior é um erro explicado; a meta é a lista toda intercalada.
// =====================================================================
function intercalar(def, ctx) {
  const a = [...def.a], b = [...def.b], out = [];
  let feita = false;
  const ret = h('p', { class: 'small', 'aria-live': 'polite' });
  const area = h('div', { class: 'ic-area' });
  function col(nome, lista, lado) {
    return h('div', { class: 'ic-col' }, h('p', { class: 'ic-nome' }, nome),
      h('ol', { class: 'ic-lista' }, lista.map((x, k) => h('li', { class: k === 0 ? 'ic-frente' : '' }, x))),
      h('button', { class: 'btn alt', type: 'button', disabled: feita || !lista.length ? true : null, onclick: () => pegar(lado) }, lista.length ? L(`Pegar ${lista[0]}`, `Take ${lista[0]}`) : L('Vazia', 'Empty')));
  }
  function desenhar(foco) {
    limpar(area).append(col(L('Metade esquerda', 'Left half'), a, 'a'), col(L('Metade direita', 'Right half'), b, 'b'),
      h('div', { class: 'ic-col ic-out' }, h('p', { class: 'ic-nome' }, L('Resultado', 'Result')), h('ol', { class: 'ic-lista' }, out.map(x => h('li', {}, x)))));
    if (foco) area.querySelectorAll('.btn:not([disabled])')[0]?.focus();
  }
  function pegar(lado) {
    const meu = lado === 'a' ? a : b, outro = lado === 'a' ? b : a;
    if (outro.length && outro[0] < meu[0]) {
      som('erro'); ctx.aoErro?.('intercalar');
      ret.textContent = L(`${outro[0]} é menor que ${meu[0]}: o resultado precisa do menor primeiro. Compare só as duas frentes.`, `${outro[0]} is smaller than ${meu[0]}: the result needs the smallest first. Compare only the two fronts.`);
      return;
    }
    out.push(meu.shift()); som('mover');
    ret.textContent = L(`${out.at(-1)} foi para o resultado.`, `${out.at(-1)} went to the result.`);
    if (!a.length && !b.length) { feita = true; som('ok'); ret.textContent = L(`Intercaladas: ${out.join(', ')}. Cada item foi comparado no máximo uma vez com a outra frente.`, `Merged: ${out.join(', ')}. Each item was compared at most once with the other front.`); desenhar(); ctx.aoMeta(); return; }
    desenhar(true);
  }
  desenhar();
  return { el: h('div', { class: 'bancada-intercalar' }, h('p', { class: 'small' }, L('As duas metades já estão em ordem. Pegue sempre a menor das duas frentes.', 'Both halves are already sorted. Always take the smaller of the two fronts.')), area, ret), pronta: () => feita };
}

// =====================================================================
// 14. Percurso: um desenho de nós e ligações (árvore ou grafo); tocar os nós na ordem pedida.
//     def.nos: [{ id, x, y }] (x, y de 0 a 100); def.arestas: [[a, b, peso?]]; def.dirigido;
//     def.ordem: ids na ordem certa; def.fb: { id: texto } explica um toque fora de hora (opcional).
// =====================================================================
function percurso(def, ctx) {
  let k = 0, feita = false;
  const pos = Object.fromEntries(def.nos.map(n => [n.id, n]));
  const W = 100, H = def.altura || 60;
  const marcador = def.dirigido ? s('defs', {}, s('marker', { id: `seta${++serial}`, viewBox: '0 0 10 10', refX: '10', refY: '5', markerWidth: '6', markerHeight: '6', orient: 'auto-start-reverse' }, s('path', { d: 'M0 0L10 5L0 10z', class: 'pc-ponta' }))) : null;
  const idSeta = def.dirigido ? `seta${serial}` : null;
  const linhas = def.arestas.map(([a, b, w]) => {
    const A = pos[a], B = pos[b];
    const dx = B.x - A.x, dy = B.y * H / 100 - A.y * H / 100, d = Math.hypot(dx, dy) || 1, r = 5.2;
    const x1 = A.x + dx / d * r, y1 = A.y * H / 100 + dy / d * r, x2 = B.x - dx / d * r, y2 = B.y * H / 100 - dy / d * r;
    return [s('line', { x1, y1, x2, y2, class: 'pc-aresta', 'marker-end': idSeta ? `url(#${idSeta})` : null }),
      w != null ? s('text', { x: (A.x + B.x) / 2, y: (A.y + B.y) / 2 * H / 100 - 1.4, class: 'pc-peso' }, String(w)) : null];
  });
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'pc-svg', 'aria-hidden': 'true', focusable: 'false' }, marcador, linhas);
  const botoes = def.nos.map(n => h('button', { type: 'button', class: 'pc-no', style: `left:${n.x}%;top:${n.y}%`, onclick: () => tocar(n.id),
    'aria-label': L(`Nó ${n.id}`, `Node ${n.id}`) }, n.id));
  const quadro = h('div', { class: 'pc-quadro', style: `aspect-ratio:${W}/${H}` }, svg, botoes);
  const seq = h('p', { class: 'pc-seq' });
  const ret = h('p', { class: 'small', 'aria-live': 'polite' });
  const viz = {};
  def.arestas.forEach(([a, b, w]) => { (viz[a] ||= []).push(`${b}${w != null ? ` (${w})` : ''}`); if (!def.dirigido) (viz[b] ||= []).push(`${a}${w != null ? ` (${w})` : ''}`); });
  const descr = h('details', { class: 'pc-descr' }, h('summary', {}, L('Ligações em texto', 'Links as text')),
    h('ul', {}, def.nos.map(n => h('li', {}, h('b', {}, n.id), ' → ', (viz[n.id] || []).join(', ') || L('nenhuma', 'none')))));
  function desenhar() {
    botoes.forEach((b, i) => { const id = def.nos[i].id, j = def.ordem.indexOf(id); const feito = j > -1 && j < k; b.classList.toggle('feito', feito); b.disabled = feita; b.setAttribute('aria-label', `${L('Nó', 'Node')} ${id}${feito ? L(`, ${j + 1}º da ordem`, `, number ${j + 1} in the order`) : ''}`); });
    limpar(seq).append(L('Sua ordem: ', 'Your order: '), h('strong', {}, k ? def.ordem.slice(0, k).join(' → ') : '—'));
  }
  function tocar(id) {
    if (feita) return;
    if (def.ordem.slice(0, k).includes(id)) { ret.textContent = L(`${id} já entrou na ordem.`, `${id} is already in the order.`); return; }
    if (id !== def.ordem[k]) {
      som('erro'); ctx.aoErro?.(`percurso:${id}`);
      ret.textContent = (def.fb && def.fb[id] && tx(def.fb[id])) || L(`Ainda não é a vez do ${id}.`, `It's not ${id}'s turn yet.`);
      return;
    }
    k++; som('passo'); ret.textContent = L(`${id} é o ${k}º.`, `${id} is number ${k}.`);
    if (k === def.ordem.length) { feita = true; som('ok'); ret.textContent = L(`Ordem completa: ${def.ordem.join(' → ')}.`, `Order complete: ${def.ordem.join(' → ')}.`); desenhar(); ctx.aoMeta(); return; }
    desenhar();
  }
  desenhar();
  return { el: h('div', { class: 'bancada-percurso' }, h('div', { class: 'pc-moldura' }, quadro), descr, seq, ret), pronta: () => feita };
}

// =====================================================================
// 15. Mochila: escolher itens com peso e valor sem passar da capacidade. def.capacidade; def.itens: [{ nome, peso, valor }];
//     def.meta: valor mínimo a alcançar (o ótimo, calculado no Python).
// =====================================================================
function mochila(def, ctx) {
  const marc = def.itens.map(() => false);
  let feita = false;
  const tot = h('p', { class: 'mc-tot', 'aria-live': 'polite' });
  const ret = h('p', { class: 'small', 'aria-live': 'polite' });
  const lista = h('ul', { class: 'mc-itens' }, def.itens.map((it, i) => h('li', {}, h('label', { class: 'mc-item' },
    h('input', { type: 'checkbox', onchange: e => { marc[i] = e.target.checked; som('clique'); conta(); } }),
    h('span', { class: 'mc-nome' }, tx(it.nome)), h('span', { class: 'mc-num' }, L(`${it.peso} kg · valor ${it.valor}`, `${it.peso} kg · value ${it.valor}`))))));
  function conta() {
    const p = def.itens.reduce((s, it, i) => s + (marc[i] ? it.peso : 0), 0), v = def.itens.reduce((s, it, i) => s + (marc[i] ? it.valor : 0), 0);
    limpar(tot).append(L('Peso: ', 'Weight: '), h('strong', { class: p > def.capacidade ? 'mc-passou' : '' }, `${p}/${def.capacidade} kg`), L(' · Valor: ', ' · Value: '), h('strong', {}, String(v)), h('span', { class: 'small' }, L(` · meta: ${def.meta}`, ` · goal: ${def.meta}`)));
    return { p, v };
  }
  const conferir = h('button', { class: 'btn alt', type: 'button', onclick: () => {
    const { p, v } = conta();
    if (p > def.capacidade) { som('erro'); ctx.aoErro?.('mochila:peso'); ret.textContent = L(`Passou ${p - def.capacidade} kg da capacidade: o bote afunda.`, `${p - def.capacidade} kg over capacity: the boat sinks.`); return; }
    if (v < def.meta) { som('erro'); ctx.aoErro?.(`mochila:${v}`); ret.textContent = L(`Cabe, mas vale ${v}. Dá para chegar a ${def.meta}: experimente trocar um item grande por dois menores (ou o contrário).`, `It fits, but it's worth ${v}. You can reach ${def.meta}: try swapping one big item for two smaller ones (or the other way round).`); return; }
    if (!feita) { feita = true; som('ok'); ret.textContent = L(`Valor ${v} com ${p} kg: o melhor possível.`, `Value ${v} with ${p} kg: the best possible.`); lista.querySelectorAll('input').forEach(x => { x.disabled = true; }); conferir.disabled = true; ctx.aoMeta(); }
  } }, t('conferir'));
  conta();
  return { el: h('div', { class: 'bancada-mochila' }, h('p', { class: 'small' }, L(`Capacidade do bote: ${def.capacidade} kg.`, `Boat capacity: ${def.capacidade} kg.`)), lista, tot, h('div', { class: 'acoes esq' }, conferir), ret), pronta: () => feita };
}

// =====================================================================
// 16. Grade: percorrer uma matriz (linha a linha, em cobra, na diagonal, em espiral) tocando a próxima gaveta.
//     def.linhas, def.colunas; def.ordem: [[i, j]] na ordem certa; def.pseudo: linhas do pseudocódigo;
//     def.linhaPasso: a linha do pseudocódigo que abre cada gaveta; def.regra: o lembrete da regra num toque errado.
//     As ordens vêm do Python (ferramentas/mundo_03_grade.py), que roda os percursos de verdade.
// =====================================================================
function grade(def, ctx) {
  const L_ = def.linhas, C_ = def.colunas, N = L_ * C_;
  let k = 0, feita = false, errosAqui = 0, foco = 0, ultimoErro = null;
  const vez = {};  // "i,j" -> posição na ordem (0…N−1)
  def.ordem.forEach(([i, j], n) => { vez[`${i},${j}`] = n; });
  const rotulo = (i, j) => L(`Gaveta linha ${i}, coluna ${j}`, `Drawer row ${i}, column ${j}`);
  // o rastro liga as gavetas vizinhas; os saltos (linha a linha, diagonal) ficam tracejados e apagados
  const trilha = s('path', { class: 'gr-trilha', d: '', 'vector-effect': 'non-scaling-stroke' });
  const saltos = s('path', { class: 'gr-salto', d: '', 'vector-effect': 'non-scaling-stroke' });
  const svg = s('svg', { class: 'gr-svg', viewBox: `0 0 ${C_} ${L_}`, preserveAspectRatio: 'none', 'aria-hidden': 'true', focusable: 'false' }, saltos, trilha);
  const celulas = [];
  for (let i = 0; i < L_; i++) for (let j = 0; j < C_; j++) {
    const b = h('button', { type: 'button', class: 'gr-gaveta', tabindex: i + j === 0 ? '0' : '-1', 'data-i': i, 'data-j': j,
      'data-coord': `${i},${j}`, onclick: () => tocar(i, j), onkeydown: e => mover(e, i, j) },
    h('span', { class: 'gr-num' }), h('span', { class: 'gr-puxador', 'aria-hidden': 'true' }));
    celulas.push(b);
  }
  const parede = h('div', { class: 'gr-parede', role: 'group', 'aria-label': L(`Parede de gavetas, ${L_} linhas por ${C_} colunas. Use as setas para andar e Enter para abrir.`, `Wall of drawers, ${L_} rows by ${C_} columns. Use the arrow keys to move and Enter to open.`),
    style: `grid-template-columns:repeat(${C_},1fr);aspect-ratio:${C_}/${L_}` }, svg, celulas);
  // m[i][j], cada atribuição "x ← …" e cada expressão (L − 1, esq ≤ dir, 0 ≤ j < C) não quebram no meio
  const pedacos = txt => txt.split(/(m\[[^\]]+\]\[[^\]]+\]|[\p{L}]+ ← [^;:]+|[\p{L}\d]+(?: [−+≤<] [\p{L}\d]+)+)/u).map((p, n) => (n % 2 ? h('span', { class: 'gr-nw' }, p) : p)).filter(p => p !== '');
  const codigo = h('ol', { class: 'gr-codigo', 'aria-label': L('Pseudocódigo do percurso', 'Pseudocode of the route') }, def.pseudo.map(l => h('li', {}, h('code', {}, pedacos(tx(l))))));
  const vars = h('p', { class: 'gr-vars', 'aria-live': 'off' });
  // no celular o pseudocódigo fica embaixo da grade: esta faixa repete, acima dela, a linha acesa e as variáveis
  const faixa = h('p', { class: 'gr-linha-atual', 'aria-hidden': 'true' });
  const seq = h('p', { class: 'gr-seq' });
  const ret = h('p', { class: 'small', 'aria-live': 'polite' });
  const rever = h('button', { type: 'button', class: 'btn alt gr-rever', hidden: true, onclick: () => reverRota() }, L('Rever a rota', 'Replay the route'));
  const raizEl = h('div', { class: 'bancada-grade' });

  function mover(e, i, j) {
    const d = { ArrowRight: [0, 1], ArrowLeft: [0, -1], ArrowDown: [1, 0], ArrowUp: [-1, 0] }[e.key];
    if (!d && e.key !== 'Home' && e.key !== 'End') return;
    e.preventDefault();
    let ni = i, nj = j;
    if (d) { ni = Math.min(L_ - 1, Math.max(0, i + d[0])); nj = Math.min(C_ - 1, Math.max(0, j + d[1])); }
    else nj = e.key === 'Home' ? 0 : C_ - 1;
    focar(ni * C_ + nj);
  }
  function focar(n) { celulas[foco].tabIndex = -1; foco = n; celulas[n].tabIndex = 0; celulas[n].focus(); }

  function desenhar(ate = k) {
    celulas.forEach((b, n) => {
      const i = Math.floor(n / C_), j = n % C_, pos = vez[`${i},${j}`], aberta = pos < ate;
      b.classList.toggle('aberta', aberta);
      b.classList.toggle('ultima', aberta && pos === ate - 1);
      b.querySelector('.gr-num').textContent = aberta ? String(pos + 1) : '';
      b.setAttribute('aria-label', rotulo(i, j) + (aberta ? L(`, a ${pos + 1}ª aberta`, `, opened ${pos + 1}${pos === 0 ? 'st' : pos === 1 ? 'nd' : pos === 2 ? 'rd' : 'th'}`) : ''));
    });
    let dT = '', dS = '';
    def.ordem.slice(0, ate).forEach(([i, j], n) => {
      const pt = `${j + 0.5} ${i + 0.5}`;
      if (!n) { dT += `M${pt}`; return; }
      const [pi, pj] = def.ordem[n - 1];
      if (Math.abs(pi - i) + Math.abs(pj - j) === 1) dT += `L${pt}`;
      else { dS += `M${pj + 0.5} ${pi + 0.5}L${pt}`; dT += `M${pt}`; }
    });
    trilha.setAttribute('d', dT); saltos.setAttribute('d', dS);
    const lin = ate ? def.linhaPasso[ate - 1] : -1;
    [...codigo.children].forEach((li, n) => { li.classList.toggle('atual', n === lin); if (n === lin) li.setAttribute('aria-current', 'step'); else li.removeAttribute('aria-current'); });
    const d = ate < N ? def.ordem[ate][0] + def.ordem[ate][1] : -1;  // a faixa da gaveta que vem agora
    // a faixa d em andamento só aparece depois do primeiro erro no passo (a dica do Octo vem no segundo)
    if (def.rota === 'diagonal') celulas.forEach((b, n) => b.classList.toggle('gr-faixa', errosAqui >= 1 && Math.floor(n / C_) + n % C_ === d));
    const trechos = () => {
      if (!ate) return [L('nenhuma gaveta aberta ainda', 'no drawer opened yet')];
      const [i, j] = def.ordem[ate - 1], nw = x => h('span', { class: 'gr-nw' }, x);
      const out = [nw(`i = ${i}`), ' · ', nw(`j = ${j}`)];
      if (def.rota === 'diagonal') out.push(' · ', nw(`d = i + j = ${i + j}`));
      if (def.limites) { const [tp, bs, es, dr] = def.limites[ate - 1]; out.push(h('br'), nw(L(`topo = ${tp}`, `top = ${tp}`)), ' · ', nw(L(`base = ${bs}`, `bottom = ${bs}`)), ' · ', nw(L(`esq = ${es}`, `left = ${es}`)), ' · ', nw(L(`dir = ${dr}`, `right = ${dr}`))); }
      return out;
    };
    limpar(vars).append(h('code', {}, trechos()));
    limpar(faixa).append(lin >= 0 ? h('code', { class: 'gr-la-linha' }, pedacos(tx(def.pseudo[lin]).trim())) : null, h('code', { class: 'gr-la-vars' }, trechos()));
    limpar(seq).append(L(`Abertas ${ate} de ${N}: `, `Opened ${ate} of ${N}: `), h('strong', {}, ate ? def.ordem.slice(0, ate).map(([i, j]) => `(${i},${j})`).join(' → ') : '—'));
  }

  function tocar(i, j) {
    if (feita) return;
    const pos = vez[`${i},${j}`];
    celulas.forEach(c => c.classList.remove('gr-dica'));
    if (pos < k) { ret.textContent = L(`A gaveta (${i},${j}) já foi aberta: cada uma, uma vez só.`, `Drawer (${i},${j}) is already open: each one only once.`); return; }
    if (pos !== k) {
      // o mesmo toque errado repetido (ou um duplo clique) conta uma vez só
      if (ultimoErro !== `${k}:${i},${j}`) { som('erro'); ctx.aoErro?.(`grade:${def.rota}:${i},${j}`); errosAqui++; ultimoErro = `${k}:${i},${j}`; }
      const [ci, cj] = def.ordem[k];
      const regra = def.limites && def.limites[k][2] > 0 ? def.regraDentro : def.regra;  // na espiral, do segundo anel em diante
      let msg = `${L(`Ainda não é a vez da (${i},${j}).`, `It's not (${i},${j})'s turn yet.`)} ${tx(regra)}`;
      if (def.rota === 'diagonal') desenhar();
      if (errosAqui >= 2) { celulas[ci * C_ + cj].classList.add('gr-dica'); msg += ' ' + L(`Octo acendeu de leve a próxima gaveta: a (${ci},${cj}).`, `Octo has dimly lit the next drawer: (${ci},${cj}).`); }
      ret.textContent = msg;
      return;
    }
    k++; errosAqui = 0; ultimoErro = null; som('passo');
    if (k === N) {
      feita = true; som('ok'); desenhar();
      celulas.forEach(c => { c.setAttribute('aria-disabled', 'true'); });
      limpar(ret).append(L(`Rota completa: ${N} aberturas, cada gaveta uma vez só. Esta rota custa `, `Route complete: ${N} openings, each drawer exactly once. This route costs `),
        h('span', { class: 'gr-nw' }, L('O(L × C)', 'O(R × C)')), L(', como as outras.', ', like the others.'));
      rever.hidden = false;
      ctx.aoMeta();
      return;
    }
    ret.textContent = L(`(${i},${j}) é a ${k}ª.`, `(${i},${j}) is number ${k}.`);
    desenhar();
  }

  let revendo = false;
  async function reverRota() {
    if (revendo) return;
    revendo = true; rever.setAttribute('aria-disabled', 'true');  // sem disabled: o foco fica no botão
    ret.textContent = L('Revendo a rota…', 'Replaying the route…');
    const parado = document.documentElement.classList.contains('sem-movimento');
    if (!parado) for (let n = 0; n <= N; n++) { if (!raizEl.isConnected && n) break; desenhar(n); if (n) som('passo'); await espera(260); }
    desenhar(N);
    ret.textContent = L(`Rota revista. A ordem completa está em “Abertas ${N} de ${N}”.`, `Route replayed. The full order is under “Opened ${N} of ${N}”.`);
    revendo = false; rever.removeAttribute('aria-disabled');
  }

  desenhar();
  raizEl.append(
    h('div', { class: 'gr-mesa' },
      h('div', { class: 'gr-lado-parede', style: `--cols:${C_}` }, h('p', { class: 'gr-rota' }, h('span', { class: 'gr-tag' }, tx(def.nome)), ' ', `${L_} × ${C_}`), faixa, parede, ret),
      h('div', { class: 'gr-lado-codigo' }, codigo, vars)),
    seq, h('div', { class: 'acoes esq' }, rever));
  return { el: raizEl, pronta: () => feita };
}

const TIPOS = { tabela, classificar, ordenar, rastrear, contar, crescimento, vetor, lista, busca, pilha, hash, barras, intercalar, percurso, mochila, grade };
export const tiposBancada = Object.keys(TIPOS);

export function criarBancada(def, ctx = {}) {
  const fn = TIPOS[def.tipo];
  if (!fn) throw new Error(`bancada desconhecida: ${def.tipo}`);
  const b = fn(def, { aoMeta: () => {}, ...ctx });
  b.el.classList.add('bancada-corpo');
  return b;
}
