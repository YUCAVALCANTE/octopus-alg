// Octópolis, a cidade que os polvos constroem: o lugar do nível avançado. Existe de verdade, em Jervis Bay (Austrália):
// polvos da espécie Octopus tetricus vivem juntos sobre um leito de conchas, restos das refeições deles (Scheel,
// Godfrey-Smith e Lawrence, Scientia Marina 78, 2014). Aqui a encosta tem quatro bairros e
// uma construção por missão: silhueta (ainda fechada), de luz apagada (aberta), com andaime (em obra) e acesa (pronta).
import { L, tx } from '../jogo/i18n.js';
import { h, s, limpar, octoNadando } from '../jogo/ui.js';
import * as E from '../jogo/estado.js';
import { pol, ret, circ, lin, leque, alga, peixe, arco, mix, sorteio } from '../jogo/cenas.js';

const ROSA = '#F08FB0', ROSA2 = '#C9557F', CLARO = '#FFD3E1', TURQ = '#3FB8AF', TURQ2 = '#267E7C', ESPUMA = '#BFEDE8', AMBAR = '#F4B860', AMBAR2 = '#C98A2E', AREIA = '#FFE2A8', LILAS = '#8E7BD0', LILAS2 = '#5E5594', AMEIXA = '#3A1F4A', NOITE = '#2A1D45';
// a cor da água de cada bairro: do dia claro na Rua das Conchas à noite na Praça do Farol
export const AGUAS = ['#1D5A69', '#20456A', '#2B2F62', '#231B4B', '#120A24'];
const T = 250; // o chão de cada construção

