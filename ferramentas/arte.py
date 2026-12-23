"""Arte do Octopus.alg em SVG, desenhada à mão em código (sem imagens externas).

Octo (polvo guia), Lia (lula aprendiz) e Mora (moreia mentora), na paleta do jogo:
ameixa #3A1F4A, rosa polvo #F08FB0, rosa claro #FBEEF3, turquesa #3FB8AF e âmbar #F4B860.
Usado por gerar_pagina.py (ementa e jogo) e gerar_aulas.py.
"""

AMEIXA = "#3A1F4A"
ROSA = "#F08FB0"
ROSA_SOMBRA = "#D9668F"
ROSA_CLARO = "#FFD6E4"

import math

ROSA_FUNDO = "#C9557F"
ROSA_VENTOSA = "#FFE6EE"
AMBAR_OLHO = "#F4B860"


def _braco(base, ang, comp, onda, fase, enrola, w0, n=26):
    """Contorno de um braço que afina até a ponta (mesmo número de pontos em toda variação, para animar o 'd')
    e a linha das ventosas, no lado de dentro da curva da ponta."""
    pts = [base]
    a = math.radians(ang)
    for i in range(1, n + 1):
        f = i / n
        a += math.radians(onda) * math.cos(f * math.pi * 1.3 + fase) / n * 2.4 + math.radians(enrola) * max(0.0, f - .5) ** 2 / n * 18
        x, y = pts[-1]
        passo = comp / n * (1 - .4 * f)
        pts.append((x + math.cos(a) * passo, y + math.sin(a) * passo))
    l1, l2, vent = [], [], []
    for i, (x, y) in enumerate(pts):
        j = min(i, n - 1)
        dx, dy = pts[j + 1][0] - pts[j][0], pts[j + 1][1] - pts[j][1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = w0 * (1 - i / n) ** .8 + .9
        l1.append((x + nx * w, y + ny * w)); l2.append((x - nx * w, y - ny * w))
        lado = -1 if enrola > 0 else 1
        k = w * .45
        vent.append((x + nx * k * lado, y + ny * k * lado))
    contorno = l1 + l2[::-1]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in contorno) + "Z"
    dv = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in vent[5:n - 1])
    return d, dv


# Braços do Octo: base, ângulo, comprimento, onda, fase, enrolar a ponta, largura, fica atrás?
# Cada braço tem duas poses; o SVG anima o contorno entre elas (ondulação suave, sem girar o braço inteiro).
BRACOS = [
    ((84, 124), 158, 104, 30, .4, 250, 12, False),
    ((94, 132), 122, 104, 34, 2.2, -280, 12.5, False),
    ((104, 134), 132, 96, 26, 1.2, 300, 11, True),
    ((126, 138), 96, 98, 30, .2, -300, 11, True),
    ((140, 134), 50, 96, 26, 2.8, 300, 11, True),
    ((148, 132), 58, 104, 34, 1.6, 280, 12.5, False),
    ((158, 124), 22, 104, 30, .9, -250, 12, False),
    ((114, 138), 80, 84, 28, 2.0, -300, 10, True),
]


def _pose(b, alt):
    base, ang, comp, onda, fase, enr, w0, _ = b
    if alt:  # segunda pose: a onda corre pelo braço e a ponta enrola um pouco mais
        return _braco(base, ang + 5, comp * .98, onda * .7, fase + 1.4, enr * 1.25, w0)
    return _braco(base, ang, comp, onda, fase, enr, w0)


