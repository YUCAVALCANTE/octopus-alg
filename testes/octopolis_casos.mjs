// Emite em JSON, para testes/octopolis_python.py: a tradução para Python de cada solução certa e o que o pseudocódigo
// respondeu em cada entrada das provas.
import { readFileSync } from 'node:fs';
import { entradas } from '../js/octopolis/provas.js';
import { compilar, maquina, copiar, lerChamada, Registro, Mapa, Conjunto } from '../js/octopolis/lingua.js';
import { EXTRAS } from './octopolis_python_extra.mjs';
import { paraPython } from '../js/octopolis/python.js';

const le = f => JSON.parse(readFileSync(new URL('../conteudo/avancado/' + f, import.meta.url), 'utf8'));
const emb = v => v === Infinity ? { inf: 1 } : Array.isArray(v) ? v.map(emb) : v instanceof Registro ? { dic: Object.entries(v.c).map(([k, x]) => [k, emb(x)]) } : v instanceof Mapa ? { dic: [...v.m.values()].map(([k, x]) => [emb(k), emb(x)]) } : v instanceof Conjunto ? { conj: [...v.m.values()].map(emb) } : v;
const lotes = [];
const lote = (onde, cod, nome, todas) => {
  const m = maquina(compilar(cod), { teto: 5e6 }), casos = [];
  for (const args of todas) { const a = copiar(args), antes = emb(args); m.zerar(5e6); const v = emb(m.chamar(nome, a)); casos.push({ args: antes, certo: v, depois: emb(a) }); }
  lotes.push({ onde, py: paraPython(cod), nome, casos });
};
for (const { id } of le('indice.json').missoes) for (const lang of ['pt', 'en']) {
  const M = le(id + '.json');
  M.guia.forEach((b, k) => { if (b.b === 'exemplo') { const c = lerChamada(b.chamada[lang]); lote(`${id} guia ${k} ${lang}`, b.codigo[lang], c.n, [c.args]); } });
  for (const e of M.etapas) if (e.tipo === 'programa') {
    const { fixos, soltos } = entradas(e, lang, 41), motor = e.motor ? '\n' + e.motor[lang] : '';
    [e.solucao, ...(e.outras || [])].forEach((s, k) => lote(`${e.id} ${lang} ${k}`, s[lang] + motor, (e.prova || e.chama)[lang], [...fixos, ...soltos].map(c => c.args)));
  }
}
for (const [nome, cod, f, args, trecho] of EXTRAS) { lote(nome, cod, f, args); lotes.at(-1).trecho = trecho; }
console.log(JSON.stringify(lotes));