// cada construção recebe J, a cor das janelas
const PREDIOS = {
  // cinco portas em ordem; três iguais no meio, a primeira e a última com moldura
  comporta: J => ret(14, 84, 34, 166, LILAS) + pol([[14, 84], [48, 84], [14, 150]], '#A99BE6') + ret(192, 84, 34, 166, LILAS2) + ret(4, 64, 232, 22, '#A99BE6') + pol([[4, 64], [236, 64], [236, 86]], LILAS) + pol([[84, 64], [120, 24], [156, 64]], ROSA) + pol([[120, 24], [156, 64], [120, 64]], ROSA2) + circ(120, 50, 8, J)
    + [70, 104, 104, 104, 138].map((a, i) => { const x = 51 + i * 28; return ret(x, T - a, 25, a, i && i < 4 ? AMBAR : TURQ) + pol([[x, T - a], [x + 25, T - a], [x, T - a + 34]], i && i < 4 ? AREIA : ESPUMA) + ret(x + 7, T - 26, 11, 26, J); }).join('') + lin('M79 146h81v104M79 146v104', ROSA2, 4),
  // uma fileira de janelas e a moldura que corre sobre três delas
  janela: J => ret(8, 128, 224, 122, TURQ2) + pol([[8, 128], [120, 128], [8, 220]], TURQ) + pol([[0, 128], [36, 78], [204, 78], [240, 128]], ROSA2) + pol([[0, 128], [36, 78], [120, 78], [92, 128]], ROSA) + ret(176, 46, 22, 40, LILAS2) + ret(172, 40, 30, 10, LILAS)
    + [0, 1, 2, 3, 4].map(i => ret(20 + i * 42, 152, 32, 46, NOITE) + ret(23 + i * 42, 155, 26, 40, J)).join('') + `<rect x="56" y="144" width="124" height="62" fill="none" stroke="${AMBAR}" stroke-width="7"/>` + ret(108, 214, 24, 36, NOITE) + pol([[56, 206], [68, 206], [62, 218]], AMBAR) + pol([[168, 206], [180, 206], [174, 218]], AMBAR),
  // cada degrau soma os anteriores
  escadaria: J => [30, 56, 78, 118, 142, 178].map((a, i) => { const x = 12 + i * 36; return ret(x, T - a, 36, a, i % 2 ? '#D9668F' : ROSA) + pol([[x, T - a], [x + 36, T - a], [x + 36, T - a + 36]], i % 2 ? ROSA : CLARO) + ret(x + 11, T - 22, 14, 22, J); }).join('') + lin('M12 206L48 180L84 158L120 118L156 94L192 58', AMBAR, 5, 'stroke-linejoin="round"') + [12, 48, 84, 120, 156, 192].map((x, i) => lin(`M${x} ${[206, 180, 158, 118, 94, 58][i]}v16`, AMBAR2, 4)).join('') + pol([[208, 72], [208, 24], [238, 36], [208, 48]], AMBAR) + lin('M208 72V22', LILAS, 4),
  // o guindaste do conserto, com a peça que falta pendurada
  guindaste: J => ret(18, 156, 120, 94, LILAS2) + pol([[18, 156], [138, 156], [18, 226]], LILAS) + ret(18, 146, 34, 12, '#A99BE6') + ret(68, 146, 34, 12, '#A99BE6') + ret(34, 176, 24, 28, J) + ret(82, 176, 24, 28, J) + ret(56, 218, 26, 32, NOITE)
    + ret(176, 40, 24, 210, AMBAR2) + ret(176, 40, 10, 210, AMBAR) + [0, 1, 2, 3, 4, 5].map(i => lin(`M178 ${66 + i * 30}l20 22`, AMEIXA, 4)).join('') + pol([[60, 34], [236, 22], [236, 44], [60, 46]], AMBAR) + pol([[60, 46], [236, 44], [236, 52]], AMBAR2) + pol([[176, 40], [188, 4], [200, 40]], AREIA) + lin('M78 46v42', ESPUMA, 3) + ret(58, 88, 40, 30, ROSA) + pol([[58, 88], [98, 88], [58, 118]], CLARO) + ret(214, 50, 22, 24, LILAS2),
  // o heap: quem está em cima é menor que os de baixo
  piramide: J => pol([[120, 20], [236, T], [4, T]], AMBAR2) + pol([[120, 20], [120, T], [4, T]], AMBAR) + lin('M120 74L72 142M120 74L168 142M72 142L44 210M72 142L98 210M168 142L142 210M168 142L196 210', AMEIXA, 6) + [[120, 74, 20], [72, 142, 17], [168, 142, 17], [44, 212, 14], [98, 212, 14], [142, 212, 14], [196, 212, 14]].map(([x, y, r]) => circ(x, y, r, AMEIXA) + circ(x, y, r - 5, J)).join('') + pol([[120, 20], [134, 48], [106, 48]], AREIA),
  // o móbile: os braços só param quando os dois lados pesam quase igual
  mobile: J => ret(112, 60, 16, 190, LILAS2) + ret(112, 60, 7, 190, LILAS) + pol([[80, T], [120, 212], [160, T]], LILAS2) + pol([[80, T], [120, 212], [120, T]], LILAS) + circ(120, 48, 18, AMBAR) + circ(120, 48, 9, J) + lin('M34 86L206 80', AMBAR, 8, 'stroke-linecap="round"') + lin('M34 86v30M206 80v30M120 48v36', ESPUMA, 3) + lin('M8 120L62 116M178 112L234 116', TURQ, 7, 'stroke-linecap="round"') + lin('M8 120v24M62 116v24M178 112v44M234 116v20', ESPUMA, 3)
    + [[8, 144, ROSA, CLARO], [62, 140, TURQ, ESPUMA], [178, 156, AMBAR, AREIA], [228, 136, ROSA, CLARO]].map(([x, y, a, b]) => pol([[x, y], [x + 20, y + 26], [x, y + 46], [x - 20, y + 26]], a) + pol([[x, y], [x, y + 46], [x - 20, y + 26]], b) + circ(x, y + 25, 6, J)).join(''),
  // quatro silos, cada concha no seu
  silos: J => [[14, 118, TURQ, ESPUMA, TURQ2], [70, 156, ROSA, CLARO, ROSA2], [126, 92, AMBAR, AREIA, AMBAR2], [182, 136, LILAS, '#C9BDF5', LILAS2]].map(([x, a, c, b, e], i) => ret(x, T - a, 46, a, c) + ret(x + 32, T - a, 14, a, e) + `<path d="M${x} ${T - a}a23 23 0 0 1 46 0z" fill="${b}"/>` + ret(x, T - a + 26, 46, 5, e) + [0, 1, 2].map(k => circ(x + 16, T - 22 - k * 26, 7, k < [2, 3, 1, 2][i] ? J : NOITE)).join('')).join('') + lin('M8 66H200V92M37 66v50M93 66v14M149 66v78', '#A99BE6', 6) + ret(0, 54, 40, 22, LILAS2),
  // o armazém: cada coisa na prateleira certa
  armazem: J => arco(10, T, 220, 176, ROSA2) + `<path d="M10 ${T}v-66a110 110 0 0 1 110 -110v176z" fill="${ROSA}"/>` + arco(30, T, 180, 146, NOITE) + ret(30, 158, 180, 6, AMBAR) + ret(30, 204, 180, 6, AMBAR) + [[42, 134, 24, TURQ], [70, 126, 20, LILAS], [98, 134, 34, J], [138, 122, 18, ROSA], [162, 134, 26, TURQ]].map(([x, y, w, c]) => ret(x, y, w, 158 - y, c)).join('') + [[40, 178, 30, LILAS], [76, 172, 18, J], [100, 180, 40, TURQ2], [146, 170, 22, AMBAR], [174, 180, 28, J]].map(([x, y, w, c]) => ret(x, y, w, 204 - y, c)).join('') + ret(44, 222, 32, 28, AMBAR2) + ret(84, 226, 24, 24, ROSA) + ret(132, 218, 40, 32, J) + pol([[96, 74], [120, 44], [144, 74]], AMBAR),
  // duas ilhas e a ponte de corda que as junta
  pontes: J => pol([[0, T], [16, 176], [70, 176], [92, T]], LILAS2) + pol([[0, T], [16, 176], [44, 176], [30, T]], LILAS) + pol([[150, T], [170, 176], [226, 176], [240, T]], LILAS2) + pol([[150, T], [170, 176], [200, 176], [186, T]], LILAS) + ret(22, 104, 40, 72, TURQ) + pol([[22, 104], [62, 104], [22, 156]], ESPUMA) + pol([[14, 104], [42, 70], [70, 104]], ROSA) + pol([[42, 70], [70, 104], [42, 104]], ROSA2) + ret(34, 122, 16, 22, J) + ret(178, 92, 40, 84, AMBAR) + pol([[178, 92], [218, 92], [178, 146]], AREIA) + pol([[170, 92], [198, 56], [226, 92]], ROSA) + pol([[198, 56], [226, 92], [198, 92]], ROSA2) + ret(190, 112, 16, 24, J)
    + lin('M62 158Q120 204 178 158', AMBAR, 5) + lin('M62 134Q120 180 178 134', AREIA, 3) + [0, 1, 2, 3, 4, 5].map(i => { const t = (i + 1) / 7, x = 62 + 116 * t, y = 158 + 92 * t * (1 - t); return lin(`M${x} ${y}v-24`, AREIA, 3); }).join(''),
  // três torres e o cabo mais barato entre elas
  torres: J => lin('M46 116Q82 150 120 72Q160 140 200 130', AMBAR, 5) + [[46, 116, TURQ, ESPUMA, TURQ2], [120, 70, ROSA, CLARO, ROSA2], [200, 130, LILAS, '#C9BDF5', LILAS2]].map(([x, y, a, b, c]) => pol([[x - 14, y], [x + 14, y], [x + 26, T], [x - 26, T]], a) + pol([[x, y], [x + 14, y], [x + 26, T], [x, T]], c) + pol([[x - 14, y], [x, y], [x - 20, y + 60]], b) + ret(x - 20, y - 8, 40, 12, b) + circ(x, y - 24, 17, AMEIXA) + circ(x, y - 24, 11, J) + ret(x - 7, T - 28, 14, 28, NOITE)).join(''),
  // o aqueduto: a água desce e devolve energia
  canal: J => ret(0, 104, 240, 26, LILAS) + pol([[0, 104], [240, 104], [240, 130]], '#A99BE6') + [0, 1, 2].map(i => ret(2 + i * 78, 130, 80, 120, LILAS2) + pol([[2 + i * 78, 130], [82 + i * 78, 130], [2 + i * 78, 190]], '#7568B4') + arco(16 + i * 78, T, 52, 96, NOITE)).join('') + arco(100, T, 40, 70, J) + `<path d="M0 104q15 -14 30 0t30 0t30 0t30 0t30 0t30 0t30 0t30 0v14h-240z" fill="${TURQ}"/>` + lin('M0 96q15 -12 30 0t30 0t30 0t30 0t30 0t30 0t30 0t30 0', ESPUMA, 4) + pol([[60, 76], [150, 76], [150, 62], [182, 84], [150, 106], [150, 92], [60, 92]], ROSA) + pol([[150, 62], [182, 84], [150, 84]], CLARO),
  // a casa-caracol: a mesma sala, cada vez menor
  caracol: J => [[108, ROSA2], [88, ROSA], [70, LILAS2], [54, AMBAR], [40, TURQ2], [27, CLARO], [15, J]].map(([r, c], i) => `<path d="M${124 - r + i * 5} ${T}v-${r * .62}a${r} ${r} 0 0 1 ${2 * r} 0v${r * .62}z" fill="${c}"/>`).join('') + pol([[16, T], [50, 218], [24, 160], [21, T]], CLARO) + lin('M40 118L22 84M58 98L46 58', ROSA, 6, 'stroke-linecap="round"') + circ(22, 80, 7, AMBAR) + circ(46, 54, 7, AMBAR),
  // o tear: casa por casa, a trama lembra o que já foi feito
  tear: J => ret(10, 50, 18, 200, AMBAR2) + ret(10, 50, 8, 200, AMBAR) + ret(212, 50, 18, 200, AMBAR2) + ret(212, 50, 8, 200, AMBAR) + ret(0, 38, 240, 20, AMBAR) + pol([[0, 38], [240, 38], [0, 58]], AREIA) + [0, 1, 2, 3, 4, 5, 6].map(i => lin(`M${40 + i * 27} 58V236`, LILAS, 3)).join('') + [0, 1, 2, 3, 4].map(j => [0, 1, 2, 3, 4, 5, 6].map(i => i + j * 1.4 < 8.2 ? ret(28 + i * 26, 74 + j * 30, 24, 26, [ROSA, TURQ, AMBAR, LILAS, ROSA2, J, ESPUMA][(i * 3 + j * 2) % 7]) + pol([[28 + i * 26, 74 + j * 30], [52 + i * 26, 74 + j * 30], [28 + i * 26, 100 + j * 30]], '#ffffff33') : '').join('')).join('') + ret(28, 234, 184, 10, AMBAR2) + pol([[196, 196], [236, 206], [196, 216]], CLARO),
  // a rosa dos ventos: indica um bom rumo, sem prometer o melhor
  bussola: J => ret(86, 196, 68, 54, LILAS2) + ret(86, 196, 30, 54, LILAS) + ret(70, 184, 100, 14, '#A99BE6') + circ(120, 102, 88, AMEIXA) + circ(120, 102, 80, TURQ2) + circ(120, 102, 62, NOITE) + [0, 90, 180, 270].map(a => `<g transform="rotate(${a} 120 102)">${pol([[120, 18], [134, 88], [120, 102]], ROSA2)}${pol([[120, 18], [106, 88], [120, 102]], CLARO)}</g>`).join('') + [45, 135, 225, 315].map(a => `<g transform="rotate(${a} 120 102)">${pol([[120, 48], [129, 92], [120, 102]], AMBAR2)}${pol([[120, 48], [111, 92], [120, 102]], AMBAR)}</g>`).join('') + circ(120, 102, 13, AMEIXA) + circ(120, 102, 8, J) + ret(108, 220, 24, 30, NOITE),
  // o Grande Farol
  farol: J => pol([[70, 96], [170, 96], [196, T], [44, T]], ROSA) + pol([[120, 96], [170, 96], [196, T], [120, T]], ROSA2) + [0, 1].map(i => pol([[64 - i * 11, 132 + i * 60], [176 + i * 11, 132 + i * 60], [181 + i * 11, 160 + i * 60], [59 - i * 11, 160 + i * 60]], i ? CLARO : CLARO) + pol([[120, 132 + i * 60], [176 + i * 11, 132 + i * 60], [181 + i * 11, 160 + i * 60], [120, 160 + i * 60]], ROSA)).join('') + ret(56, 82, 128, 16, AMBAR) + pol([[56, 82], [184, 82], [56, 98]], AREIA) + ret(82, 34, 76, 48, AMEIXA) + ret(90, 38, 60, 44, J) + lin('M110 38v44M130 38v44', AMEIXA, 4) + pol([[72, 36], [120, -6], [168, 36]], TURQ) + pol([[120, -6], [168, 36], [120, 36]], TURQ2) + circ(120, -10, 6, AMBAR) + arco(106, T, 28, 40, NOITE) + ret(113, 112, 14, 16, J),
};
const ANDAIME = lin('M22 250V112M120 250V96M218 250V112', AREIA, 5) + lin('M10 214H230M10 166H230M10 120H230', AMBAR2, 7) + lin('M22 214L120 166M120 214L218 166M22 166L120 120', AREIA, 3) + pol([[150, 120], [150, 92], [184, 92], [184, 120]], ROSA) + pol([[150, 92], [184, 92], [150, 120]], CLARO);