def octo(classe="octo", com_id=""):
    """O polvo inteiro (viewBox 0 0 240 240), com a anatomia do polvo-comum: manto em saco caído para trás, olhos
    âmbar saltados com pupila em barra deitada, sifão ao lado e membrana entre os braços. Braços b1..b8 ondulam
    (animação do contorno); os olhos trocam com a reação (feliz, festa, erro, pensa)."""
    bracos_atras, bracos_frente = [], []
    for k, b in enumerate(BRACOS, 1):
        d1, v1 = _pose(b, False)
        d2, v2 = _pose(b, True)
        dur = 3.4 + (k % 3) * .45
        anim = lambda a, c: (f'<animate attributeName="d" dur="{dur:.2f}s" repeatCount="indefinite" calcMode="spline" '
                             f'keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1" values="{a};{c};{a}" begin="-{k * .37:.2f}s"/>')
        fundo = b[7]
        cor = "url(#octo-braco-atras)" if fundo else "url(#octo-braco)"
        g = (f'<g class="braco b{k}"><path d="{d1}" fill="{cor}" stroke="{ROSA_FUNDO}" stroke-width="1.2" stroke-linejoin="round">{anim(d1, d2)}</path>'
             f'<path d="{v1}" fill="none" stroke="{ROSA_VENTOSA}" stroke-width="3.4" stroke-linecap="round" stroke-dasharray=".1 6.2" opacity="{.6 if fundo else .95}">{anim(v1, v2)}</path></g>')
        (bracos_atras if fundo else bracos_frente).append(g)
    ident = f' id="{com_id}"' if com_id else ""
    return f'''<g class="{classe}"{ident}>
  <ellipse class="sombra-chao" cx="120" cy="232" rx="66" ry="5" fill="#120818" opacity=".25"/>
  <g class="bracos-atras">{"".join(bracos_atras)}</g>
  <g class="bracos-frente">{"".join(bracos_frente)}</g>
  <g class="corpo-octo">
    <path d="M70 128C64 150 82 160 98 150C108 162 132 162 142 150C158 160 178 150 172 126Z" fill="url(#octo-braco-atras)" stroke="{ROSA_FUNDO}" stroke-width="1.2"/>
    <path d="M78 118C62 88 78 50 104 30C132 8 178 14 192 46C204 76 188 104 168 120C160 140 142 146 122 146S86 138 78 118Z" fill="url(#octo-manto)" stroke="{ROSA_FUNDO}" stroke-width="1.4" stroke-linejoin="round"/>
    <g stroke="none"><path d="M104 30C132 8 160 12 176 24L142 52Z" fill="#fff" opacity=".28"/><path d="M104 30L142 52L104 82L76 84C78 62 88 42 104 30Z" fill="#fff" opacity=".13"/><path d="M176 24C190 34 196 52 194 68L160 82L142 52Z" fill="{ROSA_FUNDO}" opacity=".16"/><path d="M194 68C192 92 182 108 168 120L160 82Z" fill="{ROSA_FUNDO}" opacity=".34"/><path d="M142 52L160 82L132 96L104 82Z" fill="{ROSA_FUNDO}" opacity=".07"/></g>
    <g fill="{ROSA_FUNDO}" opacity=".5"><path d="M150 34l7 4-1 8-8 1-5-7zM172 54l6 4-2 7-7 0-3-7zM128 30l5 3-1 5-6 1-3-5zM166 90l5 3-1 6-6 0-2-5z"/></g>
    <g fill="#FFD3E1" opacity=".85"><circle cx="118" cy="46" r="2.2"/><circle cx="108" cy="58" r="1.6"/><circle cx="130" cy="64" r="1.8"/><circle cx="96" cy="68" r="1.4"/></g>
    <path d="M160 126C172 124 182 130 184 140" stroke="#D9668F" stroke-width="13" stroke-linecap="round" fill="none"/><ellipse cx="184" cy="142" rx="6.4" ry="4" fill="{AMEIXA}"/>
    <g class="olhos">
      <path d="M72 106C70 88 82 78 95 80S116 96 112 112S76 124 72 106Z" fill="#F7A6C2" stroke="{ROSA_FUNDO}" stroke-width="1.2"/><path d="M130 112C126 96 135 81 148 79S173 90 170 106S134 126 130 112Z" fill="#F7A6C2" stroke="{ROSA_FUNDO}" stroke-width="1.2"/>
      <ellipse cx="92" cy="103" rx="14.5" ry="14" fill="{AMBAR_OLHO}" stroke="{AMEIXA}" stroke-width="2"/><ellipse cx="150" cy="103" rx="14.5" ry="14" fill="{AMBAR_OLHO}" stroke="{AMEIXA}" stroke-width="2"/>
      <path d="M81 97Q92 86 103 97M139 97Q150 86 161 97" stroke="#FFE9B8" stroke-width="2.4" fill="none" opacity=".8"/>
      <g class="pupilas"><rect x="82" y="99" width="20" height="10" rx="5" fill="#160A1F"/><rect x="140" y="99" width="20" height="10" rx="5" fill="#160A1F"/><circle cx="98" cy="99" r="3.2" fill="#fff"/><circle cx="156" cy="99" r="3.2" fill="#fff"/><circle cx="87" cy="106" r="1.3" fill="#fff" opacity=".8"/><circle cx="145" cy="106" r="1.3" fill="#fff" opacity=".8"/></g>
      <g class="boca-o" opacity="0" fill="#160A1F"><circle cx="92" cy="103" r="7.5"/><circle cx="150" cy="103" r="7.5"/><g fill="#fff"><circle cx="95" cy="100" r="2.2"/><circle cx="153" cy="100" r="2.2"/></g></g>
      <g class="palpebras" fill="#F08FB0"><rect x="76" y="88" width="32" height="0" class="palp"/><rect x="134" y="88" width="32" height="0" class="palp"/></g>
      <g class="olhos-felizes" opacity="0"><ellipse cx="92" cy="103" rx="16" ry="15.5" fill="#F7A6C2"/><ellipse cx="150" cy="103" rx="16" ry="15.5" fill="#F7A6C2"/><path d="M80 106Q92 94 104 106M138 106Q150 94 162 106" fill="none" stroke="{AMEIXA}" stroke-width="3.6" stroke-linecap="round"/></g>
    </g>
    <path class="sobrancelha" d="M74 84Q86 70 102 76M140 76Q156 70 168 84" stroke="{ROSA_FUNDO}" stroke-width="3" stroke-linecap="round" fill="none" opacity=".75"/>
    <path d="M108 124Q121 130 134 124" stroke="{ROSA_FUNDO}" stroke-width="2.2" stroke-linecap="round" fill="none" opacity=".55"/>
  </g>
</g>'''


