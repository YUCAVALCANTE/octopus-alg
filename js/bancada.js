/* Octopus.alg · "Ache a chave abrindo poucas gavetas" (mundo 04, busca binária)
   15 gavetas fechadas com códigos em ordem crescente. A pessoa abre as que quiser; "Abrir a do meio" faz o passo
   da busca binária. Cada gaveta aberta risca a metade que não pode ter o código (só faz sentido em ordem).
   "Embaralhar" quebra a pré-condição: a mesma estratégia passa a errar. Cor nunca é o único sinal (× e texto). */
(function () {
  'use strict';

  var N = 15;
  var lista = document.getElementById('demo-gavetas');
  if (!lista) return;
  var el = {
    alvo: document.getElementById('demo-alvo'), msg: document.getElementById('demo-msg'),
    abertas: document.getElementById('demo-abertas'), restam: document.getElementById('demo-restam'),
    meio: document.getElementById('demo-meio'), novo: document.getElementById('demo-novo'), emb: document.getElementById('demo-embaralhar')
  };
  var S = { cod: [], alvo: 0, lo: 0, hi: N - 1, abertas: 0, aberta: [], fim: false, embaralhado: false };

  var TXT = {
    pt: {
      gaveta: function (i, v) { return 'Gaveta ' + i + (v != null ? ', código ' + v : ', fechada'); },
      comeco: 'Comece pela gaveta do meio (índice 7) ou escolha outra. Cada gaveta aberta diz se o código está à esquerda ou à direita.',
      menor: function (v) { return 'Saiu <strong>' + v + '</strong>, menor que o procurado: o código só pode estar à direita. A metade da esquerda foi descartada.'; },
      maior: function (v) { return 'Saiu <strong>' + v + '</strong>, maior que o procurado: o código só pode estar à esquerda. A metade da direita foi descartada.'; },
      achou: function (n) { return 'Achou em <strong>' + n + (n === 1 ? ' tentativa' : ' tentativas') + '</strong>! Com 15 gavetas em ordem, a busca binária nunca precisa de mais de 4 (2⁴ = 16).'; },
      fora: 'Essa gaveta já foi descartada: o código não pode estar lá, se as gavetas estiverem em ordem.',
      perdeu: function (n) { return 'Não sobrou nenhuma gaveta possível depois de ' + n + ' tentativas, mas o código existe! Com as gavetas embaralhadas, descartar metades não vale: a pré-condição falhou.'; },
      embaralhou: 'Gavetas embaralhadas. Tente a mesma estratégia e veja se ela ainda garante achar o código.'
    },
    en: {
      gaveta: function (i, v) { return 'Drawer ' + i + (v != null ? ', code ' + v : ', closed'); },
      comeco: 'Start with the middle drawer (index 7) or pick another. Each opened drawer tells you whether the code is to the left or to the right.',
      menor: function (v) { return 'Got <strong>' + v + '</strong>, smaller than the target: the code can only be to the right. The left half was discarded.'; },
      maior: function (v) { return 'Got <strong>' + v + '</strong>, larger than the target: the code can only be to the left. The right half was discarded.'; },
      achou: function (n) { return 'Found it in <strong>' + n + (n === 1 ? ' try' : ' tries') + '</strong>! With 15 drawers in order, binary search never needs more than 4 (2⁴ = 16).'; },
      fora: 'That drawer was already discarded: the code cannot be there, if the drawers are in order.',
      perdeu: function (n) { return 'No possible drawer left after ' + n + ' tries, but the code exists! With shuffled drawers, discarding halves does not work: the precondition failed.'; },
      embaralhou: 'Drawers shuffled. Try the same strategy and see whether it still guarantees finding the code.'
    }
  };
  function idioma() { return (window.OA && window.OA.idioma) || 'pt'; }
  function T() { return TXT[idioma()]; }

  function sortear() {
    var usados = {}, v = [], x = 10 + Math.floor(Math.random() * 20);
    while (v.length < N) { x += 3 + Math.floor(Math.random() * 9); if (!usados[x]) { usados[x] = 1; v.push(x); } }
    return v;
  }
  function embaralhar(v) {
    for (var i = v.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = v[i]; v[i] = v[j]; v[j] = t; }
    return v;
  }

  function novo() {
    S.cod = sortear();
    if (S.embaralhado) embaralhar(S.cod);
    S.alvo = S.cod[Math.floor(Math.random() * N)];
    S.lo = 0; S.hi = N - 1; S.abertas = 0; S.aberta = []; S.fim = false;
    el.msg.innerHTML = S.embaralhado ? T().embaralhou : T().comeco;
    desenhar();
  }

  function desenhar() {
    el.alvo.textContent = S.alvo;
    el.abertas.textContent = S.abertas;
    el.restam.textContent = S.fim && S.cod[S.lo] !== S.alvo ? 0 : Math.max(0, S.hi - S.lo + 1);
    lista.innerHTML = '';
    S.cod.forEach(function (v, i) {
      var li = document.createElement('li');
      var aberta = S.aberta.indexOf(i) >= 0;
      li.className = 'gaveta' + (aberta ? ' aberta' : '') + (i < S.lo || i > S.hi ? ' fora' : '') + (aberta && v === S.alvo ? ' achou' : '');
      var b = document.createElement('button');
      b.type = 'button';
      b.textContent = aberta ? v : '';
      b.setAttribute('aria-label', T().gaveta(i, aberta ? v : null) + (i < S.lo || i > S.hi ? (idioma() === 'pt' ? ', descartada' : ', discarded') : ''));
      if (S.fim) b.disabled = true;
      b.addEventListener('click', function () { abrir(i); });
      var ind = document.createElement('span');
      ind.className = 'ind'; ind.setAttribute('aria-hidden', 'true'); ind.textContent = i;
      li.appendChild(b); li.appendChild(ind);
      lista.appendChild(li);
    });
    el.meio.disabled = S.fim;
  }

  function abrir(i) {
    if (S.fim) return;
    if (i < S.lo || i > S.hi) { el.msg.innerHTML = T().fora; return; }
    if (S.aberta.indexOf(i) < 0) { S.aberta.push(i); S.abertas++; }
    var v = S.cod[i];
    if (v === S.alvo) { S.fim = true; S.lo = S.hi = i; el.msg.innerHTML = T().achou(S.abertas); }
    else if (v < S.alvo) { S.lo = i + 1; el.msg.innerHTML = T().menor(v); }
    else { S.hi = i - 1; el.msg.innerHTML = T().maior(v); }
    if (!S.fim && S.lo > S.hi) { S.fim = true; el.msg.innerHTML = T().perdeu(S.abertas); }
    desenhar();
    var foco = lista.querySelectorAll('button')[i];
    if (foco && !S.fim) foco.focus();
  }

  el.meio.addEventListener('click', function () { abrir(Math.floor((S.lo + S.hi) / 2)); });
  el.novo.addEventListener('click', novo);
  el.emb.addEventListener('click', function () {
    S.embaralhado = !S.embaralhado;
    el.emb.setAttribute('aria-pressed', String(S.embaralhado));
    novo();
  });
  document.addEventListener('octopus:idioma', function () { el.msg.innerHTML = S.abertas ? el.msg.innerHTML : (S.embaralhado ? T().embaralhou : T().comeco); desenhar(); });
  novo();
})();
