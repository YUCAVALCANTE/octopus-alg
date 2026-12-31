// Octopus.alg: os 12 lugares da descida em arte geométrica (triângulos, arcos, módulos e labirintos) e o cabo
// de descida, que liga a boia da superfície ao fundo e segura uma lanterna por lição. Tudo em SVG feito por código.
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
    + leque(190, CHAO, 74, [AMBAR2, AMBAR, '#FFE2A8', AMBAR], 60) + leque(300, CHAO, 46, [TURQ2, TURQ, ESPUMA], 34) + leque(1100, CHAO, 50, [TURQ2, TURQ, ESPUMA, TURQ], 40) + leque(470, CHAO, 34, [ROSA2, ROSA, CLARO], 18) + leque(690, CHAO, 40, [AMBAR2, AMBAR, '#FFE2A8'], 20)
    + peixe(230, 210, 1.3, AMBAR, '#FFE2A8') + peixe(290, 250, .9, AMBAR, '#FFE2A8') + peixe(690, 206, 1.3, ESPUMA, TURQ, -1) + peixe(640, 236, 1, ESPUMA, TURQ, -1),
  // 02 floresta de algas: cada touceira tem o dobro da anterior
  () => [[812, 1], [866, 2], [930, 4], [1010, 8]].map(([x, n], i) => alga(x, n, 38, i % 2 ? '#4FC9BE' : TURQ, i % 2 ? TURQ2 : '#1F6B69')).join('') + alga(1090, 10, 34, '#2E9C94', '#1F6B69')
    + alga(150, 9, 40, TURQ, TURQ2) + alga(236, 7, 36, '#58D0B8', '#1F6B69') + alga(306, 4, 32, TURQ, TURQ2) + alga(420, 2, 26, TURQ, TURQ2) + alga(690, 2, 26, TURQ, TURQ2) + peixe(700, 210, 1.2, AMBAR, '#FFE2A8', -1) + peixe(330, 230, 1.2, ROSA, CLARO),
  // 03 naufrágio das gavetas: o casco é um vetor, casas numeradas a partir do zero
  () => `<g transform="rotate(7 950 448) translate(0 14)">` + pol([[770, 320], [1130, 296], [1080, CHAO + 6], [830, CHAO + 6]], '#5A3B6B') + pol([[770, 320], [1130, 296], [1121, 324], [778, 346]], '#8B5F96') + pol([[930, CHAO + 6], [1080, CHAO + 6], [1130, 296], [1010, 304]], '#47305A')
    + [0, 1, 2, 3, 4].map(i => `<g transform="rotate(-3.6 ${820 + i * 54} 376)">${ret(818 + i * 54, 354, 48, 46, i === 2 ? '#FFE2A8' : AMBAR)}${pol([[818 + i * 54, 400], [866 + i * 54, 400], [866 + i * 54, 354]], AMBAR2, 'opacity=".55"')}<text x="${842 + i * 54}" y="385" text-anchor="middle" class="cn-num">${i}</text></g>`).join('')
    + pol([[936, 316], [936, 168], [940, 150], [943, 162], [947, 144], [948, 316]], '#8B5F96')
    + pol([[948, 176], [1040, 226], [1022, 232], [1030, 250], [1004, 248], [1000, 268], [976, 258], [964, 280], [948, 268]], ROSA) + pol([[948, 176], [948, 268], [964, 280], [984, 224]], CLARO) + '</g>'
    + `<g transform="rotate(-24 850 400)">${ret(716, 414, 128, 9, '#8B5F96')}${pol([[724, 423], [800, 423], [788, 446], [772, 436], [756, 452], [742, 438]], ROSA2)}</g>`
    + pol([[140, CHAO], [196, 330], [252, CHAO]], '#5A3B6B') + pol([[196, 330], [252, CHAO], [206, CHAO]], '#47305A') + ret(240, 400, 58, 48, AMBAR2) + ret(240, 400, 58, 14, AMBAR) + ret(264, 408, 10, 14, AMEIXA) + leque(330, CHAO, 34, [TURQ2, TURQ, ESPUMA], 20) + peixe(250, 240, 1.2, ESPUMA, TURQ),
  // 04 arquivo submerso: colunas em ordem e a do meio acesa, como na busca binária
  () => pol([[790, 230], [945, 130], [1100, 230]], LILAS) + pol([[945, 130], [1100, 230], [945, 230]], LILAS2) + circ(945, 190, 18, AMBAR) + circ(945, 190, 9, '#FFF1CF') + ret(800, 230, 290, 218, '#3D3870') + ret(790, 230, 310, 16, '#A99BE6')
    + [0, 1, 2, 3, 4].map(i => arco(816 + i * 54, CHAO - 8, 42, 170, i === 2 ? AMBAR : '#25204A') + (i === 2 ? arco(824 + i * 54, CHAO - 8, 26, 140, '#FFF1CF') : '') + ret(808 + i * 54, 246, 6, 202, LILAS)).join('') + ret(1078, 246, 6, 202, LILAS) + ret(780, CHAO - 10, 330, 16, '#A99BE6')
    + [[140, 210], [200, 150], [260, 250]].map(([x, h]) => ret(x, CHAO - h, 34, h, LILAS2) + ret(x, CHAO - h, 12, h, LILAS) + ret(x - 7, CHAO - h - 12, 48, 12, '#A99BE6')).join('') + pol([[128, 222], [310, 180], [310, 192], [128, 236]], '#A99BE6') + peixe(480, 300, 1, AMBAR, '#FFE2A8'),
  // 05 torres de coral: a pilha, o último a entrar fica em cima
  () => [[820, 6, ROSA, CLARO, ROSA2], [930, 9, TURQ, ESPUMA, TURQ2], [1040, 4, AMBAR, '#FFE2A8', AMBAR2], [170, 8, TURQ, ESPUMA, TURQ2], [270, 5, ROSA, CLARO, ROSA2], [370, 2, AMBAR, '#FFE2A8', AMBAR2], [676, 2, ROSA, CLARO, ROSA2]].map(([x, n, a, b, c]) => Array.from({ length: n }, (_, i) => { const w = 88 - i * 4, y = CHAO - 34 - i * 34; return ret(x - w / 2, y, w, 30, a, 'rx="15"') + `<path d="M${x - w / 2} ${y + 15}a15 15 0 0 1 15 -15h${w - 30}a15 15 0 0 1 15 15z" fill="${i === n - 1 ? '#fff' : b}" opacity="${i === n - 1 ? .85 : .7}"/>` + [0, 1, 2].map(k => circ(x - w / 4 + k * w / 4, y + 21, 3, c)).join(''); }).join('')).join('') + peixe(510, 214, 1.2, AMBAR, '#FFE2A8'),
  // 06 caverna dos ecos: um arco dentro do outro, até o menor (recursão)
  () => [[300, 330, '#3A2E5E'], [246, 278, '#5E5594'], [196, 226, '#3A2E5E'], [150, 176, '#C9557F'], [108, 128, '#3A2E5E'], [70, 84, AMBAR], [36, 44, '#FFF1CF']].map(([w, h, c]) => arco(945 - w / 2, CHAO + 4, w, h, c)).join('')
    + [[200, 210, 230], [200, 156, 172], [200, 104, 116], [200, 56, 62]].map(([x, w, h], i) => arco(x - w / 2, CHAO + 4, w, h, [LILAS2, '#2C2450', TURQ2, ESPUMA][i])).join('') + leque(330, CHAO, 30, [TURQ2, TURQ, ESPUMA], 16) + leque(700, CHAO, 36, [ROSA2, ROSA, CLARO], 20) + peixe(520, 230, 1.1, AMBAR, '#FFE2A8'),
  // 07 correnteza: a água põe as colunas em ordem de tamanho
  () => [60, 96, 132, 168, 204, 240, 276].map((h, i) => ret(800 + i * 42, CHAO - h, 34, h, [ROSA2, '#D9668F', ROSA, AMBAR, '#8BE3DB', TURQ, TURQ2][i]) + pol([[800 + i * 42, CHAO - h], [834 + i * 42, CHAO - h], [800 + i * 42, CHAO - h + 34]], '#ffffff55')).join('')
    + [150, 90, 220, 60, 180].map((h, i) => ret(130 + i * 42, CHAO - h, 34, h, [ROSA, AMBAR, TURQ, ROSA2, LILAS][i]) + pol([[130 + i * 42, CHAO - h], [164 + i * 42, CHAO - h], [130 + i * 42, CHAO - h + 34]], '#ffffff44')).join('')
    + [0, 1, 2, 3].map(i => lin(`M0 ${132 + i * 30}${Array.from({ length: 10 }, (_, k) => `a60 ${26 + i * 4} 0 0 ${k % 2} 120 0`).join('')}`, ESPUMA, 5 - i, `opacity="${.34 - i * .06}"`)).join('') + peixe(560, 205, 1.1, AMBAR, '#FFE2A8', -1) + peixe(660, 250, 1.1, AMBAR, '#FFE2A8', -1),
  // 08 concha espiral: quartos de círculo que crescem somando os dois anteriores
  () => {
    // cada câmara é uma cópia menor da anterior, girada: a mesma regra até o centro
    const R = 192, g = 2.7, cx = 918, cy = CHAO - 84, fim = Math.PI * 2 - .35, em = th => { const q = R * g ** ((th - fim) / (Math.PI * 2)); return [cx + Math.cos(th) * q, cy + Math.sin(th) * q]; };
    const cores = [LILAS, ROSA, AMBAR, CLARO, TURQ, ROSA2], T = Math.PI / 5; let o = '';
    for (let i = 27; i >= 0; i--) {
      const t1 = fim - i * T, passos = [0, .25, .5, .75, 1], fora = passos.map(f => em(t1 - T + f * T)), dentro = passos.map(f => em(t1 - Math.PI * 2 - f * T));
      o += pol([...fora, ...dentro], cores[i % 6], `stroke="${AMEIXA}" stroke-width="2.4" stroke-linejoin="round"`) + pol([...fora, ...fora.map(([x, y]) => [cx + (x - cx) * .84, cy + (y - cy) * .84]).reverse()], '#ffffff', 'opacity=".22"');
    }
    // a boca, por trás das câmaras: continua a última volta e mostra o escuro de dentro
    const [x1, y1] = em(fim), [x0, y0] = em(fim - Math.PI * 2 + 1.05), [lx, ly] = em(fim + .16), [mx, my] = em(fim - Math.PI * 2);
    o = `<path d="M${mx} ${my}L${x1} ${y1}Q${x1 + 9} ${(y1 + ly) / 2} ${lx} ${ly}C${lx - 6} ${ly + 44} ${x0 + 62} ${y0 + 22} ${x0} ${y0}Z" fill="${CLARO}" stroke="${AMEIXA}" stroke-width="2.4" stroke-linejoin="round"/><path d="M${mx} ${my}L${x1 - 14} ${y1 + 5}Q${x1 - 4} ${(y1 + ly) / 2 + 6} ${lx - 13} ${ly + 2}C${lx - 20} ${ly + 34} ${x0 + 58} ${y0 + 9} ${x0} ${y0 - 8}Z" fill="${ROSA2}"/><path d="M${mx} ${my}L${x1 - 40} ${y1 + 14}Q${x1 - 34} ${(y1 + ly) / 2 + 14} ${lx - 50} ${ly + 4}C${lx - 58} ${ly + 20} ${x0 + 44} ${y0 - 4} ${x0} ${y0 - 14}Z" fill="${AMEIXA}"/>` + o;
   return o + [[150, 60], [230, 100], [320, 40]].map(([px, r], i) => [1, .75, .5, .25].map((f, k) => `<path d="M${px - r * f} ${CHAO}a${r * f} ${r * f} 0 0 1 ${2 * r * f} 0z" fill="${[[LILAS2, LILAS], [ROSA2, ROSA], [AMBAR2, AMBAR]][i][k % 2]}"/>`).join('')).join('') + peixe(300, 220, 1.2, ESPUMA, TURQ); },
  // 09 bosque de corais: cada galho se divide em dois
  () => ramos(945, CHAO, 122, -90, 4, ROSA, AMBAR) + ramos(215, CHAO, 74, -90, 4, LILAS, ESPUMA) + ramos(400, CHAO, 34, -90, 3, TURQ, '#FFE2A8') + ramos(670, CHAO, 34, -90, 3, TURQ, CLARO) + peixe(500, 226, 1.1, AMBAR, '#FFE2A8'),
  // 10 fontes termais: as fontes são pontos e os canos, ligações (grafo)
  () => { const p = [[822, 352], [896, 236], [962, 340], [1040, 222], [1112, 346]], ar = [[0, 1], [0, 2], [1, 2], [1, 3], [2, 4], [3, 4]]; return p.map(([x, y], i) => { const h = CHAO - y, w = 70 + h * .3; return monte(x - w * .45, w, h, i % 2 ? '#7B5890' : '#6B4A7C', '#47305A'); }).join('') + ar.map(([a, b]) => lin(`M${p[a]}L${p[b]}`, AMBAR, 6)).join('') + p.map(([x, y], i) => circ(x, y, 24, i % 2 ? ROSA2 : TURQ2) + circ(x, y, 17, i % 2 ? ROSA : TURQ) + circ(x - 5, y - 5, 6, '#ffffffaa')).join('') + [[130, 130, 150], [260, 110, 100]].map(([x, w, h]) => monte(x, w, h, '#6B4A7C', '#47305A') + pol([[x + w * .38, CHAO - h * .85], [x + w * .45, CHAO - h], [x + w * .47, CHAO - h * .85]], AMBAR)).join('') + [[196, 270, 20], [206, 225, 28], [192, 170, 36], [306, 320, 16], [316, 284, 22]].map(([x, y, r]) => circ(x, y, r, '#C9B8D8', 'opacity=".28"')).join(''); },
  // 11 planície abissal: o peixe-lanterna ilumina o caminho do labirinto
  () => '<g transform="translate(148 60) scale(.84)">' + circ(800, 190, 110, AMBAR, 'opacity=".10"') + circ(800, 190, 66, AMBAR, 'opacity=".16"') + lin('M930 220C900 120 830 120 800 180', LILAS, 5) + circ(800, 190, 17, AMBAR) + circ(800, 190, 9, '#FFF6DC')
    + pol([[850, 290], [930, 200], [1030, 210], [1090, 280], [1030, 356], [920, 366]], '#5E4A8C') + pol([[850, 290], [930, 200], [960, 290]], LILAS) + pol([[930, 200], [1030, 210], [960, 290]], '#7B68B8') + pol([[1090, 280], [1150, 226], [1150, 336]], LILAS2) + pol([[960, 366], [1010, 356], [1000, 396]], LILAS2) + pol([[850, 290], [960, 300], [920, 366]], '#2A1D45') + [0, 1, 2, 3].map(i => pol([[866 + i * 22, 293 + i * 2], [880 + i * 22, 294 + i * 2], [873 + i * 22, 314 + i * 2]], '#FFF1CF')).join('') + circ(918, 252, 13, '#FFF1CF') + circ(915, 252, 6, '#1A1430') + '</g>'
    + labirinto(120, 277, 7, 5, 34, '#3A2C66', 16, 23) + labirinto(120, 270, 7, 5, 34, LILAS2, 14, 23) + labirinto(120, 266, 7, 5, 34, LILAS, 7, 23) + lin('M137 256v31', AMBAR, 6) + circ(137, 250, 8, AMBAR),
  // 12 fossa: as paredes se fecham e, no fundo, o portão-labirinto
  () => pol([[0, 230], [60, 170], [130, 214], [190, 186], [330, 360], [420, H], [0, H]], '#2C1B40') + pol([[190, 186], [330, 360], [250, 390], [180, 270]], '#4A3266') + pol([[180, 270], [250, 390], [120, 440]], '#3A2652') + pol([[60, 170], [130, 214], [90, 330]], '#3A2652') + pol([[W, 150], [1150, 200], [1124, 340], [1080, H], [W, H]], '#2C1B40') + pol([[1150, 200], [1124, 340], [1170, 300]], '#4A3266')
    + circ(935, 300, 170, AMBAR, 'opacity=".08"') + arco(805, CHAO + 4, 260, 330, LILAS2) + arco(823, CHAO + 4, 224, 300, '#1D1230') + labirinto(845, 240, 6, 6, 30, AMBAR, 6, 12) + arco(917, CHAO + 4, 36, 40, '#FFF1CF') + [[790, 380], [1080, 380]].map(([x, h]) => ret(x - 12, CHAO - 300, 24, 304, LILAS2) + pol([[x - 18, CHAO - 300], [x, CHAO - 340], [x + 18, CHAO - 300]], AMBAR)).join(''),
];