// Desenha uma construção. estado: 'fechada' | 'aberta' | 'obra' | 'pronta'
export function predio(nome, estado, agua = AGUAS[0], classe = '', nevoa = .13) {
  const farol = nome === 'farol', svg = s('svg', { viewBox: farol ? '0 -24 240 276' : '0 -4 240 256', class: `predio predio-${nome} ${estado} ${classe}`, 'aria-hidden': 'true' });
  const luz = estado === 'pronta' || estado === 'obra' ? '#FFF1CF' : '#4A3A6E';
  let o = PREDIOS[nome](luz);
  if (estado === 'fechada') o = o.replace(/#[0-9A-F]{6}/gi, c => mix(mix(agua, '#8BE3DB', .14), c, nevoa));
  if (estado === 'pronta') o = circ(120, 130, 128, AMBAR, 'opacity=".09"') + circ(120, 140, 92, AMBAR, 'opacity=".10"') + o;
  svg.innerHTML = o + (estado === 'obra' ? `<g class="andaime">${ANDAIME}</g>` : '');
  return svg;
}

// ---------- o que está aberto ----------
// Cada missão abre com o mundo ligado a ela concluído; com o curso terminado, abre tudo.
export function situacao(m, X) {
  const a = E.estado().avancado?.[m.id], feitas = m.etapas.filter(e => a?.etapas?.[e]?.ok).length;
  const aberta = X.cursoCompleto() || X.mundoCompleto(m.mundo) || !!a?.concluida || feitas > 0;
  return { aberta, feitas, total: m.etapas.length, estado: !aberta ? 'fechada' : feitas === m.etapas.length ? 'pronta' : feitas || a?.vista ? 'obra' : 'aberta', prox: m.etapas.findIndex(e => !a?.etapas?.[e]?.ok) };
}
export const resumoCidade = (I, X) => { const v = I.missoes.map(m => situacao(m, X)); return { total: v.length, prontas: v.filter(x => x.estado === 'pronta').length, abertas: v.filter(x => x.aberta).length }; };
const rotulo = (m, st, X) => st.estado === 'pronta' ? L('Pronta', 'Built') : st.estado === 'obra' ? L(`Em obra · ${st.feitas} de ${st.total}`, `Under way · ${st.feitas} of ${st.total}`) : st.aberta ? L(`${st.total} etapas · uns ${m.minutos} min`, `${st.total} stages · about ${m.minutos} min`) : L(`Abre com o Mundo ${m.mundo}`, `Opens with World ${m.mundo}`);

// ---------- a tela da cidade ----------
export function telaCidade(I, raiz, X) {
  const r = resumoCidade(I, X), porId = Object.fromEntries(I.missoes.map(m => [m.id, m]));
  const st = Object.fromEntries(I.missoes.map(m => [m.id, situacao(m, X)]));
  const emObra = I.missoes.find(m => st[m.id].estado === 'obra'), aqui = emObra || I.missoes.find(m => st[m.id].estado === 'aberta') || null;
  let n = 0;
  const bairros = I.bairros.map((b, k) => h('section', { class: `bairro bairro-${k + 1}`, 'aria-labelledby': `b${k}`, style: `--agua:${AGUAS[k]};--agua2:${AGUAS[k + 1]}` },
    h('div', { class: 'ceu', 'aria-hidden': 'true' }, aoLonge(k)),
    h('div', { class: 'morro', 'aria-hidden': 'true' }),
    h('div', { class: 'envelope bairro-cab' }, h('p', { class: 'kicker' }, L(`Bairro ${k + 1}`, `District ${k + 1}`)), h('h2', { id: `b${k}` }, tx(b.nome)), h('p', {}, tx(b.assunto))),
    h('ol', { class: `casas envelope ${b.missoes.length === 3 ? 'tres' : ''}`, start: String(n + 1) }, b.missoes.map(id => {
      const m = porId[id], q = st[id]; n++;
      return h('li', { class: `casa ${q.estado} ${m === aqui ? 'aqui' : ''} casa-${m.predio}` },
        h('a', { href: `#/octopolis/${id}` },
          h('span', { class: 'casa-arte' }, predio(m.predio, q.estado, AGUAS[k])),
          h('span', { class: 'placa' }, h('span', { class: 'placa-n' }, L(`Missão ${n}`, `Mission ${n}`)), h('b', {}, tx(m.titulo)), h('span', { class: 'placa-estado' }, q.estado === 'pronta' ? h('span', { class: 'lamp', 'aria-hidden': 'true' }) : null, rotulo(m, q, X)))),
        m === aqui ? h('span', { class: 'octo-obra', 'aria-hidden': 'true' }, octoNadando()) : null);
    }))));
  const alvo = aqui && `#/octopolis/${aqui.id}`;
  limpar(raiz).append(h('div', { class: 'octopolis' },
    h('header', { class: 'envelope cidade-cab' },
      h('a', { class: 'voltar', href: '#/' }, '← ', L('Voltar ao mapa', 'Back to the map')),
      h('p', { class: 'kicker' }, L('Nível avançado', 'Advanced level')),
      h('h1', { tabindex: '-1' }, L('Octópolis, a cidade que os polvos constroem', 'Octopolis, the city octopuses build')),
      h('div', { class: 'cidade-duas' },
        h('div', {},
          h('p', { class: 'lead' }, L('Aqui você escreve os algoritmos. Seu programa roda de verdade, contra casos de borda e entradas grandes, com cada passo na tela. A missão pronta acende a construção.', 'Here you write the algorithms. Your program really runs, against edge cases and large inputs, with every step on screen. A finished mission lights its building.')),
          h('p', { class: 'cidade-acao' }, aqui ? h('a', { class: 'btn primario', href: alvo }, emObra ? L('Continuar a obra: ', 'Continue building: ') : L('Começar por: ', 'Start with: '), tx(aqui.titulo)) : null,
            h('span', { class: 'cidade-conta' }, h('b', {}, `${r.prontas}/${r.total}`), ' ', L('construções acesas', 'buildings lit')))),
        h('div', { class: 'cidade-nota' },
          h('p', {}, h('b', {}, L('Octópolis existe.', 'Octopolis is real.')), ' ', L('Em Jervis Bay, na costa leste da Austrália, mergulhadores acharam em 2009 polvos da espécie Octopus tetricus morando lado a lado num leito de conchas, a uns 17 metros de fundura. Quase todas vieram das refeições deles: levam vieiras para casa, comem e largam a casca ali.', 'In Jervis Bay, on the east coast of Australia, divers found gloomy octopuses (Octopus tetricus) in 2009, living side by side on a bed of shells about 17 metres down. Almost all of it comes from their meals: they bring scallops home, eat them and drop the shells right there.')),
          h('p', {}, r.abertas === r.total ? L('Todas as construções estão abertas, em qualquer ordem.', 'Every building is open, in any order.') : L(`Cada construção abre quando você conclui o mundo ligado a ela. ${r.abertas ? `Abertas agora: ${r.abertas}.` : 'A primeira que abre é a do Mundo 03.'} O curso e o certificado não dependem daqui.`, `Each building opens when you complete the world linked to it. ${r.abertas ? `Open now: ${r.abertas}.` : 'The first to open is the one for World 03.'} The course and the certificate don't depend on this.`))))),
    ...bairros));
  const medir = () => raiz.querySelectorAll('.bairro').forEach((b, k) => desenharMorro(b, k));
  medir(); requestAnimationFrame(medir); document.fonts?.ready.then(medir);
  let q = 0; const re = () => { cancelAnimationFrame(q); q = requestAnimationFrame(medir); };
  addEventListener('resize', re);
  return () => { cancelAnimationFrame(q); removeEventListener('resize', re); };
}

// ao longe, em cada bairro: montes facetados, algas e peixes
function aoLonge(k) {
  const agua = AGUAS[k], r = sorteio(k + 31), svg = s('svg', { viewBox: '0 0 1200 520', preserveAspectRatio: 'xMidYMin slice', class: 'longe' });
  const m = Array.from({ length: 4 }, (_, i) => { const x = i * 330 - 90 + r() * 80, w = 420 + r() * 200, a = 150 + r() * 200, y = 520; return pol([[x, y], [x + w * .45, y - a], [x + w * .55, y]], mix(agua, '#8BE3DB', .10)) + pol([[x + w * .45, y - a], [x + w, y], [x + w * .55, y]], mix(agua, '#8BE3DB', .04)); }).join('');
  const bichos = [peixe(760, 90, 1.2, AMBAR, AREIA) + peixe(840, 126, .9, AMBAR, AREIA) + peixe(330, 250, 1, ESPUMA, TURQ, -1), peixe(930, 120, 1.2, ROSA, CLARO, -1) + peixe(640, 180, .9, ESPUMA, TURQ), peixe(600, 110, 1.1, AMBAR, AREIA, -1) + peixe(690, 150, .8, AMBAR, AREIA, -1), Array.from({ length: 26 }, () => circ(r() * 1200, r() * 330, 1 + r() * 2.4, ESPUMA, `opacity="${(.25 + r() * .5).toFixed(2)}"`)).join('')][k];
  svg.innerHTML = m + bichos; return svg;
}

// O monte de conchas: uma linha de chão por fileira, plana debaixo de cada construção, com conchas na borda e o caminho.
function desenharMorro(b, k) {
  const alvo = b.querySelector('.morro'), base = b.getBoundingClientRect(); if (!base.width) return;
  const W = Math.round(base.width), H = Math.round(base.height), fileiras = [];
  for (const li of b.querySelectorAll('.casa')) {
    const a = li.querySelector('.casa-arte').getBoundingClientRect(), c = { x: a.left - base.left, w: a.width, y: a.bottom - base.top - 3, topo: a.top, pronta: li.classList.contains('pronta') }, f = fileiras.at(-1);
    if (f && a.left > f.at(-1).x + base.left) f.push(c); else fileiras.push([c]);
  }
  const terra = mix(AGUAS[k + 1], '#E8B9C8', .20), r = sorteio(k * 13 + 5); let o = '';
  fileiras.forEach((f, i) => {
    const cor = mix(terra, AGUAS[k + 1], i * .22), pts = [[0, f[0].y - 14 + r() * 8]];
    f.forEach(c => pts.push([c.x - 6, c.y], [c.x + c.w + 6, c.y])); pts.push([W, f.at(-1).y + 10 + r() * 14]);
    o += `<path d="M0 ${H + 2}L${pts.map(p => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('L')}L${W} ${H + 2}Z" fill="${cor}"/>`;
    // facetas do paredão, logo abaixo da linha
    for (let x = -20; x < W; x += 54 + r() * 40) { const y = altura(pts, Math.max(0, Math.min(W, x + 20))) + 2, w = 46 + r() * 44; o += pol([[x, y + (altura(pts, clamp(x, W)) - y)], [clampX(x + w, W), altura(pts, clamp(x + w, W))], [x + w * (.3 + r() * .4), y + 24 + r() * 34]].map(p => p.map(v => +v.toFixed(1))), mix(cor, '#F3C9D6', .07 + r() * .08)); }
    // o caminho que passa pelas portas
    f.forEach((c, j) => { const d = f[j + 1]; if (d) o += `<path d="M${c.x + c.w / 2} ${c.y + 9}L${c.x + c.w + 6} ${c.y + 9}L${d.x - 6} ${d.y + 9}L${d.x + d.w / 2} ${d.y + 9}" class="caminho ${c.pronta ? 'aceso' : ''}"/>`; });
    // conchas espalhadas na borda: é delas que o monte é feito
    for (let x = 6; x < W; x += 15 + r() * 26) { const y = altura(pts, x) + 3 + r() * 2, t = 5 + r() * 8, c = [[ROSA, CLARO], [AMBAR, AREIA], [TURQ, ESPUMA], [LILAS, '#C9BDF5'], [ROSA2, ROSA]][Math.floor(r() * 5)], q = (x2 => x2.toFixed(1)); const perto = f.some(p => x > p.x + p.w * .2 && x < p.x + p.w * .8); if (perto && r() < .7) continue;
      o += r() < .72 ? `<path d="M${q(x - t)} ${q(y)}a${q(t)} ${q(t)} 0 0 1 ${q(2 * t)} 0z" fill="${c[0]}"/><path d="M${q(x - t * .5)} ${q(y)}a${q(t * .5)} ${q(t * .5)} 0 0 1 ${q(t)} 0z" fill="${c[1]}"/>` : pol([[q(x - t * .7), q(y)], [q(x), q(y - t * 1.6)], [q(x + t * .7), q(y)]], c[0]) + pol([[q(x), q(y - t * 1.6)], [q(x + t * .7), q(y)], [q(x), q(y)]], c[1]); }
    // moitas nas pontas largas
    if (W > 1300 && f.length > 2) { o += alga(46, 5 + k % 3, 26, TURQ, TURQ2, altura(pts, 46) + 4) + leque(W - 62, altura(pts, W - 62) + 4, 42, k % 2 ? [TURQ2, TURQ, ESPUMA] : [AMBAR2, AMBAR, AREIA], 26); }
  });
  o += `<linearGradient id="fim-${k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${AGUAS[k + 1]}" stop-opacity="0"/><stop offset="1" stop-color="${AGUAS[k + 1]}"/></linearGradient>` + ret(0, H - 70, W, 72, `url(#fim-${k})`);
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H }); svg.innerHTML = o; alvo.replaceChildren(svg);
}
const clamp = (x, W) => Math.max(0, Math.min(W, x)), clampX = clamp;
const altura = (pts, x) => { for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) { const [a, b] = [pts[i - 1], pts[i]]; return b[0] === a[0] ? b[1] : a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); } return pts.at(-1)[1]; };