# O Octo nadando ao lado do caminho: manto em saco levado para trás, olhos saltados na cabeça e oito braços compridos
# que nascem da membrana e correm atrás dele. (base, ângulo, comprimento, onda, fase, enrolar a ponta, largura, atrás?)
BRACOS_NADO = [
    ((150, 214), 168, 232, 58, .1, 190, 11, False),
    ((156, 220), 150, 236, 66, 1.1, 200, 12, True),
    ((162, 222), 122, 250, 70, 2.3, 220, 12.5, False),
    ((172, 225), 104, 262, 74, .5, -200, 12, True),
    ((184, 225), 92, 256, 72, 1.7, 210, 12.5, False),
    ((194, 224), 80, 240, 70, 2.6, -220, 12, True),
    ((204, 220), 52, 232, 66, .9, 210, 12, False),
    ((210, 211), 12, 212, 60, .2, -200, 11, True),
]


def octo_nadando():
    """O polvo inteiro e solto na água (viewBox 0 0 400 480)."""
    frente, atras, meio = [], [], []
    for k, (base, ang, comp, onda, fase, enr, w0, fundo) in enumerate(BRACOS_NADO, 1):
        d1, v1 = _braco(base, ang, comp, onda, fase, enr, w0, 40)
        d2, v2 = _braco(base, ang + 4, comp, onda * .8, fase + 1, enr * 1.12, w0, 40)
        dur = 5 + (k % 3) * .6
        anim = lambda a, c: (f'<animate attributeName="d" dur="{dur:.1f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" '
                             f'keySplines=".45 0 .55 1;.45 0 .55 1" values="{a};{c};{a}" begin="-{k * .5:.1f}s"/>')
        cor, vent = ("url(#octo-braco-atras)", "#F2A5C0") if fundo else ("url(#octo-braco)", ROSA_VENTOSA)
        (atras if fundo else frente).append(
            f'<g class="braco b{k}"><path d="{d1}" fill="{cor}" stroke="{ROSA_FUNDO}" stroke-width="1.1" stroke-linejoin="round">{anim(d1, d2)}</path>'
            f'<path d="{v1}" fill="none" stroke="{vent}" stroke-width="3.6" stroke-linecap="round" stroke-dasharray=".1 7">{anim(v1, v2)}</path></g>')
        # meio do braço, onde a membrana se prende (o contorno tem 41 pontos de ida e 41 de volta)
        pt = [tuple(map(float, q.split())) for q in d1[1:-1].split(" L")]
        i = 9 if k in (1, 8) else 13
        meio.append(((pt[i][0] + pt[81 - i][0]) / 2, (pt[i][1] + pt[81 - i][1]) / 2))
    # membrana: liga o começo de cada braço ao do vizinho, em arcos para dentro
    web = f"M150 206Q{(150 + meio[0][0]) / 2:.1f} {(206 + meio[0][1]) / 2 - 4:.1f} {meio[0][0]:.1f} {meio[0][1]:.1f}"
    for (x1, y1), (x2, y2) in zip(meio, meio[1:]):
        web += f"Q{(x1 + x2) / 2 * .72 + 180 * .28:.1f} {(y1 + y2) / 2 * .72 + 214 * .28:.1f} {x2:.1f} {y2:.1f}"
    manto = "M150 170C122 152 106 112 120 76C131 46 160 28 188 30C220 32 243 56 245 90C247 122 232 152 212 170C224 180 229 194 224 210C214 230 148 230 138 210C133 194 138 180 150 170Z"
    olho = lambda x, d: (f'<g transform="translate({x} 188)"><path d="M{-20 * d} 8C{-24 * d} -10 {-10 * d} -20 {3 * d} -17C{16 * d} -13 {18 * d} 6 {8 * d} 14C{-2 * d} 20 {-16 * d} 18 {-20 * d} 8Z" fill="#F7A6C2" stroke="{ROSA_FUNDO}" stroke-width="1.1"/>'
                         f'<ellipse cx="{-3 * d}" cy="0" rx="11.5" ry="11" fill="{AMBAR_OLHO}" stroke="{AMEIXA}" stroke-width="1.6"/>'
                         f'<rect class="pupilas" x="{-3 * d - 8.5}" y="-3.4" width="17" height="7.4" rx="3.7" fill="#160A1F"/><circle cx="{-3 * d + 4}" cy="-4.4" r="2.6" fill="#fff"/>'
                         f'<path d="M{-3 * d - 12.5} -4.5Q{-3 * d} -16 {-3 * d + 12.5} -4.5Q{-3 * d} -9.5 {-3 * d - 12.5} -4.5Z" fill="#E77AA0"/></g>')
    return f'''<g class="octo-nado" transform="rotate(20 180 210)"><clipPath id="corte-manto"><path d="{manto}"/></clipPath>
  {"".join(atras)}<path d="{web}L226 196Z" fill="url(#octo-braco-atras)"/>{"".join(frente)}
  <path d="{manto}" fill="url(#octo-manto)" stroke="{ROSA_FUNDO}" stroke-width="1.3"/>
  <g clip-path="url(#corte-manto)"><path d="M100 20H210L176 74L128 96L100 140Z" fill="#fff" opacity=".17"/><path d="M210 20H260V120L214 92L176 74Z" fill="{ROSA_FUNDO}" opacity=".13"/><path d="M260 120L214 92L206 150L180 172L230 232H260Z" fill="{ROSA_FUNDO}" opacity=".3"/><path d="M176 74L214 92L206 150L180 172L148 140L128 96Z" fill="{ROSA_FUNDO}" opacity=".06"/>
    <g fill="{ROSA_FUNDO}" opacity=".5"><path d="M206 58l9 4-1 10-10 2-6-8zM226 92l7 4-2 9-8 1-4-9zM184 44l6 3-1 6-7 1-3-5zM214 124l6 3-1 7-7 1-3-7zM192 78l5 3-1 5-6 1-3-5z"/></g>
    <g fill="#FFE1EB" opacity=".9"><circle cx="150" cy="64" r="2.6"/><circle cx="140" cy="82" r="1.9"/><circle cx="160" cy="88" r="2.1"/><circle cx="136" cy="108" r="1.6"/><circle cx="152" cy="116" r="1.8"/></g></g>
  {olho(142, 1)}{olho(220, -1)}
</g>'''


