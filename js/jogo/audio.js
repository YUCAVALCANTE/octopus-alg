// Octopus.alg: sons sintetizados na hora (WebAudio), sem arquivos. O tema é o fundo do mar:
// bolhas que sobem (seno com o tom subindo), notas de marimba macia numa escala pentatônica e um eco curto.
// Ficam ligados por padrão e o botão do topo desliga; nada toca antes da primeira interação (regra dos navegadores).
let ligado = true, AC = null, saida = null;
export const somLigado = () => ligado;
export function ligarSom(v) { ligado = !!v; }

const N = { G3: 196, A3: 220, C4: 261.6, D4: 293.7, E4: 329.6, G4: 392, A4: 440, C5: 523.3, D5: 587.3, E5: 659.3, G5: 784, A5: 880, C6: 1046.5 };

function ctx() {
  if (!AC) {
    AC = new (window.AudioContext || window.webkitAudioContext)();
    saida = AC.createGain(); saida.gain.value = 0.12;
    const lp = AC.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 3600;
    // eco curto, como dentro d'água
    const eco = AC.createDelay(); eco.delayTime.value = 0.11;
    const volta = AC.createGain(); volta.gain.value = 0.22;
    saida.connect(lp); lp.connect(AC.destination); lp.connect(eco); eco.connect(volta); volta.connect(eco); volta.connect(AC.destination);
  }
  if (AC.state === 'suspended') AC.resume();
  return AC;
}

// Nota de marimba: seno + harmônico curto
function nota(f, t, dur = 0.5, vol = 1) {
  [[f, 'sine', 1], [f * 4, 'sine', 0.18], [f * 2.01, 'triangle', 0.25]].forEach(([fq, tipo, g], i) => {
    const o = AC.createOscillator(), e = AC.createGain();
    o.type = tipo; o.frequency.value = fq;
    const d = i === 1 ? dur * 0.25 : dur;
    e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(g * vol, t + 0.005); e.gain.exponentialRampToValueAtTime(0.0008, t + d);
    o.connect(e).connect(saida); o.start(t); o.stop(t + d + 0.05);
  });
}
// Bolha: seno curto com o tom subindo depressa
function bolha(t, f = 380, sobe = 2.4, dur = 0.09, vol = 0.8) {
  const o = AC.createOscillator(), e = AC.createGain();
  o.type = 'sine'; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * sobe, t + dur);
  e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(vol, t + 0.008); e.gain.exponentialRampToValueAtTime(0.0008, t + dur);
  o.connect(e).connect(saida); o.start(t); o.stop(t + dur + 0.03);
}
// Baque grave e abafado (erro, gaveta)
function baque(t, f = 140, dur = 0.18, vol = 0.9) {
  const o = AC.createOscillator(), e = AC.createGain();
  o.type = 'triangle'; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * 0.6, t + dur);
  e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(vol, t + 0.01); e.gain.exponentialRampToValueAtTime(0.0008, t + dur);
  o.connect(e).connect(saida); o.start(t); o.stop(t + dur + 0.03);
}

const SONS = {
  clique: t => bolha(t, 520, 1.8, 0.06, 0.5),
  mover: t => bolha(t, 300, 2, 0.08, 0.6),
  passo: t => nota(N.G4, t, 0.25, 0.6),
  tique: t => bolha(t, 900, 1.3, 0.04, 0.35),
  ponteiro: t => { nota(N.E5, t, 0.18, 0.5); },
  gaveta: t => { baque(t, 220, 0.12, 0.6); bolha(t + 0.05, 420, 2.2, 0.08, 0.5); },
  ok: t => { nota(N.E5, t, 0.45); nota(N.A5, t + 0.09, 0.7); bolha(t + 0.12, 600, 2.2, 0.1, 0.4); },
  erro: t => { baque(t, 180, 0.22); nota(N.C4, t + 0.1, 0.4, 0.5); },
  virar: t => { bolha(t, 340, 1.6, 0.07, 0.4); },
  fim: t => { [N.C5, N.E5, N.G5, N.A5].forEach((f, i) => nota(f, t + i * 0.08, 0.5)); nota(N.C6, t + 0.34, 1.1); [0, .1, .22, .3, .4].forEach((d, i) => bolha(t + 0.4 + d, 300 + i * 90, 2.4, 0.1, 0.4)); },
  conquista: t => { [N.C5, N.D5, N.E5, N.G5, N.A5, N.C6].forEach((f, i) => nota(f, t + i * 0.06, 0.4, 0.8)); nota(N.E5, t + 0.42, 0.9); nota(N.C6, t + 0.5, 1.3); },
  nivel: t => { [N.G4, N.C5, N.E5, N.G5, N.C6].forEach((f, i) => nota(f, t + i * 0.07, 0.6)); [0, .08, .16, .24, .32, .4].forEach((d, i) => bolha(t + 0.35 + d, 260 + i * 70, 2.6, 0.12, 0.45)); },
};

export function som(tipo) {
  if (!ligado || !SONS[tipo]) return;
  try { const c = ctx(); SONS[tipo](c.currentTime + 0.01); } catch { /* sem áudio, sem problema */ }
}
