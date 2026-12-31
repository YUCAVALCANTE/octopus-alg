// Octopus.alg: a voz do bicho, calculada na hora com Web Audio, sem arquivo. Tem controle próprio nos ajustes, separado dos sons
// do jogo. Toca quando a pessoa termina uma lição ou clica no bicho; nunca sozinha.
let ligada = true, a = null, saida = null;
export const vozLigada = () => ligada;
export function ligarVoz(v) { ligada = !!v; }

function falar(t) {
  const tom = (f, t, d, v, tipo = 'sine', { ate = f, ataque = 0.006, meio = 0 } = {}) => {
    const o = a.createOscillator(), g = a.createGain(); o.type = tipo; o.frequency.setValueAtTime(f, t);
    if (meio) o.frequency.exponentialRampToValueAtTime(meio, t + d * 0.4);
    o.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(g).connect(saida); o.start(t); o.stop(t + d + 0.03);
  };
  const gota = (f, t, v = 0.4, sobe = 2.2, d = 0.09) => tom(f, t, d, v, 'sine', { ate: f * sobe });
  [262, 311, 370, 440, 523, 622].forEach((f, i) => { gota(f, t + i * .1, .6, 2, .06); tom(f * 2.4, t + i * .1 + .045, .03, .2, 'triangle'); }); tom(880, t + .72, .42, .5, 'sine', { ate: 180, ataque: .02 }); [300, 400].forEach((f, i) => gota(f, t + 1.12 + i * .1, .35, 1.8, .09)); return 1.4;
}
let ultima = 0;
export function vozDoBicho() {
  if (!ligada || document.hidden || performance.now() - ultima < 900) return;
  try {
    if (!a) { a = new (window.AudioContext || window.webkitAudioContext)(); saida = a.createGain(); saida.gain.value = 0.41; saida.connect(a.destination); }
    if (a.state === 'suspended') a.resume();
    ultima = performance.now(); falar(a.currentTime + 0.02);
  } catch { /* sem áudio, sem problema */ }
}
