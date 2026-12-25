from .base import *

BASE = """
função alt(no):
  se no = nada: devolva 0
  devolva no.alt

função atualize(no):
  no.alt ← 1 + máximo(alt(no.esq), alt(no.dir))
"""
GIROS = BASE + """
função gire_direita(no):
  novo ← no.esq
  no.esq ← novo.dir
  novo.dir ← no
  atualize(no); atualize(novo)
  devolva novo

função gire_esquerda(no):
  novo ← no.dir
  no.dir ← novo.esq
  novo.esq ← no
  atualize(no); atualize(novo)
  devolva novo
"""
EQUIL = GIROS + """
função equilibre(no):
  atualize(no)
  se alt(no.esq) > alt(no.dir) + 1:
    se alt(no.esq.dir) > alt(no.esq.esq): no.esq ← gire_esquerda(no.esq)
    devolva gire_direita(no)
  se alt(no.dir) > alt(no.esq) + 1:
    se alt(no.dir.esq) > alt(no.dir.dir): no.dir ← gire_direita(no.dir)
    devolva gire_esquerda(no)
  devolva no
"""
MOTOR = """
função em_ordem(no, saida):
  se no ≠ nada:
    em_ordem(no.esq, saida); acrescente(saida, no.chave); em_ordem(no.dir, saida)
  devolva saida

função prova_insira(v):
  r ← nada
  para cada x em v: r ← insira_chave(r, x)
  devolva [em_ordem(r, []), alt(r)]
"""

