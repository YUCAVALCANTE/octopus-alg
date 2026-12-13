// Octopus.alg: o fundo do mar. O jogo inteiro acontece embaixo d'água: a página escurece conforme se desce,
// o plâncton e as bolhas flutuam no fundo, a tela inicial mostra o Arquivo submerso (cada mundo concluído acende
// uma câmara) e o mapa é uma descida em 12 zonas, do recife raso à fossa.
import { L } from './i18n.js';
import { h, s } from './ui.js';

// As 12 zonas da descida: profundidade, nome do lugar e cor da água. A cor escurece com a profundidade.
export const ZONAS = [
  { prof: 10, nome: ['Recife raso', 'Shallow reef'], agua: '#1B5566' },
  { prof: 40, nome: ['Floresta de algas', 'Kelp forest'], agua: '#1A4A60' },
  { prof: 120, nome: ['Naufrágio das gavetas', 'Shipwreck of drawers'], agua: '#1B3F5A' },
  { prof: 300, nome: ['Arquivo submerso', 'Sunken archive'], agua: '#1E3555' },
  { prof: 600, nome: ['Torres de coral', 'Coral towers'], agua: '#232D52' },
  { prof: 900, nome: ['Caverna dos ecos', 'Echo cave'], agua: '#27274D' },
  { prof: 1500, nome: ['Correnteza', 'The current'], agua: '#2A2248' },
  { prof: 2200, nome: ['Concha espiral', 'Spiral shell'], agua: '#2B1D43' },
  { prof: 3000, nome: ['Bosque de corais', 'Coral grove'], agua: '#29193D' },
  { prof: 4000, nome: ['Fontes termais', 'Hydrothermal vents'], agua: '#251535' },
  { prof: 6000, nome: ['Planície abissal', 'Abyssal plain'], agua: '#1F112D' },
  { prof: 10900, nome: ['Fossa', 'The trench'], agua: '#190C24' },
];
export const metros = p => `${p.toLocaleString(L('pt-BR', 'en-US'))} m`;

// ---------- oceano de fundo: plâncton e bolhas num canvas fixo, atrás de tudo ----------
let parar = null;
export function oceano(ligado) {
  parar?.(); parar = null;
  let cv = document.getElementById('oceano');
  if (!cv) { cv = h('canvas', { id: 'oceano', 'aria-hidden': 'true' }); document.body.prepend(cv); }
  const ctx = cv.getContext('2d');
  if (!ctx) return;
  const dpr = Math.min(2, devicePixelRatio || 1);
  let W = 0, H = 0;
  const medir = () => { W = innerWidth; H = innerHeight; cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); };
  medir();
  const rnd = (a, b) => a + Math.random() * (b - a);
  const pl = Array.from({ length: Math.round(Math.min(70, W / 18)) }, () => ({ x: rnd(0, W), y: rnd(0, H), r: rnd(.6, 2.1), v: rnd(.05, .22), f: rnd(0, 6.28), a: rnd(.18, .55), rosa: Math.random() < .25 }));
  const bo = Array.from({ length: 9 }, () => ({ x: rnd(0, W), y: rnd(0, H), r: rnd(2, 6), v: rnd(.3, .8), f: rnd(0, 6.28) }));
  const desenhar = t => {
    ctx.clearRect(0, 0, W, H);
    for (const p of pl) {
      ctx.globalAlpha = p.a * (.7 + .3 * Math.sin(t / 900 + p.f));
      ctx.fillStyle = p.rosa ? '#F7A6C2' : '#BFEDE8';
      ctx.beginPath(); ctx.arc(p.x + Math.sin(t / 2400 + p.f) * 6, p.y, p.r, 0, 6.283); ctx.fill();
    }
    ctx.globalAlpha = .45; ctx.strokeStyle = '#E6F7F5'; ctx.lineWidth = 1;
    for (const b of bo) { ctx.beginPath(); ctx.arc(b.x + Math.sin(t / 700 + b.f) * 4, b.y, b.r, 0, 6.283); ctx.stroke(); }
    ctx.globalAlpha = 1;
  };
  if (!ligado) { desenhar(0); addEventListener('resize', () => { medir(); desenhar(0); }, { once: true }); return; }
  let id = 0, ultimo = performance.now();
  const passo = t => {
    const dt = Math.min(50, t - ultimo); ultimo = t;
    for (const p of pl) { p.y -= p.v * dt / 16; if (p.y < -4) { p.y = H + 4; p.x = rnd(0, W); } }
    for (const b of bo) { b.y -= b.v * dt / 16; if (b.y < -10) { b.y = H + 10; b.x = rnd(0, W); } }
    desenhar(t);
    id = requestAnimationFrame(passo);
  };
  const vis = () => { cancelAnimationFrame(id); if (!document.hidden) { ultimo = performance.now(); id = requestAnimationFrame(passo); } };
  addEventListener('resize', medir);
  document.addEventListener('visibilitychange', vis);
  id = requestAnimationFrame(passo);
  parar = () => { cancelAnimationFrame(id); removeEventListener('resize', medir); document.removeEventListener('visibilitychange', vis); };
}

