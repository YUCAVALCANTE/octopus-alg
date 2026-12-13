// Octopus.alg: entrada do jogo, no formato do Coral.py e do Silk.web.
// O endereço raiz abre o jogo: cena viva do Octo, cartão "Começar a jornada", nível, XP e sequência, e o mapa
// com os 12 mundos (os que ainda não chegaram aparecem travados, com as aulas previstas).
// Telas: #/ (início e mapa), #/licao/<id>, #/revisao, #/caderno, #/colecao, #/diagnostico, #/certificado.
import { t, tx, L, setLang, getLang } from './i18n.js';
import { h, s, anunciar, limpar, rico, octoVivo, reagir } from './ui.js';
import * as E from './estado.js';
import { abrirLicao, nomeNivel } from './licao.js';
import { nivelPorXP, calibracao } from './logica.js';
import { cartaoRevisao, telaRevisao, itensDevidos } from './revisao.js';
import { secaoConquistas, calcularConquistas } from './conquistas.js';
import { iniciarConta, botaoConta } from './conta.js';
import { iniciarMetricas } from './metricas.js';
import { telaCertificado, cursoCompleto } from './certificado.js';
import { som, ligarSom, somLigado } from './audio.js';

const raiz = document.getElementById('app');
const CHAVE_IDIOMA = 'code-fauna-idioma'; // a mesma da ementa e do hub: o idioma acompanha a pessoa
let C = null, encerrarTela = null;

async function carregarConteudo() {
  const base = new URL('../../conteudo/', import.meta.url);
  const pega = async u => { const r = await fetch(new URL(u, base)); if (!r.ok) throw new Error(u); return r.json(); };
  const j = await pega('mundos.json');
  const jogaveis = j.mundos.filter(m => m.jogavel);
  const ordem = jogaveis.flatMap(m => [...m.licoes, m.desafio]);
  const licoes = Object.fromEntries(await Promise.all(ordem.map(async id => [id, await pega(`licoes/${id}.json`)])));
  return { mundos: j.mundos, licoes, ordem };
}

function aplicarAjustes() {
  const a = E.estado().ajustes;
  const reduz = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.toggle('texto-maior', !!a.textoMaior);
  document.documentElement.classList.toggle('alto-contraste', !!a.contraste);
  document.documentElement.classList.toggle('sem-movimento', a.animacoes === false || (a.animacoes == null && reduz));
  ligarSom(a.sons !== false);
}

function idiomaInicial() {
  const url = new URLSearchParams(location.search).get('lang');
  if (url === 'pt' || url === 'en') return url;
  const a = E.estado().ajustes.idioma;
  if (a) return a;
  try { const v = localStorage.getItem(CHAVE_IDIOMA); if (v === 'pt' || v === 'en') return v; } catch { /* sem armazenamento */ }
  return /^pt/i.test(navigator.language || '') ? 'pt' : 'en';
}

function trocarIdioma(l) {
  setLang(l);
  E.ajustar('idioma', l);
  try { localStorage.setItem(CHAVE_IDIOMA, l); } catch { /* sem armazenamento */ }
  montarTopo();
  rota();
}

// ---------- estado derivado ----------
const feita = id => E.concluida(id);
const totalFeitas = () => C.ordem.filter(feita).length;
// Uma lição abre quando a anterior foi concluída (a primeira está sempre aberta)
const liberada = id => { const i = C.ordem.indexOf(id); return i <= 0 || feita(C.ordem[i - 1]); };
const proxima = () => C.ordem.find(id => !feita(id)) || null;
const mundoDe = id => C.mundos.find(m => m.jogavel && (m.licoes.includes(id) || m.desafio === id));
const rotuloMundo = m => `${t('mundo', { n: m.numero })} · ${tx(m.titulo)}`;

