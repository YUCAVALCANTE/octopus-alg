#!/usr/bin/env python3
"""Gera index.html (o jogo, no endereço raiz, como no Coral.py e no Silk.web), ementa/index.html (a ementa completa)
e as imagens vetoriais img/icone.svg e img/glifos.svg do Octopus.alg.

Uso:
  python3 ferramentas/gerar_pagina.py             # regrava os arquivos
  python3 ferramentas/gerar_pagina.py --conferir  # falha se algum estiver desatualizado (CI)
"""
import html, json, math, os, random, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from conteudo import ATOS, CICLO, MISSOES, PERSONAGENS, RUBRICA, FRONTEIRAS, REFERENCIAS  # noqa: E402
import arte  # noqa: E402

RAIZ = os.path.dirname(AQUI)
URL = "https://yucavalcante.com/octopus-alg/"
TITULO = "Curso de algoritmos e estruturas de dados grátis · Octopus.alg"
DESC = ("Aprenda algoritmos e estruturas de dados do zero, de graça e jogando: Big O, vetores, busca binária, "
        "pilhas, hash, ordenação, recursão, árvores e grafos. 12 mundos, sem precisar programar.")
OG_ALT = "O polvo Octo no centro de um labirinto de linhas que se ramificam, com o nome Octopus.alg."
SUPABASE = "https://mssudkzjvzbbdnlwnxso.supabase.co"


def e(s):
    return html.escape(s, quote=True)


def T(pt, en, tag="span", cls="", attrs=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c}{attrs} data-pt="{e(pt)}" data-en="{e(en)}">{e(pt)}</{tag}>'


def P(par, tag="span", cls="", attrs=""):
    return T(par[0], par[1], tag, cls, attrs)


# ---------- labirinto de oito braços: rede de linhas que se ramificam a partir do Octo ----------
def labirinto(cx=560, cy=380, semente=8):
    rnd = random.Random(semente)
    arestas, nos = [], []
    for k in range(8):
        a0 = -math.pi / 2 + k * math.pi / 4 + rnd.uniform(-.12, .12)
        x0, y0 = cx + 150 * math.cos(a0), cy + 130 * math.sin(a0)
        frente = [(x0, y0, a0, 0)]
        nos.append((x0, y0, 0))
        while frente:
            x, y, a, nivel = frente.pop()
            if nivel >= 3:
                continue
            filhos = 2 if nivel < 2 else rnd.choice((1, 2))
            for f in range(filhos):
                da = (f - (filhos - 1) / 2) * rnd.uniform(.35, .6) + rnd.uniform(-.1, .1)
                comp = rnd.uniform(90, 140) * (1 - nivel * .12)
                nx, ny = x + comp * math.cos(a + da), y + comp * .86 * math.sin(a + da)
                # passagens em cotovelo (labirinto), não retas
                mx, my = (x + nx) / 2 + rnd.uniform(-18, 18), (y + ny) / 2 + rnd.uniform(-18, 18)
                arestas.append((f"M{x:.0f} {y:.0f}Q{mx:.0f} {my:.0f} {nx:.0f} {ny:.0f}", nivel))
                nos.append((nx, ny, nivel + 1))
                frente.append((nx, ny, a + da, nivel + 1))
    centro = "".join(f'<path class="raiz" d="M{cx} {cy}L{cx + 150 * math.cos(-math.pi / 2 + k * math.pi / 4):.0f} {cy + 130 * math.sin(-math.pi / 2 + k * math.pi / 4):.0f}"/>' for k in range(8))
    caminhos = "".join(f'<path class="ar n{n}" d="{d}"/>' for d, n in arestas)
    pontos = "".join(f'<circle class="no n{n}" cx="{x:.0f}" cy="{y:.0f}" r="{5 - n}"/>' for x, y, n in nos)
    # algumas rotas "acesas" percorrem o labirinto (fluxo animado)
    acesas = "".join(f'<path class="acesa a{i}" d="{arestas[j][0]}"/>' for i, j in enumerate(rnd.sample(range(len(arestas)), 10)))
    return centro + caminhos + acesas + pontos


