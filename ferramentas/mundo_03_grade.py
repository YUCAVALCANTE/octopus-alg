"""Octopus.alg · mundo 03: a missão "Quatro rotas pela mesma grade" (GDD v1.1, decisão 0053 do hub).

Percorrer uma matriz linha a linha, em cobra, na diagonal e em espiral. As ordens esperadas e a linha do
pseudocódigo de cada passo saem das funções abaixo, que rodam os percursos de verdade; gerar_conteudo.py --conferir
compara a grade 3 × 4 com a tabela do GDD.
"""
from licao_base import P, op, cartao, esc, banc, prev

# ---------------------------------------------------------------------------------------------------
# Os quatro percursos. Cada um devolve [(i, j, linha_do_pseudocodigo)], com i = linha e j = coluna a partir de 0.
# ---------------------------------------------------------------------------------------------------


def rota_linhas(L, C):
    return [(i, j, 2) for i in range(L) for j in range(C)]


def rota_cobra(L, C):
    out = []
    for i in range(L):
        js = range(C) if i % 2 == 0 else range(C - 1, -1, -1)
        out += [(i, j, 2 if i % 2 == 0 else 4) for j in js]
    return out


def rota_diagonal(L, C):
    out = []
    for d in range(L + C - 1):
        for i in range(L):
            j = d - i
            if 0 <= j < C:
                out.append((i, j, 3))
    return out


def rota_espiral(L, C):
    out = []
    topo, base, esq, dir_ = 0, L - 1, 0, C - 1
    while topo <= base and esq <= dir_:
        out += [(topo, j, 2) for j in range(esq, dir_ + 1)]
        topo += 1
        out += [(i, dir_, 3) for i in range(topo, base + 1)]
        dir_ -= 1
        if topo <= base:
            out += [(base, j, 4) for j in range(dir_, esq - 1, -1)]
            base -= 1
        if esq <= dir_:
            out += [(i, esq, 5) for i in range(base, topo - 1, -1)]
            esq += 1
    return out


def limites_espiral(L, C):
    """Os quatro limites (topo, base, esq, dir) no momento em que cada gaveta da espiral é aberta."""
    out = []
    topo, base, esq, dir_ = 0, L - 1, 0, C - 1
    while topo <= base and esq <= dir_:
        out += [[topo, base, esq, dir_]] * (dir_ - esq + 1)
        topo += 1
        out += [[topo, base, esq, dir_]] * max(0, base - topo + 1)
        dir_ -= 1
        if topo <= base:
            out += [[topo, base, esq, dir_]] * max(0, dir_ - esq + 1)
            base -= 1
        if esq <= dir_:
            out += [[topo, base, esq, dir_]] * max(0, base - topo + 1)
            esq += 1
    return out


ROTAS = {"linhas": rota_linhas, "cobra": rota_cobra, "diagonal": rota_diagonal, "espiral": rota_espiral}

PSEUDO = {
    "linhas": [P("para i de 0 até L − 1:", "for i from 0 to R − 1:"),
               P("  para j de 0 até C − 1:", "  for j from 0 to C − 1:"),
               P("    abrir m[i][j]", "    open m[i][j]")],
    "cobra": [P("para i de 0 até L − 1:", "for i from 0 to R − 1:"),
              P("  se i é par:", "  if i is even:"),
              P("    para j de 0 até C − 1: abrir m[i][j]", "    for j from 0 to C − 1: open m[i][j]"),
              P("  senão:", "  else:"),
              P("    para j de C − 1 até 0: abrir m[i][j]", "    for j from C − 1 down to 0: open m[i][j]")],
    "diagonal": [P("para d de 0 até L + C − 2:", "for d from 0 to R + C − 2:"),
                 P("  para i de 0 até L − 1:", "  for i from 0 to R − 1:"),
                 P("    j ← d − i", "    j ← d − i"),
                 P("    se 0 ≤ j < C: abrir m[i][j]", "    if 0 ≤ j < C: open m[i][j]")],
    "espiral": [P("topo ← 0; base ← L − 1; esq ← 0; dir ← C − 1", "top ← 0; bottom ← R − 1; left ← 0; right ← C − 1"),
                P("enquanto topo ≤ base e esq ≤ dir:", "while top ≤ bottom and left ≤ right:"),
                P("  → linha topo, de esq até dir; topo ← topo + 1", "  → row top, from left to right; top ← top + 1"),
                P("  ↓ coluna dir, de topo até base; dir ← dir − 1", "  ↓ column right, from top to bottom; right ← right − 1"),
                P("  se topo ≤ base: ← linha base, de dir até esq; base ← base − 1", "  if top ≤ bottom: ← row bottom, from right to left; bottom ← bottom − 1"),
                P("  se esq ≤ dir: ↑ coluna esq, de base até topo; esq ← esq + 1", "  if left ≤ right: ↑ column left, from bottom to top; left ← left + 1")],
}

