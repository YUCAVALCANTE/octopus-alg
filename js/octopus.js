/* Octopus.alg · página da ementa
   Idioma (PT/EN), animações pausáveis (respeitando "reduzir movimento"), revelação ao rolar e menu ativo.
   Outros scripts escutam o evento "octopus:idioma" e "octopus:movimento". */
(function () {
  'use strict';

  var CHAVE_IDIOMA = 'code-fauna-idioma';   // a mesma chave do hub: o idioma acompanha a pessoa
  var CHAVE_MOVIMENTO = 'octopus-alg-movimento';
  var doc = document.documentElement;
  doc.classList.add('js');

  var OA = window.OA = { idioma: 'pt', parado: false };

  var TEXTOS = {
    pt: {
      titulo: 'Curso de algoritmos e estruturas de dados grátis · Octopus.alg',
      descricao: 'Aprenda algoritmos e estruturas de dados do zero, de graça e jogando: Big O, vetores, busca binária, pilhas, hash, ordenação, recursão, árvores e grafos. 12 mundos, sem precisar programar.',
      trocaIdioma: 'EN, switch to English', rotuloIdioma: 'EN',
      pausar: 'Pausar animações', retomar: 'Retomar animações'
    },
    en: {
      titulo: 'Free algorithms and data structures course · Octopus.alg',
      descricao: 'Learn algorithms and data structures from zero, for free and by playing: Big O, arrays, binary search, stacks, hashing, sorting, recursion, trees and graphs. 12 worlds, no coding needed.',
      trocaIdioma: 'PT, mudar para português', rotuloIdioma: 'PT',
      pausar: 'Pause animations', retomar: 'Resume animations'
    }
  };

  function guardar(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* modo privado */ } }
  function ler(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function avisar(nome) { document.dispatchEvent(new CustomEvent(nome)); }

  /* ---------- idioma ---------- */
  var bIdioma = document.getElementById('b-idioma');
  var bMov = document.getElementById('b-movimento');
  var rotMov = document.getElementById('movimento-rotulo');

  function rotuloMovimento() {
    var T = TEXTOS[OA.idioma];
    var txt = OA.parado ? T.retomar : T.pausar;
    rotMov.textContent = txt;
    bMov.setAttribute('title', txt);
    bMov.setAttribute('aria-pressed', OA.parado ? 'true' : 'false');
  }

  OA.aplicarIdioma = function (lang) {
    OA.idioma = lang;
    var T = TEXTOS[lang];
    doc.lang = lang === 'en' ? 'en' : 'pt-BR';
    document.querySelectorAll('[data-' + lang + ']').forEach(function (el) { el.textContent = el.getAttribute('data-' + lang); });
    document.querySelectorAll('[data-' + lang + '-aria-label]').forEach(function (el) { el.setAttribute('aria-label', el.getAttribute('data-' + lang + '-aria-label')); });
    document.title = T.titulo;
    var md = document.querySelector('meta[name="description"]');
    if (md) md.setAttribute('content', T.descricao);
    bIdioma.textContent = T.rotuloIdioma;
    bIdioma.setAttribute('aria-label', T.trocaIdioma);
    bIdioma.setAttribute('lang', lang === 'en' ? 'pt-BR' : 'en');
    rotuloMovimento();
    avisar('octopus:idioma');
  };

  bIdioma.addEventListener('click', function () {
    var novo = OA.idioma === 'en' ? 'pt' : 'en';
    guardar(CHAVE_IDIOMA, novo);
    OA.aplicarIdioma(novo);
  });

  /* ---------- movimento ---------- */
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  function definirParado(v) {
    OA.parado = v;
    doc.classList.toggle('parado', v);
    rotuloMovimento();
    avisar('octopus:movimento');
  }
  bMov.addEventListener('click', function () {
    var v = !OA.parado;
    guardar(CHAVE_MOVIMENTO, v ? 'parado' : 'livre');
    definirParado(v);
  });
  if (mq.addEventListener) mq.addEventListener('change', function (ev) { if (!ler(CHAVE_MOVIMENTO)) definirParado(ev.matches); });

  /* ---------- revelação ao rolar ---------- */
  var revelar = document.querySelectorAll('.revela, .rubrica');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('visivel'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    revelar.forEach(function (el) { io.observe(el); });
  } else {
    revelar.forEach(function (el) { el.classList.add('visivel'); });
  }

  /* ---------- menu ativo ---------- */
  var links = Array.prototype.slice.call(document.querySelectorAll('.menu a'));
  if ('IntersectionObserver' in window && links.length) {
    var mapa = {};
    links.forEach(function (a) { mapa[a.getAttribute('href').slice(1)] = a; });
    var ioMenu = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (en) {
        if (en.isIntersecting && mapa[en.target.id]) {
          links.forEach(function (a) { a.classList.remove('ativo'); a.removeAttribute('aria-current'); });
          mapa[en.target.id].classList.add('ativo');
          mapa[en.target.id].setAttribute('aria-current', 'true');
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(mapa).forEach(function (id) { var s = document.getElementById(id); if (s) ioMenu.observe(s); });
  }

  /* ---------- início ---------- */
  var salvoMov = ler(CHAVE_MOVIMENTO);
  definirParado(salvoMov ? salvoMov === 'parado' : !!mq.matches);

  var pedido = new URLSearchParams(location.search).get('lang');
  var salvo = ler(CHAVE_IDIOMA);
  var navegador = (navigator.language || 'pt').toLowerCase();
  var inicial = pedido === 'en' || pedido === 'pt' ? pedido : (salvo === 'en' || salvo === 'pt' ? salvo : (navegador.indexOf('pt') === 0 ? 'pt' : 'en'));
  OA.aplicarIdioma(inicial);
})();