DEFS_OCTO = f'''<defs>
  <radialGradient id="octo-manto" cx="38%" cy="28%" r="78%"><stop offset="0" stop-color="#FFC2D5"/><stop offset=".45" stop-color="{ROSA}"/><stop offset="1" stop-color="#D45A86"/></radialGradient>
  <linearGradient id="octo-braco" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ROSA}"/><stop offset="1" stop-color="#E77AA0"/></linearGradient>
  <linearGradient id="octo-braco-atras" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D9668F"/><stop offset="1" stop-color="#B94A74"/></linearGradient>
</defs>'''


def lia():
    """Lula aprendiz (viewBox 0 0 120 120): manto turquesa com barbatanas e olhos grandes."""
    return '''<g class="lia">
  <path d="M60 10L80 34H40Z" fill="#2E9C94"/>
  <path d="M40 34C40 22 50 12 60 10C70 12 80 22 80 34V66C80 76 72 82 60 82S40 76 40 66Z" fill="#3FB8AF"/>
  <path d="M28 40L40 34V56Z" fill="#2E9C94"/><path d="M92 40L80 34V56Z" fill="#2E9C94"/>
  <circle cx="50" cy="40" r="2.2" fill="#BFEDE8"/><circle cx="68" cy="30" r="2.6" fill="#BFEDE8"/><circle cx="70" cy="48" r="1.8" fill="#BFEDE8"/>
  <ellipse cx="51" cy="62" rx="8" ry="9" fill="#fff"/><ellipse cx="69" cy="62" rx="8" ry="9" fill="#fff"/>
  <circle cx="52" cy="64" r="4.4" fill="#3A1F4A"/><circle cx="70" cy="64" r="4.4" fill="#3A1F4A"/>
  <circle cx="53.6" cy="62" r="1.5" fill="#fff"/><circle cx="71.6" cy="62" r="1.5" fill="#fff"/>
  <path d="M56 74Q60 77 64 74" stroke="#3A1F4A" stroke-width="2" stroke-linecap="round" fill="none"/>
  <g stroke="#3FB8AF" stroke-width="6" stroke-linecap="round" fill="none">
    <path d="M45 80C42 92 38 100 40 108"/><path d="M53 82C52 94 50 102 52 110"/><path d="M60 82V112"/><path d="M67 82C68 94 70 102 68 110"/><path d="M75 80C78 92 82 100 80 108"/>
  </g>
</g>'''