// ---------- tela inicial: o Arquivo submerso ----------
// estados: lista de 12 com 'acesa' (mundo concluído), 'atual', 'aberta' (jogável) ou 'fechada' (ainda não chegou)
const PEIXE = 'M0 0c5-5 13-6 19 0-6 6-14 5-19 0zM18 0l7-5v10z';
export function cenaArquivo(estados) {
  const svg = s('svg', { viewBox: '0 0 560 340', class: 'cena-mar', 'aria-hidden': 'true', preserveAspectRatio: 'xMidYMid slice' });
  const jan = (k, x, y) => {
    const e = estados[k];
    return `<g class="camara ${e}" transform="translate(${x} ${y})"><path d="M-11 22V2a11 11 0 0 1 22 0v20z" class="cam-luz"/>`
      + (e === 'fechada' ? '<path d="M-11 9h22M0-9v31" class="cam-grade"/>' : '')
      + `<text x="0" y="17" class="cam-n">${String(k + 1).padStart(2, '0')}</text></g>`;
  };
  const janelas = Array.from({ length: 12 }, (_, k) => jan(k, 262 + (k % 6) * 30, k < 6 ? 150 : 196)).join('');
  svg.innerHTML = `
  <defs>
    <linearGradient id="mar-agua" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2B8090"/><stop offset=".45" stop-color="#1E4A68"/><stop offset="1" stop-color="#26193F"/></linearGradient>
    <linearGradient id="mar-raio" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9FFFC" stop-opacity=".5"/><stop offset="1" stop-color="#E9FFFC" stop-opacity="0"/></linearGradient>
    <radialGradient id="mar-brilho" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FFD98A"/><stop offset="1" stop-color="#F4B860" stop-opacity="0"/></radialGradient>
    <linearGradient id="mar-areia" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4A3A5E"/><stop offset="1" stop-color="#2A1D3C"/></linearGradient>
  </defs>
  <rect width="560" height="340" fill="url(#mar-agua)"/>
  <g class="raios"><path class="raio r1" d="M90 0h46L70 340H-10z"/><path class="raio r2" d="M230 0h30L250 340h-70z"/><path class="raio r3" d="M380 0h40L480 340h-90z"/><path class="raio r4" d="M500 0h30l60 340h-50z"/></g>
  <path d="M0 0h560v8q-17.5 7-35 0t-35 0t-35 0t-35 0t-35 0t-35 0t-35 0t-35 0t-35 0t-35 0t-35 0t-35 0t-35 0t-35 0t-35 0t-35 0z" fill="#BFEDE8" opacity=".16"/>
  <g class="ruinas-longe" fill="#2A4466" opacity=".8">
    <path d="M18 250V170h14v80zM44 250v-58h14v58zM10 166h56v-8H10z"/><path d="M500 250v-96h16v96zM530 250v-70h16v70zM494 150h62v-10h-62z"/>
    <path d="M96 252c0-40 22-64 50-64s50 24 50 64h-16c0-30-14-48-34-48s-34 18-34 48z"/>
  </g>
  <g class="arquivo">
    <path d="M232 118l98-46 98 46z" fill="#3B3566" stroke="#5E5594" stroke-width="2"/>
    <path d="M300 72c0-18 14-30 30-30s30 12 30 30" fill="#352F5E" stroke="#5E5594" stroke-width="2"/>
    <circle cx="330" cy="100" r="9" fill="none" stroke="#F08FB0" stroke-width="2" opacity=".8"/>
    <path d="M323 104q7 6 14 0M325 108l-3 6M330 109v6M335 108l3 6" stroke="#F08FB0" stroke-width="1.6" fill="none" stroke-linecap="round" opacity=".8"/>
    <rect x="240" y="118" width="180" height="112" fill="#2E2A55" stroke="#5E5594" stroke-width="2"/>
    <g fill="#3D3870">${[244, 404].map(x => `<rect x="${x}" y="122" width="12" height="106"/>`).join('')}</g>
    ${janelas}
    <path d="M226 230h208v10H226zM216 240h228v10H216z" fill="#3B3566" stroke="#5E5594" stroke-width="1.5"/>
    <path d="M318 230v-18a12 12 0 0 1 24 0v18z" fill="#1A1430" stroke="#5E5594" stroke-width="1.5"/>
  </g>
  <g class="cardume">${[0, 1, 2, 3, 4, 5].map(k => `<g transform="translate(${-40 - (k % 3) * 22} ${70 + k * 9 + (k % 2) * 6}) scale(${.7 + (k % 3) * .15})"><path class="peixe p${k}" d="${PEIXE}"/></g>`).join('')}</g>
  <g class="agua-viva" transform="translate(470 70)"><path d="M-16 0a16 14 0 0 1 32 0q-4 4-8 0-4 4-8 0-4 4-8 0-4 4-8 0z" fill="#F7A6C2" opacity=".55"/><path d="M-10 4q-3 14 2 26M-3 4q2 12-1 24M4 4q3 12 0 22M10 4q-2 12 3 24" stroke="#F7A6C2" stroke-width="1.4" fill="none" opacity=".6"/></g>
  <path d="M0 268c60-14 120 6 190-4s140-18 210-6 120 10 160 0v82H0z" fill="url(#mar-areia)"/>
  <g fill="none" stroke="#6B5A86" stroke-width="1.2" opacity=".6"><path d="M40 300q20-6 40 0t40 0"/><path d="M300 312q20-6 40 0t40 0"/><path d="M430 296q16-5 32 0t32 0"/></g>
  <g class="coral" transform="translate(470 270)"><path d="M0 0c-4-20-18-26-16-44M0 0c2-22 10-30 6-50M0 0c8-16 22-20 24-36M-2-28c-8-6-12-14-10-22M4-34c8-4 12-10 12-18" stroke="#F08FB0" stroke-width="5" stroke-linecap="round" fill="none"/></g>
  <g class="coral c2" transform="translate(150 280)"><path d="M0 0c-2-14-10-20-8-32M0 0c3-16 9-22 6-34M0 0c6-10 14-14 16-24" stroke="#F4B860" stroke-width="4" stroke-linecap="round" fill="none" opacity=".85"/></g>
  <g class="algas">
    <path class="alga a0" d="M28 340c-12-34 14-58 0-92-8-22 8-38 4-58" stroke="#2E8F88" stroke-width="7" fill="none" stroke-linecap="round"/>
    <path class="alga a1" d="M52 340c-8-30 10-46 0-74" stroke="#3FB8AF" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8"/>
    <path class="alga a2" d="M534 340c10-34-12-56 0-90 6-20-6-34-2-52" stroke="#2E8F88" stroke-width="7" fill="none" stroke-linecap="round"/>
    <path class="alga a3" d="M512 340c6-26-8-40 0-64" stroke="#3FB8AF" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8"/>
  </g>
  <g class="toca-mora" transform="translate(404 300)"><ellipse cx="0" cy="8" rx="34" ry="20" fill="#2A1D3C"/><ellipse cx="0" cy="6" rx="16" ry="11" fill="#120A1C"/>
    <g class="mora-espia"><path d="M-6 8c-2-12 4-22 14-24 8-2 14 4 12 10-2 5-10 6-16 4" fill="#F4B860" stroke="#D99A3D" stroke-width="1.5"/><circle cx="12" cy="-10" r="3" fill="#fff"/><circle cx="12.6" cy="-9.6" r="1.6" fill="#3A1F4A"/></g></g>`;
  return svg;
}

