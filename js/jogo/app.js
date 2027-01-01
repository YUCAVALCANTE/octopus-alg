// Octopus.alg: entrada do jogo, no formato do Coral.py e do Silk.web.
// O endereço raiz abre o jogo: cena viva do Octo, cartão "Começar a jornada", nível, XP e sequência, e o mapa
// com os 12 mundos (os que ainda não chegaram aparecem travados, com as aulas previstas).
// Telas: #/ (início e mapa), #/licao/<id>, #/revisao, #/caderno, #/colecao, #/diagnostico, #/certificado e o
// nível avançado: #/octopolis e #/octopolis/<aNN> (js/octopolis).
import { t, tx, L, setLang, getLang } from './i18n.js';
import { h, s, anunciar, limpar, rico, octoVivo, octoNadando, reagir, movimentoOcto } from './ui.js';
import * as E from './estado.js';
import { abrirLicao, nomeNivel } from './licao.js';
import { nivelPorXP, calibracao } from './logica.js';
import { cartaoRevisao, telaRevisao, itensDevidos } from './revisao.js';
import { secaoConquistas, calcularConquistas } from './conquistas.js';
import { iniciarConta, botaoConta, usuario, telaDeConsulta } from './conta.js';
import { iniciarMetricas } from './metricas.js';
import { telaCertificado, cursoCompleto } from './certificado.js';
import { som, ligarSom, somLigado } from './audio.js';
import { vozDoBicho, ligarVoz, vozLigada } from './voz.js';
import { andarNoMapa } from './caminho.js';
import { ZONAS, metros, oceano, cenaArquivo } from './mar.js';
import { cenaLugar, desenharCabo, boia, ondas } from './cenas.js';
import { telaCidade, faixaCidade, colecaoCidade } from '../octopolis/cidade.js';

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
  // o nível avançado é à parte: se o índice não chegar, o curso abre do mesmo jeito
  const avancado = await pega('avancado/indice.json').catch(() => null);
  return { mundos: j.mundos, licoes, ordem, avancado };
}