def mora():
    """Moreia mentora (viewBox 0 0 120 120): corpo comprido âmbar com pintas, saindo de uma toca."""
    return '''<g class="mora">
  <path d="M14 112C14 96 24 88 40 88H84C98 88 106 96 106 112Z" fill="#5B3A6B"/>
  <path d="M40 104C34 84 40 64 54 52C64 43 70 34 70 24" stroke="#D99A3D" stroke-width="26" stroke-linecap="round" fill="none"/>
  <path d="M40 104C34 84 40 64 54 52C64 43 70 34 70 24" stroke="#F4B860" stroke-width="20" stroke-linecap="round" fill="none"/>
  <g fill="#B97A24" opacity=".7"><circle cx="44" cy="90" r="3"/><circle cx="40" cy="76" r="2.4"/><circle cx="50" cy="62" r="3"/><circle cx="60" cy="50" r="2.4"/></g>
  <path d="M58 14C68 8 86 10 92 22C96 30 90 36 80 36C72 36 62 34 58 28Z" fill="#F4B860"/>
  <path d="M80 36C84 36 92 34 94 28L86 30Z" fill="#7A2E3A"/>
  <path d="M62 12C70 4 82 4 88 12" stroke="#D99A3D" stroke-width="4" stroke-linecap="round" fill="none"/>
  <circle cx="76" cy="20" r="6" fill="#fff"/><circle cx="77" cy="21" r="3.2" fill="#3A1F4A"/><circle cx="78.2" cy="19.6" r="1.1" fill="#fff"/>
  <path d="M68 16l14-4" stroke="#3A1F4A" stroke-width="2.4" stroke-linecap="round"/>
</g>'''


