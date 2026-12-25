// Octopus.alg: progresso e ajustes no localStorage, com versão. Junta o progresso local com o da conta.
// Cada lição fica em dados.licoes[id] = { concluida, concluidaEm, semErro, pistas, passo }: é a chave que o certificado confere.
const CHAVE = 'octopus-alg:v1';
const VERSAO = 1;

const novo = () => ({
  v: VERSAO,
  ajustes: { idioma: null, textoMaior: false, contraste: false, animacoes: null, sons: true, metricas: true },
  licoes: {}, xp: 0, dias: [], meta: { porSemana: 0 }, revisao: {}, revisoes: [], previsoes: [], diagnostico: null, antesVisto: false,
  avancado: {}, // Octópolis: { a01: { etapas: { 'a01.1': { ok, em, dicas } }, vista, concluida, concluidaEm } }
});

let E = novo(), disponivel = true, aoSalvar = () => {};
export function quandoSalvar(fn) { aoSalvar = fn; }

export function carregar() {
  try {
    const bruto = localStorage.getItem(CHAVE);
    if (bruto) {
      const j = JSON.parse(bruto);
      if (j && j.v === VERSAO) E = { ...novo(), ...j, ajustes: { ...novo().ajustes, ...j.ajustes } };
    }
  } catch { disponivel = false; }
  return E;
}

export function salvar() {
  try { localStorage.setItem(CHAVE, JSON.stringify(E)); } catch { disponivel = false; }
  aoSalvar();
}
export const armazenamentoOk = () => disponivel;
export const estado = () => E;

// Dia local (número de dias desde 1970 no fuso da pessoa)
export const hoje = () => Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);

// Só o que vai para a nuvem (ajustes ficam no aparelho)
export function progresso() {
  const { licoes, xp, dias, meta, revisao, revisoes, previsoes, diagnostico, antesVisto, avancado } = E;
  return { v: VERSAO, licoes, xp, dias, meta, revisao, revisoes, previsoes, diagnostico, antesVisto, avancado };
}

// Junta o progresso da conta com o deste aparelho sem perder nada dos dois lados.
export function juntarProgresso(nuvem) {
  if (!nuvem || nuvem.v !== VERSAO) return;
  for (const [id, m] of Object.entries(nuvem.licoes || {})) {
    const l = E.licoes[id];
    if (!l) { E.licoes[id] = m; continue; }
    l.concluida = l.concluida || m.concluida;
    l.semErro = l.semErro || m.semErro;
    l.concluidaEm = Math.min(l.concluidaEm || Infinity, m.concluidaEm || Infinity);
    if (!isFinite(l.concluidaEm)) delete l.concluidaEm;
    l.passo = Math.max(l.passo || 0, m.passo || 0);
  }
  E.xp = Math.max(E.xp || 0, nuvem.xp || 0);
  E.dias = [...new Set([...(nuvem.dias || []), ...E.dias])].sort((a, b) => a - b).slice(-400);
  if (!E.meta?.porSemana && nuvem.meta?.porSemana) E.meta = nuvem.meta;
  for (const [id, r] of Object.entries(nuvem.revisao || {})) {
    const l = E.revisao[id];
    if (!l || r.t > l.t) E.revisao[id] = r;
  }
  E.revisoes = [...new Set([...(nuvem.revisoes || []), ...(E.revisoes || [])])].sort((a, b) => a - b).slice(-400);
  if ((nuvem.previsoes || []).length > (E.previsoes || []).length) E.previsoes = nuvem.previsoes;
  E.diagnostico = E.diagnostico || nuvem.diagnostico || null;
  E.antesVisto = E.antesVisto || nuvem.antesVisto;
  // nível avançado: vale o que foi feito em qualquer um dos lados
  if (!E.avancado) E.avancado = {};
  for (const [id, m] of Object.entries(nuvem.avancado || {})) {
    const l = E.avancado[id] || (E.avancado[id] = { etapas: {} });
    l.vista = l.vista || m.vista || false;
    if (!l.etapas) l.etapas = {};
    for (const [e, x] of Object.entries(m.etapas || {})) {
      const y = l.etapas[e];
      if (!y || (x.ok && !y.ok)) l.etapas[e] = x;
      else if (x.ok && y.ok) { y.em = Math.min(y.em || Infinity, x.em || Infinity); y.dicas = Math.min(y.dicas ?? 9, x.dicas ?? 9); }
    }
    if (m.concluida) { l.concluida = true; l.concluidaEm = Math.min(l.concluidaEm || Infinity, m.concluidaEm || Infinity); }
  }
  salvar();
}

const RASCUNHOS = 'octopus-alg:octopolis'; // o código em andamento fica só no aparelho
export function limparProgresso() { const aj = E.ajustes; E = novo(); E.ajustes = aj; try { localStorage.removeItem(RASCUNHOS); } catch { /* sem armazenamento */ } salvar(); }