NOMES = {"linhas": P("Linha a linha", "Row by row"), "cobra": P("Em cobra", "Snake"),
         "diagonal": P("Na diagonal", "Diagonal"), "espiral": P("Em espiral", "Spiral")}

# O que dizer num toque fora de hora: a regra daquele percurso, sem entregar a gaveta.
REGRA = {
    "linhas": P("Linha a linha: termine a linha inteira, da esquerda para a direita, antes de descer.",
                "Row by row: finish the whole row, left to right, before going down."),
    "cobra": P("Em cobra: a linha par vai para a direita, a ímpar volta para a esquerda, começando de onde a anterior acabou.",
               "Snake: even rows go right, odd rows come back left, starting where the previous one ended."),
    "diagonal": P("Na diagonal: abra todas as gavetas com o mesmo i + j, de cima para baixo, antes de passar para o próximo d.",
                  "Diagonal: open every drawer with the same i + j, top to bottom, before moving on to the next d."),
    "espiral": P("Em espiral: siga pela borda no sentido horário (→ ↓ ← ↑) e só entre para dentro depois de fechar a volta.",
                 "Spiral: follow the edge clockwise (→ ↓ ← ↑) and only move inwards after closing the loop."),
}


REGRA_DENTRO = P("Siga este anel na ordem: → pelo topo, ↓ pela direita, ← pela base e ↑ pela esquerda, dentro dos limites atuais. Só entre no próximo anel depois de fechar este.",
                 "Follow this ring in order: → along the top, ↓ down the right, ← along the bottom and ↑ up the left, inside the current limits. Only move into the next ring once this one is closed.")


def grade(rota, L, C):
    passos = ROTAS[rota](L, C)
    return {"tipo": "grade", "rota": rota, "nome": NOMES[rota], "linhas": L, "colunas": C,
            "ordem": [[i, j] for i, j, _ in passos], "pseudo": PSEUDO[rota], "linhaPasso": [k for _, _, k in passos],
            "regra": REGRA[rota], **({"limites": limites_espiral(L, C), "regraDentro": REGRA_DENTRO} if rota == "espiral" else {})}


def numeros(rota, L, C):
    """A ordem como no GDD: gavetas numeradas de 1 a L·C, da esquerda para a direita e de cima para baixo."""
    return [i * C + j + 1 for i, j, _ in ROTAS[rota](L, C)]


# Tabela do GDD (docs/gdd/octopus-alg.md v1.1, grade 3 × 4): o --conferir exige que as funções batam com ela.
GDD_3X4 = {
    "linhas": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    "cobra": [1, 2, 3, 4, 8, 7, 6, 5, 9, 10, 11, 12],
    "diagonal": [1, 2, 5, 3, 6, 9, 4, 7, 10, 8, 11, 12],
    "espiral": [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7],
}


def conferir_grade(b):
    """Cada gaveta uma vez só, nenhum índice fora, e a ordem é a que o percurso produz."""
    L, C, ordem = b["linhas"], b["colunas"], b["ordem"]
    assert len(ordem) == L * C and len({tuple(x) for x in ordem}) == L * C, b["rota"]
    assert all(0 <= i < L and 0 <= j < C for i, j in ordem), b["rota"]
    assert ordem == [[i, j] for i, j, _ in ROTAS[b["rota"]](L, C)], b["rota"]
    if "limites" in b:
        assert b["limites"] == limites_espiral(L, C) and len(b["limites"]) == len(ordem), b["rota"]
    assert len(b["linhaPasso"]) == len(ordem) and all(0 <= k < len(b["pseudo"]) for k in b["linhaPasso"]), b["rota"]


