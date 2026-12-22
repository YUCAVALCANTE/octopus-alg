// Octopus.alg: os 12 lugares da descida em arte geométrica (triângulos, arcos, módulos e labirintos) e o tentáculo
// do Octo, que desce o mapa e se ramifica até cada lição. Tudo em SVG feito por código.
import { s } from './ui.js';
import { ZONAS } from './mar.js';

const W = 1200, H = 520, CHAO = 448;
const ROSA = '#F08FB0', ROSA2 = '#C9557F', CLARO = '#FFD3E1', TURQ = '#3FB8AF', TURQ2 = '#267E7C', ESPUMA = '#BFEDE8', AMBAR = '#F4B860', AMBAR2 = '#C98A2E', LILAS = '#8E7BD0', LILAS2 = '#5E5594', AMEIXA = '#3A1F4A';
const sorteio = n => { let x = n * 7919 + 17; return () => (x = x * 16807 % 2147483647) / 2147483647; };
const canal = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const mix = (a, b, t) => { const A = canal(a), B = canal(b); return `#${A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join('')}`; };
const pol = (pts, c, x = '') => `<path d="M${pts.map(p => p.join(' ')).join('L')}Z" fill="${c}" ${x}/>`;
const ret = (x, y, w, h, c, k = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" ${k}/>`;
const circ = (x, y, r, c, k = '') => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" ${k}/>`;
const lin = (d, c, e = 4, k = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${e}" ${k}/>`;
// monte de duas faces: a da luz e a da sombra
const monte = (x, w, h, a, b, y = CHAO) => pol([[x, y], [x + w * .45, y - h], [x + w * .55, y]], a) + pol([[x + w * .45, y - h], [x + w, y], [x + w * .55, y]], b);
// leque de coral: semicírculos concêntricos sobre uma haste
const leque = (x, y, r, cores, haste = 30) => ret(x - 4, y - haste, 8, haste, cores[0]) + cores.map((c, i) => { const q = r * (1 - i / cores.length); return `<path d="M${x - q} ${y - haste}a${q} ${q} 0 0 1 ${2 * q} 0z" fill="${c}"/>`; }).join('');
// alga modular: folhas em quarto de círculo, alternadas numa haste
const alga = (x, n, t, a, b, y = CHAO) => { let o = ret(x - 2, y - n * t, 4, n * t, b); for (let i = 0; i < n; i++) { const yy = y - i * t; o += i % 2 ? `<path d="M${x} ${yy}a${t} ${t} 0 0 1 ${-t} ${-t}a${t} ${t} 0 0 1 ${t} ${t}z" fill="${a}"/><path d="M${x} ${yy}v${-t}h${-t}a${t} ${t} 0 0 0 ${t} ${t}z" fill="${a}"/>` : `<path d="M${x} ${yy}v${-t}h${t}a${t} ${t} 0 0 1 ${-t} ${t}z" fill="${b}"/>`; } return o; };
const peixe = (x, y, t, a, b, d = 1) => `<g transform="translate(${x} ${y}) scale(${d * t} ${t})">${pol([[0, 0], [14, -9], [14, 9]], a)}${pol([[14, -9], [32, 0], [14, 9]], b)}${pol([[30, 0], [40, -7], [40, 7]], a)}${circ(8, -1, 1.6, '#1A1430')}</g>`;
// labirinto perfeito (cada sala ligada por um só caminho), em linhas retas
function labirinto(x, y, cols, lins, t, cor, e, semente) {
  const r = sorteio(semente), visto = new Set(['0,0']), pilha = [[0, 0]], passagens = new Set();
  while (pilha.length) {
    const [a, b] = pilha[pilha.length - 1];
    const viz = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([i, j]) => [a + i, b + j]).filter(([i, j]) => i >= 0 && j >= 0 && i < cols && j < lins && !visto.has(`${i},${j}`));
    if (!viz.length) { pilha.pop(); continue; }
    const [i, j] = viz[Math.floor(r() * viz.length)];
    visto.add(`${i},${j}`); passagens.add(`${a},${b}|${i},${j}`).add(`${i},${j}|${a},${b}`); pilha.push([i, j]);
  }
  let d = `M${x} ${y}h${cols * t}v${(lins - 1) * t}M${x} ${y + t}v${(lins - 1) * t}h${cols * t}`;
  for (let i = 0; i < cols; i++) for (let j = 0; j < lins; j++) {
    if (i + 1 < cols && !passagens.has(`${i},${j}|${i + 1},${j}`)) d += `M${x + (i + 1) * t} ${y + j * t}v${t}`;
    if (j + 1 < lins && !passagens.has(`${i},${j}|${i},${j + 1}`)) d += `M${x + i * t} ${y + (j + 1) * t}h${t}`;
  }
  return lin(d, cor, e, 'stroke-linecap="square"');
}
// árvore que se divide em duas a cada nível
const ramos = (x, y, comp, ang, n, cor, folha) => { if (!n) return circ(x, y, 9, folha) + circ(x - 2.5, y - 2.5, 3, '#ffffff88'); const a = ang * Math.PI / 180, x2 = x + Math.cos(a) * comp, y2 = y + Math.sin(a) * comp; return lin(`M${x} ${y}L${x2.toFixed(1)} ${y2.toFixed(1)}`, cor, n * 3 + 2, 'stroke-linecap="round"') + ramos(x2, y2, comp * .76, ang - 27, n - 1, cor, folha) + ramos(x2, y2, comp * .76, ang + 27, n - 1, cor, folha); };
const arco = (x, y, w, h, c) => `<path d="M${x} ${y}v${-(h - w / 2)}a${w / 2} ${w / 2} 0 0 1 ${w} 0v${h - w / 2}z" fill="${c}"/>`;

const LUGARES = [
  // 01 recife raso: a escadaria de passos, um de cada vez
  () => [0, 1, 2, 3, 4].map(i => { const x = 830 + i * 48, a = 44 + i * 44; return ret(x, CHAO - a, 48, a, i % 2 ? '#D9668F' : ROSA) + pol([[x, CHAO - a], [x + 48, CHAO - a], [x + 48, CHAO - a + 48]], i % 2 ? ROSA : CLARO) + circ(x + 24, CHAO - 22, 8, AMEIXA, 'opacity=".45"'); }).join('')
    + leque(190, CHAO, 74, [AMBAR2, AMBAR, '#FFE2A8', AMBAR], 60) + leque(300, CHAO, 46, [TURQ2, TURQ, ESPUMA], 34) + leque(1100, CHAO, 50, [TURQ2, TURQ, ESPUMA, TURQ], 40) + leque(470, CHAO, 34, [ROSA2, ROSA, CLARO], 18) + leque(700, CHAO, 40, [AMBAR2, AMBAR, '#FFE2A8'], 20)
    + peixe(230, 210, 1.3, AMBAR, '#FFE2A8') + peixe(290, 250, .9, AMBAR, '#FFE2A8') + peixe(900, 130, 1.4, ESPUMA, TURQ, -1) + peixe(960, 170, 1, ESPUMA, TURQ, -1),
  // 02 floresta de algas: cada touceira tem o dobro da anterior
  () => [[812, 1], [866, 2], [930, 4], [1010, 8]].map(([x, n], i) => alga(x, n, 38, i % 2 ? '#4FC9BE' : TURQ, i % 2 ? TURQ2 : '#1F6B69')).join('') + alga(1090, 10, 34, '#2E9C94', '#1F6B69')
    + alga(150, 9, 40, TURQ, TURQ2) + alga(236, 7, 36, '#58D0B8', '#1F6B69') + alga(306, 4, 32, TURQ, TURQ2) + alga(420, 2, 26, TURQ, TURQ2) + alga(740, 2, 26, TURQ, TURQ2) + peixe(960, 96, 1.2, AMBAR, '#FFE2A8', -1) + peixe(330, 230, 1.2, ROSA, CLARO),
  // 03 naufrágio das gavetas: o casco é um vetor, casas numeradas a partir do zero
  () => pol([[770, 320], [1130, 296], [1080, CHAO + 6], [830, CHAO + 6]], '#5A3B6B') + pol([[770, 320], [1130, 296], [1121, 324], [778, 346]], '#8B5F96') + pol([[930, CHAO + 6], [1080, CHAO + 6], [1130, 296], [1010, 304]], '#47305A')
    + [0, 1, 2, 3, 4].map(i => `<g transform="rotate(-3.6 ${820 + i * 54} 376)">${ret(818 + i * 54, 354, 48, 46, i === 2 ? '#FFE2A8' : AMBAR)}${pol([[818 + i * 54, 400], [866 + i * 54, 400], [866 + i * 54, 354]], AMBAR2, 'opacity=".55"')}<text x="${842 + i * 54}" y="385" text-anchor="middle" class="cn-num">${i}</text></g>`).join('')
    + ret(936, 90, 10, 226, '#8B5F96') + pol([[946, 100], [1056, 190], [946, 216]], ROSA) + pol([[946, 100], [946, 216], [990, 160]], CLARO) + pol([[934, 120], [934, 226], [862, 220]], ROSA2)
    + pol([[140, CHAO], [196, 330], [252, CHAO]], '#5A3B6B') + pol([[196, 330], [252, CHAO], [206, CHAO]], '#47305A') + ret(240, 400, 58, 48, AMBAR2) + ret(240, 400, 58, 14, AMBAR) + ret(264, 408, 10, 14, AMEIXA) + leque(330, CHAO, 34, [TURQ2, TURQ, ESPUMA], 20) + peixe(250, 240, 1.2, ESPUMA, TURQ),
  // 04 arquivo submerso: colunas em ordem e a do meio acesa, como na busca binária
  () => pol([[790, 230], [945, 130], [1100, 230]], LILAS) + pol([[945, 130], [1100, 230], [945, 230]], LILAS2) + circ(945, 190, 18, AMBAR) + circ(945, 190, 9, '#FFF1CF') + ret(800, 230, 290, 218, '#3D3870') + ret(790, 230, 310, 16, '#A99BE6')
    + [0, 1, 2, 3, 4].map(i => arco(816 + i * 54, CHAO - 8, 42, 170, i === 2 ? AMBAR : '#25204A') + (i === 2 ? arco(824 + i * 54, CHAO - 8, 26, 140, '#FFF1CF') : '') + ret(808 + i * 54, 246, 6, 202, LILAS)).join('') + ret(1078, 246, 6, 202, LILAS) + ret(780, CHAO - 10, 330, 16, '#A99BE6')
    + [[140, 210], [200, 150], [260, 250]].map(([x, h]) => ret(x, CHAO - h, 34, h, LILAS2) + ret(x, CHAO - h, 12, h, LILAS) + ret(x - 7, CHAO - h - 12, 48, 12, '#A99BE6')).join('') + pol([[128, 222], [310, 180], [310, 192], [128, 236]], '#A99BE6') + labirinto(340, 400, 6, 2, 24, LILAS2, 4, 4) + peixe(480, 300, 1, AMBAR, '#FFE2A8'),
  // 05 torres de coral: a pilha, o último a entrar fica em cima
  () => [[820, 6, ROSA, CLARO, ROSA2], [930, 9, TURQ, ESPUMA, TURQ2], [1040, 4, AMBAR, '#FFE2A8', AMBAR2], [170, 8, TURQ, ESPUMA, TURQ2], [270, 5, ROSA, CLARO, ROSA2], [370, 2, AMBAR, '#FFE2A8', AMBAR2], [700, 2, ROSA, CLARO, ROSA2]].map(([x, n, a, b, c]) => Array.from({ length: n }, (_, i) => { const w = 88 - i * 4, y = CHAO - 34 - i * 34; return ret(x - w / 2, y, w, 30, a, 'rx="15"') + `<path d="M${x - w / 2} ${y + 15}a15 15 0 0 1 15 -15h${w - 30}a15 15 0 0 1 15 15z" fill="${i === n - 1 ? '#fff' : b}" opacity="${i === n - 1 ? .85 : .7}"/>` + [0, 1, 2].map(k => circ(x - w / 4 + k * w / 4, y + 21, 3, c)).join(''); }).join('')).join('') + lin('M990 96v-46M976 66l14-18 14 18', AMBAR, 6, 'stroke-linejoin="round"') + peixe(300, 180, 1.2, AMBAR, '#FFE2A8'),
  // 06 caverna dos ecos: um arco dentro do outro, até o menor (recursão)
  () => [[300, 330, '#3A2E5E'], [246, 278, '#5E5594'], [196, 226, '#3A2E5E'], [150, 176, '#C9557F'], [108, 128, '#3A2E5E'], [70, 84, AMBAR], [36, 44, '#FFF1CF']].map(([w, h, c]) => arco(945 - w / 2, CHAO + 4, w, h, c)).join('')
    + [[200, 210, 230], [200, 156, 172], [200, 104, 116], [200, 56, 62]].map(([x, w, h], i) => arco(x - w / 2, CHAO + 4, w, h, [LILAS2, '#2C2450', TURQ2, ESPUMA][i])).join('') + [380, 430, 470, 730, 770].map((x, i) => pol([[x, 0], [x + 34, 0], [x + 17, 70 + i * 22 % 60]], '#3A2E5E')).join('') + [0, 1, 2].map(i => lin(`M${1100 + i * 16} ${200 - i * 18}a${60 + i * 24} ${60 + i * 24} 0 0 1 0 ${100 + i * 36}`, ESPUMA, 3, `opacity="${.8 - i * .22}" stroke-linecap="round"`)).join(''),
  // 07 correnteza: a água põe as colunas em ordem de tamanho
  () => [60, 96, 132, 168, 204, 240, 276].map((h, i) => ret(800 + i * 42, CHAO - h, 34, h, [ROSA2, '#D9668F', ROSA, AMBAR, '#8BE3DB', TURQ, TURQ2][i]) + pol([[800 + i * 42, CHAO - h], [834 + i * 42, CHAO - h], [800 + i * 42, CHAO - h + 34]], '#ffffff55')).join('')
    + [150, 90, 220, 60, 180].map((h, i) => ret(130 + i * 42, CHAO - h, 34, h, [ROSA, AMBAR, TURQ, ROSA2, LILAS][i]) + pol([[130 + i * 42, CHAO - h], [164 + i * 42, CHAO - h], [130 + i * 42, CHAO - h + 34]], '#ffffff44')).join('')
    + [0, 1, 2, 3].map(i => lin(`M0 ${90 + i * 38}${Array.from({ length: 10 }, (_, k) => `a60 ${26 + i * 4} 0 0 ${k % 2} 120 0`).join('')}`, ESPUMA, 5 - i, `opacity="${.34 - i * .06}"`)).join('') + peixe(560, 128, 1.1, AMBAR, '#FFE2A8', -1) + peixe(1010, 100, 1.1, AMBAR, '#FFE2A8', -1),
  // 08 concha espiral: quartos de círculo que crescem somando os dois anteriores
  () => { const c = [CLARO, ROSA, AMBAR, '#FFE2A8', TURQ, ROSA2, LILAS]; const fib = [13, 13, 26, 39, 65, 104, 169]; let x = 948, y = 292, o = ''; const dir = [[1, 0], [0, 1], [-1, 0], [0, -1]]; let ax = x, ay = y; fib.forEach((r, i) => { const [ux, uy] = dir[i % 4], [vx, vy] = dir[(i + 1) % 4]; const x1 = ax + ux * r, y1 = ay + uy * r, x2 = ax + vx * r, y2 = ay + vy * r; o = `<path d="M${ax} ${ay}L${x1} ${y1}A${r} ${r} 0 0 1 ${x2} ${y2}Z" fill="${c[i]}"/><path d="M${x1} ${y1}A${r} ${r} 0 0 1 ${x2} ${y2}" fill="none" stroke="${AMEIXA}" stroke-width="4"/>` + [.35, .7].map(f => `<path d="M${ax + ux * r * f} ${ay + uy * r * f}A${r * f} ${r * f} 0 0 1 ${ax + vx * r * f} ${ay + vy * r * f}" fill="none" stroke="${AMEIXA}" stroke-width="2" opacity=".3"/>`).join('') + o; const prox = fib[i + 1] || 0; ax = x2 - vx * prox; ay = y2 - vy * prox; }); return o + [[150, 60], [230, 100], [320, 40]].map(([px, r], i) => [1, .75, .5, .25].map((f, k) => `<path d="M${px - r * f} ${CHAO}a${r * f} ${r * f} 0 0 1 ${2 * r * f} 0z" fill="${[[LILAS2, LILAS], [ROSA2, ROSA], [AMBAR2, AMBAR]][i][k % 2]}"/>`).join('')).join('') + peixe(300, 220, 1.2, ESPUMA, TURQ); },
  // 09 bosque de corais: cada galho se divide em dois
  () => ramos(945, CHAO, 92, -90, 5, ROSA, AMBAR) + ramos(215, CHAO, 74, -90, 4, LILAS, ESPUMA) + ramos(400, CHAO, 34, -90, 3, TURQ, '#FFE2A8') + ramos(730, CHAO, 34, -90, 3, TURQ, CLARO) + peixe(330, 180, 1.1, AMBAR, '#FFE2A8'),
  // 10 fontes termais: as fontes são pontos e os canos, ligações (grafo)
  () => { const p = [[830, 330], [905, 200], [960, 340], [1040, 230], [1090, 350]], ar = [[0, 1], [0, 2], [1, 2], [1, 3], [2, 4], [3, 4]]; return ar.map(([a, b]) => lin(`M${p[a]}L${p[b]}`, AMBAR, 6)).join('') + p.map(([x, y], i) => circ(x, y, 24, i % 2 ? ROSA2 : TURQ2) + circ(x, y, 17, i % 2 ? ROSA : TURQ) + circ(x - 5, y - 5, 6, '#ffffffaa')).join('') + [[800, 90, 70], [930, 120, 96], [1060, 90, 64], [130, 130, 150], [260, 110, 100]].map(([x, w, h]) => monte(x, w, h, '#6B4A7C', '#47305A') + pol([[x + w * .38, CHAO - h * .85], [x + w * .45, CHAO - h], [x + w * .47, CHAO - h * .85]], AMBAR)).join('') + [[196, 270, 20], [206, 225, 28], [192, 170, 36], [306, 320, 16], [316, 284, 22]].map(([x, y, r]) => circ(x, y, r, '#C9B8D8', 'opacity=".28"')).join(''); },
  // 11 planície abissal: o peixe-lanterna ilumina o caminho do labirinto
  () => circ(800, 190, 110, AMBAR, 'opacity=".10"') + circ(800, 190, 66, AMBAR, 'opacity=".16"') + lin('M930 220C900 120 830 120 800 180', LILAS, 5) + circ(800, 190, 17, AMBAR) + circ(800, 190, 9, '#FFF6DC')
    + pol([[850, 290], [930, 200], [1030, 210], [1090, 280], [1030, 356], [920, 366]], '#5E4A8C') + pol([[850, 290], [930, 200], [960, 290]], LILAS) + pol([[930, 200], [1030, 210], [960, 290]], '#7B68B8') + pol([[1090, 280], [1150, 226], [1150, 336]], LILAS2) + pol([[960, 366], [1010, 356], [1000, 396]], LILAS2) + pol([[850, 290], [960, 300], [920, 366]], '#2A1D45') + [0, 1, 2, 3].map(i => pol([[866 + i * 22, 293 + i * 2], [880 + i * 22, 294 + i * 2], [873 + i * 22, 314 + i * 2]], '#FFF1CF')).join('') + circ(918, 252, 13, '#FFF1CF') + circ(915, 252, 6, '#1A1430')
    + labirinto(120, 270, 7, 5, 34, LILAS, 6, 23) + lin('M137 256v31', AMBAR, 6) + circ(137, 250, 8, AMBAR),
  // 12 fossa: as paredes se fecham e, no fundo, o portão-labirinto
  () => pol([[0, 0], [250, 0], [330, 300], [420, H], [0, H]], '#2C1B40') + pol([[250, 0], [330, 300], [250, 340], [180, 120]], '#4A3266') + pol([[180, 120], [250, 340], [120, 420]], '#3A2652') + pol([[W, 0], [1110, 0], [1130, 300], [1080, H], [W, H]], '#2C1B40') + pol([[1110, 0], [1130, 300], [1160, 160]], '#4A3266')
    + circ(935, 300, 170, AMBAR, 'opacity=".08"') + arco(805, CHAO + 4, 260, 330, LILAS2) + arco(823, CHAO + 4, 224, 300, '#1D1230') + labirinto(845, 240, 6, 6, 30, AMBAR, 6, 12) + arco(917, CHAO + 4, 36, 40, '#FFF1CF') + [[790, 380], [1080, 380]].map(([x, h]) => ret(x - 12, CHAO - 300, 24, 304, LILAS2) + pol([[x - 18, CHAO - 300], [x, CHAO - 340], [x + 18, CHAO - 300]], AMBAR)).join(''),
];

export function cenaLugar(k, classe = '') {
  const agua = ZONAS[k].agua, prox = ZONAS[Math.min(11, k + 1)].agua, r = sorteio(k + 3);
  // ao longe: montes facetados; embaixo: o chão, que já tem a cor da zona seguinte
  const longe = [[-40, 380, 190], [270, 300, 130], [520, 360, 170], [860, 420, 230]].map(([x, w, h]) => monte(x, w, h * (.8 + r() * .4), mix(agua, '#8BE3DB', .10), mix(agua, '#8BE3DB', .04))).join('');
  let chao = ret(0, CHAO, W, H - CHAO + 2, prox), ant = CHAO;
  for (let x = 0; x < W; x += 60) { const y = CHAO - 4 - r() * 14; chao += pol([[x, H + 2], [x, ant], [x + 60, y], [x + 60, H + 2]], mix(prox, '#D9B8E8', .07 + r() * .07)) + pol([[x, ant], [x + 60, y], [x + 30, CHAO + 26 + r() * 20]], mix(prox, '#D9B8E8', .16 + r() * .08)); ant = y; }
  const svg = s('svg', { viewBox: matchMedia('(max-width: 820px)').matches ? `760 60 360 ${H - 60}` : `0 0 ${W} ${H}`, class: `lugar ${classe}`, 'aria-hidden': 'true', preserveAspectRatio: 'xMidYMax slice' });
  svg.innerHTML = longe + LUGARES[k]() + chao;
  return svg;
}

// ---------- o tentáculo que vira caminho ----------
const bez = (p, t) => { const u = 1 - t; return [0, 1].map(i => u * u * u * p[0][i] + 3 * u * u * t * p[1][i] + 3 * u * t * t * p[2][i] + t * t * t * p[3][i]); };
// contorno de um braço que afina de w0 até w1 seguindo os pontos, e a linha das ventosas
function braco(pts, w0, w1) {
  const l1 = [], l2 = [], vent = [];
  pts.forEach((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], n = Math.hypot(dx, dy) || 1, w = w0 + (w1 - w0) * i / (pts.length - 1); l1.push([p[0] - dy / n * w, p[1] + dx / n * w]); l2.push([p[0] + dy / n * w, p[1] - dx / n * w]); vent.push([p[0] - dy / n * w * .45, p[1] + dx / n * w * .45]); });
  const d = v => v.map(p => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('L');
  return { corpo: `M${d(l1)}L${d(l2.reverse())}Z`, vent: `M${d(vent.slice(0, -2))}` };
}
const pele = (b, vivo, e) => `<path d="${b.corpo}" class="tent ${vivo ? 'vivo' : ''}"/><path d="${b.vent}" class="tent-vent ${vivo ? 'vivo' : ''}" stroke-width="${e}" stroke-dasharray=".1 ${e * 1.9}"/>`;

// Mede as pérolas de cada zona e desenha o tronco e um ramo até cada uma. Rosa = caminho já percorrido.
export function desenharTentaculo(lista) {
  const zonas = [...lista.querySelectorAll('.zona')];
  zonas.forEach((z, k) => {
    z.querySelector(':scope > .tentaculo')?.remove();
    const base = z.getBoundingClientRect(), itens = [...z.querySelectorAll('.trilha-item')];
    if (!itens.length || !base.width) return;
    const estreito = base.width < 820, cx = estreito ? 24 : base.width / 2, grosso = estreito ? 8 : 15, fim = k === zonas.length - 1;
    const alvos = itens.map(li => { const r = li.querySelector('.trilha-ic').getBoundingClientRect(); return { x: r.left - base.left + r.width / 2, y: r.top - base.top + r.height / 2, r: r.width / 2, vivo: li.classList.contains('feita') || li.classList.contains('atual') }; });
    const alt = fim ? alvos[alvos.length - 1].y - 20 : base.height;
    const onda = y => cx + Math.sin(y / alt * Math.PI * 4) * (estreito ? 5 : 20);
    const limite = z.classList.contains('completo') ? alt : z.classList.contains('aqui') ? Math.max(...alvos.filter(a => a.vivo).map(a => a.y)) - 24 : 0;
    const tronco = (de, ate) => { const p = []; for (let y = de; y < ate; y += 14) p.push([onda(y), y]); p.push([onda(ate), ate]); return p; };
    // o tronco passa um pouco da borda da zona e o svg corta reto: a emenda com a zona vizinha some
    const FOLGA = 16, ate = y => (y >= alt && !fim ? alt + FOLGA : y);
    let o = '';
    const troncoApagado = limite < alt ? pele(braco(tronco(limite || -FOLGA, ate(alt)), grosso, fim ? 3 : grosso), false, grosso * .55) : '';
    let mortos = '', vivos = '';
    // o ramo nasce antes, curva até a pérola e se enrola em volta dela
    alvos.forEach(a => {
      const y0 = Math.max(4, a.y - (estreito ? 34 : 62)), x0 = onda(y0), lado = Math.sign(a.x - x0) || 1, R = a.r + (estreito ? 4 : 7), pts = [];
      const ini = [a.x - lado * R * .2, a.y - R];
      for (let t = 0; t <= 1; t += .06) pts.push(bez([[x0, y0], [x0 + lado * (estreito ? 2 : 14), y0 + (estreito ? 18 : 44)], [a.x - lado * (estreito ? 18 : 74), a.y - R - (estreito ? 6 : 4)], ini], t));
      for (let g = 6; g <= 250; g += 12) { const an = (-90 - lado * 12 + lado * g) * Math.PI / 180; pts.push([a.x + Math.cos(an) * R, a.y + Math.sin(an) * R]); }
      const ramo = pele(braco(pts, grosso * .72, 1.6), a.vivo, grosso * .4);
      if (a.vivo) vivos += ramo; else mortos += ramo;
    });
    // cada tronco cobre a raiz dos próprios ramos
    o = mortos + troncoApagado + vivos;
    if (limite > 0) o += pele(braco(tronco(-FOLGA, ate(limite)), grosso, limite < alt ? grosso * .9 : grosso), true, grosso * .55);
    const svg = s('svg', { class: 'tentaculo', 'aria-hidden': 'true', width: base.width, height: base.height, viewBox: `0 0 ${base.width} ${base.height}` });
    svg.innerHTML = o;
    z.querySelector('.lugar').after(svg);
  });
}