def simbolos():
    """Símbolos <symbol> para reutilizar com <use>: o Octo, e retratos redondos dos três."""
    return f'''{DEFS_OCTO}<symbol id="octo" viewBox="0 0 240 240">{octo()}</symbol>
    <symbol id="retrato-octo" viewBox="0 0 120 120"><circle cx="60" cy="60" r="57" fill="#FBEEF3" stroke="{ROSA_SOMBRA}" stroke-width="2.5"/><clipPath id="corte-retrato-octo"><circle cx="60" cy="60" r="55.5"/></clipPath><g clip-path="url(#corte-retrato-octo)"><svg x="5" y="5" width="110" height="110" viewBox="30 22 180 180"><use href="#octo" x="0" y="0" width="240" height="240"/></svg></g></symbol>
    <symbol id="retrato-lia" viewBox="0 0 120 120"><circle cx="60" cy="60" r="57" fill="#E2F5F3" stroke="#2E9C94" stroke-width="2.5"/><svg x="8" y="6" width="104" height="104" viewBox="0 0 120 120">{lia()}</svg></symbol>
    <symbol id="retrato-mora" viewBox="0 0 120 120"><circle cx="60" cy="60" r="57" fill="#FDF0DA" stroke="#C98A2E" stroke-width="2.5"/><svg x="8" y="8" width="104" height="104" viewBox="0 0 120 120">{mora()}</svg></symbol>'''