// ---------- Octópolis (nível avançado): fora da ordem, dos 100% e do certificado ----------
export const avancado = id => (E.avancado ||= {})[id] || (E.avancado[id] = { etapas: {} });
export function visitarAvancado(id) { const a = avancado(id); if (!a.vista) { a.vista = true; salvar(); } }
// Devolve { nova, pronta }: se a etapa foi vencida agora e se ela terminou a missão
export function vencerEtapa(id, etapa, dicas, todas) {
  const a = avancado(id), antes = a.etapas[etapa]?.ok, jaPronta = !!a.concluida;
  if (!antes) a.etapas[etapa] = { ok: true, em: Date.now(), dicas };
  if (todas.every(e => a.etapas[e]?.ok) && !a.concluida) { a.concluida = true; a.concluidaEm = Date.now(); }
  registrarAtividade(); salvar();
  return { nova: !antes, pronta: !!a.concluida && !jaPronta };
}
export function rascunho(chave, valor) {
  try {
    const r = JSON.parse(localStorage.getItem(RASCUNHOS) || '{}');
    if (valor === undefined) return r[chave] ?? null;
    if (valor === null) delete r[chave]; else r[chave] = valor;
    localStorage.setItem(RASCUNHOS, JSON.stringify(r));
  } catch { /* sem armazenamento */ }
  return null;
}

export const licao = id => E.licoes[id] || (E.licoes[id] = { concluida: false, passo: 0, pistas: 0 });
export const concluida = id => !!E.licoes[id]?.concluida;

export function registrarAtividade() {
  const d = hoje();
  if (E.dias[E.dias.length - 1] !== d) E.dias.push(d);
}
export function ganharXP(n) { E.xp = (E.xp || 0) + n; registrarAtividade(); salvar(); }

// Guarda em que passo a pessoa está (para continuar de onde parou)
export function salvarPasso(id, passo) { licao(id).passo = passo; E.ultima = id; salvar(); }
// Conclui uma lição. Devolve true se for a primeira vez (só a primeira dá o XP cheio).
export function concluirLicao(id, { semErro = false, pistas = 0 } = {}) {
  const l = licao(id); const primeira = !l.concluida;
  if (primeira) { l.concluida = true; l.concluidaEm = Date.now(); }
  l.semErro = l.semErro || semErro;
  l.pistas = primeira ? pistas : Math.min(l.pistas ?? pistas, pistas);
  l.passo = 0;
  registrarAtividade();
  salvar();
  return primeira;
}
// O diagnóstico "Já sei um pouco" libera um mundo inteiro: as lições ficam como concluídas, marcadas "pelo diagnóstico".
export function liberarPorDiagnostico(ids, mundo) {
  ids.forEach(id => { const l = licao(id); if (!l.concluida) { l.concluida = true; l.concluidaEm = Date.now(); l.diagnostico = true; } });
  E.diagnostico = { mundo, em: Date.now() };
  registrarAtividade();
  salvar();
}
// Previsão com grau de certeza (1 chute, 2 acho, 3 tenho certeza); só a primeira de cada exercício entra na calibração.
export function registrarPrevisao(exId, conf, certa) {
  if ((E.previsoes || []).some(p => p.id === exId)) return;
  E.previsoes = [...(E.previsoes || []), { id: exId, conf, certa }].slice(-300);
  salvar();
}
export function marcarAntes() { E.antesVisto = true; salvar(); }
export function ajustar(chave, valor) { E.ajustes[chave] = valor; salvar(); }

// ---------- revisão espaçada e meta semanal ----------
// Caixas de Leitner: acertar de primeira empurra a pergunta para a próxima caixa; errar volta para a primeira.
export function responderRevisao(item, acertou) {
  const r = E.revisao[item];
  const b = acertou ? Math.min((r?.b ?? 0) + 1, 5) : 0;
  E.revisao[item] = { b, t: hoje() };
  salvar();
}
export function concluirRevisao() {
  const d = hoje();
  if (!E.revisoes) E.revisoes = [];
  if (!E.revisoes.includes(d)) E.revisoes.push(d);
  registrarAtividade();
  salvar();
}
export function definirMeta(n) { E.meta = { ...(E.meta || {}), porSemana: n }; salvar(); }
// Dias com atividade na semana atual (de segunda a domingo). O dia 0 (1/1/1970) foi uma quinta-feira.
export function inicioDaSemana(d = hoje()) { return d - ((d + 3) % 7); }
export function diasNaSemana(d = hoje()) {
  const ini = inicioDaSemana(d);
  return E.dias.filter(x => x >= ini && x <= d).length;
}
// Dias seguidos com atividade, contando hoje ou ontem
export function sequencia(d = hoje()) {
  const set = new Set(E.dias); let n = 0; let x = set.has(d) ? d : d - 1;
  while (set.has(x)) { n++; x--; }
  return n;
}