document.addEventListener('click', e => { const b = e.target.closest?.('.octo-vivo, .octo-nadando'); if (b) { reagir(b, 'feliz'); vozDoBicho(); } });
function aplicarAjustes() {
  const a = E.estado().ajustes;
  const reduz = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.toggle('texto-maior', !!a.textoMaior);
  document.documentElement.classList.toggle('alto-contraste', !!a.contraste);
  const parado = a.animacoes === false || (a.animacoes == null && reduz);
  document.documentElement.classList.toggle('sem-movimento', parado);
  ligarSom(a.sons !== false);
  ligarVoz(a.somBicho ?? a.sons !== false); // quem já jogava sem som continua sem som
  oceano(!parado);
  movimentoOcto(!parado);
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
// Lições "extra" (acréscimos depois do lançamento): contam no progresso, mas não trancam o que vem depois, não
// desfazem um mundo concluído e não são exigidas para o certificado. Quem já passou delas segue de onde estava.
const extra = id => !!C.licoes[id]?.extra;
const liberada = id => { const i = C.ordem.indexOf(id); for (let k = i - 1; k >= 0; k--) if (!extra(C.ordem[k])) return feita(C.ordem[k]); return true; };
const proxima = () => {
  // quem já começou uma unidade exigida volta para ela
  const comecada = C.ordem.find(id => !extra(id) && !feita(id) && (E.estado().licoes[id]?.passo || 0) > 0 && liberada(id));
  if (comecada) return comecada;
  let frente = -1;
  C.ordem.forEach((id, k) => { if (!extra(id) && feita(id)) frente = k; });
  return C.ordem.find((id, k) => !feita(id) && (!extra(id) || k > frente)) || null;
};
const extraPendente = () => C.ordem.find(id => extra(id) && !feita(id) && liberada(id)) || null;
const mundoDe = id => C.mundos.find(m => m.jogavel && (m.licoes.includes(id) || m.desafio === id));
const rotuloMundo = m => `${t('mundo', { n: m.numero })} · ${tx(m.titulo)}`;

// O que Octópolis (nível avançado) precisa saber do curso
const CURSO = { mundoCompleto: n => { const m = C.mundos.find(x => x.numero === n); return !!m && completo(m); }, cursoCompleto: () => cursoCompleto(C), mundo: n => C.mundos.find(x => x.numero === n), proximaDo: n => idsMundo(C.mundos.find(x => x.numero === n)).find(id => !feita(id)), liberada };

// ---------- topo ----------
const algumSom = () => somLigado() || vozLigada(); // o botão do topo cala tudo; na roda dentada cada um tem o seu
const ICONE_SOM = on => s('svg', { viewBox: '0 0 24 24', 'aria-hidden': 'true', class: 'ic' },
  s('path', { d: 'M4 9h4l5-4v14l-5-4H4z', fill: 'currentColor' }),
  on ? s('path', { d: 'M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12', fill: 'none', stroke: 'currentColor', 'stroke-width': 2, 'stroke-linecap': 'round' })
    : s('path', { d: 'M16 9l5 6M21 9l-5 6', fill: 'none', stroke: 'currentColor', 'stroke-width': 2, 'stroke-linecap': 'round' }));
function montarTopo() {
  const topo = document.getElementById('topo');
  const st = E.estado();
  const btnSom = h('button', { class: 'botao-icone so-largo', type: 'button', 'aria-pressed': String(algumSom()), 'aria-label': t('sons'), title: t('sons'), onclick: () => {
    const v = !algumSom(); ligarSom(v); ligarVoz(v); E.ajustar('sons', v); E.ajustar('somBicho', v); btnSom.setAttribute('aria-pressed', String(v)); limpar(btnSom).append(ICONE_SOM(v)); if (v) som('ok');
  } }, ICONE_SOM(algumSom()));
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
    E.limparProgresso(usuario()?.id); anunciar(t('apagado')); fechar(); montarTopo(); rota();
  } }, usuario() ? L('Apagar meu progresso neste aparelho e na conta', 'Delete my progress on this device and in the account') : t('apagarProgresso'));
  const fechar = () => { dlg.close(); dlg.remove(); if (voltar?.isConnected) voltar.focus?.(); };
  const dlg = h('dialog', { class: 'ajustes', 'aria-labelledby': 'aj-t' },
    h('div', { class: 'aj-cab' }, h('h2', { id: 'aj-t' }, t('ajustes')), h('button', { class: 'botao-icone', type: 'button', 'aria-label': t('fechar'), onclick: () => fechar() }, '✕')),
    caixa(L('Sons do jogo', 'Game sounds'), somLigado(), v => { E.ajustar('somBicho', vozLigada()); E.ajustar('sons', v); }),
    caixa(L('Som do bicho', 'Animal sounds'), vozLigada(), v => { E.ajustar('somBicho', v); if (v) { ligarVoz(true); vozDoBicho(); } }),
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

// ---------- cena do início: o Arquivo submerso ----------
// Cada mundo é uma câmara do arquivo: acende quando o mundo é concluído; a do mundo atual pulsa.
const idsMundo = m => (m.jogavel ? [...m.licoes, m.desafio] : []);
const completo = m => m.jogavel && idsMundo(m).filter(id => !extra(id)).every(feita);
function cenaInicio() {
  const atual = proxima();
  const mAtual = atual ? mundoDe(atual) : null;
  const estados = C.mundos.map(m => completo(m) ? 'acesa' : m === mAtual ? 'atual' : m.jogavel ? 'aberta' : 'fechada');
  const acesas = estados.filter(e => e === 'acesa').length;
  const octo = octoVivo('cena-octo');
  const caixa = h('figure', { class: 'cena' },
    h('div', { class: 'cena-quadro', 'aria-hidden': 'true' }, cenaArquivo(estados),
      h('div', { class: 'cena-octo-pos' }, octo),
      ...Array.from({ length: 8 }, (_, k) => h('i', { class: `bolha b${k}` }))),
    h('figcaption', { class: 'cena-legenda' }, h('b', {}, L('Arquivo submerso', 'Sunken archive')), ' · ',
      L(`${acesas} de 12 câmaras acesas`, `${acesas} of 12 chambers lit`)));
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
    def ? h('p', { class: 'kicker' }, `${rotuloMundo(m)} · ${def.tipo === 'desafio' ? L('Desafio', 'Challenge') : L(`uns ${def.minutos} min`, `about ${def.minutos} min`)}`) : h('p', { class: 'kicker' }, L('Os 12 mundos concluídos', 'All 12 worlds complete')),
    h('h2', { id: 'jr-t' }, def ? tx(def.titulo) : L('O arquivo submerso está todo aceso!', 'The sunken archive is fully lit!')),
    def ? h('a', { class: 'btn primario grande', href: `#/licao/${prox}` }, comecou ? L('Continuar a jornada', 'Continue the journey') : L('Começar a jornada', 'Start the journey'))
      : h('a', { class: 'btn primario grande', href: '#/certificado' }, L('Ver o certificado', 'See the certificate')),
    !def && extraPendente() ? h('p', { class: 'extra-nova' }, h('span', { class: 'trilha-tag' }, L('Missão extra', 'Extra mission')), ' ',
      h('a', { href: `#/licao/${extraPendente()}` }, tx(C.licoes[extraPendente()].titulo)), L(` · ${rotuloMundo(mundoDe(extraPendente()))}`, ` · ${rotuloMundo(mundoDe(extraPendente()))}`)) : null,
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
    cursoCompleto(C) ? h('div', { class: 'envelope' }, h('a', { class: 'faixa-cert', href: '#/certificado' }, L('Você concluiu os 12 mundos! Ver e emitir o certificado', 'You completed all 12 worlds! View and issue the certificate'))) : null,
    h('div', { class: 'envelope' }, cartaoRevisao(C)),
    C.avancado ? h('div', { class: 'envelope' }, faixaCidade(C.avancado, CURSO)) : null,
    secaoMundos(),
    rodape());
  raiz.querySelector('.zona.aqui')?.classList.add('chegou');
  caboDescida();
  andarNoMapa(raiz.querySelector('.octo-aqui'), [...raiz.querySelectorAll('.zona[data-mundo]')].map(el => ({ id: el.dataset.mundo, el: el.querySelector('.zona-cab') })), m?.numero);
}