export function cenaLugar(k, classe = '') {
  const agua = ZONAS[k].agua, prox = ZONAS[Math.min(11, k + 1)].agua, r = sorteio(k + 3);
  // ao longe: montes facetados; embaixo: o chão, que já tem a cor da zona seguinte
  const n = 2 + k % 3, longe = Array.from({ length: n }, (_, i) => { const w = 1200 / n * (.75 + r() * .7); return monte(i * 1200 / n - 60 + r() * 90, w, 90 + r() * 190, mix(agua, '#8BE3DB', .10), mix(agua, '#8BE3DB', .04)); }).join('');
  const COR_CHAO = mix(prox, '#D9B8E8', .10);
  let chao = ret(0, CHAO, W, H - CHAO + 2, COR_CHAO), ant = CHAO;
  // cada zona tem o seu relevo: facetas largas ou miúdas, rasas ou fundas; embaixo elas somem na água da zona seguinte
  const passo = [60, 100, 40, 150, 75, 50, 120, 60, 100, 48, 200, 80][k], relevo = [14, 26, 10, 30, 18, 24, 12, 20, 30, 14, 10, 26][k];
  for (let x = 0; x < W; x += passo) { const y = CHAO - 4 - r() * relevo; chao += pol([[x, H + 2], [x, ant], [x + passo, y], [x + passo, H + 2]], COR_CHAO, `stroke="${COR_CHAO}"`) + pol([[x, ant], [x + passo, y], [x + passo * (.35 + r() * .3), CHAO + 20 + r() * 26]], mix(prox, '#D9B8E8', .16 + r() * .08)); ant = y; }
  chao += `<linearGradient id="some-${k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${prox}" stop-opacity="0"/><stop offset="1" stop-color="${prox}"/></linearGradient>` + ret(0, H - 46, W, 48, `url(#some-${k})`);
  const svg = s('svg', { viewBox: matchMedia('(max-width: 820px)').matches ? `738 -20 410 ${H + 20}` : `0 0 ${W} ${H}`, class: `lugar ${classe}`, 'aria-hidden': 'true', preserveAspectRatio: 'xMidYMax slice' });
  svg.innerHTML = longe + LUGARES[k]() + chao;
  return svg;
}