def json_ld():
    secoes = []
    for ato in ATOS:
        for no, nome, cont, _m, aulas in ato["mundos"]:
            secoes.append({"@type": "Syllabus", "name": f"Mundo {no}: {nome}", "description": cont[0]})
    # o nível avançado é opcional e tem duração própria: a do curso continua a dos 12 mundos
    avancado = json.load(open(os.path.join(RAIZ, "conteudo", "avancado", "indice.json"), encoding="utf-8"))
    por = {m["id"]: m for m in avancado["missoes"]}
    minutos = sum(m["minutos"] for m in avancado["missoes"])
    for b in avancado["bairros"]:
        secoes.append({"@type": "Syllabus", "name": f"Nível avançado (opcional) · {b['nome']['pt']}: {b['assunto']['pt']}",
                       "description": ", ".join(por[i]["titulo"]["pt"] for i in b["missoes"]), "timeRequired": f"PT{sum(por[i]['minutos'] for i in b['missoes'])}M"})
    dado = {
        "@context": "https://schema.org",
        "@type": "Course",
        "name": "Curso de algoritmos e estruturas de dados grátis · Octopus.alg",
        "description": "Aprenda algoritmos e estruturas de dados do zero jogando: 12 mundos, de passos e Big O a vetores, busca binária, pilhas, hash, ordenação, recursão, árvores, grafos e programação dinâmica, sem precisar programar.",
        "url": URL,
        "inLanguage": ["pt-BR", "en"],
        "isAccessibleForFree": True,
        "educationalLevel": "Iniciante",
        "teaches": ["Algoritmos", "Estruturas de dados", "Notação Big O", "Busca binária", "Pilhas e filas",
                    "Tabelas hash", "Algoritmos de ordenação", "Recursão", "Árvores", "Grafos", "Programação dinâmica"],
        "image": URL + "img/og.png",
        "provider": {"@type": "Organization", "name": "Code Fauna", "url": "https://yucavalcante.com/code-fauna/"},
        "author": {"@type": "Person", "name": "Yury Cavalcante", "url": "https://yucavalcante.com/"},
        "offers": {"@type": "Offer", "price": 0, "priceCurrency": "BRL", "category": "Free"},
        "hasCourseInstance": [
            {"@type": "CourseInstance", "name": "Curso: 12 mundos, com certificado", "courseMode": "Online", "courseWorkload": "PT36H"},
            {"@type": "CourseInstance", "name": f"Nível avançado opcional: Octópolis, {len(por)} missões", "courseMode": "Online",
             "courseWorkload": f"PT{round(minutos / 60)}H"},
        ],
        "license": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "syllabusSections": secoes,
    }
    return json.dumps(dado, ensure_ascii=False, indent=1)


def aulas_html():
    mundos = json.load(open(os.path.join(RAIZ, "conteudo", "mundos.json"), encoding="utf-8"))["mundos"]
    itens = []
    for m in mundos:
        for mid in m.get("licoes", []):
            seo = json.load(open(os.path.join(RAIZ, "conteudo", "licoes", mid + ".json"), encoding="utf-8"))["seo"]
            pt = seo["titulo"]["pt"].split(":")[0]
            en = seo["titulo"]["en"].split(":")[0]
            itens.append(f'          <li><span class="aula-no">{m["numero"]}</span> <a href="aulas/{seo["slug"]}/">{T(pt, en)}</a></li>')
    return ('      <div class="aulas-abertas revela">\n'
            f'        <h3>{T("Aulas abertas dos 12 mundos", "Open lessons from all 12 worlds")}</h3>\n'
            f'        <p>{T("Cada aula explica a ideia com exemplos e leva direto para a lição jogável.", "Each lesson explains the idea with examples and takes you straight to the playable lesson.")}</p>\n'
            '        <ul>\n' + "\n".join(itens) + '\n        </ul>\n      </div>')


def avancado_html():
    """Octópolis na ementa: os quatro bairros e as quinze missões, a partir do índice gerado."""
    dado = json.load(open(os.path.join(RAIZ, "conteudo", "avancado", "indice.json"), encoding="utf-8"))
    por = {m["id"]: m for m in dado["missoes"]}
    blocos, n = [], 0
    for b in dado["bairros"]:
        itens = []
        for mid in b["missoes"]:
            m = por[mid]
            n += 1
            itens.append(f'''          <li value="{n}"><h4>{T(m["titulo"]["pt"], m["titulo"]["en"])}</h4>
            {T(m["resumo"]["pt"], m["resumo"]["en"], "p")}
            {T(f"Abre com o Mundo {m['mundo']}. {len(m['etapas'])} etapas, uns {m['minutos']} min.", f"Opens with World {m['mundo']}. {len(m['etapas'])} stages, about {m['minutos']} min.", "p", "av-abre")}</li>''')
        blocos.append(f'''        <h3>{T(b["nome"]["pt"], b["nome"]["en"])} <small>{T(b["assunto"]["pt"], b["assunto"]["en"])}</small></h3>
        <ol>
''' + "\n".join(itens) + "\n        </ol>")
    return '''      <section class="avancado revela" id="avancado" aria-labelledby="avancado-tit">
        <div class="secao-cab">
''' + "          " + T("Nível avançado", "Advanced level", "p", "rotulo") + "\n          " + T("Octópolis: quinze missões de escrever algoritmos", "Octopolis: fifteen missions of writing algorithms", "h2", "h2-menor", ' id="avancado-tit"') + "\n          " + T(
        "Depois do curso, quem quiser ir além escreve o programa inteiro no pseudocódigo do jogo. Ele roda de verdade, passo a passo, e enfrenta casos de borda, entradas sorteadas e listas grandes, com o trabalho contado em operações. Cada missão abre quando o mundo ligado a ela termina. O certificado do curso não depende desta parte.",
        "After the course, anyone who wants to go further writes the whole program in the game's pseudocode. It really runs, step by step, and faces edge cases, random inputs and large lists, with the work counted in operations. Each mission opens when the world linked to it is complete. The course certificate does not depend on this part.", "p") + "\n        </div>\n" + "\n".join(blocos) + "\n      </section>"