// O cabo de descida é redesenhado quando a tela muda de tamanho ou as fontes chegam
let medida = 0;
function caboDescida() {
  const lista = raiz.querySelector('.descida');
  if (lista) desenharCabo(lista);
}
const remedir = () => { cancelAnimationFrame(medida); medida = requestAnimationFrame(caboDescida); };
addEventListener('resize', remedir);
document.fonts?.ready.then(remedir);

// ---------- o mapa: a descida em 12 zonas ----------
function secaoMundos() {
  const prox = proxima();
  const fundo = C.mundos.findIndex(m => !completo(m));
  const profAtual = ZONAS[Math.max(0, fundo === -1 ? 11 : fundo)].prof;
  return h('section', { class: 'mundos descida-sec', 'aria-labelledby': 'mundos-t' },
    h('div', { class: 'envelope' },
      h('p', { class: 'kicker' }, L('A descida', 'The descent')),
      h('h2', { id: 'mundos-t' }, L('Os 12 mundos do arquivo, do recife à fossa', 'The archive\'s 12 worlds, from reef to trench')),
      h('p', { class: 'mundos-lead' }, L(`Cada mundo fica mais fundo: do recife raso, a 10 m, até a fossa, a 10.900 m. Os mundos abrem em ordem, e o diagnóstico deixa pular os que você já sabe. Você está a ${metros(profAtual)}.`,
        `Each world lies deeper: from the shallow reef at 10 m down to the trench at 10,900 m. Worlds open in order, and the placement test lets you skip the ones you already know. You are at ${metros(profAtual)}.`))),
    h('div', { class: 'superficie', 'aria-hidden': 'true' }, ondas(), boia()),
    h('ol', { class: 'lista-mundos descida' }, C.mundos.map((m, k) => {
      const z = ZONAS[k];
      const cab = h('div', { class: 'zona-cab' },
        h('div', { class: 'zona-prof', 'aria-hidden': 'true' }, metros(z.prof)),
        h('span', { class: 'vigia', 'aria-hidden': 'true' }, glifo(m)),
        h('div', { class: 'zona-nome' },
          h('h3', {}, h('span', { class: 'mundo-n' }, t('mundo', { n: m.numero }), ' · ', z.nome[L(0, 1)], h('span', { class: 'visualmente-oculto' }, `, ${metros(z.prof)}`)),
            h('b', { lang: m.jogavel ? null : 'en' }, m.jogavel ? tx(m.titulo) : m.nome)),
          m.jogavel ? h('span', { class: 'mundo-prog' }, `${idsMundo(m).filter(id => !extra(id) && feita(id)).length}/${idsMundo(m).filter(id => !extra(id)).length}`) : h('span', { class: 'selo-breve' }, t('emBreve'))));
      if (!m.jogavel) {
        return h('li', { class: 'mundo zona travado', style: `--agua:${z.agua};--agua2:${(ZONAS[k + 1] || z).agua}` }, cenaLugar(k), cab,
          h('details', { class: 'zona-futura' }, h('summary', {}, L('O que este mundo vai ensinar', 'What this world will teach')),
            h('p', {}, tx(m.competencia)), h('ul', { class: 'aulas-futuras' }, (m.aulas || []).map(a => h('li', {}, tx(a))))));
      }
      const ids = idsMundo(m);
      // só a zona em que a pessoa está começa aberta; as outras mostram o lugar, o nome e quanto já foi feito
      const aberta = ids.includes(prox) || (!prox && k === C.mundos.length - 1), alvo = `licoes-${m.numero}`;
      const rotulo = v => v ? L('Recolher as lições', 'Hide the lessons') : L(`Ver as ${ids.length} lições`, `See the ${ids.length} lessons`);
      const zona = h('li', { 'data-mundo': m.numero, class: `mundo zona ${aberta ? '' : 'recolhida'} ${completo(m) ? 'completo' : ''} ${ids.includes(prox) ? 'aqui' : ''}`, style: `--agua:${z.agua};--agua2:${(ZONAS[k + 1] || z).agua};--cor-mundo:${m.cor}` }, cenaLugar(k), cab,
        h('button', { type: 'button', class: 'btn alt mini zona-abre', 'aria-expanded': String(aberta), 'aria-controls': alvo,
          onclick: e => { const v = !zona.classList.toggle('recolhida'); e.currentTarget.setAttribute('aria-expanded', String(v)); e.currentTarget.firstChild.textContent = rotulo(v); caboDescida(); } }, rotulo(aberta), h('span', { class: 'visualmente-oculto' }, `: ${tx(m.titulo)}`)),
        h('p', { class: 'mundo-abertura' }, tx(m.abertura)),
        aberta ? h('div', { class: 'octo-aqui', 'aria-hidden': 'true' }, octoNadando()) : null,
        h('ol', { class: 'trilha perolas', id: alvo }, ids.map((id, i) => itemLicao(id, id === prox, i))));
      return zona;
    })),
    h('p', { class: 'envelope fundo-mar small' }, L('Lá embaixo, a 10.900 m, fica a fossa: o último mundo. Cada mundo concluído acende uma câmara do arquivo.', 'Far below, at 10,900 m, lies the trench: the last world. Every completed world lights a chamber of the archive.'),
      C.avancado ? [' ', h('a', { href: '#/octopolis' }, L('Quer ir além? Visite Octópolis, o nível avançado.', 'Want to go further? Visit Octopolis, the advanced level.'))] : null));
}
const glifo = m => s('svg', { class: 'mundo-glifo', viewBox: '0 0 32 32', 'aria-hidden': 'true' }, s('use', { href: `#g${m.numero}` }));