# Ícone do app: o rosto do Octo num quadrado ameixa, com dois braços que viram chaves { }
ICONE = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="{AMEIXA}"/>
<g stroke="{ROSA}" stroke-width="3.6" stroke-linecap="round" fill="none"><path d="M20 35c-6 4-8 10-12 12"/><path d="M25 38c-2 6-5 10-7 15"/><path d="M30 39c0 6-1 11-2 16"/><path d="M34 39c0 6 1 11 2 16"/><path d="M39 38c2 6 5 10 7 15"/><path d="M44 35c6 4 8 10 12 12"/></g>
<path d="M15 28c0-11 7.6-18 17-18s17 7 17 18c0 7.4-7.6 11-17 11s-17-3.6-17-11z" fill="{ROSA}"/>
<ellipse cx="26" cy="28" rx="4.2" ry="4.6" fill="#fff"/><ellipse cx="38" cy="28" rx="4.2" ry="4.6" fill="#fff"/>
<circle cx="26.8" cy="29" r="2.3" fill="{AMEIXA}"/><circle cx="38.8" cy="29" r="2.3" fill="{AMEIXA}"/>
<path d="M29.5 34q2.5 2 5 0" stroke="{AMEIXA}" stroke-width="1.6" stroke-linecap="round" fill="none"/>
<g fill="#3FB8AF"><circle cx="8" cy="47" r="2.4"/><circle cx="56" cy="47" r="2.4"/></g>
</svg>
'''

# Glifos dos 12 mundos (traço, 32×32) e emblemas dos personagens
GLIFOS = {
    "01": '<path d="M4 27h7v-6h7v-6h7V9h3"/><circle cx="7.5" cy="23" r="1.4"/><circle cx="14.5" cy="17" r="1.4"/><circle cx="21.5" cy="11" r="1.4"/>',
    "02": '<path d="M5 4v23h23"/><path d="M7 25C14 24 21 18 26 6"/><path d="M7 25C14 23 20 22 27 18" opacity=".55"/>',
    "03": '<rect x="3" y="11" width="26" height="10" rx="1.5"/><path d="M9.5 11v10M16 11v10M22.5 11v10"/><path d="M6 25h1M12.5 25h1M19 25h1M25.5 25h1"/>',
    "04": '<circle cx="13" cy="13" r="8"/><path d="M19 19l8 8"/><path d="M9 13h8M13 9v8" opacity=".5"/>',
    "05": '<rect x="7" y="20" width="18" height="5" rx="1"/><rect x="7" y="13" width="18" height="5" rx="1"/><rect x="7" y="6" width="18" height="5" rx="1" opacity=".55"/><path d="M28 4v8M25.5 6.5L28 4l2.5 2.5"/>',
    "06": '<path d="M12 5L9 27M23 5l-3 22M6 12h21M5 20h21"/>',
    "07": '<path d="M7 27v-6M13 27V16M19 27V11M25 27V6"/>',
    "08": '<rect x="4" y="4" width="24" height="24" rx="2"/><rect x="9" y="9" width="14" height="14" rx="2"/><rect x="13" y="13" width="6" height="6" rx="1"/>',
    "09": '<circle cx="16" cy="6" r="3"/><circle cx="8" cy="16" r="3"/><circle cx="24" cy="16" r="3"/><circle cx="4.5" cy="26" r="2.5"/><circle cx="12" cy="26" r="2.5"/><path d="M14 8.5L10 13.5M18 8.5l4 5M7 19l-1.6 4.6M9 19l2 4.6"/>',
    "10": '<circle cx="6" cy="8" r="2.6"/><circle cx="26" cy="7" r="2.6"/><circle cx="16" cy="17" r="2.6"/><circle cx="7" cy="26" r="2.6"/><circle cx="25" cy="25" r="2.6"/><path d="M8.3 9.5l5.5 5.6M23.8 8.6l-5.6 6.6M14 19l-5 5M18.2 18.8l4.6 4.6M8.6 8h14.8"/>',
    "11": '<path d="M4 28V18l8-6 6 5 10-11"/><path d="M12 12v-8M12 4h7l-2 2.5 2 2.5h-7"/><path d="M18 17v11" opacity=".55"/>',
    "12": '<path d="M16 3l11 4v8c0 7-5 12-11 14C10 27 5 22 5 15V7z"/><path d="M11 15.5l3.5 3.5L21 12"/>',
}
EMBLEMAS = {
    "octo": '<path d="M7 15c0-6 4-10 9-10s9 4 9 10c0 4-4 6-9 6s-9-2-9-6z"/><path d="M9 20c-2 3-3 5-5 6M13 21c-1 3-2 5-2 7M19 21c1 3 2 5 2 7M23 20c2 3 3 5 5 6"/><circle cx="13" cy="14" r="1.3"/><circle cx="19" cy="14" r="1.3"/>',
    "lia": '<path d="M16 3l5 7H11z"/><path d="M11 10h10v10c0 3-2 5-5 5s-5-2-5-5z"/><path d="M13 25l-1 4M16 25v4M19 25l1 4"/>',
    "mora": '<path d="M8 28C6 20 9 14 14 11c3-2 5-5 5-8"/><path d="M17 4c3-2 8-1 9 3 1 2-1 4-4 4-2 0-4-1-5-3"/><circle cx="22" cy="6.5" r="1"/>',
}


def glifos_simbolos():
    return "".join(f'<symbol id="g{k}" viewBox="0 0 32 32"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{v}</g></symbol>'
                   for k, v in GLIFOS.items())


def icone_simbolo():
    """O ícone do app como símbolo (#icone-app) para o topo do jogo."""
    corpo = ICONE.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return f'<symbol id="icone-app" viewBox="0 0 64 64">{corpo}</symbol>'


def glifos_svg():
    simb = [f'<symbol id="g{k}" viewBox="0 0 32 32"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{v}</g></symbol>'
            for k, v in GLIFOS.items()]
    simb += [f'<symbol id="e-{k}" viewBox="0 0 32 32"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{v}</g></symbol>'
             for k, v in EMBLEMAS.items()]
    return ('<svg xmlns="http://www.w3.org/2000/svg">\n<!-- Octopus.alg: glifos dos 12 mundos e emblemas dos personagens (CC BY-NC-SA 4.0) -->\n'
            + "\n".join(simb) + "\n</svg>\n")