def mundo_html(no, nome, cont, missao, aulas, jogavel):
    selo = T("Jogável", "Playable", "span", "jogavel") if jogavel else T("Em breve", "Coming soon", "span", "embreve")
    lista = "".join(f'<li>{P(a)}</li>' for a in aulas)
    return f'''          <li class="mundo revela{' jogavel-m' if jogavel else ''}">
            <div class="mundo-topo"><svg class="glifo" aria-hidden="true"><use href="img/glifos.svg#g{no}"/></svg><span class="mundo-no">{no}</span>{selo}</div>
            <h4 lang="en">{e(nome)}</h4>
            {P(cont, "p", "comp")}
            <p class="aulas-rot">{T("Aulas", "Lessons")}</p>
            <ol class="aulas">{lista}</ol>
            <p class="dominio">{T("Missão de domínio", "Mastery mission", "span", "dom-rot")}{P(missao, "span", "dom-txt")}</p>
          </li>'''


def ato_html(k, ato):
    mundos = "\n".join(mundo_html(no, nome, cont, m, aulas, True) for no, nome, cont, m, aulas in ato["mundos"])
    if ato.get("mitos"):
        itens = "".join(f"<li>{P(m)}</li>" for m in ato["mitos"])
        mitos = f'''<div class="mitos">{T("Equívocos que o ato desmonta", "Misconceptions this act takes apart", "p", "mini-tit")}<ul>{itens}</ul></div>'''
    else:
        mitos = f'''<div class="mitos">{T("Extensões opcionais", "Optional extensions", "p", "mini-tit")}{P(ato["extensoes"], "p")}</div>'''
    return f'''      <article class="ato" id="ato-{k + 1}" aria-labelledby="ato-{k + 1}-tit">
        <header class="ato-cab revela">
          {P(ato["no"], "span", "ato-no")}
          <h3 id="ato-{k + 1}-tit" lang="en">{ato["nome"]}</h3>
          {P(ato["sub"], "p", "ato-sub")}
          {P(ato["meta"], "p", "ato-meta")}
        </header>
        <ol class="mundos">
{mundos}
        </ol>
        <div class="ato-pe revela">
          <div class="checkpoint">{T("Checkpoint do ato", "Act checkpoint", "p", "mini-tit")}{P(ato["checkpoint"], "p")}</div>
          {mitos}
        </div>
      </article>'''


def cabeca_comum(prefixo=""):
    return f'''<link rel="icon" href="{prefixo}img/icone.svg" type="image/svg+xml">
<link rel="icon" href="{prefixo}img/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="{prefixo}img/apple-touch-icon.png">
<link rel="manifest" href="{prefixo}manifest.webmanifest">'''


def pagina():
    atos = "\n".join(ato_html(k, a) for k, a in enumerate(ATOS))
    aulas = aulas_html()
    avancado = avancado_html()
    ciclo = "\n".join(f'''        <li class="etapa revela"><span class="etapa-no">{k + 1}</span>{P(n, "h3")}{P(a, "p", "acao")}<p class="retorno">{P(r, "span", "ret-txt")}</p></li>'''
                      for k, (n, a, r) in enumerate(CICLO))
    missoes = "\n".join(f'''        <article class="missao revela">
          <p class="missao-topo"><span class="missao-letra">{l}</span>{T(f"Mundo {m}", f"World {m}", "span", "missao-mundo")}</p>
          {P(t, "h3")}
          {P(d, "p")}
          <p class="criterio">{T("Critério", "Criterion", "span", "crit-rot")}{P(c, "span", "crit-txt")}</p>
        </article>''' for l, m, t, d, c in MISSOES)
    pers = "\n".join(f'''        <li class="pers revela pers-{s}">
          <svg class="retrato-p" viewBox="0 0 120 120" aria-hidden="true"><use href="#retrato-{s}"/></svg>
          <h3>{n}</h3>
          {P(papel, "p", "papel")}
          {P(d, "p")}
        </li>''' for s, n, papel, d in PERSONAGENS)
    rub = "\n".join(f'''            <li><div class="rub-cab">{P(n, "span", "rub-nome")}<span class="rub-peso">{w}%</span></div><div class="rub-barra" aria-hidden="true"><span class="w{w}"></span></div>{P(d, "p", "rub-desc")}</li>'''
                    for w, n, d in RUBRICA)
    front = "\n".join(f'''          <li><a href="/{s}/">{n}</a>{P(d, "span")}</li>''' for s, n, d in FRONTEIRAS)
    refs = "\n".join(f'          <li><a href="{u}" rel="noopener">{e(n)}</a></li>' for u, n in REFERENCIAS)

    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https://*.goatcounter.com; font-src 'self'; connect-src 'self' https://*.goatcounter.com; manifest-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{TITULO}</title>