for _r, _esperada in GDD_3X4.items():
    assert numeros(_r, 3, 4) == _esperada, (_r, numeros(_r, 3, 4))
# a armadilha da espiral: com uma linha só, ou uma coluna só, não pode repetir gaveta
for _L, _C in ((1, 4), (4, 1), (1, 1), (2, 5), (4, 5), (5, 4)):
    _o = rota_espiral(_L, _C)
    assert len(_o) == _L * _C and len({(i, j) for i, j, _ in _o}) == _L * _C, (_L, _C)

ESP_45 = numeros("espiral", 4, 5)  # 1 2 3 4 5 10 15 20 19 18 17 16 11 6 7 8 9 14 13 12


def extra_seo():
    """Na aula aberta: a tabela das quatro ordens na grade 3 × 4 (a mesma do GDD) e o pseudocódigo de cada rota."""
    linhas = [[NOMES[r]["pt"], ", ".join(map(str, numeros(r, 3, 4)))] for r in ROTAS]
    return [
        {"titulo": P("As quatro ordens numa grade 3 × 4", "The four orders on a 3 × 4 grid"),
         "texto": P("Gavetas numeradas de 1 a 12, da esquerda para a direita e de cima para baixo. Todas as rotas abrem as 12, cada uma uma vez: só a ordem muda.",
                    "Drawers numbered 1 to 12, left to right and top to bottom. Every route opens all 12, each once: only the order changes."),
         "tabela": {"cab": ["Percurso", "Ordem das gavetas"], "linhas": linhas}},
    ] + [{"titulo": P(f"Pseudocódigo: {NOMES[r]['pt'].lower()}", f"Pseudocode: {NOMES[r]['en'].lower()}"), "codigo": PSEUDO[r]} for r in ROTAS]