// ---------- topo ----------
const ICONE_SOM = on => s('svg', { viewBox: '0 0 24 24', 'aria-hidden': 'true', class: 'ic' },
  s('path', { d: 'M4 9h4l5-4v14l-5-4H4z', fill: 'currentColor' }),
  on ? s('path', { d: 'M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12', fill: 'none', stroke: 'currentColor', 'stroke-width': 2, 'stroke-linecap': 'round' })
    : s('path', { d: 'M16 9l5 6M21 9l-5 6', fill: 'none', stroke: 'currentColor', 'stroke-width': 2, 'stroke-linecap': 'round' }));
function montarTopo() {
  const topo = document.getElementById('topo');
  const st = E.estado();
  const btnSom = h('button', { class: 'botao-icone', type: 'button', 'aria-pressed': String(somLigado()), 'aria-label': t('sons'), title: t('sons'), onclick: () => {
    const v = !somLigado(); ligarSom(v); E.ajustar('sons', v); btnSom.setAttribute('aria-pressed', String(v)); limpar(btnSom).append(ICONE_SOM(v)); if (v) som('ok');
  } }, ICONE_SOM(somLigado()));
  limpar(topo).append(h('div', { class: 'envelope topo-linha' },
    h('a', { class: 'voltar-cf', href: '/code-fauna/', 'aria-label': L('Voltar para a Code Fauna', 'Back to Code Fauna') }, h('span', { 'aria-hidden': 'true' }, '<'), h('span', { class: 'vt', 'aria-hidden': 'true' }, ' Code Fauna')),
    h('a', { class: 'marca', href: '#/', 'aria-label': 'Octopus.alg' }, s('svg', { viewBox: '0 0 64 64', class: 'marca-icone', 'aria-hidden': 'true' }, s('use', { href: '#icone-app' })), h('span', { class: 'marca-txt', 'aria-hidden': 'true' }, 'Octopus', h('b', {}, '.alg'))),
    h('div', { class: 'controles' },
      h('span', { class: 'pilula xp-pil', title: 'XP' }, h('b', {}, String(st.xp || 0)), ' XP'),
      h('span', { class: 'pilula seq-pil', title: L('Dias seguidos', 'Day streak') }, s('svg', { viewBox: '0 0 24 24', 'aria-hidden': 'true', class: 'ic' }, s('path', { d: 'M12 2c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-4 2-5 0 2 1 3 2 3 0-4-1-6 1-9z', fill: 'currentColor' })),
        h('b', {}, String(E.sequencia())), h('span', { class: 'visualmente-oculto' }, L(' dias seguidos', ' day streak'))),
      btnSom,
      h('button', { class: 'botao-icone', type: 'button', 'aria-label': t('ajustes'), title: t('ajustes'), onclick: abrirAjustes },
        s('svg', { viewBox: '0 0 24 24', 'aria-hidden': 'true', class: 'ic' }, s('path', { d: 'M12 8.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7zM19.4 13a7.5 7.5 0 0 0 0-2l2-1.6-2-3.4-2.4 1a7.6 7.6 0 0 0-1.7-1L15 3.5h-4L10.7 6a7.6 7.6 0 0 0-1.7 1l-2.4-1-2 3.4L6.6 11a7.5 7.5 0 0 0 0 2l-2 1.6 2 3.4 2.4-1c.5.4 1.1.7 1.7 1l.3 2.5h4l.3-2.5c.6-.3 1.2-.6 1.7-1l2.4 1 2-3.4z', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linejoin': 'round' }))),
      botaoConta(),
      h('div', { class: 'idioma', role: 'group', 'aria-label': 'Idioma / Language' },
        ['pt', 'en'].map(l => h('button', { type: 'button', 'aria-pressed': String(getLang() === l), onclick: () => trocarIdioma(l) }, l.toUpperCase()))))));
}

function abrirAjustes() {
  const a = E.estado().ajustes;
  const voltar = document.activeElement;
  const caixa = (rotulo, valor, aoMudar) => h('label', { class: 'ajuste' },
    h('input', { type: 'checkbox', checked: valor, onchange: e => { aoMudar(e.target.checked); aplicarAjustes(); montarTopo(); } }), h('span', {}, rotulo));
  let confirmar = false;
  const apagar = h('button', { class: 'btn perigo mini', type: 'button', onclick: () => {
    if (!confirmar) { confirmar = true; apagar.textContent = t('apagarQ'); return; }
    E.limparProgresso(); anunciar(t('apagado')); fechar(); montarTopo(); rota();
  } }, t('apagarProgresso'));
  const fechar = () => { dlg.close(); dlg.remove(); if (voltar?.isConnected) voltar.focus?.(); };
  const dlg = h('dialog', { class: 'ajustes', 'aria-labelledby': 'aj-t' },
    h('div', { class: 'aj-cab' }, h('h2', { id: 'aj-t' }, t('ajustes')), h('button', { class: 'botao-icone', type: 'button', 'aria-label': t('fechar'), onclick: () => fechar() }, '✕')),
    caixa(t('sons'), a.sons !== false, v => E.ajustar('sons', v)),
    caixa(t('textoMaior'), !!a.textoMaior, v => E.ajustar('textoMaior', v)),
    caixa(t('contraste'), !!a.contraste, v => E.ajustar('contraste', v)),
    caixa(t('animacoes'), !document.documentElement.classList.contains('sem-movimento'), v => E.ajustar('animacoes', v)),
    caixa(L('Métricas anônimas', 'Anonymous metrics'), a.metricas !== false, v => E.ajustar('metricas', v)),
    h('p', { class: 'small aj-nota' }, L('Contam, sem nome nem conta, em que passo as pessoas param e que erro mais confunde, para melhorar as lições. Nada do que você digita é enviado. Com “Não rastrear” ligado no navegador, nada sai.', 'They count, with no name or account, where people stop and which mistake confuses most, to improve the lessons. Nothing you type is sent. With “Do Not Track” on in your browser, nothing is sent.')),
    h('hr'), apagar);
  dlg.addEventListener('cancel', e => { e.preventDefault(); fechar(); });
  document.body.append(dlg);
  dlg.showModal();
}

// ---------- cena do início: o recife-labirinto com os 12 mundos ----------
// Cada mundo é um nó da rede; os nós acendem conforme os mundos são concluídos e o Octo nada até o mundo atual.
const NOS = [[70, 300], [150, 236], [236, 286], [300, 200], [392, 250], [452, 160], [372, 98], [270, 128], [176, 120], [104, 170], [36, 96], [130, 44]];
function cenaInicio() {
  const atual = proxima();
  const mAtual = atual ? mundoDe(atual) : C.mundos.filter(m => m.jogavel).pop();
  const kAtual = C.mundos.indexOf(mAtual);
  const svg = s('svg', { viewBox: '0 0 500 360', class: 'cena-rede', 'aria-hidden': 'true' });
  const defs = s('defs', {}, s('radialGradient', { id: 'luz-no' }, s('stop', { offset: '0', 'stop-color': '#FBEEF3' }), s('stop', { offset: '1', 'stop-color': '#F08FB0', 'stop-opacity': '0' })));
  svg.append(defs);
  // algas e areia
  svg.append(s('path', { d: 'M0 330C80 312 160 340 250 326S420 300 500 320V360H0Z', fill: '#3A1F4A' }),
    ...[[20, 340], [470, 330], [430, 345], [60, 350]].map(([x, y], k) => s('path', { class: `alga a${k}`, d: `M${x} ${y}c-10-30 12-50 0-80 -8-20 6-34 4-50`, fill: 'none', stroke: k % 2 ? '#3FB8AF' : '#2E8F88', 'stroke-width': 5, 'stroke-linecap': 'round', opacity: 0.7 })));
  // caminhos entre os mundos
  for (let k = 0; k < NOS.length - 1; k++) {
    const [x1, y1] = NOS[k], [x2, y2] = NOS[k + 1];
    const m = C.mundos[k];
    const feito = m.jogavel && [...m.licoes, m.desafio].every(feita);
    svg.append(s('line', { x1, y1, x2, y2, class: `rede-fio ${feito ? 'aceso' : ''} ${k >= 3 ? 'futuro' : ''}` }));
  }
  C.mundos.forEach((m, k) => {
    const [x, y] = NOS[k];
    const ids = m.jogavel ? [...m.licoes, m.desafio] : [];
    const n = ids.filter(feita).length;
    const completo = m.jogavel && n === ids.length;
    const g = s('g', { class: `rede-no ${completo ? 'completo' : ''} ${k === kAtual ? 'atual' : ''} ${m.jogavel ? '' : 'travado'}`, transform: `translate(${x} ${y})` });
    if (k === kAtual) g.append(s('circle', { r: 30, fill: 'url(#luz-no)', class: 'halo' }));
    g.append(s('circle', { r: 17 }), s('use', { href: `#g${m.numero}`, x: -10, y: -10, width: 20, height: 20 }));
    if (m.jogavel && !completo && n) g.append(s('circle', { r: 21, class: 'anel', 'stroke-dasharray': `${(n / ids.length) * 132} 132`, transform: 'rotate(-90)' }));
    svg.append(g);
  });
  const octo = octoVivo('cena-octo');
  const [ox, oy] = NOS[Math.max(0, kAtual)];
  const caixa = h('div', { class: 'cena', 'aria-hidden': 'true' }, svg,
    h('div', { class: 'cena-octo-pos', style: `--x:${(ox / 500) * 100}%;--y:${(oy / 360) * 100}%` }, octo),
    ...Array.from({ length: 8 }, (_, k) => h('i', { class: `bolha b${k}` })));
  caixa.addEventListener('pointerenter', () => reagir(octo, 'feliz'));
  return caixa;
}

// ---------- tela inicial + mapa ----------
function telaInicio() {
  const st = E.estado();
  const prox = proxima();
  const def = prox ? C.licoes[prox] : null;
  const m = prox ? mundoDe(prox) : null;
  const nv = nivelPorXP(st.xp || 0);
  const feitas = totalFeitas();
  const comecou = feitas > 0 || Object.values(st.licoes).some(l => l.passo > 0);
  const devidas = itensDevidos(C).length;
  const conq = calcularConquistas(C, st);

  const cartao = h('section', { class: 'cartao-jornada', 'aria-labelledby': 'jr-t' },
    def ? h('p', { class: 'kicker' }, `${rotuloMundo(m)} · ${def.tipo === 'desafio' ? L('Desafio', 'Challenge') : L(`uns ${def.minutos} min`, `about ${def.minutos} min`)}`) : h('p', { class: 'kicker' }, L('Mundos 01 a 04 concluídos', 'Worlds 01 to 04 complete')),
    h('h2', { id: 'jr-t' }, def ? tx(def.titulo) : L('Você chegou ao fim do que já está no ar!', 'You reached the end of what is live!')),
    def ? h('a', { class: 'btn primario grande', href: `#/licao/${prox}` }, comecou ? L('Continuar a jornada', 'Continue the journey') : L('Começar a jornada', 'Start the journey'))
      : h('a', { class: 'btn primario grande', href: '#/certificado' }, L('Ver o certificado', 'See the certificate')),
    h('div', { class: 'nivel-linha' },
      h('p', {}, h('b', {}, L(`Nível ${nv.nivel}`, `Level ${nv.nivel}`)), ' · ', nomeNivel(nv.nivel)),
      h('div', { class: 'barra-xp', role: 'progressbar', 'aria-label': L('XP até o próximo nível', 'XP to next level'), 'aria-valuemin': '0', 'aria-valuemax': String(nv.faixa), 'aria-valuenow': String(nv.dentro) }, h('i', { style: `width:${Math.round((nv.dentro / nv.faixa) * 100)}%` })),
      h('p', { class: 'small' }, L(`${nv.dentro}/${nv.faixa} XP · ${feitas}/${C.ordem.length} lições e desafios`, `${nv.dentro}/${nv.faixa} XP · ${feitas}/${C.ordem.length} lessons and challenges`))),
    h('ul', { class: 'atalhos' },
      h('li', {}, h('a', { class: 'atalho', href: '#/diagnostico' }, L('Já sei um pouco: diagnóstico', 'I know a bit: placement test'))),
      h('li', {}, h('a', { class: 'atalho', href: '#/caderno' }, L('Caderno de conceitos', 'Concept notebook'))),
      h('li', {}, h('a', { class: 'atalho', href: '#/revisao' }, L('Revisão', 'Review'), devidas ? h('span', { class: 'contagem' }, String(Math.min(devidas, 5)), h('span', { class: 'visualmente-oculto' }, L(' para hoje', ' due today'))) : null)),
      h('li', {}, h('a', { class: 'atalho', href: '#/colecao' }, L(`Coleção · ${conq.filter(c => c.ganha).length}/${conq.length}`, `Collection · ${conq.filter(c => c.ganha).length}/${conq.length}`)))));

  limpar(raiz).append(
    h('h1', { class: 'visualmente-oculto', tabindex: '-1' }, L('Octopus.alg: algoritmos e estruturas de dados', 'Octopus.alg: algorithms and data structures')),
    h('section', { class: 'inicio envelope' }, cenaInicio(), cartao),
    cursoCompleto(C) ? h('div', { class: 'envelope' }, h('a', { class: 'faixa-cert', href: '#/certificado' }, L('Você concluiu os quatro mundos! Ver e emitir o certificado', 'You completed all four worlds! View and issue the certificate'))) : null,
    h('div', { class: 'envelope' }, cartaoRevisao(C)),
    secaoMundos(),
    rodape());
}

function secaoMundos() {
  const prox = proxima();
  return h('section', { class: 'mundos envelope', 'aria-labelledby': 'mundos-t' },
    h('h2', { id: 'mundos-t' }, L('Os 12 mundos do arquivo', 'The archive\'s 12 worlds')),
    h('p', { class: 'mundos-lead' }, L('Os quatro primeiros já estão no ar. Os outros chegam aos poucos: dá para ver o que cada um vai ensinar.', 'The first four are live. The others arrive gradually: you can see what each one will teach.')),
    h('ol', { class: 'lista-mundos' }, C.mundos.map(m => {
      if (!m.jogavel) {
        return h('li', { class: 'mundo travado' }, h('details', {},
          h('summary', {}, glifo(m), h('span', { class: 'mundo-nome' }, h('span', { class: 'mundo-n' }, t('mundo', { n: m.numero })), h('b', { lang: 'en' }, m.nome)), h('span', { class: 'selo-breve' }, t('emBreve'))),
          h('div', { class: 'mundo-corpo' }, h('p', {}, tx(m.competencia)),
            h('ul', { class: 'aulas-futuras' }, (m.aulas || []).map(a => h('li', {}, tx(a)))))));
      }
      const ids = [...m.licoes, m.desafio];
      const n = ids.filter(feita).length;
      const aberto = ids.includes(prox);
      return h('li', { class: `mundo ${n === ids.length ? 'completo' : ''}`, style: `--cor-mundo:${m.cor}` }, h('details', { open: aberto || null },
        h('summary', {}, glifo(m), h('span', { class: 'mundo-nome' }, h('span', { class: 'mundo-n' }, t('mundo', { n: m.numero })), h('b', {}, tx(m.titulo))),
          h('span', { class: 'mundo-prog' }, `${n}/${ids.length}`)),
        h('div', { class: 'mundo-corpo' }, h('p', { class: 'mundo-abertura' }, tx(m.abertura)),
          h('ol', { class: 'trilha' }, ids.map(id => itemLicao(id, id === prox))))));
    })));
}
const glifo = m => s('svg', { class: 'mundo-glifo', viewBox: '0 0 32 32', 'aria-hidden': 'true' }, s('use', { href: `#g${m.numero}` }));

function itemLicao(id, atual) {
  const def = C.licoes[id];
  const ok = feita(id), livre = liberada(id);
  const desafio = def.tipo === 'desafio';
  const estado = ok ? L('Concluída', 'Completed') : atual ? L('Próxima', 'Up next') : livre ? L('Liberada', 'Unlocked') : L('Conclua a anterior para abrir', 'Complete the previous one to unlock');
  const icone = h('span', { class: 'trilha-ic', 'aria-hidden': 'true' }, ok ? '✓' : livre ? (desafio ? '★' : '▶') : '🔒');
  const corpo = [icone, h('span', { class: 'trilha-txt' }, desafio ? h('span', { class: 'trilha-tag' }, L('Desafio', 'Challenge')) : null, h('b', {}, tx(def.titulo)),
    h('span', { class: 'trilha-estado' }, estado, ok && E.estado().licoes[id]?.diagnostico ? L(' · pelo diagnóstico', ' · via placement test') : '', !ok && livre ? ` · ${L(`${def.minutos} min`, `${def.minutos} min`)}` : ''))];
  return h('li', { class: `trilha-item ${ok ? 'feita' : ''} ${atual ? 'atual' : ''} ${livre ? '' : 'trancada'} ${desafio ? 'desafio' : ''}` },
    livre ? h('a', { href: `#/licao/${id}` }, ...corpo) : h('span', { class: 'trilha-trancada', 'aria-disabled': 'true' }, ...corpo));
}

function rodape() {
  return h('footer', { class: 'rodape-jogo envelope' },
    h('p', {}, L('Octopus.alg faz parte da Code Fauna: jogos gratuitos e open source para aprender tecnologia.', 'Octopus.alg is part of Code Fauna: free, open-source games to learn technology.')),
    h('p', { class: 'rodape-links' },
      h('a', { href: 'ementa/' }, L('Ementa completa', 'Full syllabus')), ' · ',
      h('a', { href: '/code-fauna/privacidade/' + L('', '#en') }, L('Privacidade', 'Privacy')), ' · ',
      h('a', { href: '/code-fauna/termos/' + L('', '#en') }, L('Termos de uso', 'Terms of use')), ' · ',
      h('a', { href: 'https://github.com/YUCAVALCANTE/octopus-alg' }, 'GitHub')));
}

// ---------- caderno de conceitos ----------
function telaCaderno() {
  const st = E.estado();
  const cal = calibracao(st.previsoes || []);
  const nomes = [t('certeza1'), t('certeza2'), t('certeza3')];
  const blocos = C.mundos.filter(m => m.jogavel).map(m => {
    const ids = [...m.licoes, m.desafio];
    const termos = ids.filter(feita).flatMap(id => (C.licoes[id].cartoes || []).filter(c => c.termo).map(c => c.termo));
    const regras = ids.filter(feita).map(id => C.licoes[id].diario).filter(Boolean);
    return h('section', { class: 'caderno-mundo', style: `--cor-mundo:${m.cor}` },
      h('h2', {}, glifo(m), rotuloMundo(m)),
      termos.length ? h('dl', { class: 'termos' }, termos.flatMap(tm => [h('dt', {}, tx(tm.termo)), h('dd', {}, tx(tm.def))]))
        : h('p', { class: 'vazio-txt' }, L('Página em branco: conclua uma lição deste mundo para as palavras aparecerem aqui.', 'Blank page: complete a lesson in this world for its words to show up here.')),
      regras.length ? h('ul', { class: 'regras' }, regras.map(r => rico(r, 'li'))) : null);
  });
  limpar(raiz).append(h('article', { class: 'pagina envelope' },
    h('a', { class: 'voltar', href: '#/' }, '← ', t('voltarMapa')),
    h('h1', { tabindex: '-1' }, L('Caderno de conceitos', 'Concept notebook')),
    h('p', { class: 'lead' }, L('As palavras e as regras de cada lição concluída, para consultar quando quiser.', 'The words and rules from each completed lesson, to look up whenever you like.')),
    ...blocos,
    h('section', { class: 'cartao calibracao', 'aria-labelledby': 'cal-t' },
      h('h2', { id: 'cal-t' }, L('Suas previsões', 'Your predictions')),
      cal.total ? h('table', { class: 'tab-dados tab-mini' },
        h('caption', {}, L('Acertos por grau de certeza', 'Hits by level of confidence')),
        h('thead', {}, h('tr', {}, [L('Certeza', 'Confidence'), L('Previsões', 'Predictions'), L('Certas', 'Right')].map(c => h('th', { scope: 'col' }, c)))),
        h('tbody', {}, cal.niveis.map((n, k) => h('tr', {}, h('th', { scope: 'row' }, nomes[k]), h('td', { class: 'num' }, n.total), h('td', { class: 'num' }, n.certas)))))
        : h('p', { class: 'vazio-txt' }, L('Antes de cada bancada você faz uma previsão. Aqui aparece o quanto a sua certeza combina com os acertos.', 'Before each bench you make a prediction. This is where you see how well your confidence matches your hits.')),
      cal.surpresas ? h('p', { class: 'small' }, L(`Surpresas que ensinaram (tinha certeza e não era): ${cal.surpresas}.`, `Surprises that taught you (sure, but it wasn't so): ${cal.surpresas}.`)) : null)));
}

function telaColecao() {
  limpar(raiz).append(h('article', { class: 'pagina envelope' },
    h('a', { class: 'voltar', href: '#/' }, '← ', t('voltarMapa')),
    h('h1', { tabindex: '-1' }, L('Coleção', 'Collection')),
    secaoConquistas(C, E.estado())));
}

// ---------- diagnóstico "Já sei um pouco" ----------
// Escolha até onde pular: duas perguntas de cada mundo anterior. Acertando 3 de cada 4, os mundos anteriores ficam concluídos.
function telaDiagnostico(alvo) {
  const jog = C.mundos.filter(m => m.jogavel);
  const k = jog.findIndex(m => m.numero === alvo);
  if (k <= 0) {
    limpar(raiz).append(h('article', { class: 'pagina envelope' },
      h('a', { class: 'voltar', href: '#/' }, '← ', t('voltarMapa')),
      h('h1', { tabindex: '-1' }, L('Já sei um pouco', 'I know a bit')),
      h('p', { class: 'lead' }, L('Se você já estudou algoritmos, pode pular mundos. Responda duas perguntas de cada mundo anterior; acertando 3 de cada 4, eles ficam concluídos e você começa direto no mundo escolhido.', 'If you have studied algorithms before, you can skip worlds. Answer two questions from each earlier world; get 3 out of every 4 right and they are marked complete, so you start straight in the chosen world.')),
      h('ul', { class: 'diag-lista' }, jog.slice(1).map(m => h('li', {}, h('a', { class: 'diag-op', href: `#/diagnostico/${m.numero}` }, glifo(m),
        h('span', {}, h('b', {}, L(`Começar no ${rotuloMundo(m)}`, `Start at ${rotuloMundo(m)}`)), h('span', { class: 'small' }, L(`${(jog.indexOf(m)) * 2} perguntas`, `${jog.indexOf(m) * 2} questions`))))))),
      h('p', { class: 'small' }, L('Errou? Sem problema: nada se perde, e você começa do Mundo 01 com tudo liberado em ordem.', 'Missed some? No problem: nothing is lost, and you start from World 01 in order.'))));
    return null;
  }
  const exs = jog.slice(0, k).flatMap(m => m.licoes.slice(0, 2).map(id => {
    const d = C.licoes[id];
    const ex = (d.exercicios || []).find(e => ['escolha', 'numero'].includes(e.tipo));
    return ex ? { ...ex, _origem: d.titulo, quem: ex.quem || d.quem, pistas: [] } : null;
  })).filter(Boolean);
  let certas = 0;
  return abrirLicao({ id: 'diagnostico', tipo: 'revisao', titulo: { pt: 'Diagnóstico', en: 'Placement test' }, exercicios: exs }, raiz, {
    C, mundo: L('Diagnóstico', 'Placement test'), aoSair: () => { location.hash = '#/'; },
    revisao: {
      aoResponder: (ex, ok) => { if (ok) certas++; },
      aoFim: ({ palco, botao }) => {
        const passou = certas >= Math.ceil(exs.length * 0.75);
        if (passou) {
          const ids = jog.slice(0, k).flatMap(m => [...m.licoes, m.desafio]);
          E.liberarPorDiagnostico(ids, alvo);
          E.ganharXP(10);
        }
        limpar(palco).append(h('section', { class: 'fim-licao' },
          h('p', { class: 'kicker' }, L('Diagnóstico', 'Placement test')),
          h('h2', { tabindex: '-1' }, L(`Você acertou ${certas} de ${exs.length}`, `You got ${certas} of ${exs.length}`)),
          h('p', {}, passou ? L(`Mundos anteriores concluídos. Você começa no Mundo ${alvo}. Se quiser, as lições puladas continuam abertas para rever.`, `Earlier worlds marked complete. You start at World ${alvo}. The skipped lessons stay open if you want to revisit them.`)
            : L('Ainda não deu para pular, e tudo bem: começar do Mundo 01 vai ser rápido para você. As primeiras lições levam poucos minutos.', 'Not enough to skip yet, and that is fine: starting from World 01 will be quick for you. The first lessons take just a few minutes.'))));
        palco.querySelector('h2').focus();
        som(passou ? 'fim' : 'passo');
        botao(passou ? L('Ir para o mapa', 'Go to the map') : L('Começar do Mundo 01', 'Start from World 01'), () => { location.hash = passou ? '#/' : `#/licao/${C.ordem[0]}`; });
      },
    },
  });
}

// ---------- rotas ----------
function rota() {
  encerrarTela?.(); encerrarTela = null;
  document.body.classList.remove('em-foco');
  const [, tela, id] = (location.hash || '').match(/^#\/([\w-]+)(?:\/([\w-]+))?/) || [];
  document.title = t('titulo');
  const voltar = () => { location.hash = '#/'; };
  if (tela === 'licao' && C.licoes[id]) {
    if (!liberada(id)) { location.replace('#/'); return; }
    const def = C.licoes[id], m = mundoDe(id);
    const i = C.ordem.indexOf(id), prox = C.ordem[i + 1];
    document.title = `${tx(def.titulo)} · Octopus.alg`;
    encerrarTela = abrirLicao(def, raiz, { C, mundo: tx(m.titulo), aoSair: () => { montarTopo(); voltar(); }, proxima: prox ? () => { montarTopo(); location.hash = `#/licao/${prox}`; } : null });
  } else if (tela === 'revisao') {
    document.title = `${L('Revisão', 'Review')} · Octopus.alg`;
    encerrarTela = telaRevisao(C, raiz, { aoSair: () => { montarTopo(); voltar(); } });
  } else if (tela === 'diagnostico') {
    document.title = `${L('Diagnóstico', 'Placement test')} · Octopus.alg`;
    encerrarTela = telaDiagnostico(id);
  } else if (tela === 'caderno') {
    document.title = `${L('Caderno de conceitos', 'Concept notebook')} · Octopus.alg`;
    telaCaderno();
  } else if (tela === 'colecao') {
    document.title = `${L('Coleção', 'Collection')} · Octopus.alg`;
    telaColecao();
  } else if (tela === 'certificado') {
    document.title = `${L('Certificado', 'Certificate')} · Octopus.alg`;
    telaCertificado(C, raiz);
  } else telaInicio();
  const foco = raiz.querySelector('h1');
  if (foco) foco.focus({ preventScroll: true });
  scrollTo(0, 0);
}

async function iniciar() {
  E.carregar();
  setLang(idiomaInicial());
  aplicarAjustes();
  montarTopo();
  try { C = await carregarConteudo(); }
  catch { limpar(raiz).append(h('div', { class: 'envelope vazio' }, h('p', {}, t('erroCarregar')), h('button', { class: 'btn primario', type: 'button', onclick: () => location.reload() }, L('Tentar de novo', 'Try again')))); return; }
  addEventListener('hashchange', rota);
  rota();
  iniciarMetricas();
  iniciarConta(() => {
    montarTopo();
    const tela = (location.hash.match(/^#\/([\w-]+)/) || [])[1];
    if (!['licao', 'revisao', 'diagnostico'].includes(tela)) rota();
  });
}
iniciar();