<meta name="description" content="{e(DESC)}">
<meta name="theme-color" content="#3A1F4A">
<meta name="color-scheme" content="light">
<link rel="canonical" href="{URL}">
<link rel="alternate" hreflang="pt-BR" href="{URL}">
{cabeca_comum()}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Code Fauna">
<meta property="og:title" content="Octopus.alg · Many paths. Better solutions.">
<meta property="og:description" content="Curso de algoritmos e estruturas de dados grátis, do zero e jogando: 12 mundos, de Big O a grafos. Open source e bilíngue.">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{URL}img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(OG_ALT)}">
<meta property="og:locale" content="pt_BR">
<meta property="og:locale:alternate" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="fontes/space-grotesk-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fontes/atkinson-hyperlegible-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/octopus.css?v=2">
<script type="application/ld+json">
{json_ld()}
</script>
<script src="/code-fauna/js/medicao.js" defer></script>
</head>
<body>
<a class="pular" href="#principal" data-pt="Pular para o conteúdo" data-en="Skip to content">Pular para o conteúdo</a>
<svg class="simbolos" width="0" height="0" aria-hidden="true" focusable="false"><defs>
    {arte.simbolos()}
</defs></svg>

<header class="topo" id="topo">
  <div class="topo-in">
    <a class="voltar-cf" href="/code-fauna/"><span aria-hidden="true">&lt;</span><span class="vt"> Code Fauna</span><span class="so-leitor" data-pt=" (voltar ao ecossistema)" data-en=" (back to the ecosystem)"> (voltar ao ecossistema)</span></a>
    <a class="marca-topo" href="#inicio"><img src="img/icone.svg" alt="" width="34" height="34"><span>Octopus<em>.alg</em></span></a>
    <nav class="menu" aria-label="Seções" data-pt-aria-label="Seções" data-en-aria-label="Sections">
      <a href="jogar/" data-pt="Jogar" data-en="Play">Jogar</a>
      <a href="#bancada" data-pt="Experimente" data-en="Try it">Experimente</a>
      <a href="#ementa" data-pt="Ementa" data-en="Syllabus">Ementa</a>
      <a href="#ciclo" data-pt="Como funciona" data-en="How it works">Como funciona</a>
      <a href="#personagens" data-pt="Personagens" data-en="Characters">Personagens</a>
      <a href="#projeto" data-pt="Projeto final" data-en="Final project">Projeto final</a>
    </nav>
    <div class="acoes-topo">
      <button type="button" class="b-topo" id="b-movimento" aria-pressed="false"><span class="ico-mov" aria-hidden="true"></span><span class="so-leitor" id="movimento-rotulo">Pausar animações</span></button>
      <button type="button" class="b-topo b-idioma" id="b-idioma" lang="en" aria-label="EN, switch to English">EN</button>
    </div>
  </div>
</header>