# ===================================================================================================
# A lição
# ===================================================================================================
l_grade = {
    "id": "quatro-rotas-pela-grade", "mundo": "03", "tipo": "licao", "minutos": 8, "quem": "octo",
    # acréscimo da versão 1.1: conta no progresso, mas não é exigida para o certificado nem trava o que vem depois
    "extra": True,
    "titulo": P("Quatro rotas pela mesma grade", "Four routes through the same grid"),
    "seo": {"slug": "percorrer-matriz", "titulo": P("Como percorrer uma matriz: linha a linha, em cobra, na diagonal e em espiral (aula grátis)",
                                                    "How to traverse a matrix: row by row, snake, diagonal and spiral (free lesson)"),
            "descricao": P("Aprenda os quatro percursos clássicos de uma matriz (linha a linha, em cobra, na diagonal e em espiral), com a ordem de cada um numa grade 3 × 4, o pseudocódigo, o custo O(L × C) e a armadilha da espiral que cai em entrevistas.",
                           "Learn the four classic matrix traversals (row by row, snake, diagonal and spiral), with the order of each on a 3 × 4 grid, the pseudocode, the O(R × C) cost and the spiral trap that comes up in interviews."),
            "exemplo": 4, "extra": extra_seo()},
    "cartoes": [
        cartao(P("Uma parede do arquivo tem gavetas em **linhas e colunas**: é uma **matriz**, um vetor de vetores. A gaveta **m[i][j]** fica na linha **i** e na coluna **j**, as duas contadas a partir de 0. Uma matriz com L linhas e C colunas tem **L × C** gavetas.",
                 "One wall of the archive has drawers in **rows and columns**: it's a **matrix**, an array of arrays. Drawer **m[i][j]** sits in row **i** and column **j**, both counted from 0. A matrix with R rows and C columns has **R × C** drawers."), quem="octo",
               titulo=P("A parede de gavetas", "The wall of drawers"),
               termo=(P("Matriz", "Matrix"), P("Tabela de linhas e colunas; m[i][j] é o elemento da linha i, coluna j.", "A table of rows and columns; m[i][j] is the element in row i, column j."))),
        cartao(P("Octo precisa abrir **todas**, cada uma **uma vez só**. O jeito mais comum é **linha a linha**. A **cobra** faz o mesmo, mas volta pela linha seguinte em vez de pular de novo para a esquerda.",
                 "Octo has to open **all** of them, each **exactly once**. The most common way is **row by row**. The **snake** does the same, but comes back along the next row instead of jumping back to the left."),
               titulo=P("Duas rotas retas", "Two straight routes")),
        cartao(P("Na **diagonal**, as gavetas em que **i + j** dá o mesmo número formam uma faixa inclinada: primeiro i + j = 0, depois 1, 2… Na **espiral**, Octo contorna a borda no sentido horário e, a cada lado percorrido, encolhe um dos quatro limites (topo, direita, base, esquerda).",
                 "On the **diagonal**, drawers where **i + j** gives the same number form a slanted band: first i + j = 0, then 1, 2… On the **spiral**, Octo goes round the edge clockwise and, after each side, shrinks one of the four limits (top, right, bottom, left)."), quem="mora",
               titulo=P("Duas rotas tortas", "Two bent routes"),
               termo=(P("Percurso (traversal)", "Traversal"), P("Ordem em que se visita cada elemento de uma estrutura, um de cada vez.", "The order in which each element of a structure is visited, one at a time."))),
        cartao(P("As quatro rotas fazem exatamente **L × C** aberturas: o custo é **O(L × C)** em todas. O que muda é a **ordem**, e é a ordem que o problema pede.",
                 "All four routes make exactly **R × C** openings: the cost is **O(R × C)** for every one. What changes is the **order**, and it's the order the problem asks for."),
               titulo=P("Mesmo custo, outra ordem", "Same cost, different order")),
    ],
    "exercicios": [
        banc(P("Abra as gavetas **linha a linha**. Toque na próxima gaveta; a linha do pseudocódigo acende junto.",
               "Open the drawers **row by row**. Tap the next drawer; the pseudocode line lights up with it."),
             grade("linhas", 3, 4),
             [P("Comece no canto de cima, à esquerda: m[0][0].", "Start at the top-left corner: m[0][0]."),
              P("Quando j chega a C − 1, o laço de dentro acaba e i aumenta.", "When j reaches C − 1, the inner loop ends and i goes up."),
              P("Exemplo resolvido: (0,0) (0,1) (0,2) (0,3), depois (1,0) (1,1)…, até (2,3).", "Worked example: (0,0) (0,1) (0,2) (0,3), then (1,0) (1,1)…, up to (2,3).")],
             P("Linha a linha: o laço de fora escolhe a linha, o de dentro anda pelas colunas. É a ordem em que se lê um texto.",
               "Row by row: the outer loop picks the row, the inner one walks the columns. It's the order you read a text in."),
             previsao=prev(P("A linha 0 acabou em m[0][3]. Qual é a próxima gaveta?", "Row 0 ended at m[0][3]. Which drawer is next?"),
                           [P("m[1][0], o começo da linha 1", "m[1][0], the start of row 1"), P("m[0][4]", "m[0][4]"), P("m[1][3], logo abaixo", "m[1][3], right below")], 0,
                           P("m[0][4] sairia da grade (as colunas vão de 0 a 3). Linha a linha, volta-se ao começo da linha seguinte.",
                             "m[0][4] would fall off the grid (columns go from 0 to 3). Row by row, you go back to the start of the next row."))),
        banc(P("Agora **em cobra**: uma linha para a direita, a seguinte para a esquerda.", "Now as a **snake**: one row to the right, the next to the left."),
             grade("cobra", 3, 4),
             [P("A linha 1 começa embaixo de onde a linha 0 acabou, e anda para a esquerda.", "Row 1 starts below where row 0 ended, and moves left."),
              P("Na linha 1, j diminui: 3, 2, 1, 0. Na linha 2, volta a crescer.", "In row 1, j goes down: 3, 2, 1, 0. In row 2, it goes up again."),
              P("Exemplo resolvido: (0,0)…(0,3), depois (1,3) (1,2) (1,1) (1,0), depois (2,0)…(2,3).", "Worked example: (0,0)…(0,3), then (1,3) (1,2) (1,1) (1,0), then (2,0)…(2,3).")],
             P("Em cobra, i par anda para a direita e i ímpar para a esquerda. Cada passo vai para uma gaveta vizinha: nada de pular de volta.",
               "In the snake, even i moves right and odd i moves left. Every step goes to a neighbouring drawer: no jumping back."),
             previsao=prev(P("Em cobra, qual será a **5ª** gaveta aberta?", "In the snake, which will be the **5th** drawer opened?"),
                           [P("m[1][0]", "m[1][0]"), P("m[1][3]", "m[1][3]"), P("m[2][3]", "m[2][3]")], 1,
                           P("As 4 primeiras são a linha 0 inteira, até m[0][3]. A cobra não volta ao começo: desce para a vizinha de baixo, m[1][3], e anda para a esquerda.",
                             "The first 4 are all of row 0, up to m[0][3]. The snake doesn't go back to the start: it steps down to the neighbour below, m[1][3], and moves left."))),
        banc(P("**Na diagonal**: abra as gavetas de cada faixa com o mesmo i + j, de cima para baixo.", "**Diagonal**: open the drawers of each band with the same i + j, top to bottom."),
             grade("diagonal", 3, 4),
             [P("Faixa d = 0 só tem m[0][0]. Faixa d = 1: quais gavetas têm i + j = 1?", "Band d = 0 only has m[0][0]. Band d = 1: which drawers have i + j = 1?"),
              P("Dentro da faixa, comece pela linha de cima: i = 0, depois i = 1…", "Within the band, start with the top row: i = 0, then i = 1…"),
              P("Exemplo resolvido: d=0 (0,0); d=1 (0,1) (1,0); d=2 (0,2) (1,1) (2,0); d=3 (0,3) (1,2) (2,1); d=4 (1,3) (2,2); d=5 (2,3).",
                "Worked example: d=0 (0,0); d=1 (0,1) (1,0); d=2 (0,2) (1,1) (2,0); d=3 (0,3) (1,2) (2,1); d=4 (1,3) (2,2); d=5 (2,3).")],
             P("São L + C − 1 faixas. O teste 0 ≤ j < C descarta o j que sairia da grade: sem ele, a diagonal pediria m[0][4] ou m[2][−1].",
               "There are R + C − 1 bands. The test 0 ≤ j < C discards any j that would fall off the grid: without it, the diagonal would ask for m[0][4] or m[2][−1]."),
             previsao=prev(P("Depois de m[0][3] (faixa d = 3), qual é a próxima gaveta?", "After m[0][3] (band d = 3), which drawer is next?"),
                           [P("m[1][3]", "m[1][3]"), P("m[0][4]", "m[0][4]"), P("m[1][2]", "m[1][2]")], 2,
                           P("Ainda é a faixa d = 3: i = 1 dá j = 3 − 1 = 2. A m[1][3] é da faixa seguinte (1 + 3 = 4). E m[0][4] não existe: a grade só tem as colunas 0 a 3.",
                             "It's still band d = 3: i = 1 gives j = 3 − 1 = 2. m[1][3] belongs to the next band (1 + 3 = 4). And m[0][4] doesn't exist: the grid only has columns 0 to 3."))),
        banc(P("**Em espiral**: contorne a borda no sentido horário e vá fechando para dentro.", "**Spiral**: go round the edge clockwise and keep closing inwards."),
             grade("espiral", 3, 4),
             [P("Primeiro a linha de cima inteira; depois desça pela coluna da direita.", "First the whole top row; then go down the right-hand column."),
              P("Depois da base (da direita para a esquerda), suba pela coluna da esquerda, sem repetir a gaveta (0,0).", "After the bottom (right to left), go up the left column, without repeating drawer (0,0)."),
              P("Exemplo resolvido: (0,0)…(0,3), (1,3) (2,3), (2,2) (2,1) (2,0), (1,0), e por dentro (1,1) (1,2).", "Worked example: (0,0)…(0,3), (1,3) (2,3), (2,2) (2,1) (2,0), (1,0), and inside (1,1) (1,2).")],
             P("A espiral guarda quatro limites. Cada lado percorrido encolhe um deles: topo desce, direita recua, base sobe, esquerda avança. Acaba quando os limites se cruzam.",
               "The spiral keeps four limits. Each side walked shrinks one of them: top moves down, right moves in, bottom moves up, left moves in. It ends when the limits cross.")),
        esc(P("Lia rodou a espiral numa grade de **1 linha com 4 gavetas**: (0,0) (0,1) (0,2) (0,3)… e o programa dela continuou voltando por (0,2) (0,1) (0,0). O que faltou?",
              "Lia ran the spiral on a grid with **1 row of 4 drawers**: (0,0) (0,1) (0,2) (0,3)… and her program kept going back through (0,2) (0,1) (0,0). What was missing?"), [
            op("Conferir se topo ≤ base antes de percorrer a base", "Checking that top ≤ bottom before walking the bottom row", True,
               "Depois da linha de cima, topo passou a 1 e base é 0: não existe mais linha de base. Sem esse teste, a mesma linha é lida de volta.",
               "After the top row, top became 1 and bottom is 0: there is no bottom row left. Without that test, the same row is read back."),
            op("Começar a espiral pela coluna da esquerda, e não pela linha de cima", "Starting the spiral at the left column instead of the top row", False,
               "O ponto de partida não resolve: sem o teste de limite, o lado de volta relê a mesma linha, seja qual for o começo.",
               "The starting point doesn't fix it: without the bounds test, the way back rereads the same row, whatever the start."),
            op("Trocar a espiral pela rota em cobra, que não tem esse problema", "Replacing the spiral with the snake route, which doesn't have this problem", False,
               "A cobra daria outra ordem. O pedido é a espiral; o conserto é um teste de limite.",
               "The snake would give a different order. The request is the spiral; the fix is a bounds test.")],
            [P("Depois de percorrer a linha de cima, quanto valem topo e base?", "After walking the top row, what are top and bottom?"),
             P("Se topo > base, ainda existe uma linha de base para percorrer?", "If top > bottom, is there still a bottom row to walk?"),
             P("Exemplo resolvido: topo = 1, base = 0. O teste “se topo ≤ base” pula a volta pela base, e a espiral acaba com as 4 gavetas, cada uma uma vez.",
               "Worked example: top = 1, bottom = 0. The test “if top ≤ bottom” skips the bottom row, and the spiral ends with the 4 drawers, each once.")],
            P("A armadilha clássica da espiral: quando sobra uma linha só (ou uma coluna só), os dois últimos lados precisam de teste, senão repetem gavetas. Teste sempre com 1 linha e com 1 coluna.",
              "The classic spiral trap: when only one row (or one column) is left, the last two sides need a test, or they repeat drawers. Always test with 1 row and with 1 column."), quem="lia"),
        banc(P("A espiral de novo, agora numa grade de **4 linhas e 5 colunas**. Não é quadrada, e isso importa. De olho nos quatro limites: topo, base, esq e dir.",
               "The spiral again, now on a grid with **4 rows and 5 columns**. It isn't square, and that matters. Keep an eye on the four limits: top, bottom, left and right."),
             grade("espiral", 4, 5),
             [P("A borda tem 5 + 3 + 4 + 2 = 14 gavetas.", "The edge has 5 + 3 + 4 + 2 = 14 drawers."),
              P("Por dentro sobra uma grade de 2 linhas e 3 colunas: repita a regra nela.", "Inside, a grid of 2 rows and 3 columns is left: apply the rule to it."),
              P("Exemplo resolvido: linha 0 inteira; coluna 4 de (1,4) a (3,4); linha 3 de (3,3) a (3,0); coluna 0 de (2,0) a (1,0); por dentro (1,1) (1,2) (1,3), (2,3) (2,2) (2,1).",
                "Worked example: whole row 0; column 4 from (1,4) to (3,4); row 3 from (3,3) to (3,0); column 0 from (2,0) to (1,0); inside (1,1) (1,2) (1,3), (2,3) (2,2) (2,1).")],
             P("Numa grade que não é quadrada, linhas e colunas acabam em momentos diferentes: por isso a espiral usa quatro limites, e não um só contador de voltas. São 20 aberturas, L × C, como nas outras rotas.",
               "On a grid that isn't square, rows and columns run out at different moments: that's why the spiral uses four limits, not a single lap counter. It's 20 openings, R × C, like the other routes."),
             previsao=prev(P("A linha 0 acabou em m[0][4]. Qual é a próxima gaveta?", "Row 0 ended at m[0][4]. Which drawer is next?"),
                           [P("m[4][0]", "m[4][0]"), P("m[1][4]", "m[1][4]"), P("m[0][5]", "m[0][5]")], 1,
                           P("m[i][j] é linha i, coluna j: m[4][0] trocou as duas e cairia fora da grade, que só tem as linhas 0 a 3. E m[0][5] passa da última coluna. Desce-se pela coluna 4: m[1][4].",
                             "m[i][j] is row i, column j: m[4][0] swapped the two and would fall off the grid, which only has rows 0 to 3. And m[0][5] goes past the last column. You go down column 4: m[1][4]."))),
        esc(P("Um robô de pintura passa o rolo em todas as gavetas e **não pode voltar ao começo da linha** sem pintar por cima. Qual rota ele deve usar?",
              "A painting robot rolls over every drawer and **can't go back to the start of the row** without painting over it. Which route should it use?"), [
            op("Linha a linha", "Row by row", False,
               "Ao fim de cada linha, ele teria de atravessar a linha pintada para voltar à esquerda.",
               "At the end of each row, it would have to cross the painted row to get back to the left."),
            op("Na diagonal", "Diagonal", False,
               "As quatro rotas fazem as mesmas L × C aberturas; e na diagonal o robô salta entre gavetas que não são vizinhas.",
               "All four routes make the same R × C openings; and on the diagonal the robot jumps between drawers that aren't neighbours."),
            op("Em cobra", "Snake", True,
               "A cobra nunca salta: no fim da linha, desce para a vizinha de baixo e volta. Para ler um texto, linha a linha continua sendo a certa.",
               "The snake never jumps: at the end of the row, it steps down and comes back. For reading a text, row by row is still the right one.")],
            [P("Em qual rota cada gaveta é vizinha da anterior?", "In which route is every drawer next to the previous one?"),
             P("Linha a linha, onde fica a gaveta seguinte a m[0][3]?", "Row by row, where is the drawer after m[0][3]?"),
             P("Exemplo resolvido: linha a linha salta de m[0][3] para m[1][0]; a cobra vai de m[0][3] para m[1][3], logo abaixo.",
               "Worked example: row by row jumps from m[0][3] to m[1][0]; the snake goes from m[0][3] to m[1][3], right below.")],
            P("A rota certa depende do problema: texto → linha a linha; quem não pode saltar → cobra; faixas com i + j constante → diagonal; contornos e camadas → espiral. Percorrer matrizes é pergunta comum em entrevistas técnicas, e as armadilhas são estas: trocar linha por coluna, supor grade quadrada e repetir gavetas na espiral.",
              "The right route depends on the problem: text → row by row; something that can't jump → snake; bands with constant i + j → diagonal; outlines and layers → spiral. Matrix traversal is a common technical interview question, and these are the traps: swapping row and column, assuming a square grid and repeating drawers in the spiral."), quem="mora"),
    ],
    "diario": P("Matriz: m[i][j], linha i e coluna j a partir de 0. Linha a linha, cobra (ímpar volta), diagonal (mesmo i + j) e espiral (quatro limites que encolhem): todas O(L × C), cada gaveta uma vez. Na espiral, teste com 1 linha e com 1 coluna.",
                "Matrix: m[i][j], row i and column j from 0. Row by row, snake (odd rows come back), diagonal (same i + j) and spiral (four shrinking limits): all O(R × C), each drawer once. For the spiral, test with 1 row and with 1 column."),
}