function itemLicao(id, atual, i = 0) {
  const def = C.licoes[id];
  const ok = feita(id), livre = liberada(id);
  const desafio = def.tipo === 'desafio';
  const estado = ok ? L('Concluída', 'Completed') : atual ? L('Próxima', 'Up next') : livre ? L('Liberada', 'Unlocked') : L('Conclua a anterior para abrir', 'Complete the previous one to unlock');
  const cadeado = s('svg', { viewBox: '0 0 24 24', class: 'ic-cadeado' }, s('path', { d: 'M7 11V8a5 5 0 0 1 10 0v3', fill: 'none', stroke: 'currentColor', 'stroke-width': 2.2, 'stroke-linecap': 'round' }), s('rect', { x: 5, y: 11, width: 14, height: 10, rx: 2.5, fill: 'currentColor' }));
  const icone = h('span', { class: 'trilha-ic', 'aria-hidden': 'true' }, ok ? '✓' : livre ? (desafio ? '★' : '▶') : cadeado);
  const corpo = [icone, h('span', { class: 'trilha-txt' }, desafio ? h('span', { class: 'trilha-tag' }, L('Desafio', 'Challenge')) : null, def.extra ? h('span', { class: 'trilha-tag' }, L('Missão extra', 'Extra mission')) : null, h('b', {}, tx(def.titulo)),
    h('span', { class: 'trilha-estado' }, estado, ok && E.estado().licoes[id]?.diagnostico ? L(' · pelo diagnóstico', ' · via placement test') : '', !ok && livre ? ` · ${L(`${def.minutos} min`, `${def.minutos} min`)}` : ''))];
  return h('li', { class: `trilha-item onda-${i % 4} ${ok ? 'feita' : ''} ${atual ? 'atual' : ''} ${livre ? '' : 'trancada'} ${desafio ? 'desafio' : ''}` },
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
    secaoConquistas(C, E.estado()),
    C.avancado ? colecaoCidade(C.avancado, CURSO) : null));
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
          const ids = jog.slice(0, k).flatMap(m => [...m.licoes, m.desafio]).filter(id => !extra(id));  // o diagnóstico não mede as missões extra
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