// ---------- na Coleção: contagem própria, fora das conquistas do curso ----------
export function colecaoCidade(I, X) {
  const r = resumoCidade(I, X), toda = r.prontas === r.total;
  return h('section', { class: 'colecao-cidade', 'aria-labelledby': 'cc-t' },
    h('h2', { id: 'cc-t' }, L('Nível avançado', 'Advanced level')),
    h('p', {}, toda ? L('As 15 construções de Octópolis estão acesas. ', 'All 15 buildings of Octopolis are lit. ') : L(`${r.prontas} de ${r.total} construções acesas em Octópolis. `, `${r.prontas} of ${r.total} buildings lit in Octopolis. `), L('Esta contagem é separada das conquistas do curso.', 'This count is separate from the course achievements.')),
    h('ol', { class: `cc-rua ${toda ? 'toda' : ''}` }, I.missoes.map((m, i) => { const q = situacao(m, X); return h('li', {}, h('a', { href: `#/octopolis/${m.id}` }, predio(m.predio, q.estado, '#2A2350', '', .3), h('span', {}, tx(m.titulo)), h('span', { class: 'visualmente-oculto' }, { pronta: L(', pronta', ', finished'), obra: L(', em obra', ', under construction'), aberta: L(', aberta', ', open'), fechada: L(', fechada', ', closed') }[q.estado]))); })));
}