// ---------- decoração de cada zona da descida (silhuetas pequenas, 160×90) ----------
const DECOR = [
  // 01 recife raso: corais em leque e peixinhos
  '<path d="M30 90c-4-22-18-28-16-46M30 90c2-24 10-32 6-52M30 90c8-18 22-22 24-38" stroke="#F08FB0" stroke-width="5" stroke-linecap="round" fill="none"/><path d="M96 90c-2-14-10-20-8-32M96 90c3-16 9-22 6-34" stroke="#F4B860" stroke-width="4" stroke-linecap="round" fill="none"/><path class="peixe-z" d="M110 30c5-5 13-6 19 0-6 6-14 5-19 0zM128 30l7-5v10z" fill="#BFEDE8"/>',
  // 02 floresta de algas
  '<path class="alga-z" d="M24 90c-10-30 12-50 0-80" stroke="#3FB8AF" stroke-width="6" fill="none" stroke-linecap="round"/><path class="alga-z z2" d="M60 90c8-26-10-44 0-74" stroke="#2E8F88" stroke-width="7" fill="none" stroke-linecap="round"/><path class="alga-z" d="M104 90c-6-22 8-36 0-60" stroke="#3FB8AF" stroke-width="5" fill="none" stroke-linecap="round"/><path class="alga-z z2" d="M136 90c6-28-8-42 0-70" stroke="#2E8F88" stroke-width="6" fill="none" stroke-linecap="round"/>',
  // 03 naufrágio das gavetas
  '<path d="M14 80l18-30h96l18 30z" fill="#5A4366" stroke="#8B6FA0" stroke-width="2"/><path d="M60 50V14M60 18l34 14-34 6" stroke="#8B6FA0" stroke-width="3" fill="none"/><g fill="#F4B860" opacity=".85"><rect x="40" y="58" width="16" height="10" rx="2"/><rect x="62" y="58" width="16" height="10" rx="2"/><rect x="84" y="58" width="16" height="10" rx="2"/></g>',
  // 04 arquivo submerso
  '<path d="M30 30l50-22 50 22z" fill="#5E5594"/><rect x="34" y="30" width="92" height="52" fill="#3D3870"/><g fill="#F4B860" opacity=".9"><path d="M46 70V50a6 6 0 0 1 12 0v20zM74 70V50a6 6 0 0 1 12 0v20zM102 70V50a6 6 0 0 1 12 0v20z"/></g><path d="M26 82h108v6H26z" fill="#5E5594"/>',
  // 05 torres de coral (pilhas)
  '<g fill="#F08FB0"><rect x="30" y="70" width="34" height="12" rx="4"/><rect x="34" y="56" width="26" height="12" rx="4"/><rect x="38" y="42" width="18" height="12" rx="4"/></g><g fill="#3FB8AF"><rect x="96" y="70" width="34" height="12" rx="4"/><rect x="100" y="56" width="26" height="12" rx="4"/><rect x="104" y="42" width="18" height="12" rx="4" opacity=".7"/><rect x="108" y="28" width="10" height="12" rx="4" opacity=".45"/></g>',
  // 06 caverna dos ecos
  '<path d="M0 90V40C20 10 60 0 80 0s60 10 80 40v50h-30c0-30-20-50-50-50S30 60 30 90z" fill="#3A2E5E"/><g fill="none" stroke="#BFEDE8" stroke-width="1.6" opacity=".7"><path d="M64 70a16 16 0 0 1 32 0"/><path d="M56 70a24 24 0 0 1 48 0" opacity=".6"/><path d="M48 70a32 32 0 0 1 64 0" opacity=".35"/></g>',
  // 07 correnteza
  '<g fill="none" stroke="#BFEDE8" stroke-width="2" stroke-linecap="round" opacity=".6"><path class="corrente" d="M6 30c30-12 50 12 80 0s50-12 70 0"/><path class="corrente z2" d="M0 52c30-12 50 12 80 0s50-12 76 0"/><path class="corrente" d="M10 74c30-12 50 12 80 0s50-12 66 0"/></g>',
  // 08 concha espiral
  '<path d="M80 80a34 34 0 1 1 30-50 24 24 0 1 1-30 30 14 14 0 1 1 14-16" fill="none" stroke="#F4B860" stroke-width="5" stroke-linecap="round"/>',
  // 09 bosque de corais-árvore
  '<g stroke="#F08FB0" stroke-width="4" stroke-linecap="round" fill="none"><path d="M40 90V50M40 60l-14-18M40 54l14-20M26 42l-6-10M54 34l6-10"/><path d="M114 90V46M114 58l-16-16M114 52l14-18M98 42l-4-12M128 34l8-10" stroke="#B97AE0"/></g>',
  // 10 fontes termais
  '<path d="M30 90l12-40h14l12 40zM100 90l10-30h12l10 30z" fill="#4A3A5E"/><g class="fumaca" fill="#C9B8D8" opacity=".35"><circle cx="49" cy="40" r="8"/><circle cx="54" cy="26" r="10"/><circle cx="46" cy="10" r="9"/><circle cx="116" cy="50" r="7"/><circle cx="120" cy="36" r="9"/></g>',
  // 11 planície abissal: peixe-lanterna
  '<path d="M40 60c14-16 46-18 64 0-18 18-50 16-64 0z" fill="#3A2E5E" stroke="#6B5A86" stroke-width="2"/><path d="M104 60l18-12v24z" fill="#3A2E5E"/><path d="M60 46q-6-24 14-30" stroke="#6B5A86" stroke-width="2" fill="none"/><circle class="lanterna" cx="76" cy="16" r="5" fill="#F4B860"/><circle cx="54" cy="56" r="3" fill="#F4B860"/>',
  // 12 fossa
  '<path d="M0 0h50l14 90h32l14-90h50v90H0z" fill="#2A1D3C"/><path d="M70 90V60M80 90V50M90 90V64" stroke="#6B5A86" stroke-width="1.2" stroke-dasharray="2 4"/>',
];
export function decorZona(k) {
  const svg = s('svg', { viewBox: '0 0 160 90', class: 'zona-decor', 'aria-hidden': 'true' });
  svg.innerHTML = DECOR[k] || '';
  return svg;
}