<main id="principal">
  <section class="heroi" id="inicio" aria-labelledby="titulo">
    <svg class="labirinto" viewBox="0 0 1120 760" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{labirinto()}</svg>
    <div class="heroi-in">
      <div class="heroi-texto">
        <p class="sobretitulo"><span>Code Fauna</span><span>Nº 01</span><span data-pt="Algoritmos" data-en="Algorithms">Algoritmos</span></p>
        <h1 id="titulo"><span class="marca">Octopus<em>.alg</em></span> <span class="h1-busca" data-pt="Curso de algoritmos e estruturas de dados grátis" data-en="A free algorithms and data structures course">Curso de algoritmos e estruturas de dados grátis</span></h1>
        <p class="lema" lang="en">Many paths. Better solutions.</p>
        <p class="lead" data-pt="Um arquivo submerso perdeu as rotas de acesso. Ao lado do polvo Octo, você organiza os registros e encontra caminhos eficientes: prevê o que um algoritmo faz, conta quanto ele custa e escolhe a estrutura certa. Começa sem código, com cartões, gavetas e contadores, e vai até grafos e programação dinâmica." data-en="A sunken archive has lost its access routes. Alongside Octo the octopus, you organize the records and find efficient paths: predict what an algorithm does, count what it costs and choose the right structure. It starts with no code, using cards, drawers and counters, and goes all the way to graphs and dynamic programming.">Um arquivo submerso perdeu as rotas de acesso. Ao lado do polvo Octo, você organiza os registros e encontra caminhos eficientes: prevê o que um algoritmo faz, conta quanto ele custa e escolhe a estrutura certa. Começa sem código, com cartões, gavetas e contadores, e vai até grafos e programação dinâmica.</p>
        <div class="heroi-acoes">
          <a class="cta" href="jogar/"><span data-pt="Jogar os 12 mundos" data-en="Play all 12 worlds">Jogar os 12 mundos</span> <span aria-hidden="true">→</span></a>
          <a class="cta fantasma" href="#ementa"><span data-pt="Ver a ementa" data-en="See the syllabus">Ver a ementa</span> <span aria-hidden="true">↓</span></a>
        </div>
        <p class="selo"><span class="ponto" aria-hidden="true"></span><span data-pt="12 mundos jogáveis · gratuito, open source, em português e inglês" data-en="12 playable worlds · free, open source, in Portuguese and English">12 mundos jogáveis · gratuito, open source, em português e inglês</span></p>
      </div>
      <figure class="heroi-arte">
        <svg class="octo-heroi" viewBox="0 0 240 240" role="img" aria-labelledby="octo-tit">
          <title id="octo-tit" data-pt="Octo, o polvo guia do arquivo submerso, acenando com os oito braços" data-en="Octo, the sunken archive's octopus guide, waving all eight arms">Octo, o polvo guia do arquivo submerso, acenando com os oito braços</title>
          {arte.octo("octo animado")}
        </svg>
        <div class="bolhas" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>
      </figure>
    </div>
  </section>

  <section class="faixa-numeros" aria-label="O jogo em números" data-pt-aria-label="O jogo em números" data-en-aria-label="The game in numbers">
    <ul>
      <li class="revela"><strong>12</strong><span data-pt="mundos" data-en="worlds">mundos</span></li>
      <li class="revela"><strong>48</strong><span data-pt="aulas" data-en="lessons">aulas</span></li>
      <li class="revela"><strong>4</strong><span data-pt="atos" data-en="acts">atos</span></li>
      <li class="revela"><strong>0</strong><span data-pt="linhas de código exigidas" data-en="lines of code required">linhas de código exigidas</span></li>
      <li class="revela"><strong>R$ 0</strong><span data-pt="para sempre" data-en="forever">para sempre</span></li>
    </ul>
  </section>

  <section class="bancada" id="bancada" aria-labelledby="bancada-tit">
    <div class="wrap">
      <div class="bancada-cab">
        <p class="rotulo" data-pt="Experimente · Mundo 04" data-en="Try it · World 04">Experimente · Mundo 04</p>
        <h2 id="bancada-tit" data-pt="Ache a chave abrindo poucas gavetas" data-en="Find the key opening few drawers">Ache a chave abrindo poucas gavetas</h2>
        <p data-pt="As 15 gavetas guardam códigos em ordem crescente, mas estão fechadas. Clique numa gaveta para abrir. Se você sempre abrir a do meio do que sobrou, acha qualquer código em no máximo 4 tentativas. Depois embaralhe as gavetas e veja o que acontece com a mesma estratégia." data-en="The 15 drawers hold codes in ascending order, but they are closed. Click a drawer to open it. If you always open the middle one of what is left, you find any code in at most 4 tries. Then shuffle the drawers and see what happens with the same strategy.">As 15 gavetas guardam códigos em ordem crescente, mas estão fechadas. Clique numa gaveta para abrir. Se você sempre abrir a do meio do que sobrou, acha qualquer código em no máximo 4 tentativas. Depois embaralhe as gavetas e veja o que acontece com a mesma estratégia.</p>
      </div>
      <div class="bancada-corpo" id="demo-busca">
        <div class="painel">
          <p class="alvo"><span data-pt="Procure o código" data-en="Look for code">Procure o código</span> <strong id="demo-alvo">—</strong></p>
          <ol class="gavetas" id="demo-gavetas" aria-label="Gavetas" data-pt-aria-label="Gavetas" data-en-aria-label="Drawers"></ol>
          <p class="demo-msg" id="demo-msg" aria-live="polite"></p>
        </div>
        <div class="controles">
          <div class="placar">
            <p><strong id="demo-abertas">0</strong> <span data-pt="gavetas abertas" data-en="drawers opened">gavetas abertas</span></p>
            <p><strong id="demo-restam">15</strong> <span data-pt="ainda possíveis" data-en="still possible">ainda possíveis</span></p>
          </div>
          <div class="botoes">
            <button type="button" class="b" id="demo-meio" data-pt="Abrir a do meio" data-en="Open the middle one">Abrir a do meio</button>
            <button type="button" class="b fantasma" id="demo-novo" data-pt="Novo código" data-en="New code">Novo código</button>
            <button type="button" class="b fantasma" id="demo-embaralhar" aria-pressed="false" data-pt="Embaralhar as gavetas" data-en="Shuffle the drawers">Embaralhar as gavetas</button>
          </div>
          <p class="nota-sim" data-pt="Sem pré-condição, sem garantia: a busca binária só funciona se as gavetas estiverem em ordem." data-en="No precondition, no guarantee: binary search only works if the drawers are in order.">Sem pré-condição, sem garantia: a busca binária só funciona se as gavetas estiverem em ordem.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="ementa" id="ementa" aria-labelledby="ementa-tit">
    <div class="wrap">
      <div class="secao-cab">
        <p class="rotulo" data-pt="Ementa" data-en="Syllabus">Ementa</p>
        <h2 id="ementa-tit" data-pt="Doze mundos, quarenta e oito aulas" data-en="Twelve worlds, forty-eight lessons">Doze mundos, quarenta e oito aulas</h2>
        <p data-pt="Do primeiro passo de um algoritmo à defesa de uma solução. Cada mundo tem introdução, prática guiada, desafio independente, retorno e transferência. O começo é leve de propósito: primeiro você prevê e manipula, depois formaliza. A revisão espaçada traz os conceitos de volta sem punir ausências." data-en="From an algorithm's first step to defending a solution. Each world has an introduction, guided practice, an independent challenge, feedback and transfer. The start is gentle on purpose: first you predict and manipulate, then you formalize. Spaced review brings concepts back without punishing absences.">Do primeiro passo de um algoritmo à defesa de uma solução. Cada mundo tem introdução, prática guiada, desafio independente, retorno e transferência. O começo é leve de propósito: primeiro você prevê e manipula, depois formaliza. A revisão espaçada traz os conceitos de volta sem punir ausências.</p>
      </div>
{atos}
{aulas}
{avancado}
    </div>
  </section>

  <section class="ciclo" id="ciclo" aria-labelledby="ciclo-tit">
    <div class="wrap">
      <div class="secao-cab">
        <p class="rotulo" data-pt="Como funciona" data-en="How it works">Como funciona</p>
        <h2 id="ciclo-tit" data-pt="Uma missão em seis etapas" data-en="A mission in six steps">Uma missão em seis etapas</h2>
        <p data-pt="Ver uma animação ensina pouco; prever, mexer e explicar ensina muito. Por isso toda missão pede uma previsão antes do resultado, e você mesmo move as peças. XP registra prática, mas não substitui domínio, e não há cronômetro: a dificuldade cresce pelo problema, nunca pela pressa." data-en="Watching an animation teaches little; predicting, tinkering and explaining teaches a lot. That is why every mission asks for a prediction before the result, and you move the pieces yourself. XP records practice but does not replace mastery, and there is no timer: difficulty grows with the problem, never with speed.">Ver uma animação ensina pouco; prever, mexer e explicar ensina muito. Por isso toda missão pede uma previsão antes do resultado, e você mesmo move as peças. XP registra prática, mas não substitui domínio, e não há cronômetro: a dificuldade cresce pelo problema, nunca pela pressa.</p>
      </div>
      <ol class="etapas">
{ciclo}
      </ol>
      <div class="secao-cab sub">
        <h2 class="h2-menor" data-pt="Missões de exemplo" data-en="Sample missions">Missões de exemplo</h2>
      </div>
      <div class="missoes">
{missoes}
      </div>
    </div>
  </section>

  <section class="personagens" id="personagens" aria-labelledby="pers-tit">
    <div class="wrap">
      <div class="secao-cab">
        <p class="rotulo" data-pt="Personagens" data-en="Characters">Personagens</p>
        <h2 id="pers-tit" data-pt="Sem vilão. Só rotas perdidas e pressa." data-en="No villain. Just lost routes and haste.">Sem vilão. Só rotas perdidas e pressa.</h2>
        <p data-pt="Octo guia, mas não resolve. Lia erra do jeito que todo iniciante erra, e Mora pede provas. Errar é parte da rota: cada resposta errada vem explicada e você tenta de novo." data-en="Octo guides, but does not solve. Lia makes the mistakes every beginner makes, and Mora asks for proof. Getting it wrong is part of the route: every wrong answer is explained and you try again.">Octo guia, mas não resolve. Lia erra do jeito que todo iniciante erra, e Mora pede provas. Errar é parte da rota: cada resposta errada vem explicada e você tenta de novo.</p>
      </div>
      <ul class="lista-pers">
{pers}
      </ul>
    </div>
  </section>

  <section class="projeto" id="projeto" aria-labelledby="projeto-tit">
    <div class="wrap projeto-in">
      <div>
        <p class="rotulo" data-pt="Projeto final" data-en="Final project">Projeto final</p>
        <h2 id="projeto-tit" data-pt="O indexador do labirinto" data-en="The labyrinth indexer">O indexador do labirinto</h2>
        <p data-pt="Projetar um indexador e um planejador de rotas para o acervo do Labirinto de Oito Braços: escolher as estruturas, apresentar testes, calcular a complexidade e comparar com pelo menos uma alternativa." data-en="Design an indexer and a route planner for the Eight-Armed Labyrinth's archive: choose the structures, present tests, work out the complexity and compare with at least one alternative.">Projetar um indexador e um planejador de rotas para o acervo do Labirinto de Oito Braços: escolher as estruturas, apresentar testes, calcular a complexidade e comparar com pelo menos uma alternativa.</p>
        <p class="conclusao" data-pt="Para concluir: 80% ou mais na rubrica, com todos os critérios essenciais. Erros críticos, como usar busca binária sem ordem ou Dijkstra com peso negativo, não são compensados por XP nem por outros acertos. Dá para refazer quantas vezes quiser." data-en="To complete it: 80% or more on the rubric, with all essential criteria met. Critical errors, such as binary search without order or Dijkstra with a negative weight, are not offset by XP or other correct answers. You can redo it as many times as you like.">Para concluir: 80% ou mais na rubrica, com todos os critérios essenciais. Erros críticos, como usar busca binária sem ordem ou Dijkstra com peso negativo, não são compensados por XP nem por outros acertos. Dá para refazer quantas vezes quiser.</p>
        <p class="nota" data-pt="Certificado de curso livre, sem equivalência acadêmica automática." data-en="A non-formal course certificate, with no automatic academic equivalence.">Certificado de curso livre, sem equivalência acadêmica automática.</p>
      </div>
      <figure class="rubrica">
        <figcaption data-pt="Rubrica (peso de cada dimensão, total 100%)" data-en="Rubric (weight of each dimension, 100% total)">Rubrica (peso de cada dimensão, total 100%)</figcaption>
        <ul>
{rub}
        </ul>
      </figure>
    </div>
  </section>

  <section class="publico" aria-labelledby="publico-tit">
    <div class="wrap publico-in">
      <div>
        <p class="rotulo" data-pt="Para quem é" data-en="Who it is for">Para quem é</p>
        <h2 id="publico-tit" data-pt="Basta saber o que é um passo a passo" data-en="All you need is to know what step by step means">Basta saber o que é um passo a passo</h2>
        <p data-pt="Para quem já entende a ideia de variável, condição e repetição, ou quer entender agora: o mundo 01 começa do zero. Útil para estudantes de computação, quem se prepara para entrevistas técnicas e quem programa sem nunca ter visto por que um código fica lento." data-en="For anyone who already gets the idea of variables, conditions and repetition, or wants to get it now: world 01 starts from zero. Useful for computing students, people preparing for technical interviews and anyone who codes without ever having seen why some code gets slow.">Para quem já entende a ideia de variável, condição e repetição, ou quer entender agora: o mundo 01 começa do zero. Útil para estudantes de computação, quem se prepara para entrevistas técnicas e quem programa sem nunca ter visto por que um código fica lento.</p>
        <p data-pt="Acessível por princípio: navegação por teclado, alternativa em texto para toda animação, cor e som nunca como único sinal, animações e sons que podem ser desligados, e nenhum cronômetro." data-en="Accessible by principle: keyboard navigation, a text alternative for every animation, colour and sound never the only signal, animations and sounds that can be turned off, and no timers.">Acessível por princípio: navegação por teclado, alternativa em texto para toda animação, cor e som nunca como único sinal, animações e sons que podem ser desligados, e nenhum cronômetro.</p>
      </div>
      <div>
        <h3 data-pt="Como ele conversa com os outros jogos" data-en="How it fits with the other games">Como ele conversa com os outros jogos</h3>
        <ul class="fronteiras">
{front}
        </ul>
        <p class="nota" data-pt="Primeiro jogo da trilha Computational Foundations da Code Fauna, sem ser pré-requisito obrigatório de nenhum outro." data-en="The first game in the Code Fauna Computational Foundations track, without being a mandatory prerequisite for any other.">Primeiro jogo da trilha Computational Foundations da Code Fauna, sem ser pré-requisito obrigatório de nenhum outro.</p>
      </div>
    </div>
  </section>