// ---------- a entrada no início do jogo ----------
export function faixaCidade(I, X) {
  const r = resumoCidade(I, X), vis = ['escadaria', 'comporta', 'guindaste', 'silos', 'farol', 'torres', 'armazem', 'caracol'];
  const porPredio = Object.fromEntries(I.missoes.map(m => [m.predio, situacao(m, X).estado]));
  return h('section', { class: 'faixa-cidade', 'aria-labelledby': 'cid-t' },
    h('div', { class: 'faixa-cidade-arte', 'aria-hidden': 'true' }, ...vis.map(p => predio(p, porPredio[p], '#1D4A62', '', .42))),
    h('i', { class: 'faixa-chao', 'aria-hidden': 'true' }),
    h('div', { class: 'faixa-cidade-txt' },
      h('p', { class: 'kicker' }, L('Nível avançado', 'Advanced level')),
      h('h2', { id: 'cid-t' }, 'Oct', L('ó', 'o'), 'polis'),
      h('p', {}, L('Quinze missões em que você escreve o algoritmo e o vê rodar passo a passo. ', 'Fifteen missions where you write the algorithm and watch it run step by step. '),
        r.prontas ? L(`${r.prontas} de ${r.total} construções acesas.`, `${r.prontas} of ${r.total} buildings lit.`) : r.abertas ? L(`${r.abertas} de ${r.total} já estão abertas para você.`, `${r.abertas} of ${r.total} are already open to you.`) : L('A primeira abre quando você concluir o Mundo 03.', 'The first opens when you complete World 03.')),
      h('a', { class: 'btn alt', href: '#/octopolis' }, L('Visitar a cidade', 'Visit the city'))));
}