// ---------- o cabo de descida ----------
// Como num mergulho de verdade: uma boia na superfície, um cabo até o fundo e um peso na ponta. De cada lado saem
// cabinhos com uma lanterna por lição. A parte já percorrida fica acesa.
export function boia() {
  const svg = s('svg', { class: 'boia', viewBox: '0 0 160 130', 'aria-hidden': 'true' });
  svg.innerHTML = pol([[80, 6], [80, 40], [112, 22]], AMBAR) + pol([[80, 6], [112, 22], [80, 24]], '#FFE2A8') + ret(77.5, 4, 5, 46, CLARO)
    + pol([[52, 50], [108, 50], [122, 78], [38, 78]], ROSA) + pol([[52, 50], [80, 50], [72, 78], [38, 78]], CLARO) + pol([[38, 78], [122, 78], [104, 104], [56, 104]], ROSA2) + pol([[38, 78], [72, 78], [70, 104], [56, 104]], '#D9668F')
    + ret(74, 104, 12, 8, AMEIXA) + `<circle cx="80" cy="118" r="7" fill="none" stroke="#FFE2A8" stroke-width="4"/>`;
  return svg;
}
// a linha d'água: três ondas de papel, da espuma até a cor do primeiro mundo
export function ondas() {
  const svg = s('svg', { class: 'ondas', viewBox: '0 0 1200 60', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
  const onda = (y, a, passo, fase, c) => { let d = `M${-fase} ${y}`; for (let x = -fase; x < 1200; x += passo) d += `q${passo / 4} ${-a} ${passo / 2} 0t${passo / 2} 0`; return `<path d="${d}V61H${-fase}Z" fill="${c}"/>`; };
  svg.innerHTML = onda(22, 12, 200, 60, mix(ZONAS[0].agua, '#BFEDE8', .5)) + onda(32, 12, 240, 150, mix(ZONAS[0].agua, '#8BE3DB', .25)) + onda(44, 10, 200, 20, ZONAS[0].agua);
  return svg;
}
const linha = pts => `M${pts.map(p => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('L')}`;
const cabo = (d, vivo, fino) => `<path d="${d}" class="cabo ${vivo ? 'aceso' : ''} ${fino ? 'fino' : ''}"/><path d="${d}" class="cabo-fio ${vivo ? 'aceso' : ''} ${fino ? 'fino' : ''}"/>`;

// Mede as lanternas de cada zona e desenha o cabo principal e um cabinho até cada uma.
export function desenharCabo(lista) {
  const zonas = [...lista.querySelectorAll('.zona')];
  zonas.forEach((z, k) => {
    z.querySelector(':scope > .descida-cabo')?.remove();
    const base = z.getBoundingClientRect(), fechada = z.classList.contains('recolhida'), itens = fechada ? [] : [...z.querySelectorAll('.trilha-item')];
    if ((!itens.length && !fechada) || !base.width) return;
    const estreito = base.width < 820, cx = estreito ? 22 : base.width / 2, fim = k === zonas.length - 1;
    const alvos = itens.map(li => { const r = li.querySelector('.trilha-ic').getBoundingClientRect(); return { x: r.left - base.left + r.width / 2, y: r.top - base.top + r.height / 2, r: r.width / 2, vivo: li.classList.contains('feita') || li.classList.contains('atual') }; });
    const chao = z.querySelector('.lugar').getBoundingClientRect(), escala = Math.max(chao.width / W, chao.height / H);
    const alt = fim ? base.height - (H - CHAO) * (estreito ? chao.height / (H + 20) : escala) - 34 : base.height;
    const onda = y => cx + Math.sin(y / alt * Math.PI * 2) * (estreito ? 3 : 9);
    const limite = z.classList.contains('completo') ? alt : Math.max(0, ...alvos.filter(a => a.vivo).map(a => a.y - (estreito ? 0 : 26)));
    const trecho = (de, ate) => { const p = []; for (let y = de; y < ate; y += 12) p.push([onda(y), y]); p.push([onda(ate), ate]); return linha(p); };
    let o = cabo(trecho(0, alt), false);
    if (limite) o += cabo(trecho(0, limite), true);
    let noAntes = -99;
    alvos.forEach(a => {
      // o cabinho sai de um nó no cabo e cai um pouco com o próprio peso até a lanterna
      let y0 = a.y - (estreito ? 0 : 26); if (Math.abs(y0 - noAntes) < 14) y0 = noAntes; noAntes = y0;
      const x0 = onda(y0), lado = Math.sign(a.x - x0) || 1, x1 = a.x - lado * (a.r + 3);
      o += cabo(`M${x0.toFixed(1)} ${y0.toFixed(1)}Q${((x0 + x1) / 2).toFixed(1)} ${(a.y + (estreito ? 5 : 12)).toFixed(1)} ${x1.toFixed(1)} ${a.y.toFixed(1)}`, a.vivo, true)
        + `<circle cx="${x0.toFixed(1)}" cy="${y0.toFixed(1)}" r="${estreito ? 4.5 : 6.5}" class="cabo-no ${a.vivo ? 'aceso' : ''}"/>`;
    });
    if (fim) { const x = onda(alt); o += `<g transform="translate(${x} ${alt}) scale(${estreito ? .8 : 1})">${pol([[-10, 0], [10, 0], [24, 40], [-24, 40]], LILAS)}${pol([[-10, 0], [0, 0], [-6, 40], [-24, 40]], '#A99BE6')}${pol([[10, 0], [24, 40], [10, 40]], LILAS2)}</g>`; }
    const svg = s('svg', { class: 'descida-cabo', 'aria-hidden': 'true', width: base.width, height: base.height, viewBox: `0 0 ${base.width} ${base.height}` });
    svg.innerHTML = o;
    z.querySelector('.lugar').after(svg);
  });
}

// peças da mesma técnica para outros lugares (Octópolis)
export { pol, ret, circ, lin, monte, leque, alga, peixe, ramos, arco, mix, sorteio };