</main>

<footer class="rodape">
  <div class="wrap rodape-in">
    <div>
      <p class="marca-rodape"><img src="img/icone.svg" alt="" width="40" height="40"><span>Octopus<em>.alg</em></span></p>
      <p data-pt="Um jogo da Code Fauna, coleção gratuita e open source de jogos para aprender tecnologia. Projeto de Yury Cavalcante." data-en="A Code Fauna game, a free and open source collection of games to learn tech. A project by Yury Cavalcante.">Um jogo da Code Fauna, coleção gratuita e open source de jogos para aprender tecnologia. Projeto de Yury Cavalcante.</p>
      <p class="links-rodape"><a href="/code-fauna/" data-pt="Todos os jogos" data-en="All games">Todos os jogos</a> <a href="https://github.com/YUCAVALCANTE/octopus-alg">GitHub</a> <a href="/code-fauna/privacidade/" data-pt="Privacidade" data-en="Privacy">Privacidade</a> <a href="/code-fauna/termos/" data-pt="Termos de uso" data-en="Terms of use">Termos de uso</a></p>
    </div>
    <div>
      <p class="mini-tit" data-pt="Referências do currículo" data-en="Curriculum references">Referências do currículo</p>
      <ul class="refs">
{refs}
      </ul>
    </div>
    <div>
      <p class="mini-tit" data-pt="Licenças" data-en="Licenses">Licenças</p>
      <p data-pt="Código sob AGPL-3.0. Textos e arte sob CC BY-NC-SA 4.0: use em aulas e projetos sem fins lucrativos, citando a fonte, mas não venda. Fontes sob SIL OFL." data-en="Code under AGPL-3.0. Text and art under CC BY-NC-SA 4.0: use it in classes and non-profit projects with credit, but do not sell it. Fonts under SIL OFL.">Código sob AGPL-3.0. Textos e arte sob CC BY-NC-SA 4.0: use em aulas e projetos sem fins lucrativos, citando a fonte, mas não venda. Fontes sob SIL OFL.</p>
      <p class="lema-rodape" lang="en">Different worlds. Different languages. One journey.</p>
    </div>
  </div>