// Transição de mergulho: bolhas sobem pela tela ao entrar numa lição (some com movimento reduzido)
function mergulho() {
  if (document.documentElement.classList.contains('sem-movimento')) return;
  const el = h('div', { class: 'mergulho', 'aria-hidden': 'true' }, ...Array.from({ length: 14 }, (_, k) => h('i', { class: `mb mb${k}` })));
  document.body.append(el);
  setTimeout(() => el.remove(), 1100);
}

// ---------- rotas ----------
let telaAnterior = '';
function rota() {
  encerrarTela?.(); encerrarTela = null;
  document.body.classList.remove('em-foco');
  const [, tela, id] = (location.hash || '').match(/^#\/([\w-]+)(?:\/([\w-]+))?/) || [];
  document.title = t('titulo');
  const voltar = () => { location.hash = '#/'; };
  const entrouFoco = ['licao', 'revisao', 'diagnostico'].includes(tela) && !['licao', 'revisao', 'diagnostico'].includes(telaAnterior);
  telaAnterior = tela || '';
  if (tela === 'licao' && C.licoes[id]) {
    if (!liberada(id)) { location.replace('#/'); return; }
    if (entrouFoco) mergulho();
    const def = C.licoes[id], m = mundoDe(id);
    // depois de uma missão extra feita fora de hora, segue para onde o aluno realmente está, e não para o que ele já fez
    const i = C.ordem.indexOf(id), seguinte = C.ordem[i + 1];
    const prox = def.extra && (!seguinte || feita(seguinte)) ? proxima() : seguinte;
    document.title = `${tx(def.titulo)} · Octopus.alg`;
    encerrarTela = abrirLicao(def, raiz, { C, mundo: tx(m.titulo), zona: Math.max(0, C.mundos.indexOf(m)), aoSair: () => { montarTopo(); voltar(); }, proxima: prox ? () => { montarTopo(); location.hash = `#/licao/${prox}`; } : null });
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
  } else if (tela === 'octopolis' && C.avancado) {
    const m = C.avancado.missoes.find(x => x.id === id);
    document.title = `${m ? tx(m.titulo) : L('Octópolis', 'Octopolis')} · Octopus.alg`;
    if (!m) encerrarTela = telaCidade(C.avancado, raiz, CURSO);
    else {
      let vivo = true, fim = null;
      encerrarTela = () => { vivo = false; fim?.(); };
      limpar(raiz).append(h('p', { class: 'envelope carregando', role: 'status' }, L('Abrindo a obra…', 'Opening the site…')));
      import('../octopolis/missao.js').then(async M => { const f = await M.abrirMissao(m, C.avancado, raiz, { ...CURSO, aoSalvar: montarTopo }); if (vivo) { fim = f; raiz.querySelector('h1')?.focus({ preventScroll: true }); } else f?.(); })
        .catch(() => { if (vivo) limpar(raiz).append(h('div', { class: 'envelope vazio' }, h('p', {}, t('erroCarregar')), h('button', { class: 'btn primario', type: 'button', onclick: () => location.reload() }, L('Tentar de novo', 'Try again')))); });
    }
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
  const aoMudarConta = () => {
    montarTopo();
    const tela = (location.hash.match(/^#\/([\w-]+)/) || [])[1];
    // quem está escrevendo não perde a tela quando a conta responde
    if (!['licao', 'revisao', 'diagnostico'].includes(tela) && !/^#\/octopolis\/a/.test(location.hash)) rota();
  };
  // Chegou progresso da conta ou de outra aba: a tela não é refeita por baixo de quem está respondendo, escrevendo ou navegando nela.
  let quem = usuario()?.id;
  const semAtrapalhar = () => {
    const trocou = quem !== usuario()?.id, foco = document.activeElement, campos = 'input, textarea, select, [contenteditable="true"]';
    quem = usuario()?.id;
    const ocupada = raiz.contains(foco) && (trocou ? foco.matches(campos) : foco !== raiz && !foco.matches('h1'));
    if (ocupada || (!trocou && (!telaDeConsulta() || raiz.querySelector('input[type="text"], textarea, [contenteditable="true"]')))) { montarTopo(); return; }
    const y = scrollY; aoMudarConta(); if (!trocou) scrollTo(0, y);
  };
  E.quandoVierDeFora(() => { aplicarAjustes(); semAtrapalhar(); });
  iniciarConta(semAtrapalhar);
}
iniciar();
