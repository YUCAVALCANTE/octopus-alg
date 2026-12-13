"""Arte do Octopus.alg em SVG, desenhada à mão em código (sem imagens externas).

Octo (polvo guia), Lia (lula aprendiz) e Mora (moreia mentora), na paleta do jogo:
ameixa #3A1F4A, rosa polvo #F08FB0, rosa claro #FBEEF3, turquesa #3FB8AF e âmbar #F4B860.
Usado por gerar_pagina.py (ementa e jogo) e gerar_aulas.py.
"""

AMEIXA = "#3A1F4A"
ROSA = "#F08FB0"
ROSA_SOMBRA = "#D9668F"
ROSA_CLARO = "#FFD6E4"

# Braços do Octo: (caminho, fundo?) — os do meio ficam atrás, um tom mais escuro, para dar profundidade.
BRACOS = [
    ("M80 136C62 156 40 166 30 192C24 208 38 218 47 207", False),
    ("M92 143C84 168 70 188 72 212C74 227 89 226 88 213", False),
    ("M106 147C103 174 98 196 105 220", True),
    ("M117 149C119 177 116 200 122 224", True),
    ("M128 149C132 176 139 198 134 222", True),
    ("M141 147C147 171 155 193 151 215C149 228 164 228 165 214", False),
    ("M153 143C163 165 179 183 187 205C191 219 205 214 201 201", False),
    ("M163 136C184 154 205 164 212 189C216 203 204 210 197 200", False),
]


def octo(classe="octo", com_id=""):
    """O polvo inteiro (viewBox 0 0 240 240). Cada braço tem a classe b1..b8 para animar."""
    bracos = []
    for k, (d, fundo) in enumerate(BRACOS, 1):
        cor = ROSA_SOMBRA if fundo else ROSA
        bracos.append(
            f'<g class="braco b{k}"><path d="{d}" stroke="{cor}" stroke-width="15" stroke-linecap="round" fill="none"/>'
            f'<path d="{d}" stroke="{ROSA_CLARO}" stroke-width="4.5" stroke-linecap="round" stroke-dasharray=".1 9.5" fill="none" opacity=".85"/></g>')
    atras = "".join(b for b, (_, f) in zip(bracos, BRACOS) if f)
    frente = "".join(b for b, (_, f) in zip(bracos, BRACOS) if not f)
    ident = f' id="{com_id}"' if com_id else ""
    return f'''<g class="{classe}"{ident}>
  <ellipse class="sombra-chao" cx="120" cy="230" rx="70" ry="6" fill="{AMEIXA}" opacity=".12"/>
  <g class="bracos-atras">{atras}</g>
  <g class="corpo-octo">
    <path d="M58 106C58 58 88 26 120 26S182 58 182 106C182 134 160 150 120 150S58 134 58 106Z" fill="{ROSA}"/>
    <path d="M150 38C170 52 182 76 182 106C182 128 168 143 142 148C162 132 170 108 166 84C163 64 158 50 150 38Z" fill="{ROSA_SOMBRA}" opacity=".55"/>
    <path d="M84 52C92 42 104 36 116 35" stroke="#fff" stroke-width="6" stroke-linecap="round" fill="none" opacity=".55"/>
    <circle cx="146" cy="58" r="5" fill="{ROSA_CLARO}"/><circle cx="160" cy="74" r="3.4" fill="{ROSA_CLARO}"/><circle cx="82" cy="78" r="3.6" fill="{ROSA_CLARO}"/>
    <g class="olhos">
      <ellipse cx="100" cy="104" rx="15" ry="16" fill="#fff"/><ellipse cx="140" cy="104" rx="15" ry="16" fill="#fff"/>
      <g class="pupilas"><circle cx="102" cy="107" r="8" fill="{AMEIXA}"/><circle cx="142" cy="107" r="8" fill="{AMEIXA}"/>
      <circle cx="105" cy="103" r="2.8" fill="#fff"/><circle cx="145" cy="103" r="2.8" fill="#fff"/></g>
      <g class="palpebras" fill="{ROSA}"><rect x="84" y="86" width="32" height="0" class="palp"/><rect x="124" y="86" width="32" height="0" class="palp"/></g>
    </g>
    <ellipse cx="86" cy="124" rx="7" ry="4" fill="{ROSA_SOMBRA}" opacity=".5"/><ellipse cx="154" cy="124" rx="7" ry="4" fill="{ROSA_SOMBRA}" opacity=".5"/>
    <path d="M113 126Q120 133 127 126" stroke="{AMEIXA}" stroke-width="3" stroke-linecap="round" fill="none"/>
  </g>
  <g class="bracos-frente">{frente}</g>
</g>'''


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
    return f'''<symbol id="octo" viewBox="0 0 240 240">{octo()}</symbol>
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