</footer>

<script src="js/octopus.js"></script>
<script src="js/bancada.js"></script>
</body>
</html>
'''


def prefixar(pagina_html, prefixo="../"):
    """A ementa mora em /ementa/: endereços relativos ganham ../ (o jogo é a raiz)."""
    pagina_html = pagina_html.replace('href="jogar/"', 'href="../"')
    return re.sub(r'(href|src)="(?!https?:|/|#|data:|mailto:|\.\./)([^"]+)"', lambda m: f'{m.group(1)}="{prefixo}{m.group(2)}"', pagina_html)


def ementa():
    pg = prefixar(pagina())
    pg = pg.replace(f'<link rel="canonical" href="{URL}">', f'<link rel="canonical" href="{URL}ementa/">')
    pg = pg.replace(f'<link rel="alternate" hreflang="pt-BR" href="{URL}">', f'<link rel="alternate" hreflang="pt-BR" href="{URL}ementa/">')
    pg = pg.replace(f'<meta property="og:url" content="{URL}">', f'<meta property="og:url" content="{URL}ementa/">')
    pg = pg.replace(f"<title>{TITULO}</title>", "<title>Ementa do Octopus.alg · curso de algoritmos e estruturas de dados grátis</title>")
    return pg


def jogo():
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https://*.goatcounter.com; font-src 'self'; connect-src 'self' {SUPABASE} https://*.goatcounter.com; manifest-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{TITULO}</title>
<meta name="description" content="{e(DESC)}">
<meta name="theme-color" content="#3A1F4A">
<meta name="color-scheme" content="light">
<link rel="canonical" href="{URL}">
<link rel="alternate" hreflang="pt-BR" href="{URL}">
{cabeca_comum()}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Code Fauna">
<meta property="og:title" content="Octopus.alg · curso de algoritmos grátis, jogando">
<meta property="og:description" content="Algoritmos e estruturas de dados do zero, jogando: passos, Big O, vetores, listas encadeadas e busca binária. Grátis, open source e bilíngue.">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{URL}img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(OG_ALT)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="fontes/space-grotesk-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fontes/atkinson-hyperlegible-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/jogo.css?v=3">
<link rel="stylesheet" href="css/mar.css?v=4">
<link rel="stylesheet" href="css/octopolis.css?v=2">
<link rel="modulepreload" href="js/jogo/app.js">
<script type="application/ld+json">
{json_ld()}
</script>
<script src="/code-fauna/js/medicao.js" defer></script>
</head>
<body>
<a class="pular" href="#app">Pular para o conteúdo / Skip to content</a>
<svg class="simbolos" width="0" height="0" aria-hidden="true" focusable="false"><defs>
    {arte.simbolos()}
    {arte.glifos_simbolos()}
    {arte.icone_simbolo()}
</defs></svg>
<template id="tpl-octo"><svg viewBox="0 0 240 240">{arte.octo("octo", "v")}</svg></template>
<template id="tpl-octo-nado"><svg viewBox="-6 30 330 400">{arte.octo_nadando()}</svg></template>
<header id="topo" class="topo"></header>
<main id="app" tabindex="-1">
  <div class="envelope carregando">
    <h1>Octopus.alg: curso de algoritmos grátis, jogando</h1>
    <p>Aprenda algoritmos e estruturas de dados do zero no arquivo submerso do polvo Octo: monte passos em ordem, conte operações, arrume gavetas e encontre chaves com poucas tentativas. Abrindo o arquivo…</p>
    <p><a href="ementa/">Ver a ementa completa / See the full syllabus</a></p>
    <noscript><p>O jogo precisa de JavaScript ligado. / The game needs JavaScript enabled.</p></noscript>
  </div>
</main>
<div id="anuncio" class="visualmente-oculto" aria-live="polite"></div>
<script type="module" src="js/jogo/app.js"></script>
</body>
</html>
'''


def main():
    alvos = {
        "index.html": jogo(),
        os.path.join("ementa", "index.html"): ementa(),
        os.path.join("img", "icone.svg"): arte.ICONE,
        os.path.join("img", "glifos.svg"): arte.glifos_svg(),
    }
    conferir = "--conferir" in sys.argv
    falhou = False
    for rel, saida in alvos.items():
        alvo = os.path.join(RAIZ, rel)
        if conferir:
            atual = open(alvo, encoding="utf-8").read() if os.path.exists(alvo) else ""
            if atual != saida:
                print(f"{rel} está desatualizado: rode python3 ferramentas/gerar_pagina.py")
                falhou = True
            continue
        os.makedirs(os.path.dirname(alvo), exist_ok=True)
        with open(alvo, "w", encoding="utf-8") as f:
            f.write(saida)
        print(f"{rel} gerado")
    if conferir:
        if falhou:
            sys.exit(1)
        print("página, jogo e imagens em dia")


if __name__ == "__main__":
    main()