M = missao(
    "a06", "09", "mobile", 65,
    ("A árvore que se equilibra", "The tree that balances itself"),
    ("Fazer uma árvore de busca que continua baixa mesmo quando as chaves chegam em ordem, com duas rotações e quatro casos.", "Make a search tree that stays short even when keys arrive in order, with two rotations and four cases."),
    [("O índice do arquivo usa uma árvore binária de busca. Nos testes, com chaves embaralhadas, ela tinha 20 níveis. Em produção as chaves são **datas**, que chegam em ordem. Cada nova chave foi para a direita da anterior, e a árvore virou uma fila de 200 mil nós.", "The archive's index uses a binary search tree. In testing, with shuffled keys, it had 20 levels. In production the keys are **dates**, which arrive in order. Each new key went to the right of the previous one, and the tree became a line of 200 thousand nodes."),
     ("A árvore AVL, de 1962, resolve isso com uma promessa simples: em todo nó, a altura dos dois lados difere em **no máximo 1**.", "The AVL tree, from 1962, solves this with a simple promise: at every node, the heights of the two sides differ by **at most 1**.")],
    [sub("Nós como registros", "Nodes as records"),
     tx("Um nó é um registro com campos: `{chave: 5, esq: nada, dir: nada, alt: 1}`. Para ler, use ponto: `no.esq`. A árvore vazia é `nada`, e a altura dela é 0. Uma folha tem altura 1.", "A node is a record with fields: `{key: 5, left: none, right: none, height: 1}`. To read one, use a dot: `node.left`. The empty tree is `none`, and its height is 0. A leaf has height 1."),
     exemplo("""
função procure(no, x):
  passos ← 0
  enquanto no ≠ nada:
    passos ← passos + 1
    se no.chave = x: devolva passos
    se x < no.chave: no ← no.esq
    senão: no ← no.dir
  devolva 0
""", "procure({chave: 5, esq: {chave: 2, esq: nada, dir: nada}, dir: {chave: 8, esq: {chave: 7, esq: nada, dir: nada}, dir: nada}}, 7)", "Buscar custa a **altura** da árvore. Com um milhão de chaves, a altura vai de 20, quando ela está cheia, a um milhão, quando virou fila.", "Searching costs the **height** of the tree. With a million keys, the height ranges from 20, when it is full, to a million, when it has become a line.", desenho={"tipo": "arvore", "de": "no"}),
     sub("O giro que muda a altura e não muda a ordem", "The turn that changes the height and keeps the order"),
     tx("No giro para a direita, o filho da esquerda vira a nova raiz, e a raiz antiga desce para a direita dele. Um pedaço troca de pai: o que estava **entre** os dois. Antes ele estava à direita do filho; depois fica à esquerda da raiz antiga. A leitura em ordem é a mesma nas duas figuras.", "In a right rotation, the left child becomes the new root, and the old root moves down to its right. One piece changes parent: the one that was **between** the two. Before, it was to the right of the child; after, it is to the left of the old root. Reading in order gives the same result in both pictures."),
     tab([("Antes", "Before"), ("Depois", "After")], [["`y(x(A, B), C)`", "`x(A, y(B, C))`"], [("em ordem: A x B y C", "in order: A x B y C"), ("em ordem: A x B y C", "in order: A x B y C")]], ("O giro para a direita, com três pedaços A, B e C", "The right rotation, with three pieces A, B and C")),
     nota("O caso do joelho: se o lado pesado está “para dentro” (filho esquerdo com o lado **direito** mais alto), um giro só troca o peso de lado. Gire primeiro o filho e depois a raiz.", "The bent-knee case: if the heavy side is “inward” (a left child whose **right** side is taller), a single rotation just moves the weight across. Rotate the child first and then the root.")],
    [programa(
        ("Quem está torto?", "Who is lopsided?"),
        ("`equilibrada(no)` devolve verdadeiro se, em **todos** os nós, a altura dos dois lados difere em no máximo 1. Aqui os nós têm só `chave`, `esq` e `dir`: a altura é por sua conta. A árvore vazia é equilibrada.", "`balanced(node)` returns true if, at **every** node, the heights of the two sides differ by at most 1. Here the nodes only have `key`, `left` and `right`: the height is up to you. The empty tree is balanced."),
        """
função altura(no):
  se no = nada: devolva 0
  devolva 1 + máximo(altura(no.esq), altura(no.dir))

função equilibrada(no):
  devolva verdadeiro
""", """
função altura(no):
  se no = nada: devolva 0
  devolva 1 + máximo(altura(no.esq), altura(no.dir))

função equilibrada(no):
  se no = nada: devolva verdadeiro
  se abs(altura(no.esq) - altura(no.dir)) > 1: devolva falso
  devolva equilibrada(no.esq) e equilibrada(no.dir)
""", "equilibrada",
        [caso("uma fila de três", "a line of three", "{chave: 1, esq: nada, dir: {chave: 2, esq: nada, dir: {chave: 3, esq: nada, dir: nada}}}"), caso("diferença de 1", "a difference of 1", "{chave: 2, esq: {chave: 1, esq: nada, dir: nada}, dir: nada}"),
         caso("a raiz está boa, o neto não", "the root is fine, a grandchild isn't", "{chave: 5, esq: {chave: 3, esq: {chave: 2, esq: {chave: 1, esq: nada, dir: nada}, dir: nada}, dir: nada}, dir: {chave: 8, esq: {chave: 7, esq: nada, dir: nada}, dir: {chave: 9, esq: nada, dir: nada}}}"), caso("vazia", "empty", "nada")],
        [("Comece pelo nó atual: compare `altura(no.esq)` com `altura(no.dir)`.", "Start with the current node: compare `height_of(node.left)` with `height_of(node.right)`."),
         ("A promessa vale para **todos** os nós, então a pergunta precisa descer para os dois filhos.", "The promise covers **every** node, so the question has to go down to both children."),
         ("Se a diferença (com `abs`) passa de 1, devolva falso. Senão, `equilibrada(no.esq) e equilibrada(no.dir)`.", "If the difference (with `abs`) exceeds 1, return false. Otherwise, `balanced(node.left) and balanced(node.right)`.")],
        ("Esta versão recalcula alturas a cada nível. É por isso que a árvore AVL **guarda** a altura em cada nó: no resto da missão, saber a altura custa um passo.", "This version recomputes heights at every level. That is why an AVL tree **stores** the height in each node: in the rest of the mission, knowing the height takes one step."),
        erradas=[errada("""
função altura(no):
  se no = nada: devolva 0
  devolva 1 + máximo(altura(no.esq), altura(no.dir))

função equilibrada(no):
  se no = nada: devolva verdadeiro
  devolva abs(altura(no.esq) - altura(no.dir)) ≤ 1
""", "Você só conferiu a raiz. Os dois lados podem ter a mesma altura e, mesmo assim, esconder um galho torto.", "You only checked the root. Both sides can have the same height and still hide a lopsided branch."),
                 errada("""
função altura(no):
  se no = nada: devolva 0
  devolva 1 + máximo(altura(no.esq), altura(no.dir))

função equilibrada(no):
  se no = nada: devolva verdadeiro
  se altura(no.esq) - altura(no.dir) > 1: devolva falso
  devolva equilibrada(no.esq) e equilibrada(no.dir)
""", "Sem `abs`, só o lado esquerdo é vigiado. Uma fila para a direita dá diferença negativa e passa.", "Without `abs`, only the left side is watched. A line to the right gives a negative difference and slips through.")],
        outras=["""
função medida(no):
  se no = nada: devolva 0
  a ← medida(no.esq); b ← medida(no.dir)
  se a < 0 ou b < 0 ou abs(a - b) > 1: devolva -1
  devolva 1 + máximo(a, b)

função equilibrada(no):
  devolva medida(no) ≥ 0
"""],
        campos=["chave", "esq", "dir", "alt"], sorteio={"g": "arvore_solta", "n": [0, 9], "vezes": 80}, exemplo="equilibrada({chave: 1, esq: nada, dir: {chave: 2, esq: nada, dir: {chave: 3, esq: nada, dir: nada}}})", desenho={"tipo": "arvore", "de": "no"}),

     programa(
        ("O giro para a direita", "The right rotation"),
        ("Escreva `gire_direita(no)`: o filho da esquerda sobe, a raiz antiga desce para a direita dele, e a função devolve a **nova raiz**. Não perca nenhum pedaço e deixe o campo `alt` dos dois nós certo. `atualize(no)` recalcula o `alt` a partir dos filhos.", "Write `rotate_right(node)`: the left child goes up, the old root moves down to its right, and the function returns the **new root**. Don't lose any piece, and leave the `height` field of both nodes right. `update(node)` recomputes `height` from the children."),
        BASE + """
função gire_direita(no):
  novo ← no.esq
  devolva novo
""", BASE + """
função gire_direita(no):
  novo ← no.esq
  no.esq ← novo.dir
  novo.dir ← no
  atualize(no); atualize(novo)
  devolva novo
""", "gire_direita",
        [caso("fila de três", "a line of three", "{chave: 3, alt: 3, esq: {chave: 2, alt: 2, esq: {chave: 1, alt: 1, esq: nada, dir: nada}, dir: nada}, dir: nada}"),
         caso("com pedaço no meio", "with a piece in the middle", "{chave: 5, alt: 3, esq: {chave: 2, alt: 2, esq: {chave: 1, alt: 1, esq: nada, dir: nada}, dir: {chave: 4, alt: 1, esq: nada, dir: nada}}, dir: {chave: 6, alt: 1, esq: nada, dir: nada}}"),
         caso("só dois nós", "just two nodes", "{chave: 2, alt: 2, esq: {chave: 1, alt: 1, esq: nada, dir: nada}, dir: nada}")],
        [("Desenhe os três nós e diga quem muda de pai. São só duas ligações novas.", "Draw the three nodes and say who changes parent. There are only two new links."),
         ("O pedaço do meio é `novo.dir`. Ele precisa ir para `no.esq` **antes** de `novo.dir` receber a raiz antiga.", "The middle piece is `new_one.right`. It has to go to `node.left` **before** `new_one.right` receives the old root."),
         ("Depois das ligações, atualize as alturas de baixo para cima: primeiro `no`, depois `novo`.", "After the links, update the heights from the bottom up: first `node`, then `new_one`.")],
        ("O giro mexe em duas ligações, seja a árvore de 3 ou de 3 milhões de nós. A ordem das alturas importa: `novo` agora depende de `no`, então `no` vem primeiro.", "The rotation changes two links, whether the tree has 3 nodes or 3 million. The order of the heights matters: `new_one` now depends on `node`, so `node` comes first."),
        erradas=[errada(BASE + """
função gire_direita(no):
  novo ← no.esq
  novo.dir ← no
  no.esq ← nada
  atualize(no); atualize(novo)
  devolva novo
""", "O pedaço do meio sumiu. O que estava à direita do novo topo precisa virar o lado esquerdo da raiz antiga.", "The middle piece is gone. What was to the right of the new top must become the left side of the old root."),
                 errada(BASE + """
função gire_direita(no):
  novo ← no.esq
  no.esq ← novo.dir
  novo.dir ← no
  atualize(novo); atualize(no)
  devolva novo
""", "As ligações estão certas, mas as alturas foram atualizadas na ordem errada: o topo usou a altura **velha** do nó que desceu.", "The links are right, but the heights were updated in the wrong order: the top used the **old** height of the node that moved down."),
                 errada(BASE + """
função gire_direita(no):
  novo ← no.esq
  no.esq ← novo.dir
  novo.dir ← no
  devolva novo
""", "As ligações estão certas. Faltou atualizar o campo da altura dos dois nós que mudaram de lugar.", "The links are right. The height field of the two nodes that changed places was not updated.")],
        campos=["chave", "esq", "dir", "alt"], sorteio={"g": "avl_girar", "n": [2, 4], "vezes": 40}, exemplo="gire_direita({chave: 5, alt: 3, esq: {chave: 2, alt: 2, esq: {chave: 1, alt: 1, esq: nada, dir: nada}, dir: {chave: 4, alt: 1, esq: nada, dir: nada}}, dir: {chave: 6, alt: 1, esq: nada, dir: nada}})", desenho={"tipo": "arvore", "de": "no"}),

     programa(
        ("Os quatro casos", "The four cases"),
        ("Depois de uma mudança, um nó pode ficar com um lado **2** mais alto que o outro; os filhos dele já estão equilibrados. Escreva `equilibre(no)`: atualiza a altura, faz os giros necessários e devolve a raiz (nova ou a mesma). Os dois giros estão prontos.", "After a change, a node may end up with one side **2** taller than the other; its children are already balanced. Write `rebalance(node)`: it updates the height, does the rotations needed and returns the root (new or unchanged). Both rotations are ready."),
        GIROS + """
função equilibre(no):
  atualize(no)
  se alt(no.esq) > alt(no.dir) + 1:
    devolva gire_direita(no)
  devolva no
""", EQUIL, "equilibre",
        [caso("esquerda por fora", "left, outer", "{chave: 3, alt: 3, esq: {chave: 2, alt: 2, esq: {chave: 1, alt: 1, esq: nada, dir: nada}, dir: nada}, dir: nada}"),
         caso("esquerda por dentro (joelho)", "left, inner (bent knee)", "{chave: 3, alt: 3, esq: {chave: 1, alt: 2, esq: nada, dir: {chave: 2, alt: 1, esq: nada, dir: nada}}, dir: nada}"),
         caso("direita por fora", "right, outer", "{chave: 1, alt: 3, esq: nada, dir: {chave: 2, alt: 2, esq: nada, dir: {chave: 3, alt: 1, esq: nada, dir: nada}}}"),
         caso("direita por dentro (joelho)", "right, inner (bent knee)", "{chave: 1, alt: 3, esq: nada, dir: {chave: 3, alt: 2, esq: {chave: 2, alt: 1, esq: nada, dir: nada}, dir: nada}}"),
         caso("já equilibrado", "already balanced", "{chave: 2, alt: 2, esq: {chave: 1, alt: 1, esq: nada, dir: nada}, dir: nada}")],
        [("Falta o lado direito: é o espelho do que está escrito, com `gire_esquerda`.", "The right side is missing: it mirrors what is written, with `rotate_left`."),
         ("No joelho, o filho esquerdo é mais alto do lado **direito**. Endireite o filho antes: `no.esq ← gire_esquerda(no.esq)`.", "In the bent knee, the left child is taller on its **right** side. Straighten the child first: `node.left ← rotate_left(node.left)`."),
         ("A pergunta do joelho é `se alt(no.esq.dir) > alt(no.esq.esq)`. Com empate, um giro só basta.", "The bent-knee question is `if height(node.left.right) > height(node.left.left)`. On a tie, a single rotation is enough.")],
        ("São quatro casos, mas duas ideias: endireitar o joelho, se houver, e girar para o lado leve. Cada inserção pede no máximo um conserto desses, e ele custa um número fixo de passos.", "There are four cases but two ideas: straighten the knee, if there is one, and rotate towards the light side. Each insertion needs at most one such repair, and it takes a fixed number of steps."),
        erradas=[errada(GIROS + """
função equilibre(no):
  atualize(no)
  se alt(no.esq) > alt(no.dir) + 1: devolva gire_direita(no)
  se alt(no.dir) > alt(no.esq) + 1: devolva gire_esquerda(no)
  devolva no
""", "Nos casos por fora está certo. No joelho, um giro só passa o peso para o outro lado, e a árvore continua torta.", "The outer cases are right. In the bent knee, a single rotation just moves the weight across, and the tree stays lopsided."),
                 errada(GIROS + """
função equilibre(no):
  atualize(no)
  se alt(no.esq) > alt(no.dir) + 1:
    se alt(no.esq.dir) > alt(no.esq.esq): no.esq ← gire_esquerda(no.esq)
    devolva gire_direita(no)
  devolva no
""", "Falta o lado direito inteiro. É o espelho do esquerdo, e é justamente o caso das chaves que chegam em ordem.", "The whole right side is missing. It mirrors the left, and it is exactly the case of keys arriving in order.")],
        campos=["chave", "esq", "dir", "alt"], confere="avl", sorteio={"g": "avl_torta", "n": [0, 3], "vezes": 80}, exemplo="equilibre({chave: 3, alt: 3, esq: {chave: 1, alt: 2, esq: nada, dir: {chave: 2, alt: 1, esq: nada, dir: nada}}, dir: nada})", desenho={"tipo": "arvore", "de": "no"}),

     programa(
        ("Inserir sem deixar entortar", "Insert without going lopsided"),
        ("Escreva `insira_chave(no, x)`: põe `x` na árvore e devolve a raiz. Se `x` já existe, nada muda. A cada volta da recursão, passe o nó por `equilibre`. As provas inserem milhares de chaves **em ordem** e medem a altura no fim.", "Write `insert_key(node, x)`: it puts `x` in the tree and returns the root. If `x` is already there, nothing changes. On the way back up the recursion, pass each node through `rebalance`. The tests insert thousands of keys **in order** and measure the height at the end."),
        EQUIL + """
função insira_chave(no, x):
  devolva no
""", EQUIL + """
função insira_chave(no, x):
  se no = nada: devolva {chave: x, esq: nada, dir: nada, alt: 1}
  se x < no.chave: no.esq ← insira_chave(no.esq, x)
  senão se x > no.chave: no.dir ← insira_chave(no.dir, x)
  senão: devolva no
  devolva equilibre(no)
""", "insira_chave",
        [caso("em ordem crescente", "in increasing order", "[1, 2, 3, 4, 5, 6, 7]"), caso("em ordem decrescente", "in decreasing order", "[7, 6, 5, 4, 3]"), caso("ziguezague", "zigzag", "[5, 1, 4, 2, 3]"), caso("com repetidas", "with repeats", "[3, 3, 1, 3, 1]"), caso("nenhuma", "none", "[]")],
        [("Árvore vazia: devolva um nó novo, com altura 1. Senão, decida o lado e insira **naquele filho**.", "Empty tree: return a new node, with height 1. Otherwise, choose the side and insert into **that child**."),
         ("A raiz daquele lado pode mudar. Guarde o que voltou: `no.esq ← insira_chave(no.esq, x)`.", "That side's root may change. Store what came back: `node.left ← insert_key(node.left, x)`."),
         ("Termine com `devolva equilibre(no)`. É a volta da recursão que conserta o caminho, de baixo para cima.", "Finish with `return rebalance(node)`. The way back up the recursion repairs the path, from the bottom up.")],
        ("Com 1.023 chaves em ordem, a árvore comum teria 1.023 níveis; a sua tem 10. A altura de uma AVL não passa de cerca de 1,44 × log₂ n, no pior caso possível.", "With 1,023 keys in order, a plain tree would have 1,023 levels; yours has 10. An AVL tree's height never exceeds about 1.44 × log₂ n, in the worst possible case."),
        erradas=[errada(EQUIL + """
função insira_chave(no, x):
  se no = nada: devolva {chave: x, esq: nada, dir: nada, alt: 1}
  se x < no.chave: no.esq ← insira_chave(no.esq, x)
  senão se x > no.chave: no.dir ← insira_chave(no.dir, x)
  atualize(no)
  devolva no
""", "As chaves estão todas lá, mas a árvore cresceu para um lado só. Faltou equilibrar cada nó na volta.", "All the keys are there, but the tree grew to one side only. Each node still has to be rebalanced on the way back."),
                 errada(EQUIL + """
função insira_chave(no, x):
  se no = nada: devolva {chave: x, esq: nada, dir: nada, alt: 1}
  se x < no.chave: no.esq ← insira_chave(no.esq, x)
  senão: no.dir ← insira_chave(no.dir, x)
  devolva equilibre(no)
""", "Chave repetida não entra de novo. Quando `x = no.chave`, devolva o nó como está.", "A repeated key doesn't go in again. When `x = node.key`, return the node as it is."),
                 errada(EQUIL + """
função insira_chave(no, x):
  se no = nada: devolva {chave: x, esq: nada, dir: nada, alt: 1}
  se x < no.chave: insira_chave(no.esq, x)
  senão se x > no.chave: insira_chave(no.dir, x)
  devolva equilibre(no)
""", "A chamada recursiva devolve a nova raiz daquele lado, e você jogou o valor fora. Sem ligar o que voltou, a chave nova se perde.", "The recursive call returns that side's new root, and you threw the value away. Unless you link what came back, the new key is lost.")],
        motor=MOTOR, prova="prova_insira", confere="ordem_altura", sorteio={"g": "chaves", "n": [0, 12], "vezes": 40}, grande={"g": "em_fila", "ns": [127, 511, 2047], "lim": ["nlog", 130], "onde": P("para inserir `n` chaves", "to insert `n` keys")},
        exemplo="insira_chave({chave: 1, alt: 2, esq: nada, dir: {chave: 2, alt: 1, esq: nada, dir: nada}}, 3)", desenho={"tipo": "arvore", "de": "no"}),

     programa(
        ("Tudo entre duas datas", "Everything between two dates"),
        ("É para isto que os bancos de dados usam árvores e não tabelas hash. Escreva `entre(no, a, b)`: a lista, **em ordem**, das chaves de `a` até `b`, incluindo as duas pontas. Visite só o necessário: numa árvore com milhares de chaves e meia dúzia no intervalo, ler tudo não passa.", "This is why databases use trees rather than hash tables. Write `between(node, a, b)`: the list, **in order**, of the keys from `a` to `b`, both ends included. Visit only what you need: in a tree with thousands of keys and half a dozen in the range, reading everything won't pass."),
        """
função entre(no, a, b):
  devolva []
""", """
função colha(no, a, b, saida):
  se no = nada: devolva nada
  se a < no.chave: colha(no.esq, a, b, saida)
  se a ≤ no.chave e no.chave ≤ b: acrescente(saida, no.chave)
  se no.chave < b: colha(no.dir, a, b, saida)

função entre(no, a, b):
  saida ← []
  colha(no, a, b, saida)
  devolva saida
""", "entre",
        [caso("um pedaço do meio", "a middle piece", "{chave: 5, esq: {chave: 2, esq: {chave: 1, esq: nada, dir: nada}, dir: {chave: 3, esq: nada, dir: nada}}, dir: {chave: 8, esq: {chave: 7, esq: nada, dir: nada}, dir: nada}}, 2, 7"), caso("ninguém", "nobody", "{chave: 5, esq: nada, dir: nada}, 6, 9"), caso("árvore vazia", "empty tree", "nada, 1, 2"), caso("as pontas contam", "the ends count", "{chave: 2, esq: {chave: 1, esq: nada, dir: nada}, dir: {chave: 3, esq: nada, dir: nada}}, 1, 3")],
        [("A leitura em ordem é: lado esquerdo, a própria chave, lado direito. Comece por ela.", "Reading in order goes: left side, the key itself, right side. Start from that."),
         ("Se `no.chave` já é menor ou igual a `a`, vale a pena descer à esquerda? O que há lá é menor ainda.", "If `node.key` is already less than or equal to `a`, is it worth going left? Everything there is even smaller."),
         ("Use uma função auxiliar que recebe a lista `saida` e acrescenta nela. Desça à esquerda só se `a < no.chave`, e à direita só se `no.chave < b`.", "Use a helper function that takes the list `out` and appends to it. Go left only if `a < node.key`, and right only if `node.key < b`.")],
        ("Na árvore equilibrada, o custo é O(log n + r), com `r` chaves no resultado: duas descidas até as pontas do intervalo e uma visita a cada chave que entra. Uma tabela hash teria de testar data por data.", "On a balanced tree the cost is O(log n + r), with `r` keys in the result: two descents to the ends of the range and one visit to each key that goes in. A hash table would have to test date by date."),
        erradas=[errada("""
função colha(no, a, b, saida):
  se no = nada: devolva nada
  colha(no.esq, a, b, saida)
  se a ≤ no.chave e no.chave ≤ b: acrescente(saida, no.chave)
  colha(no.dir, a, b, saida)

função entre(no, a, b):
  saida ← []
  colha(no, a, b, saida)
  devolva saida
""", "Certo, mas você visitou a árvore inteira. A chave do nó já diz se vale a pena descer para cada lado.", "Right, but you visited the whole tree. The node's key already tells you whether each side is worth visiting.", lenta=True),
                 errada("""
função colha(no, a, b, saida):
  se no = nada: devolva nada
  se a ≤ no.chave e no.chave ≤ b:
    colha(no.esq, a, b, saida)
    acrescente(saida, no.chave)
    colha(no.dir, a, b, saida)

função entre(no, a, b):
  saida ← []
  colha(no, a, b, saida)
  devolva saida
""", "Quando a raiz está fora do intervalo você para, mas um dos lados ainda pode ter chaves boas. Decida lado a lado.", "When the root is outside the range you stop, but one of the sides may still hold good keys. Decide side by side.")],
        campos=["chave", "esq", "dir", "alt"], sorteio={"g": "arvore_entre", "n": [0, 10], "vezes": 60}, grande={"g": "arvore_entre_grande", "ns": [255, 1023, 4095], "lim": ["log", 45], "nome": P("O(log n + r)", "O(log n + r)"), "onde": P("`r` é o número de chaves no resultado", "`r` is the number of keys in the result")},
        exemplo="entre({chave: 5, esq: {chave: 2, esq: {chave: 1, esq: nada, dir: nada}, dir: {chave: 3, esq: nada, dir: nada}}, dir: {chave: 8, esq: {chave: 7, esq: nada, dir: nada}, dir: nada}}, 2, 7)", sozinho=True, desenho={"tipo": "arvore", "de": "no"})],
    ("Para buscas exatas, sem intervalo nem ordem, a tabela hash é mais rápida e mais simples. E em disco os bancos usam árvores B, que guardam centenas de chaves por nó para fazer poucas leituras. A ideia de se reequilibrar é a mesma.", "For exact lookups, with no range or order, a hash table is faster and simpler. And on disk databases use B-trees, which hold hundreds of keys per node so as to do few reads. The idea of rebalancing is the same."),
    ("Você raramente escreve uma dessas no trabalho: usa a `TreeMap` do Java, o `std::map` do C++ ou o índice do banco (a `TreeMap` é uma árvore rubro-negra, parente da AVL, e o `std::map` costuma ser também). O que se cobra é saber **quando** a ordem vale o custo.", "You will rarely write one of these at work: you use Java's `TreeMap`, C++'s `std::map` or the database index (`TreeMap` is a red-black tree, a cousin of the AVL, and `std::map` usually is too). What is expected is knowing **when** order is worth its cost."),
    {"no": "node", "chave": "key", "esq": "left", "dir": "right", "alt": "height", "procure": "find", "passos": "steps", "altura": "height_of", "equilibrada": "balanced", "medida": "measure", "atualize": "update", "gire_direita": "rotate_right", "gire_esquerda": "rotate_left", "equilibre": "rebalance", "insira_chave": "insert_key", "em_ordem": "in_order", "prova_insira": "test_insert", "entre": "between", "colha": "collect"},
    quem="lia", pontes=[("Lição do Mundo 09: árvore binária de busca", "World 09 lesson: binary search tree", "#/licao/arvore-binaria-de-busca"), ("Mole.sql: índices", "Mole.sql: indexes", "/mole-sql/")],
)
