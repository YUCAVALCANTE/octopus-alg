"""Octopus.alg · mundos 09 a 12: árvores, grafos, estratégias e prova.

Lido por gerar_conteudo.py. As ordens de percurso (pré, em, pós, por nível, BFS, DFS, Dijkstra) e a meta da
mochila são calculadas aqui, rodando os algoritmos, para o conteúdo nunca discordar do próprio algoritmo.
"""
import heapq
from itertools import combinations

from licao_base import P, op, cartao, esc, num, banc, prev, erro, linhas, passo


# ---------- algoritmos de verdade, usados para gerar as metas ----------
def pre(t, r):
    return [] if r is None else [r] + pre(t, t.get(r, (None, None))[0]) + pre(t, t.get(r, (None, None))[1])


def em(t, r):
    return [] if r is None else em(t, t.get(r, (None, None))[0]) + [r] + em(t, t.get(r, (None, None))[1])


def pos(t, r):
    return [] if r is None else pos(t, t.get(r, (None, None))[0]) + pos(t, t.get(r, (None, None))[1]) + [r]


def nivel(t, r):
    out, fila = [], [r]
    while fila:
        x = fila.pop(0)
        out.append(x)
        fila += [f for f in t.get(x, (None, None)) if f is not None]
    return out


def altura(t, r):
    if r is None:
        return -1
    e, d = t.get(r, (None, None))
    return 1 + max(altura(t, e), altura(t, d))


def inserir_abb(chaves):
    t, raiz = {}, None
    for c in chaves:
        if raiz is None:
            raiz = c
            t[c] = [None, None]
            continue
        x = raiz
        while True:
            lado = 0 if c < x else 1
            if t[x][lado] is None:
                t[x][lado] = c
                t[c] = [None, None]
                break
            x = t[x][lado]
    return {k: tuple(v) for k, v in t.items()}, raiz


def caminho_abb(t, raiz, alvo):
    out, x = [], raiz
    while x is not None:
        out.append(x)
        if x == alvo:
            return out
        x = t[x][0 if alvo < x else 1]
    return out


def adj(arestas, dirigido=False):
    g = {}
    for a, b, *_ in arestas:
        g.setdefault(a, []).append(b)
        g.setdefault(b, [])
        if not dirigido:
            g[b].append(a)
    return {k: sorted(v) for k, v in g.items()}


def bfs(g, s):
    vis, fila, out = {s}, [s], []
    while fila:
        x = fila.pop(0)
        out.append(x)
        for y in g[x]:
            if y not in vis:
                vis.add(y)
                fila.append(y)
    return out


def dfs(g, s, vis=None):
    vis = vis if vis is not None else set()
    vis.add(s)
    out = [s]
    for y in g[s]:
        if y not in vis:
            out += dfs(g, y, vis)
    return out


def dist_bfs(g, s):
    d, fila = {s: 0}, [s]
    while fila:
        x = fila.pop(0)
        for y in g[x]:
            if y not in d:
                d[y] = d[x] + 1
                fila.append(y)
    return d


def dijkstra(arestas, s):
    g = {}
    for a, b, w in arestas:
        g.setdefault(a, []).append((b, w))
        g.setdefault(b, []).append((a, w))
    dist, fila, ordem = {s: 0}, [(0, s)], []
    feitos = set()
    while fila:
        d, x = heapq.heappop(fila)
        if x in feitos:
            continue
        feitos.add(x)
        ordem.append(x)
        for y, w in g[x]:
            if d + w < dist.get(y, 10**9):
                dist[y] = d + w
                heapq.heappush(fila, (d + w, y))
    return ordem, dist


def topologica(g):
    """Kahn com desempate alfabético."""
    grau = {k: 0 for k in g}
    for k in g:
        for y in g[k]:
            grau[y] += 1
    prontos, out = sorted(k for k in g if grau[k] == 0), []
    while prontos:
        x = prontos.pop(0)
        out.append(x)
        for y in g[x]:
            grau[y] -= 1
            if grau[y] == 0:
                prontos.append(y)
                prontos.sort()
    return out


def melhor_mochila(cap, itens):
    melhor = 0
    for r in range(len(itens) + 1):
        for comb in combinations(itens, r):
            if sum(i["peso"] for i in comb) <= cap:
                melhor = max(melhor, sum(i["valor"] for i in comb))
    return melhor


def guloso_razao(cap, itens):
    p = v = 0
    for i in sorted(itens, key=lambda i: -i["valor"] / i["peso"]):
        if p + i["peso"] <= cap:
            p += i["peso"]
            v += i["valor"]
    return v


def troco_guloso(valor, moedas):
    n = 0
    for m in sorted(moedas, reverse=True):
        n += valor // m
        valor %= m
    return n


def troco_otimo(valor, moedas):
    inf = 10**9
    t = [0] + [inf] * valor
    for v in range(1, valor + 1):
        t[v] = min((t[v - m] + 1 for m in moedas if m <= v), default=inf)
    return t[valor]


def escada(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def no(id_, x, y):
    return {"id": str(id_), "x": x, "y": y}


def arestas_arvore(t):
    return [[str(p), str(f)] for p, (e, d) in t.items() for f in (e, d) if f is not None]


# ===================================================================================================
# MUNDO 09 · ÁRVORES (Bosque de corais)
# ===================================================================================================
# Árvore de exemplo: o bosque de corais
T9 = {"A": ("B", "C"), "B": ("D", "E"), "C": (None, "F"), "D": (None, None), "E": (None, None), "F": (None, None)}
NOS9 = [no("A", 50, 14), no("B", 28, 46), no("C", 72, 46), no("D", 14, 82), no("E", 40, 82), no("F", 84, 82)]

l_arvore = {
    "id": "arvores-raiz-folhas-altura", "mundo": "09", "tipo": "licao", "minutos": 5, "quem": "octo",
    "titulo": P("Árvores: raiz, galhos, folhas e altura", "Trees: root, branches, leaves and height"),
    "seo": {"slug": "arvore-estrutura-de-dados", "titulo": P("Árvore em estrutura de dados: raiz, folhas e altura (aula grátis)", "Tree data structure: root, leaves and height (free lesson)"),
            "descricao": P("Entenda as árvores em computação: raiz, pai, filho, folha, subárvore e altura, por que elas organizam hierarquias como pastas e menus e o que é uma árvore binária.",
                           "Understand trees in computing: root, parent, child, leaf, subtree and height, why they organize hierarchies like folders and menus, and what a binary tree is.")},
    "cartoes": [
        cartao(P("No Bosque de corais, cada coral se ramifica em outros menores. Em computação, isso é uma **árvore**: um nó no topo, a **raiz**, e cada nó com seus **filhos**. Nós sem filhos são **folhas**.",
                 "In the Coral grove, each coral branches into smaller ones. In computing, that's a **tree**: one node at the top, the **root**, and each node with its **children**. Nodes without children are **leaves**."), quem="octo",
               titulo=P("O bosque", "The grove"),
               termo=(P("Árvore", "Tree"), P("Estrutura hierárquica com uma raiz; cada nó tem filhos e há um único caminho da raiz até cada nó.", "A hierarchical structure with a root; each node has children and there's a single path from the root to each node."))),
        cartao(P("A **altura** é o número de ligações no caminho mais longo da raiz até uma folha. Numa **árvore binária**, cada nó tem no máximo dois filhos: esquerdo e direito.",
                 "The **height** is the number of links on the longest path from the root to a leaf. In a **binary tree**, each node has at most two children: left and right."),
               titulo=P("Altura e árvore binária", "Height and binary tree"),
               termo=(P("Altura", "Height"), P("Número de ligações no caminho mais longo da raiz até uma folha.", "Number of links on the longest path from the root to a leaf."))),
        cartao(P("Pastas do computador, menus, a árvore genealógica e o próprio HTML de uma página são árvores. E muitas estruturas rápidas (Mundo 09 inteiro) são árvores que se mantêm **baixas**.",
                 "Computer folders, menus, family trees and a web page's own HTML are trees. And many fast structures (this whole world) are trees that stay **short**."), quem="mora",
               titulo=P("Árvores por toda parte", "Trees everywhere")),
    ],
    "exercicios": [
        banc(P("Toque as **folhas** do bosque, da esquerda para a direita.", "Tap the grove's **leaves**, from left to right."),
             {"tipo": "percurso", "altura": 56, "nos": NOS9, "arestas": arestas_arvore(T9), "dirigido": True,
              "ordem": [x for x in em(T9, "A") if T9[x] == (None, None)],
              "fb": {"A": P("A é a raiz: tem filhos.", "A is the root: it has children."), "B": P("B tem filhos (D e E).", "B has children (D and E)."), "C": P("C tem um filho (F).", "C has a child (F).")}},
             [P("Folha = nó sem filhos.", "Leaf = node without children."),
              P("Olhe a fileira de baixo.", "Look at the bottom row."),
              P("Exemplo resolvido: D, E, F.", "Worked example: D, E, F.")],
             P("Raiz no topo, folhas no fim dos galhos: em computação, as árvores crescem para baixo.", "Root at the top, leaves at the branch ends: in computing, trees grow downwards.")),
        num(P(f"Qual é a altura dessa árvore?", "What is this tree's height?"), altura(T9, "A"),
            [P("Conte ligações, não nós.", "Count links, not nodes."),
             P("Caminho mais longo: A → B → D.", "Longest path: A → B → D."),
             P(f"Exemplo resolvido: A–B, B–D: **{altura(T9, 'A')}** ligações.", f"Worked example: A–B, B–D: **{altura(T9, 'A')}** links.")],
            P("Altura mede quantos passos, no máximo, da raiz até o fundo.", "Height measures the most steps from the root to the bottom."),
            erros=[erro(3, "3 são os nós do caminho; a altura conta ligações.", "3 is the nodes on the path; height counts links.")]),
        num(P("Uma árvore binária **cheia** de altura 3 (todos os níveis completos) tem quantos nós?", "A **full** binary tree of height 3 (every level complete) has how many nodes?"), 15,
            [P("Cada nível tem o dobro do anterior: 1, 2, 4, …", "Each level has double the previous one: 1, 2, 4, …"),
             P("Altura 3 = 4 níveis.", "Height 3 = 4 levels."),
             P("Exemplo resolvido: 1 + 2 + 4 + 8 = **15**.", "Worked example: 1 + 2 + 4 + 8 = **15**.")],
            P("Com altura h cabem até 2^(h+1) − 1 nós. Ao contrário: n nós cabem numa altura de uns log₂ n. É daí que vem a velocidade das árvores.", "Height h holds up to 2^(h+1) − 1 nodes. Conversely: n nodes fit in a height of about log₂ n. That's where trees get their speed."),
            erros=[erro(8, "8 é só o último nível.", "8 is just the last level."), erro(7, "Esse é o total com altura 2.", "That's the total for height 2.")]),
    ],
    "diario": P("Árvore: raiz, filhos, folhas. Altura = ligações do caminho mais longo. Binária cheia de altura h: 2^(h+1) − 1 nós; n nós cabem em altura ≈ log₂ n.", "Tree: root, children, leaves. Height = links on the longest path. Full binary tree of height h: 2^(h+1) − 1 nodes; n nodes fit in height ≈ log₂ n."),
}

l_percursos = {
    "id": "percursos-em-arvore", "mundo": "09", "tipo": "licao", "minutos": 7, "quem": "lia",
    "titulo": P("Quatro jeitos de percorrer", "Four ways to walk a tree"),
    "seo": {"slug": "percurso-em-arvore-pre-ordem-em-ordem-pos-ordem", "titulo": P("Percursos em árvore: pré-ordem, em ordem, pós-ordem e por nível", "Tree traversals: pre-order, in-order, post-order and level order"),
            "descricao": P("Aprenda os quatro percursos de uma árvore binária (pré-ordem, em ordem, pós-ordem e por nível), quando usar cada um e pratique tocando os nós na ordem certa.",
                           "Learn the four traversals of a binary tree (pre-order, in-order, post-order and level order), when to use each one, and practise by tapping the nodes in the right order.")},
    "cartoes": [
        cartao(P("Para visitar todos os corais, há três percursos recursivos. A diferença é **quando** você anota o nó: **pré-ordem** (nó, esquerda, direita), **em ordem** (esquerda, nó, direita) e **pós-ordem** (esquerda, direita, nó).",
                 "To visit every coral, there are three recursive walks. The difference is **when** you write the node down: **pre-order** (node, left, right), **in-order** (left, node, right) and **post-order** (left, right, node)."), quem="lia",
               titulo=P("Pré, em e pós", "Pre, in and post"),
               termo=(P("Percurso", "Traversal"), P("Um jeito de visitar todos os nós de uma árvore uma vez cada, numa ordem definida.", "A way of visiting every node of a tree once each, in a set order."))),
        cartao(P("O quarto é **por nível**: a raiz, depois todos os filhos dela, depois os netos… da esquerda para a direita. Ele usa uma **fila** (Mundo 05), não recursão.",
                 "The fourth is **level order**: the root, then all its children, then the grandchildren… left to right. It uses a **queue** (World 05), not recursion."),
               titulo=P("Por nível", "Level order")),
        cartao(P("Usos: pré-ordem copia uma árvore; pós-ordem apaga (filhos antes do pai) ou soma tamanhos de pastas; em ordem, numa árvore de busca, lista tudo **em ordem crescente**.",
                 "Uses: pre-order copies a tree; post-order deletes (children before parent) or adds up folder sizes; in-order, on a search tree, lists everything **in ascending order**."), quem="mora",
               titulo=P("Para que serve cada um", "What each one is for")),
    ],
    "exercicios": [
        banc(P("Toque os corais em **pré-ordem** (nó, esquerda, direita).", "Tap the corals in **pre-order** (node, left, right)."),
             {"tipo": "percurso", "altura": 56, "nos": NOS9, "arestas": arestas_arvore(T9), "dirigido": True, "ordem": pre(T9, "A")},
             [P("Comece pela raiz.", "Start at the root."),
              P("Depois desça toda a esquerda antes de ir para a direita.", "Then go all the way down the left before going right."),
              P(f"Exemplo resolvido: {' → '.join(pre(T9, 'A'))}.", f"Worked example: {' → '.join(pre(T9, 'A'))}.")],
             P("Pré-ordem: o nó vem antes dos filhos.", "Pre-order: the node comes before its children.")),
        banc(P("Agora em **pós-ordem** (esquerda, direita, nó).", "Now in **post-order** (left, right, node)."),
             {"tipo": "percurso", "altura": 56, "nos": NOS9, "arestas": arestas_arvore(T9), "dirigido": True, "ordem": pos(T9, "A"),
              "fb": {"A": P("Na pós-ordem, a raiz é a última.", "In post-order, the root is last.")}},
             [P("Um nó só é anotado depois de todos os filhos.", "A node is only written down after all its children."),
              P("Quem não tem filhos pode sair primeiro.", "Those without children can go first."),
              P(f"Exemplo resolvido: {' → '.join(pos(T9, 'A'))}.", f"Worked example: {' → '.join(pos(T9, 'A'))}.")],
             P("Pós-ordem: filhos antes do pai. É a ordem certa para apagar uma pasta com tudo dentro.", "Post-order: children before parent. It's the right order to delete a folder with everything inside."),
             previsao=prev(P("Na pós-ordem, qual nó é sempre o último?", "In post-order, which node is always last?"),
                           [P("A raiz", "The root"), P("A folha mais à direita", "The rightmost leaf")], 0,
                           P("A raiz espera todos os descendentes.", "The root waits for all its descendants."))),
        banc(P("E **por nível** (camada por camada).", "And **level order** (layer by layer)."),
             {"tipo": "percurso", "altura": 56, "nos": NOS9, "arestas": arestas_arvore(T9), "dirigido": True, "ordem": nivel(T9, "A")},
             [P("Raiz primeiro.", "Root first."),
              P("Depois todos do segundo nível, da esquerda para a direita.", "Then everyone on the second level, left to right."),
              P(f"Exemplo resolvido: {' → '.join(nivel(T9, 'A'))}.", f"Worked example: {' → '.join(nivel(T9, 'A'))}.")],
             P("Por nível usa uma fila: tira um, põe os filhos dele no fim.", "Level order uses a queue: take one out, put its children at the back.")),
    ],
    "diario": P("Pré: nó, esq, dir. Em: esq, nó, dir. Pós: esq, dir, nó. Por nível: fila, camada por camada.", "Pre: node, left, right. In: left, node, right. Post: left, right, node. Level: queue, layer by layer."),
}

ABB_CH = [50, 30, 70, 20, 40, 60, 80, 35]
T_ABB, R_ABB = inserir_abb(ABB_CH)
NOS_ABB = [no(50, 50, 10), no(30, 28, 36), no(70, 72, 36), no(20, 14, 62), no(40, 40, 62), no(60, 62, 62), no(80, 86, 62), no(35, 32, 88)]
T_ABB_S = {str(k): tuple(str(x) if x is not None else None for x in v) for k, v in T_ABB.items()}

l_abb = {
    "id": "arvore-binaria-de-busca", "mundo": "09", "tipo": "licao", "minutos": 7, "quem": "mora",
    "titulo": P("Árvore binária de busca e balanceamento", "Binary search tree and balancing"),
    "seo": {"slug": "arvore-binaria-de-busca", "titulo": P("Árvore binária de busca (BST): busca, inserção e balanceamento", "Binary search tree (BST): search, insertion and balancing"),
            "descricao": P("Entenda a árvore binária de busca: menores à esquerda, maiores à direita, buscar e inserir descendo um caminho, por que ela precisa ficar balanceada e o que acontece quando vira uma linha.",
                           "Understand the binary search tree: smaller on the left, larger on the right, search and insert by walking down one path, why it needs to stay balanced and what happens when it becomes a line.")},
    "cartoes": [
        cartao(P("Numa **árvore binária de busca**, tudo à esquerda de um nó é **menor** e tudo à direita é **maior**. Para procurar, compare com o nó e desça para um lado só, como na busca binária.",
                 "In a **binary search tree**, everything to a node's left is **smaller** and everything to its right is **larger**. To search, compare with the node and go down one side only, like binary search."), quem="mora",
               titulo=P("Menores à esquerda", "Smaller on the left"),
               termo=(P("Árvore binária de busca", "Binary search tree"), P("Árvore binária em que, para cada nó, os da esquerda são menores e os da direita são maiores.", "A binary tree where, for every node, those on the left are smaller and those on the right are larger."))),
        cartao(P("Inserir é procurar até cair num lugar vazio e pendurar o novo ali. Diferente do vetor ordenado, ninguém precisa se deslocar.",
                 "Inserting is searching until you hit an empty spot and hanging the new one there. Unlike a sorted array, nobody has to shift."),
               titulo=P("Inserir", "Inserting")),
        cartao(P("O custo é a **altura**. Árvore baixa: O(log n). Mas inserir já em ordem (10, 20, 30…) faz uma linha: altura n, O(n). Árvores **balanceadas** (AVL, rubro-negra) giram nós para ficar sempre baixas.",
                 "The cost is the **height**. Short tree: O(log n). But inserting already sorted (10, 20, 30…) makes a line: height n, O(n). **Balanced** trees (AVL, red-black) rotate nodes to always stay short."), quem="octo",
               titulo=P("Ficar baixa", "Staying short")),
    ],
    "exercicios": [
        banc(P("Procure o **35** na árvore: toque os nós do caminho que a busca percorre, da raiz até ele.", "Search for **35** in the tree: tap the nodes on the path the search follows, from the root to it."),
             {"tipo": "percurso", "altura": 64, "nos": NOS_ABB, "arestas": arestas_arvore(T_ABB), "dirigido": True, "ordem": [str(x) for x in caminho_abb(T_ABB, R_ABB, 35)],
              "fb": {"70": P("35 < 50: a busca vai para a esquerda.", "35 < 50: the search goes left."), "20": P("35 > 30: vai para a direita do 30.", "35 > 30: go to 30's right."), "60": P("Esse lado foi descartado no 50.", "That side was discarded at 50.")}},
             [P("Na raiz: 35 é menor ou maior que 50?", "At the root: is 35 smaller or larger than 50?"),
              P("Esquerda: 30. 35 > 30: direita.", "Left: 30. 35 > 30: right."),
              P(f"Exemplo resolvido: {' → '.join(str(x) for x in caminho_abb(T_ABB, R_ABB, 35))}.", f"Worked example: {' → '.join(str(x) for x in caminho_abb(T_ABB, R_ABB, 35))}.")],
             P("Cada comparação descarta uma subárvore inteira.", "Each comparison discards an entire subtree.")),
        banc(P("Liste as chaves em **ordem crescente** usando o percurso em ordem.", "List the keys in **ascending order** using the in-order traversal."),
             {"tipo": "percurso", "altura": 64, "nos": NOS_ABB, "arestas": arestas_arvore(T_ABB), "dirigido": True, "ordem": [str(x) for x in em(T_ABB, R_ABB)]},
             [P("Em ordem: esquerda, nó, direita.", "In-order: left, node, right."),
              P("Comece pelo menor, o mais à esquerda.", "Start with the smallest, the leftmost."),
              P(f"Exemplo resolvido: {' → '.join(str(x) for x in em(T_ABB, R_ABB))}.", f"Worked example: {' → '.join(str(x) for x in em(T_ABB, R_ABB))}.")],
             P("Em ordem numa árvore de busca = lista ordenada, de graça.", "In-order on a search tree = a sorted list, for free.")),
        num(P("Inserindo 10, 20, 30, 40, 50, 60, 70 nessa ordem numa árvore de busca sem balancear, qual a altura?", "Inserting 10, 20, 30, 40, 50, 60, 70 in that order into an unbalanced search tree, what's the height?"),
            altura(inserir_abb([10, 20, 30, 40, 50, 60, 70])[0], 10),
            [P("Cada novo é maior que todos: vai sempre para a direita.", "Each new one is larger than all: it always goes right."),
             P("Vira uma linha de 7 nós.", "It becomes a line of 7 nodes."),
             P("Exemplo resolvido: 7 nós em linha têm **6** ligações.", "Worked example: 7 nodes in a line have **6** links.")],
            P("Balanceada, a mesma árvore teria altura 2. A ordem de chegada estragou tudo: por isso existem árvores que se balanceiam sozinhas.", "Balanced, the same tree would have height 2. The arrival order ruined it: that's why self-balancing trees exist."),
            erros=[erro(2, "Essa seria a altura balanceada. Desenhe as inserções.", "That would be the balanced height. Draw the insertions."), erro(7, "7 são os nós; a altura conta ligações.", "7 is the nodes; height counts links.")]),
    ],
    "diario": P("Árvore de busca: menores à esquerda, maiores à direita; buscar e inserir descem um caminho. Custo = altura: log n se balanceada, n se virar linha.", "Search tree: smaller left, larger right; search and insert walk one path. Cost = height: log n if balanced, n if it becomes a line."),
}

l_heap = {
    "id": "heaps-fila-de-prioridade", "mundo": "09", "tipo": "licao", "minutos": 7, "quem": "octo",
    "titulo": P("Heaps e fila de prioridade", "Heaps and priority queues"),
    "seo": {"slug": "heap-fila-de-prioridade", "titulo": P("Heap e fila de prioridade: o que são e como funcionam (aula grátis)", "Heap and priority queue: what they are and how they work (free lesson)"),
            "descricao": P("Entenda a fila de prioridade (sempre sai o mais urgente) e o heap, a árvore que a implementa com inserir e tirar o mínimo em O(log n), guardada num simples vetor.",
                           "Understand the priority queue (the most urgent always leaves first) and the heap, the tree that implements it with insert and remove-min in O(log n), stored in a plain array.")},
    "cartoes": [
        cartao(P("Os reparos do arquivo não podem esperar em fila comum: um vazamento grave passa na frente de uma lâmpada queimada. Isso é uma **fila de prioridade**: sempre sai o mais urgente.",
                 "The archive's repairs can't wait in an ordinary queue: a serious leak jumps ahead of a burnt-out bulb. That's a **priority queue**: the most urgent always leaves first."), quem="octo",
               titulo=P("O mais urgente primeiro", "Most urgent first"),
               termo=(P("Fila de prioridade", "Priority queue"), P("Estrutura em que sai sempre o item de maior prioridade (ou menor valor), não o mais antigo.", "A structure where the item with the highest priority (or lowest value) always leaves, not the oldest."))),
        cartao(P("Um **heap** de mínimo é uma árvore binária quase cheia em que todo pai é **menor ou igual** aos filhos. O menor de todos está sempre na raiz.",
                 "A min-**heap** is an almost full binary tree where every parent is **less than or equal to** its children. The smallest of all is always at the root."),
               titulo=P("Heap", "Heap"),
               termo=(P("Heap", "Heap"), P("Árvore quase cheia em que cada pai é menor (ou maior) que os filhos; a raiz guarda o mínimo (ou máximo).", "An almost full tree where each parent is smaller (or larger) than its children; the root holds the minimum (or maximum)."))),
        cartao(P("Inserir: põe no fim e **sobe** trocando com o pai enquanto for menor. Tirar o mínimo: leva o último para a raiz e **desce** trocando com o filho menor. Cada um anda no máximo a altura: **O(log n)**. E o heap cabe num vetor: filhos de i ficam em 2i + 1 e 2i + 2.",
                 "Insert: put it at the end and **sift up**, swapping with the parent while smaller. Remove-min: move the last one to the root and **sift down**, swapping with the smaller child. Each walks at most the height: **O(log n)**. And the heap fits in an array: i's children are at 2i + 1 and 2i + 2."), quem="mora",
               titulo=P("Subir e descer", "Sift up and down")),
    ],
    "exercicios": [
        esc(P("Qual destes vetores é um heap de mínimo? (filhos de i em 2i + 1 e 2i + 2)", "Which of these arrays is a min-heap? (i's children at 2i + 1 and 2i + 2)"), [
            op("[2, 5, 3, 9, 6, 4]", "[2, 5, 3, 9, 6, 4]", True, "2 ≤ 5 e 3; 5 ≤ 9 e 6; 3 ≤ 4. Todo pai menor que os filhos.", "2 ≤ 5 and 3; 5 ≤ 9 and 6; 3 ≤ 4. Every parent smaller than its children."),
            op("[2, 5, 3, 1, 6, 4]", "[2, 5, 3, 1, 6, 4]", False, "O 1 (posição 3) é filho do 5 e é menor que ele.", "1 (position 3) is 5's child and smaller than it."),
            op("[5, 2, 3, 9, 6, 4]", "[5, 2, 3, 9, 6, 4]", False, "A raiz 5 é maior que o filho 2.", "The root 5 is larger than its child 2.")],
            [P("Confira cada pai: posição 0 com 1 e 2; posição 1 com 3 e 4; posição 2 com 5.", "Check each parent: position 0 against 1 and 2; position 1 against 3 and 4; position 2 against 5."),
             P("O mínimo precisa estar na raiz.", "The minimum must be at the root."),
             P("Exemplo resolvido: [2, 5, 3, 9, 6, 4] passa em todas as checagens.", "Worked example: [2, 5, 3, 9, 6, 4] passes every check.")],
            P("Heap não é vetor ordenado: só exige pai ≤ filhos.", "A heap isn't a sorted array: it only requires parent ≤ children.")),
        num(P("Um heap tem 1.000.000 de reparos. No máximo quantas trocas um novo reparo faz ao subir? (altura ≈ log₂ n)", "A heap holds 1,000,000 repairs. At most how many swaps does a new repair make when sifting up? (height ≈ log₂ n)"), 19,
            [P("2²⁰ ≈ 1.048.576.", "2²⁰ ≈ 1,048,576."),
             P("Um milhão de nós ocupa 20 níveis: altura 19.", "A million nodes fill 20 levels: height 19."),
             P("Exemplo resolvido: do fundo à raiz são **19** trocas no máximo.", "Worked example: from the bottom to the root is at most **19** swaps.")],
            P("Inserir e tirar o mínimo: O(log n). Olhar o mínimo: O(1).", "Insert and remove-min: O(log n). Peek at the minimum: O(1)."), tol=1,
            erros=[erro(1000000, "Isso seria percorrer tudo; o heap só sobe um caminho.", "That would be walking through everything; the heap only climbs one path.")]),
        esc(P("Para os reparos, por que não um vetor ordenado por urgência?", "For the repairs, why not an array sorted by urgency?"), [
            op("Porque inserir no meio desloca muitos: O(n). O heap insere em O(log n)", "Because inserting in the middle shifts many: O(n). The heap inserts in O(log n)", True, "Chegam reparos o tempo todo; inserir precisa ser barato.", "Repairs arrive all the time; inserting must be cheap."),
            op("Porque vetor não guarda números", "Because arrays don't store numbers", False, "Guardam, sim.", "They do."),
            op("Porque o heap é sempre ordenado, do mais urgente ao menos urgente, e o vetor não", "Because the heap is always fully sorted, from the most to the least urgent, and arrays aren't", False, "O heap não é ordenado; só garante o mínimo na raiz.", "The heap isn't sorted; it only guarantees the minimum at the root.")],
            [P("Lembre do Mundo 03: inserir no meio de um vetor.", "Remember World 03: inserting in the middle of an array."),
             P("Quantas inserções a fila de reparos recebe?", "How many insertions does the repair queue get?"),
             P("Exemplo resolvido: vetor ordenado: tirar O(1), inserir O(n). Heap: os dois O(log n). Com muitas inserções, heap vence.", "Worked example: sorted array: remove O(1), insert O(n). Heap: both O(log n). With many insertions, the heap wins.")],
            P("Heap é o meio-termo certo quando entra e sai muita coisa.", "A heap is the right middle ground when lots goes in and out.")),
    ],
    "diario": P("Fila de prioridade: sai o mais urgente. Heap: pai ≤ filhos, mínimo na raiz, cabe num vetor (2i+1, 2i+2). Inserir e tirar: O(log n).", "Priority queue: the most urgent leaves. Heap: parent ≤ children, minimum at the root, fits in an array (2i+1, 2i+2). Insert and remove: O(log n)."),
}

T9D = {"M": ("H", "S"), "H": ("C", "K"), "S": ("P", "V"), "C": (None, None), "K": (None, None), "P": (None, None), "V": (None, None)}
NOS9D = [no("M", 50, 12), no("H", 27, 44), no("S", 73, 44), no("C", 13, 80), no("K", 39, 80), no("P", 61, 80), no("V", 87, 80)]
d_trees = {
    "id": "desafio-bosque-de-corais", "mundo": "09", "tipo": "desafio", "minutos": 6, "quem": "mora",
    "titulo": P("Desafio: o bosque de corais", "Challenge: the coral grove"),
    "exercicios": [
        banc(P("A árvore de busca guarda letras. Toque a busca pelo **P**, da raiz até ele.", "The search tree stores letters. Tap the search for **P**, from the root to it."),
             {"tipo": "percurso", "altura": 56, "nos": NOS9D, "arestas": arestas_arvore(T9D), "dirigido": True, "ordem": ["M", "S", "P"],
              "fb": {"H": P("P vem depois de M no alfabeto: direita.", "P comes after M in the alphabet: right."), "V": P("P vem antes de S: esquerda do S.", "P comes before S: S's left.")}},
             [P("Compare P com M.", "Compare P with M."),
              P("P > M: direita, chega no S. P < S: esquerda.", "P > M: right, to S. P < S: left."),
              P("Exemplo resolvido: M → S → P.", "Worked example: M → S → P.")],
             P("Árvore de busca funciona com qualquer coisa que se compare: números, letras, datas.", "A search tree works with anything comparable: numbers, letters, dates.")),
        banc(P("Agora toque os nós em **pós-ordem**.", "Now tap the nodes in **post-order**."),
             {"tipo": "percurso", "altura": 56, "nos": NOS9D, "arestas": arestas_arvore(T9D), "dirigido": True, "ordem": pos(T9D, "M")},
             [P("Filhos antes do pai, esquerda antes da direita.", "Children before parent, left before right."),
              P("Comece pela folha mais à esquerda.", "Start with the leftmost leaf."),
              P(f"Exemplo resolvido: {' → '.join(pos(T9D, 'M'))}.", f"Worked example: {' → '.join(pos(T9D, 'M'))}.")],
             P("Pós-ordem é a ordem de quem só pode agir depois que os de baixo terminaram.", "Post-order is the order of those who can only act after everything below has finished.")),
        esc(P("O arquivo precisa: (1) sempre atender o reparo mais urgente e (2) às vezes listar todos os registros em ordem. Que par de estruturas?", "The archive needs to: (1) always handle the most urgent repair and (2) sometimes list all records in order. Which pair of structures?"), [
            op("Heap para os reparos; árvore de busca balanceada para os registros", "Heap for repairs; balanced search tree for records", True, "Cada pergunta com a estrutura feita para ela.", "Each question with the structure built for it."),
            op("Uma pilha para tudo: o reparo mais urgente fica sempre no topo dela", "One stack for everything: the most urgent repair always stays on top", False, "A pilha atende o mais recente, não o mais urgente.", "A stack serves the most recent, not the most urgent."),
            op("Tabela hash para os dois", "Hash table for both", False, "Hash não sabe qual é o mínimo nem a ordem.", "A hash doesn't know the minimum or the order.")],
            [P("“Mais urgente” é um mínimo.", "“Most urgent” is a minimum."),
             P("“Listar em ordem” pede percurso em ordem.", "“List in order” calls for an in-order traversal."),
             P("Exemplo resolvido: heap (mínimo em O(1), inserir O(log n)) + árvore de busca balanceada (em ordem, buscar O(log n)).", "Worked example: heap (min in O(1), insert O(log n)) + balanced search tree (in-order, search O(log n)).")],
            P("Sistemas reais combinam estruturas: cada uma responde bem uma pergunta.", "Real systems combine structures: each answers one question well.")),
    ],
}

# ===================================================================================================
# MUNDO 10 · GRAFOS (Fontes termais)
# ===================================================================================================
G10_AR = [["A", "B"], ["A", "C"], ["B", "D"], ["C", "D"], ["C", "E"], ["D", "F"], ["E", "F"]]
G10_NOS = [no("A", 10, 50), no("B", 36, 18), no("C", 36, 82), no("D", 62, 50), no("E", 64, 88), no("F", 90, 50)]
G10 = adj(G10_AR)

l_grafos = {
    "id": "grafos-representacao", "mundo": "10", "tipo": "licao", "minutos": 6, "quem": "octo",
    "titulo": P("Grafos: pontos, ligações e como guardá-los", "Graphs: points, links and how to store them"),
    "seo": {"slug": "grafos-matriz-e-lista-de-adjacencia", "titulo": P("Grafos em estrutura de dados: vértices, arestas, matriz e lista de adjacência", "Graphs in data structures: vertices, edges, adjacency matrix and list"),
            "descricao": P("Entenda o que é um grafo (vértices e arestas, dirigido ou não, com pesos) e as duas formas de guardá-lo, matriz de adjacência e lista de adjacência, e quando usar cada uma.",
                           "Understand what a graph is (vertices and edges, directed or not, weighted) and the two ways to store it, adjacency matrix and adjacency list, and when to use each.")},
    "cartoes": [
        cartao(P("As Fontes termais formam uma rede: cada fonte é um **vértice**; cada túnel entre duas fontes é uma **aresta**. Isso é um **grafo**. Diferente da árvore, pode ter ciclos e mais de um caminho.",
                 "The Hot springs form a network: each spring is a **vertex**; each tunnel between two springs is an **edge**. That's a **graph**. Unlike a tree, it can have cycles and more than one path."), quem="octo",
               titulo=P("A rede de fontes", "The spring network"),
               termo=(P("Grafo", "Graph"), P("Conjunto de vértices (pontos) ligados por arestas; pode ser dirigido (mão única) e ter pesos.", "A set of vertices (points) joined by edges; it can be directed (one-way) and weighted."))),
        cartao(P("Variações: **dirigido** (túnel de mão única), **com pesos** (cada túnel tem um custo, como tempo ou distância). Mapas, redes sociais, a internet e dependências de tarefas são grafos.",
                 "Variations: **directed** (one-way tunnel), **weighted** (each tunnel has a cost, like time or distance). Maps, social networks, the internet and task dependencies are graphs."),
               titulo=P("Tipos de grafo", "Kinds of graph")),
        cartao(P("Como guardar? **Matriz de adjacência**: uma tabela n × n com 1 onde há aresta; responde “A liga com B?” em O(1), mas gasta n² de memória. **Lista de adjacência**: cada vértice guarda a lista de vizinhos; gasta só o que existe.",
                 "How to store it? **Adjacency matrix**: an n × n table with 1 where there's an edge; answers “is A linked to B?” in O(1), but uses n² memory. **Adjacency list**: each vertex keeps its list of neighbours; uses only what exists."), quem="mora",
               titulo=P("Matriz ou lista", "Matrix or list"),
               termo=(P("Lista de adjacência", "Adjacency list"), P("Para cada vértice, a lista dos vizinhos ligados a ele.", "For each vertex, the list of neighbours linked to it."))),
    ],
    "exercicios": [
        banc(P("Toque os **vizinhos** da fonte D (os ligados a ela por um túnel), em ordem alfabética.", "Tap the **neighbours** of spring D (those linked to it by a tunnel), in alphabetical order."),
             {"tipo": "percurso", "altura": 56, "nos": G10_NOS, "arestas": G10_AR, "ordem": G10["D"],
              "fb": {"A": P("A não tem túnel direto com D.", "A has no direct tunnel to D."), "E": P("E liga com C e F, não com D.", "E links to C and F, not to D."), "D": P("D é a própria fonte.", "D is the spring itself.")}},
             [P("Siga as linhas que saem de D.", "Follow the lines leaving D."),
              P("Também dá para abrir “Ligações em texto”.", "You can also open “Links as text”."),
              P(f"Exemplo resolvido: {', '.join(G10['D'])}.", f"Worked example: {', '.join(G10['D'])}.")],
             P("A lista de adjacência guarda exatamente isso: D → B, C, F.", "The adjacency list stores exactly this: D → B, C, F.")),
        num(P("Uma rede social tem 1.000.000 de pessoas, cada uma com uns 200 amigos. A matriz de adjacência teria quantos **bilhões** de células? (n²)", "A social network has 1,000,000 people, each with about 200 friends. The adjacency matrix would have how many **billion** cells? (n²)"), 1000,
            [P("n² = 10⁶ × 10⁶ = 10¹².", "n² = 10⁶ × 10⁶ = 10¹²."),
             P("Um bilhão é 10⁹.", "A billion is 10⁹."),
             P("Exemplo resolvido: 10¹² ÷ 10⁹ = **1.000** bilhões (um trilhão de células). A lista guardaria só 200 milhões de ligações.", "Worked example: 10¹² ÷ 10⁹ = **1,000** billion (a trillion cells). The list would store only 200 million links.")],
            P("Grafo esparso (poucas arestas por vértice): lista. Denso: matriz pode valer.", "Sparse graph (few edges per vertex): list. Dense: a matrix may be worth it."),
            erros=[erro(1, "1 bilhão seria 10⁹ células; n² é 10¹², mil vezes mais.", "1 billion would be 10⁹ cells; n² is 10¹², a thousand times more."), erro(200, "200 é o número de amigos; a matriz guarda todos os pares possíveis, n².", "200 is the number of friends; the matrix stores every possible pair, n².")],
            unidade=P("bilhões", "billion")),
        esc(P("O que **não** é naturalmente um grafo?", "What is **not** naturally a graph?"), [
            op("Mapa de ruas com cruzamentos", "A street map with intersections", False, "Cruzamentos são vértices, ruas são arestas.", "Intersections are vertices, streets are edges."),
            op("Quem segue quem numa rede social", "Who follows whom on a social network", False, "Pessoas e “segue”: grafo dirigido.", "People and “follows”: a directed graph."),
            op("A temperatura de cada dia do ano", "Each day's temperature over a year", True, "É uma lista de valores, sem ligações entre pares.", "It's a list of values, with no links between pairs.")],
            [P("Procure pares de coisas ligadas.", "Look for pairs of linked things."),
             P("Qual deles não tem ligação entre itens?", "Which one has no links between items?"),
             P("Exemplo resolvido: temperaturas formam um vetor, não uma rede.", "Worked example: temperatures form an array, not a network.")],
            P("Grafo modela relações: quem liga com quem.", "A graph models relationships: who connects to whom.")),
    ],
    "diario": P("Grafo: vértices + arestas (dirigidas ou não, com ou sem peso). Matriz: O(1) para “liga?”, n² de memória. Lista: só os vizinhos, ideal para grafos esparsos.", "Graph: vertices + edges (directed or not, weighted or not). Matrix: O(1) for “linked?”, n² memory. List: only the neighbours, ideal for sparse graphs."),
}

l_bfs = {
    "id": "bfs-em-camadas", "mundo": "10", "tipo": "licao", "minutos": 7, "quem": "lia",
    "titulo": P("BFS: explorar em camadas", "BFS: exploring in layers"),
    "seo": {"slug": "busca-em-largura-bfs", "titulo": P("Busca em largura (BFS): menor número de arestas em grafos", "Breadth-first search (BFS): fewest edges in graphs"),
            "descricao": P("Aprenda a busca em largura (BFS): explorar um grafo camada por camada com uma fila, por que ela acha o caminho com menos arestas e quanto custa, com uma bancada interativa.",
                           "Learn breadth-first search (BFS): exploring a graph layer by layer with a queue, why it finds the path with the fewest edges and what it costs, with an interactive bench.")},
    "cartoes": [
        cartao(P("Lia solta um sinal na fonte A. Primeiro ele chega aos vizinhos de A; depois, aos vizinhos dos vizinhos; e assim por diante, em **camadas**. Isso é a **busca em largura** (BFS).",
                 "Lia sends a signal from spring A. First it reaches A's neighbours; then the neighbours' neighbours; and so on, in **layers**. That's **breadth-first search** (BFS)."), quem="lia",
               titulo=P("O sinal que se espalha", "The spreading signal"),
               termo=(P("BFS (busca em largura)", "BFS (breadth-first search)"), P("Explora o grafo em camadas a partir de um vértice, usando uma fila; acha o caminho com menos arestas.", "Explores the graph in layers from a vertex, using a queue; finds the path with the fewest edges."))),
        cartao(P("A BFS usa uma **fila**: tira o primeiro, visita, e põe no fim os vizinhos ainda não vistos. Marcar os vistos evita andar em círculos.",
                 "BFS uses a **queue**: take the first out, visit it, and put its not-yet-seen neighbours at the back. Marking the seen ones avoids going in circles."),
               titulo=P("Fila e marcas", "Queue and marks"),
               codigo=linhas((0, "fila ← [início]; marcar início", "queue ← [start]; mark start"), (0, "enquanto a fila não está vazia:", "while the queue isn't empty:"), (1, "v ← tirar da frente", "v ← take from front"), (1, "para cada vizinho w de v não marcado:", "for each unmarked neighbour w of v:"), (2, "marcar w; pôr w no fim", "mark w; put w at the back"))),
        cartao(P("Como vai camada por camada, a primeira vez que a BFS chega a um vértice é pelo caminho com **menos arestas**. Cada vértice entra na fila uma vez e, sem direção, cada aresta é olhada duas vezes, uma de cada ponta: o custo cresce com **O(V + A)**.",
                 "Since it goes layer by layer, the first time BFS reaches a vertex is by the path with the **fewest edges**. Each vertex enters the queue once and, with no direction, each edge is looked at twice, once from each end: the cost grows as **O(V + E)**."), quem="mora",
               titulo=P("O que a BFS garante", "What BFS guarantees")),
    ],
    "exercicios": [
        banc(P("Toque as fontes na ordem em que a BFS as visita, saindo de **A** (vizinhos em ordem alfabética).", "Tap the springs in the order BFS visits them, starting from **A** (neighbours in alphabetical order)."),
             {"tipo": "percurso", "altura": 56, "nos": G10_NOS, "arestas": G10_AR, "ordem": bfs(G10, "A"),
              "fb": {"D": P("D está a 2 túneis de A. Antes, a camada 1 inteira (B e C).", "D is 2 tunnels from A. First, the whole of layer 1 (B and C)."), "F": P("F é a camada mais distante: fica por último.", "F is the farthest layer: it goes last.")}},
             [P("Camada 0: A. Camada 1: vizinhos de A.", "Layer 0: A. Layer 1: A's neighbours."),
              P("Camada 2: vizinhos de B e C ainda não vistos.", "Layer 2: B's and C's unseen neighbours."),
              P(f"Exemplo resolvido: {' → '.join(bfs(G10, 'A'))}.", f"Worked example: {' → '.join(bfs(G10, 'A'))}.")],
             P("BFS = camadas. É por isso que ela mede distância em número de arestas.", "BFS = layers. That's why it measures distance in number of edges."),
             previsao=prev(P("Quem a BFS visita logo depois de A?", "Who does BFS visit right after A?"),
                           [P("Um vizinho de A", "A neighbour of A"), P("A fonte mais distante", "The farthest spring")], 0,
                           P("A fila começa pelos vizinhos diretos.", "The queue starts with the direct neighbours."))),
        num(P("Quantos túneis tem o caminho mais curto (em número de túneis) de A até F?", "How many tunnels does the shortest path (in number of tunnels) from A to F have?"), dist_bfs(G10, "A")["F"],
            [P("Em que camada da BFS o F apareceu?", "In which BFS layer did F appear?"),
             P("A → B → D → F é um caminho.", "A → B → D → F is one path."),
             P(f"Exemplo resolvido: camada {dist_bfs(G10, 'A')['F']}: **{dist_bfs(G10, 'A')['F']}** túneis.", f"Worked example: layer {dist_bfs(G10, 'A')['F']}: **{dist_bfs(G10, 'A')['F']}** tunnels.")],
            P("A camada da BFS é a distância em arestas.", "The BFS layer is the distance in edges."),
            erros=[erro(4, "Há caminhos com 4, mas existe um mais curto.", "There are paths with 4, but a shorter one exists.")]),
        esc(P("Por que a BFS marca os vértices já vistos?", "Why does BFS mark vertices already seen?"), [
            op("Para não pôr o mesmo vértice na fila várias vezes e não andar em círculos", "So it doesn't put the same vertex in the queue many times and go in circles", True, "Grafo tem ciclos: sem marca, voltaria sempre.", "Graphs have cycles: without marks, it'd keep coming back."),
            op("Para ficar mais bonito", "To look nicer", False, "É questão de terminar.", "It's about finishing."),
            op("Só por causa dos pesos: sem a marca, ela somaria o mesmo túnel duas vezes", "Only because of the weights: without the mark, it'd add the same tunnel twice", False, "A BFS nem olha pesos.", "BFS doesn't even look at weights.")],
            [P("O que acontece num ciclo A–C–D–B–A?", "What happens in a cycle A–C–D–B–A?"),
             P("Sem marcas, A voltaria para a fila.", "Without marks, A would go back in the queue."),
             P("Exemplo resolvido: com marcas, cada vértice entra na fila uma vez: O(V + A).", "Worked example: with marks, each vertex enters the queue once: O(V + E).")],
            P("Grafo sem marcas é laço infinito em potencial.", "A graph without marks is a potential infinite loop."), quem="lia"),
    ],
    "diario": P("BFS: fila + marcas, camada por camada. Primeira chegada = menos arestas. O(V + A).", "BFS: queue + marks, layer by layer. First arrival = fewest edges. O(V + E)."),
}

G10D_AR = [["calçar", "nadar"], ["vestir", "calçar"], ["vestir", "luvas"], ["luvas", "nadar"], ["mapa", "nadar"]]
G10D_NOS = [no("vestir", 14, 30), no("calçar", 46, 18), no("luvas", 46, 66), no("mapa", 14, 82), no("nadar", 86, 50)]
l_dfs = {
    "id": "dfs-ciclos-topologica", "mundo": "10", "tipo": "licao", "minutos": 7, "quem": "mora",
    "titulo": P("DFS: ir fundo, voltar e achar ciclos", "DFS: go deep, back up and find cycles"),
    "seo": {"slug": "busca-em-profundidade-dfs", "titulo": P("Busca em profundidade (DFS), ciclos e ordenação topológica", "Depth-first search (DFS), cycles and topological sort"),
            "descricao": P("Aprenda a busca em profundidade (DFS): ir o mais fundo possível e voltar, como ela detecta ciclos e como gera a ordenação topológica de tarefas com dependências.",
                           "Learn depth-first search (DFS): go as deep as possible and back up, how it detects cycles and how it produces the topological sort of tasks with dependencies.")},
    "cartoes": [
        cartao(P("Mora explora diferente: entra num túnel e vai **o mais fundo possível**; quando não há mais saída nova, **volta** até a última bifurcação e tenta outro caminho. É a **busca em profundidade** (DFS).",
                 "Mora explores differently: she enters a tunnel and goes **as deep as possible**; when there's no new way out, she **backs up** to the last fork and tries another path. That's **depth-first search** (DFS)."), quem="mora",
               titulo=P("Fundo primeiro", "Deep first"),
               termo=(P("DFS (busca em profundidade)", "DFS (depth-first search)"), P("Explora seguindo um caminho até o fim e volta para tentar os outros; usa recursão ou uma pilha.", "Explores by following one path to the end and backing up to try the others; uses recursion or a stack."))),
        cartao(P("A DFS é recursiva (ou usa uma pilha): visitar v = marcar v e visitar cada vizinho não marcado. Também custa O(V + A). Se, descendo, ela encontra um vértice que ainda está **no caminho atual**, achou um **ciclo**.",
                 "DFS is recursive (or uses a stack): visit v = mark v and visit each unmarked neighbour. It also costs O(V + E). If, going down, it meets a vertex that's still **on the current path**, it found a **cycle**."),
               titulo=P("Recursão e ciclos", "Recursion and cycles")),
        cartao(P("Em tarefas com dependências (vestir antes de calçar a nadadeira), a **ordenação topológica** dá uma ordem em que cada tarefa vem depois das que ela exige. Só existe se o grafo dirigido não tiver ciclos.",
                 "For tasks with dependencies (suit on before putting on the flippers), a **topological sort** gives an order where each task comes after the ones it requires. It only exists if the directed graph has no cycles."), quem="octo",
               titulo=P("Ordem das tarefas", "Task order"),
               termo=(P("Ordenação topológica", "Topological sort"), P("Ordem dos vértices de um grafo dirigido sem ciclos em que toda aresta vai de um anterior para um posterior.", "An ordering of a directed acyclic graph's vertices where every edge goes from an earlier one to a later one."))),
    ],
    "exercicios": [
        banc(P("Toque as fontes na ordem em que a DFS as visita, saindo de **A** (vizinhos em ordem alfabética).", "Tap the springs in the order DFS visits them, starting from **A** (neighbours in alphabetical order)."),
             {"tipo": "percurso", "altura": 56, "nos": G10_NOS, "arestas": G10_AR, "ordem": dfs(G10, "A"),
              "fb": {"C": P("A DFS ainda está descendo pelo B: só volta ao C quando esgotar aquele caminho.", "DFS is still going down through B: it only gets back to C once that path is exhausted.")}},
             [P("De A, vá para o primeiro vizinho (B) e continue descendo.", "From A, go to the first neighbour (B) and keep going down."),
              P("B → D → … sempre o primeiro vizinho ainda não visitado.", "B → D → … always the first unvisited neighbour."),
              P(f"Exemplo resolvido: {' → '.join(dfs(G10, 'A'))}.", f"Worked example: {' → '.join(dfs(G10, 'A'))}.")],
             P("Compare com a BFS: mesmo grafo, ordem bem diferente.", "Compare with BFS: same graph, a very different order.")),
        banc(P("Octo precisa se preparar para o mergulho. Toque as tarefas numa ordem que respeite as setas (seta de X para Y: X antes de Y). Entre várias possíveis, use a alfabética quando houver empate.", "Octo needs to get ready for the dive. Tap the tasks in an order that respects the arrows (arrow from X to Y: X before Y). Among several possible ones, use alphabetical order on ties."),
             {"tipo": "percurso", "altura": 56, "nos": G10D_NOS, "arestas": G10D_AR, "dirigido": True, "ordem": topologica(adj(G10D_AR, dirigido=True)),
              "fb": {"nadar": P("Nadar depende de tudo: é a última.", "Swimming depends on everything: it's last."), "calçar": P("Calçar exige vestir antes.", "Putting on flippers requires the suit first."), "luvas": P("Luvas exigem vestir antes.", "Gloves require the suit first.")}},
             [P("Comece pelas tarefas sem nenhuma seta chegando.", "Start with tasks that have no arrows coming in."),
              P("Mapa e vestir não dependem de nada.", "Map and suit don't depend on anything."),
              P(f"Exemplo resolvido: {' → '.join(topologica(adj(G10D_AR, dirigido=True)))}.", f"Worked example: {' → '.join(topologica(adj(G10D_AR, dirigido=True)))}.")],
             P("Ordem topológica: cada tarefa depois das que ela exige.", "Topological order: each task after the ones it requires.")),
        esc(P("As tarefas: A exige B, B exige C, C exige A. Qual a ordem topológica?", "The tasks: A requires B, B requires C, C requires A. What's the topological order?"), [
            op("A, B, C", "A, B, C", False, "A exige B: A não pode vir antes de B.", "A requires B: A can't come before B."),
            op("C, B, A", "C, B, A", False, "C exige A: C não pode vir antes de A.", "C requires A: C can't come before A."),
            op("Não existe: há um ciclo", "There isn't one: there's a cycle", True, "Cada uma espera a outra: impasse.", "Each waits for the other: deadlock.")],
            [P("Desenhe as setas.", "Draw the arrows."),
             P("Dá para começar por alguma sem dependência?", "Can you start with one that has no dependency?"),
             P("Exemplo resolvido: todas dependem de alguém; o ciclo A→B→C→A impede qualquer ordem.", "Worked example: all depend on someone; the cycle A→B→C→A prevents any order.")],
            P("Ciclo em dependências = impasse. A DFS acha esses ciclos.", "A cycle in dependencies = deadlock. DFS finds those cycles."), quem="mora"),
    ],
    "diario": P("DFS: fundo primeiro, volta e tenta outro (recursão ou pilha), O(V + A). Detecta ciclos. Ordem topológica só sem ciclos.", "DFS: deep first, back up and try another (recursion or stack), O(V + E). Detects cycles. Topological order only without cycles."),
}

G10W_AR = [["A", "B", 4], ["A", "C", 1], ["C", "B", 2], ["B", "D", 1], ["C", "D", 5], ["D", "E", 3]]
G10W_NOS = [no("A", 10, 50), no("B", 42, 16), no("C", 42, 84), no("D", 70, 50), no("E", 92, 50)]
ORD_DJ, DIST_DJ = dijkstra(G10W_AR, "A")
l_dijkstra = {
    "id": "dijkstra", "mundo": "10", "tipo": "licao", "minutos": 8, "quem": "octo",
    "titulo": P("Dijkstra: a rota mais curta com pesos", "Dijkstra: the shortest route with weights"),
    "seo": {"slug": "algoritmo-de-dijkstra", "titulo": P("Algoritmo de Dijkstra explicado: menor caminho com pesos", "Dijkstra's algorithm explained: shortest path with weights"),
            "descricao": P("Entenda o algoritmo de Dijkstra: fechar sempre o vértice mais próximo ainda aberto, atualizar distâncias com uma fila de prioridade e por que os pesos não podem ser negativos.",
                           "Understand Dijkstra's algorithm: always settle the closest still-open vertex, update distances with a priority queue, and why weights can't be negative.")},
    "cartoes": [
        cartao(P("Agora os túneis têm **tempo de nado**. O caminho com menos túneis pode demorar mais: um túnel longo pode valer mais que dois curtos. A BFS sozinha não basta.",
                 "Now the tunnels have **swim times**. The path with fewer tunnels may take longer: one long tunnel can cost more than two short ones. BFS alone isn't enough."), quem="octo",
               titulo=P("Quando há pesos", "When there are weights")),
        cartao(P("**Dijkstra**: todos começam com distância ∞, a origem com 0. Repita: **feche** o vértice aberto com a menor distância e, para cada vizinho, veja se passar por ele encurta a distância do vizinho.",
                 "**Dijkstra**: everyone starts at distance ∞, the source at 0. Repeat: **settle** the open vertex with the smallest distance and, for each neighbour, check whether going through it shortens the neighbour's distance."),
               titulo=P("Fechar o mais próximo", "Settle the closest"),
               termo=(P("Algoritmo de Dijkstra", "Dijkstra's algorithm"), P("Acha os menores caminhos a partir de uma origem em grafos com pesos não negativos, fechando sempre o vértice aberto mais próximo.", "Finds shortest paths from a source in graphs with non-negative weights, always settling the closest open vertex."))),
        cartao(P("Com uma fila de prioridade (heap, Mundo 09), custa O((V + A) log V). E exige pesos **não negativos**: se um túnel “devolvesse tempo”, um vértice já fechado poderia ficar mais perto depois.",
                 "With a priority queue (heap, World 09), it costs O((V + E) log V). And it requires **non-negative** weights: if a tunnel “gave time back”, an already settled vertex could get closer later."), quem="mora",
               titulo=P("Custo e limite", "Cost and limit")),
    ],
    "exercicios": [
        banc(P("Toque as fontes na ordem em que o Dijkstra as **fecha**, saindo de A. Os números nas linhas são minutos de nado.", "Tap the springs in the order Dijkstra **settles** them, starting from A. The numbers on the lines are swim minutes."),
             {"tipo": "percurso", "altura": 56, "nos": G10W_NOS, "arestas": G10W_AR, "ordem": ORD_DJ,
              "fb": {"B": P("B a 4 pelo túnel direto, mas por C fica 1 + 2 = 3. C (distância 1) fecha antes.", "B is 4 by the direct tunnel, but via C it's 1 + 2 = 3. C (distance 1) settles first."), "D": P("D ainda não é o aberto mais próximo.", "D isn't the closest open one yet."), "E": P("E só fica perto depois que D fecha.", "E only gets close after D settles.")}},
             [P("A fecha com 0. Os vizinhos ficam B = 4 e C = 1.", "A settles at 0. Its neighbours become B = 4 and C = 1."),
              P("Feche C (1). Por C, B vira 1 + 2 = 3 e D vira 1 + 5 = 6.", "Settle C (1). Via C, B becomes 1 + 2 = 3 and D becomes 1 + 5 = 6."),
              P(f"Exemplo resolvido: {' → '.join(ORD_DJ)} (distâncias {', '.join(f'{k} {v}' for k, v in DIST_DJ.items())}).", f"Worked example: {' → '.join(ORD_DJ)} (distances {', '.join(f'{k} {v}' for k, v in DIST_DJ.items())}).")],
             P("Dijkstra fecha os vértices em ordem crescente de distância.", "Dijkstra settles vertices in increasing order of distance."),
             previsao=prev(P("A distância final de A até B é 4 (túnel direto)?", "Is the final distance from A to B 4 (direct tunnel)?"),
                           [P("Sim, é o único túnel", "Yes, it's the only tunnel"), P("Não: por C fica menor", "No: via C it's shorter")], 1,
                           P("A → C → B = 1 + 2 = 3 < 4.", "A → C → B = 1 + 2 = 3 < 4."))),
        num(P("Qual o menor tempo de A até E?", "What's the shortest time from A to E?"), DIST_DJ["E"],
            [P("Ache primeiro a menor distância até D.", "First find the shortest distance to D."),
             P("D = 4 (A → C → B → D). E está a 3 de D.", "D = 4 (A → C → B → D). E is 3 from D."),
             P(f"Exemplo resolvido: 1 + 2 + 1 + 3 = **{DIST_DJ['E']}** minutos.", f"Worked example: 1 + 2 + 1 + 3 = **{DIST_DJ['E']}** minutes.")],
            P("O menor caminho em tempo (4 túneis) é diferente do menor em número de túneis (3).", "The shortest path in time (4 tunnels) differs from the shortest in number of tunnels (3)."),
            erros=[erro(9, "A → C → D → E = 1 + 5 + 3 = 9: dá para melhorar passando por B.", "A → C → D → E = 1 + 5 + 3 = 9: you can do better via B."), erro(8, "A → B → D → E = 4 + 1 + 3 = 8. Ainda há um mais curto.", "A → B → D → E = 4 + 1 + 3 = 8. There's a shorter one.")]),
        esc(P("Num mapa de túneis com tempo, a BFS (que ignora pesos) acharia sempre o caminho mais rápido?", "On a tunnel map with times, would BFS (which ignores weights) always find the fastest path?"), [
            op("Sim", "Yes", False, "A BFS conta túneis, não minutos.", "BFS counts tunnels, not minutes."),
            op("Não: ela acha o de menos túneis, que pode ser mais lento", "No: it finds the one with fewer tunnels, which may be slower", True, "Como A → B direto (4) contra A → C → B (3).", "Like A → B direct (4) versus A → C → B (3)."),
            op("Só se o grafo for dirigido: com túneis de mão única, os tempos já não importam", "Only if the graph is directed: with one-way tunnels, the times no longer matter", False, "A direção não muda o problema dos pesos.", "Direction doesn't change the weight problem.")],
            [P("O que a BFS mede?", "What does BFS measure?"),
             P("Menos túneis = menos tempo?", "Fewer tunnels = less time?"),
             P("Exemplo resolvido: A → B tem 1 túnel e 4 min; A → C → B tem 2 túneis e 3 min.", "Worked example: A → B is 1 tunnel and 4 min; A → C → B is 2 tunnels and 3 min.")],
            P("Sem pesos (ou todos iguais): BFS. Com pesos não negativos: Dijkstra.", "No weights (or all equal): BFS. Non-negative weights: Dijkstra.")),
    ],
    "diario": P("Dijkstra: distâncias ∞, origem 0; feche o aberto mais próximo e relaxe os vizinhos. Heap: O((V + A) log V). Só pesos ≥ 0.", "Dijkstra: distances ∞, source 0; settle the closest open one and relax its neighbours. Heap: O((V + E) log V). Weights ≥ 0 only."),
}

G10X_AR = [["A", "B", 2], ["A", "C", 6], ["B", "C", 3], ["B", "D", 7], ["C", "D", 2], ["C", "E", 8], ["D", "E", 3], ["D", "F", 9], ["E", "F", 1]]
G10X_NOS = [no("A", 8, 50), no("B", 32, 16), no("C", 34, 84), no("D", 62, 30), no("E", 66, 82), no("F", 92, 54)]
ORD_X, DIST_X = dijkstra(G10X_AR, "A")
d_graphs = {
    "id": "desafio-fontes-termais", "mundo": "10", "tipo": "desafio", "minutos": 8, "quem": "mora",
    "titulo": P("Desafio: a rota mais curta", "Challenge: the shortest route"),
    "exercicios": [
        banc(P("Os oito braços do labirinto: feche as fontes na ordem do Dijkstra a partir de A.", "The labyrinth's eight arms: settle the springs in Dijkstra's order from A."),
             {"tipo": "percurso", "altura": 56, "nos": G10X_NOS, "arestas": G10X_AR, "ordem": ORD_X},
             [P("A = 0; B = 2; C = 6 (mas por B fica 5).", "A = 0; B = 2; C = 6 (but via B it's 5)."),
              P("Depois de C, D = 5 + 2 = 7.", "After C, D = 5 + 2 = 7."),
              P(f"Exemplo resolvido: {' → '.join(ORD_X)} (distâncias {', '.join(f'{k} {v}' for k, v in DIST_X.items())}).", f"Worked example: {' → '.join(ORD_X)} (distances {', '.join(f'{k} {v}' for k, v in DIST_X.items())}).")],
             P("Sempre o mais próximo entre os abertos: guloso, e aqui o guloso está certo.", "Always the closest among the open ones: greedy, and here greedy is right.")),
        num(P("Qual o menor tempo de A até F?", "What's the shortest time from A to F?"), DIST_X["F"],
            [P("Siga as distâncias que o Dijkstra fechou.", "Follow the distances Dijkstra settled."),
             P("E é alcançado com 7 + 3 = 10.", "E is reached with 7 + 3 = 10."),
             P(f"Exemplo resolvido: A → B → C → D → E → F = 2 + 3 + 2 + 3 + 1 = **{DIST_X['F']}**.", f"Worked example: A → B → C → D → E → F = 2 + 3 + 2 + 3 + 1 = **{DIST_X['F']}**.")],
            P("O caminho mais rápido usa cinco túneis curtos em vez de três longos.", "The fastest path uses five short tunnels instead of three long ones."),
            erros=[erro(18, "A → B → D → F = 2 + 7 + 9: há um mais rápido.", "A → B → D → F = 2 + 7 + 9: there's a faster one.")]),
        esc(P("Mora explica por que a BFS sozinha não resolve este desafio. Qual argumento está certo?", "Mora explains why BFS alone doesn't solve this challenge. Which argument is right?"), [
            op("A BFS minimiza túneis; aqui o mais rápido tem mais túneis que o de menos túneis", "BFS minimizes tunnels; here the fastest path has more tunnels than the fewest-tunnel one", True, "A → B → D → F (3 túneis) leva 18; o mais rápido tem 5 túneis e leva 11.", "A → B → D → F (3 tunnels) takes 18; the fastest has 5 tunnels and takes 11."),
            op("A BFS não funciona em grafos com ciclos, e o mapa das fontes tem vários deles juntos", "BFS doesn't work on graphs with cycles, and the map of the springs has several of them", False, "Funciona, graças às marcas.", "It does, thanks to the marks."),
            op("A BFS é lenta demais", "BFS is too slow", False, "A BFS é até mais rápida; o problema é a resposta errada.", "BFS is actually faster; the problem is the wrong answer.")],
            [P("Compare o caminho de menos túneis com o de menos tempo.", "Compare the fewest-tunnel path with the least-time one."),
             P("Quantos túneis tem cada um?", "How many tunnels does each have?"),
             P("Exemplo resolvido: 3 túneis/18 min contra 5 túneis/11 min. Pesos mudam a resposta.", "Worked example: 3 tunnels/18 min versus 5 tunnels/11 min. Weights change the answer.")],
            P("Escolher o algoritmo é entender o que ele otimiza.", "Choosing the algorithm is understanding what it optimizes."), quem="mora"),
    ],
}

# ===================================================================================================
# MUNDO 11 · ESTRATÉGIAS (Planície abissal)
# ===================================================================================================
MOEDAS_BR = [1, 5, 10, 25, 50]
MOEDAS_ESTRANHAS = [1, 3, 4]
l_guloso = {
    "id": "algoritmo-guloso", "mundo": "11", "tipo": "licao", "minutos": 6, "quem": "octo",
    "titulo": P("Guloso: a melhor escolha agora", "Greedy: the best choice right now"),
    "seo": {"slug": "algoritmo-guloso", "titulo": P("Algoritmo guloso: o que é, exemplos e quando funciona", "Greedy algorithm: what it is, examples and when it works"),
            "descricao": P("Entenda os algoritmos gulosos, que escolhem a melhor opção do momento sem voltar atrás, com o troco em moedas e a agenda de tarefas, e quando essa estratégia dá a resposta ótima.",
                           "Understand greedy algorithms, which pick the best option of the moment without looking back, with coin change and task scheduling, and when this strategy gives the optimal answer.")},
    "cartoes": [
        cartao(P("Na Planície abissal, a expedição precisa decidir rápido. A estratégia **gulosa** escolhe, a cada passo, o que parece melhor **agora**, e nunca volta atrás.",
                 "On the Abyssal plain, the expedition has to decide fast. The **greedy** strategy picks, at each step, what looks best **right now**, and never looks back."), quem="octo",
               titulo=P("Agora, sem voltar", "Now, no going back"),
               termo=(P("Algoritmo guloso", "Greedy algorithm"), P("Faz, a cada passo, a escolha que parece melhor no momento, sem reconsiderar escolhas anteriores.", "Makes, at each step, the choice that looks best at the moment, without reconsidering earlier choices."))),
        cartao(P("Exemplo: dar troco com o menor número de moedas. Guloso: pegue a **maior moeda que cabe**, repita. Com moedas de 1, 5, 10, 25 e 50 centavos, isso dá sempre o mínimo.",
                 "Example: giving change with the fewest coins. Greedy: take the **largest coin that fits**, repeat. With 1, 5, 10, 25 and 50-cent coins, that always gives the minimum."),
               titulo=P("O troco", "Change")),
        cartao(P("Guloso é simples e rápido. Mas só é **correto** quando dá para provar que a escolha local nunca estraga o resultado final. Dijkstra (Mundo 10) é guloso e correto. Na próxima lição, um caso em que não é.",
                 "Greedy is simple and fast. But it's only **correct** when you can prove the local choice never ruins the final result. Dijkstra (World 10) is greedy and correct. Next lesson, a case where it isn't."), quem="mora",
               titulo=P("Quando confiar", "When to trust it")),
    ],
    "exercicios": [
        num(P("Troco de 68 centavos com moedas de 1, 5, 10, 25 e 50, do jeito guloso. Quantas moedas?", "Change of 68 cents with 1, 5, 10, 25 and 50-cent coins, the greedy way. How many coins?"), troco_guloso(68, MOEDAS_BR),
            [P("Maior que cabe em 68: 50. Sobram 18.", "Largest that fits in 68: 50. 18 left."),
             P("Em 18: 10, depois 5, depois 1s.", "In 18: 10, then 5, then 1s."),
             P(f"Exemplo resolvido: 50 + 10 + 5 + 1 + 1 + 1 = **{troco_guloso(68, MOEDAS_BR)}** moedas.", f"Worked example: 50 + 10 + 5 + 1 + 1 + 1 = **{troco_guloso(68, MOEDAS_BR)}** coins.")],
            P("Com essas moedas, guloso = ótimo.", "With these coins, greedy = optimal."),
            erros=[erro(5, "Conte de novo: 50, 10, 5, 1, 1, 1.", "Count again: 50, 10, 5, 1, 1, 1.")]),
        banc(P("A expedição tem palestras com início e fim. Toque as que um guloso escolheria: sempre a que **termina primeiro** e não conflita com as já escolhidas.", "The expedition has talks with start and end times. Tap the ones a greedy algorithm would pick: always the one that **ends first** and doesn't clash with those already chosen."),
             {"tipo": "percurso", "altura": 40, "nos": [no("8–9", 12, 30), no("8–12", 30, 70), no("9–10", 40, 30), no("10–11", 60, 30), no("10–14", 70, 70), no("11–13", 88, 30)],
              "arestas": [], "ordem": ["8–9", "9–10", "10–11", "11–13"],
              "fb": {"8–12": P("Termina tarde (12h) e bloqueia três outras.", "It ends late (12) and blocks three others."), "10–14": P("Conflita com 10–11 e 11–13, que terminam antes.", "It clashes with 10–11 and 11–13, which end earlier.")}},
             [P("Qual termina primeiro?", "Which ends first?"),
              P("8–9. Depois, a que termina primeiro entre as que começam às 9 ou depois.", "8–9. Then, the one ending first among those starting at 9 or later."),
              P("Exemplo resolvido: 8–9, 9–10, 10–11, 11–13: quatro palestras.", "Worked example: 8–9, 9–10, 10–11, 11–13: four talks.")],
             P("“Termina primeiro” deixa o máximo de tempo livre: aqui o guloso é provadamente ótimo.", "“Ends first” leaves the most free time: here greedy is provably optimal.")),
        esc(P("Lia propõe outro guloso para as palestras: “sempre a **mais curta**”. É sempre ótimo?", "Lia proposes another greedy rule for the talks: “always the **shortest**”. Is it always optimal?"), [
            op("Sim: a mais curta sempre deixa mais tempo livre para as outras", "Yes: the shortest always leaves more free time for the others", False, "Uma curta no meio pode bloquear duas longas que caberiam.", "A short one in the middle can block two long ones that would fit."),
            op("Não: uma curta no meio pode cortar duas outras", "No: a short one in the middle can cut two others", True, "Ex.: 8–11 e 11–14, e uma curta 10–12: escolher a curta perde as duas.", "E.g. 8–11 and 11–14, plus a short 10–12: picking the short one loses both."),
            op("Só quando todas têm a mesma duração", "Only when they all have the same length", False, "Aí “mais curta” nem escolhe nada: todas empatam. O problema aparece com durações diferentes.", "Then “shortest” doesn't choose anything: they all tie. The problem shows up with different lengths.")],
            [P("Tente montar um contraexemplo.", "Try to build a counterexample."),
             P("Uma curta que cruza o encontro de duas longas…", "A short one crossing where two long ones meet…"),
             P("Exemplo resolvido: 8–11, 11–14, 10–12. “Mais curta” pega só 10–12 (1 palestra); o ótimo pega 2.", "Worked example: 8–11, 11–14, 10–12. “Shortest” picks only 10–12 (1 talk); the optimum picks 2.")],
            P("Um contraexemplo derruba um guloso. Para confiar, é preciso uma prova.", "One counterexample knocks down a greedy rule. To trust it, you need a proof."), quem="lia"),
    ],
    "diario": P("Guloso: a melhor escolha agora, sem voltar. Simples e rápido; correto só com prova (troco com moedas comuns, palestras por fim mais cedo, Dijkstra).", "Greedy: the best choice now, no going back. Simple and fast; correct only with proof (change with standard coins, talks by earliest end, Dijkstra)."),
}

CARGA_11 = [{"nome": P("Sonda grande", "Large probe"), "peso": 6, "valor": 30}, {"nome": P("Câmera", "Camera"), "peso": 3, "valor": 14},
            {"nome": P("Amostrador", "Sampler"), "peso": 4, "valor": 16}, {"nome": P("Lanterna", "Lantern"), "peso": 2, "valor": 9}]
CAP_11 = 10
l_falha = {
    "id": "quando-o-guloso-falha", "mundo": "11", "tipo": "licao", "minutos": 7, "quem": "mora",
    "titulo": P("Quando o guloso falha", "When greedy fails"),
    "seo": {"slug": "quando-o-algoritmo-guloso-falha", "titulo": P("Quando o algoritmo guloso falha: troco e problema da mochila", "When the greedy algorithm fails: coin change and the knapsack problem"),
            "descricao": P("Veja exemplos em que a escolha gulosa dá resposta errada, como o troco com moedas incomuns e o problema da mochila, e aprenda a procurar contraexemplos antes de confiar numa estratégia.",
                           "See examples where the greedy choice gives the wrong answer, such as coin change with unusual coins and the knapsack problem, and learn to look for counterexamples before trusting a strategy.")},
    "cartoes": [
        cartao(P("Num reino abissal, as moedas valem 1, 3 e 4. Troco de 6: o guloso pega 4 + 1 + 1 = **3 moedas**. Mas 3 + 3 = **2 moedas**. A escolha boa agora estragou o resultado.",
                 "In an abyssal kingdom, coins are worth 1, 3 and 4. Change for 6: greedy takes 4 + 1 + 1 = **3 coins**. But 3 + 3 = **2 coins**. The good choice now ruined the result."), quem="mora",
               titulo=P("Moedas estranhas", "Strange coins")),
        cartao(P("A **mochila**: um bote aguenta 10 kg; cada equipamento tem peso e valor. O guloso “melhor valor por kg primeiro” parece esperto, mas pode deixar espaço sobrando que um item menor preencheria melhor.",
                 "The **knapsack**: a boat holds 10 kg; each piece of equipment has a weight and a value. The greedy “best value per kg first” looks clever, but it can leave spare room that a smaller item would fill better."),
               titulo=P("A mochila", "The knapsack"),
               termo=(P("Problema da mochila", "Knapsack problem"), P("Escolher itens com peso e valor para levar o maior valor sem passar da capacidade.", "Choosing items with weight and value to carry the most value without exceeding the capacity."))),
    ],
    "exercicios": [
        num(P("Com moedas de 1, 3 e 4, qual o **mínimo** de moedas para dar troco de 6?", "With 1, 3 and 4 coins, what's the **minimum** number of coins for change of 6?"), troco_otimo(6, MOEDAS_ESTRANHAS),
            [P("Não confie no guloso aqui.", "Don't trust greedy here."),
             P("Tente combinações com duas moedas.", "Try two-coin combinations."),
             P("Exemplo resolvido: 3 + 3 = 6: **2** moedas.", "Worked example: 3 + 3 = 6: **2** coins.")],
            P("O guloso dá 3; o ótimo é 2. Um contraexemplo basta.", "Greedy gives 3; the optimum is 2. One counterexample is enough."),
            erros=[erro(troco_guloso(6, MOEDAS_ESTRANHAS), "Essa é a resposta gulosa (4 + 1 + 1). Dá para fazer com menos.", "That's the greedy answer (4 + 1 + 1). You can use fewer.")]),
        banc(P(f"Carregue o bote de {CAP_11} kg com o maior valor possível.", f"Load the {CAP_11} kg boat with the greatest possible value."),
             {"tipo": "mochila", "capacidade": CAP_11, "itens": CARGA_11, "meta": melhor_mochila(CAP_11, CARGA_11)},
             [P(f"O guloso por valor/kg pega sonda (5/kg) e depois… veja quanto vale (dá {guloso_razao(CAP_11, CARGA_11)}).", f"Greedy by value/kg takes the probe (5/kg) and then… see what it's worth (it gets {guloso_razao(CAP_11, CARGA_11)})."),
              P("Teste a sonda com o amostrador.", "Try the probe with the sampler."),
              P(f"Exemplo resolvido: sonda + amostrador = 10 kg, valor **{melhor_mochila(CAP_11, CARGA_11)}**.", f"Worked example: probe + sampler = 10 kg, value **{melhor_mochila(CAP_11, CARGA_11)}**.")],
             P("Para garantir o ótimo, é preciso considerar combinações, não só a melhor peça da vez.", "To guarantee the optimum, you must consider combinations, not just the best piece each time."),
             previsao=prev(P("O guloso “mais valor por kg primeiro” acerta aqui?", "Does the greedy “most value per kg first” get it right here?"),
                           [P("Sim", "Yes"), P("Não", "No")], 0 if guloso_razao(CAP_11, CARGA_11) == melhor_mochila(CAP_11, CARGA_11) else 1,
                           P(f"Guloso: {guloso_razao(CAP_11, CARGA_11)}. Ótimo: {melhor_mochila(CAP_11, CARGA_11)}.", f"Greedy: {guloso_razao(CAP_11, CARGA_11)}. Optimum: {melhor_mochila(CAP_11, CARGA_11)}."))),
        esc(P("Qual a melhor atitude diante de uma ideia gulosa nova?", "What's the best attitude towards a new greedy idea?"), [
            op("Confiar se funcionou em três exemplos bem diferentes", "Trust it if it worked on three quite different examples", False, "Exemplos que funcionam não provam nada; um que falha derruba.", "Examples that work prove nothing; one that fails knocks it down."),
            op("Procurar um contraexemplo; se não achar, tentar provar", "Look for a counterexample; if you can't find one, try to prove it", True, "É assim que se separa guloso certo de guloso sortudo.", "That's how you tell correct greedy from lucky greedy."),
            op("Nunca usar guloso", "Never use greedy", False, "Muitos gulosos são ótimos e rápidos (Dijkstra, palestras).", "Many greedy algorithms are optimal and fast (Dijkstra, talks).")],
            [P("O que o caso das moedas 1, 3, 4 ensina?", "What does the 1, 3, 4 coin case teach?"),
             P("Um caso pequeno basta para quebrar.", "One small case is enough to break it."),
             P("Exemplo resolvido: teste casos pequenos e estranhos; sem contraexemplo, busque a prova.", "Worked example: test small, odd cases; with no counterexample, look for the proof.")],
            P("Desconfie do guloso até provar.", "Distrust greedy until proven."), quem="mora"),
    ],
    "diario": P("Guloso falha em moedas 1, 3, 4 (troco de 6) e na mochila. Um contraexemplo basta; para confiar, prove.", "Greedy fails with 1, 3, 4 coins (change for 6) and the knapsack. One counterexample suffices; to trust it, prove it."),
}

l_pd = {
    "id": "programacao-dinamica", "mundo": "11", "tipo": "licao", "minutos": 8, "quem": "lia",
    "titulo": P("Programação dinâmica: guardar subproblemas", "Dynamic programming: storing subproblems"),
    "seo": {"slug": "programacao-dinamica", "titulo": P("Programação dinâmica explicada: subproblemas, tabela e exemplos", "Dynamic programming explained: subproblems, tables and examples"),
            "descricao": P("Aprenda programação dinâmica: quebrar um problema em subproblemas que se repetem, guardar as respostas numa tabela e montar a solução de baixo para cima, com escadas e troco.",
                           "Learn dynamic programming: break a problem into repeating subproblems, store the answers in a table and build the solution bottom-up, with stairs and coin change.")},
    "cartoes": [
        cartao(P("Lembra da memoização (Mundo 08)? **Programação dinâmica** é a mesma ideia, organizada: descreva a resposta em termos de respostas menores e preencha uma **tabela** do menor para o maior.",
                 "Remember memoization (World 08)? **Dynamic programming** is the same idea, organized: describe the answer in terms of smaller answers and fill a **table** from smallest to largest."), quem="lia",
               titulo=P("Tabela de respostas", "A table of answers"),
               termo=(P("Programação dinâmica", "Dynamic programming"), P("Resolver um problema combinando respostas guardadas de subproblemas menores que se repetem.", "Solving a problem by combining stored answers to smaller, repeating subproblems."))),
        cartao(P("Exemplo: de quantos jeitos Octo sobe uma escada de n degraus, subindo 1 ou 2 por vez? O último passo foi de 1 (vindo de n − 1) ou de 2 (vindo de n − 2). Então `jeitos(n) = jeitos(n − 1) + jeitos(n − 2)`.",
                 "Example: in how many ways can Octo climb a staircase of n steps, going up 1 or 2 at a time? The last step was a 1 (from n − 1) or a 2 (from n − 2). So `ways(n) = ways(n − 1) + ways(n − 2)`."),
               titulo=P("A escada", "The staircase")),
        cartao(P("Troco ótimo com moedas 1, 3, 4: `mín(v) = 1 + menor de mín(v − 1), mín(v − 3), mín(v − 4)`. Preenchendo de 0 até v, cada valor é calculado uma vez: O(v × número de moedas). Funciona para qualquer conjunto de moedas.",
                 "Optimal change with 1, 3, 4 coins: `min(v) = 1 + smallest of min(v − 1), min(v − 3), min(v − 4)`. Filling from 0 to v, each value is computed once: O(v × number of coins). It works for any coin set."), quem="mora",
               titulo=P("O troco certo", "The right change")),
    ],
    "exercicios": [
        num(P("De quantos jeitos Octo sobe 5 degraus, de 1 ou 2 por vez? (jeitos(0) = 1, jeitos(1) = 1)", "In how many ways can Octo climb 5 steps, 1 or 2 at a time? (ways(0) = 1, ways(1) = 1)"), escada(5),
            [P("Preencha: jeitos(2) = jeitos(1) + jeitos(0) = 2.", "Fill in: ways(2) = ways(1) + ways(0) = 2."),
             P("jeitos(3) = 3, jeitos(4) = 5…", "ways(3) = 3, ways(4) = 5…"),
             P(f"Exemplo resolvido: 1, 1, 2, 3, 5, **{escada(5)}**.", f"Worked example: 1, 1, 2, 3, 5, **{escada(5)}**.")],
            P("Cada casa da tabela usa as duas anteriores: O(n), em vez do exponencial da recursão ingênua.", "Each table cell uses the two before it: O(n), instead of naive recursion's exponential."),
            erros=[erro(5, "5 é jeitos(4).", "5 is ways(4)."), erro(10, "Não é 2 × 5: some as duas anteriores.", "It's not 2 × 5: add the two previous ones.")]),
        banc(P("Preencha a tabela do troco mínimo com moedas 1, 3 e 4. Toque os valores na ordem em que a programação dinâmica os calcula, do 0 ao 6.", "Fill the minimum-change table with 1, 3 and 4 coins. Tap the values in the order dynamic programming computes them, from 0 to 6."),
             {"tipo": "percurso", "altura": 30, "nos": [no(f"{v}:{troco_otimo(v, MOEDAS_ESTRANHAS)}", 8 + v * 14, 50) for v in range(7)],
              "arestas": [], "ordem": [f"{v}:{troco_otimo(v, MOEDAS_ESTRANHAS)}" for v in range(7)]},
             [P("Cada nó mostra valor:moedas mínimas.", "Each node shows value:minimum coins."),
              P("Um valor só pode ser calculado depois dos menores.", "A value can only be computed after the smaller ones."),
              P("Exemplo resolvido: 0:0, 1:1, 2:2, 3:1, 4:1, 5:2, 6:2. O 6 usa o 3 (6 − 3), que já estava pronto.", "Worked example: 0:0, 1:1, 2:2, 3:1, 4:1, 5:2, 6:2. 6 uses 3 (6 − 3), which was already done.")],
             P("De baixo para cima: quando chega a vez de v, todos os menores já estão na tabela.", "Bottom-up: when v's turn comes, all the smaller ones are already in the table.")),
        esc(P("Qual problema tem a “cara” de programação dinâmica?", "Which problem “looks like” dynamic programming?"), [
            op("Achar o maior de uma lista", "Find the largest in a list", False, "Uma passada resolve; não há subproblemas repetidos.", "One pass solves it; there are no repeating subproblems."),
            op("O menor custo para atravessar uma grade, andando só para a direita ou para baixo", "The lowest cost to cross a grid, moving only right or down", True, "custo(casa) = valor + menor entre custo(de cima) e custo(da esquerda): subproblemas que se repetem.", "cost(cell) = value + the smaller of cost(above) and cost(left): repeating subproblems."),
            op("Empilhar fichas", "Stacking cards", False, "Isso é uma pilha, não um problema de otimização.", "That's a stack, not an optimization problem.")],
            [P("Procure uma resposta que se escreve com respostas menores do mesmo tipo.", "Look for an answer written in terms of smaller answers of the same kind."),
             P("Os subproblemas se repetem?", "Do the subproblems repeat?"),
             P("Exemplo resolvido: cada casa da grade depende de duas vizinhas, e muitas rotas passam pelas mesmas casas.", "Worked example: each grid cell depends on two neighbours, and many routes pass through the same cells.")],
            P("PD = subestrutura ótima + subproblemas que se repetem.", "DP = optimal substructure + repeating subproblems.")),
    ],
    "diario": P("PD: resposta = combinação de respostas menores, guardadas numa tabela, preenchida de baixo para cima. Escada: soma das duas anteriores. Troco: 1 + mín das anteriores.", "DP: answer = combination of smaller answers, stored in a table, filled bottom-up. Stairs: sum of the two before. Change: 1 + min of the previous ones."),
}

LAB_AR = [["S", "A"], ["S", "B"], ["A", "C"], ["B", "D"], ["D", "F"]]


def dfs_ate(g, s, alvo):
    """Ordem em que a DFS entra nos vértices até chegar ao alvo."""
    vis = []

    def ir(v):
        vis.append(v)
        if v == alvo:
            return True
        return any(ir(w) for w in g[v] if w not in vis)

    ir(s)
    return vis


l_backtracking = {
    "id": "backtracking", "mundo": "11", "tipo": "licao", "minutos": 7, "quem": "octo",
    "titulo": P("Backtracking: tentar, podar e voltar", "Backtracking: try, prune and back up"),
    "seo": {"slug": "backtracking", "titulo": P("Backtracking explicado: tentar, podar e voltar (aula grátis)", "Backtracking explained: try, prune and back up (free lesson)"),
            "descricao": P("Entenda o backtracking: montar uma solução escolha por escolha, desistir assim que ela não pode dar certo (poda) e voltar para tentar outra opção, com labirintos e combinações.",
                           "Understand backtracking: build a solution choice by choice, give up as soon as it can't work (pruning) and back up to try another option, with mazes and combinations.")},
    "cartoes": [
        cartao(P("Alguns problemas não têm atalho: é preciso **tentar**. O backtracking monta a solução uma escolha por vez; se chegar a um beco, **volta** à última escolha e tenta outra. É a DFS (Mundo 10) aplicada às escolhas.",
                 "Some problems have no shortcut: you have to **try**. Backtracking builds the solution one choice at a time; if it hits a dead end, it **backs up** to the last choice and tries another. It's DFS (World 10) applied to choices."), quem="octo",
               titulo=P("Tentar e voltar", "Try and back up"),
               termo=(P("Backtracking", "Backtracking"), P("Busca que monta a solução escolha por escolha e volta atrás quando o caminho não pode dar certo.", "A search that builds the solution choice by choice and backs up when the path can't work."))),
        cartao(P("O segredo é a **poda**: assim que uma solução parcial já não pode dar certo (passou do peso, bateu na parede), abandone esse ramo inteiro sem explorar o resto.",
                 "The secret is **pruning**: as soon as a partial solution can no longer work (over the weight, hit a wall), abandon that entire branch without exploring the rest."),
               titulo=P("Podar", "Pruning")),
        cartao(P("Sem poda, testar todas as combinações de n itens custa 2ⁿ. A poda não muda o pior caso, mas na prática corta a maior parte da árvore de escolhas.",
                 "Without pruning, testing every combination of n items costs 2ⁿ. Pruning doesn't change the worst case, but in practice it cuts away most of the choice tree."), quem="mora",
               titulo=P("O custo", "The cost")),
    ],
    "exercicios": [
        banc(P("O labirinto dos oito braços: Octo sai de S e quer chegar a F. A DFS tenta os túneis em ordem alfabética e volta dos becos. Toque as câmaras na ordem em que ele **entra** nelas pela primeira vez.", "The eight-arm labyrinth: Octo leaves S and wants to reach F. DFS tries tunnels in alphabetical order and backs out of dead ends. Tap the chambers in the order he first **enters** them."),
             {"tipo": "percurso", "altura": 56, "nos": [no("S", 8, 50), no("A", 32, 18), no("B", 32, 82), no("C", 58, 18), no("D", 58, 82), no("F", 90, 50)],
              "arestas": LAB_AR,
              "ordem": dfs_ate(adj(LAB_AR), "S", "F"),
              "fb": {"B": P("Antes, o braço A precisa ser explorado até o beco.", "First, arm A must be explored to its dead end."), "F": P("F ainda não está alcançável pelo caminho atual.", "F isn't reachable on the current path yet.")}},
             [P("De S, o primeiro túnel em ordem alfabética é A.", "From S, the first tunnel alphabetically is A."),
              P("A → C é beco. Volta até S e tenta B.", "A → C is a dead end. Back to S and try B."),
              P("Exemplo resolvido: S, A, C (beco, volta), B, D, F.", "Worked example: S, A, C (dead end, back), B, D, F.")],
             P("Voltar é parte do algoritmo, não um erro.", "Backing up is part of the algorithm, not a mistake.")),
        num(P("Testando todas as escolhas “levo ou não levo” para 20 equipamentos, sem poda, quantas combinações há? (2²⁰, aproximadamente, em milhões)", "Testing every “take it or not” choice for 20 pieces of equipment, without pruning, how many combinations are there? (2²⁰, roughly, in millions)"), 1,
            [P("2¹⁰ ≈ 1.000.", "2¹⁰ ≈ 1,000."),
             P("2²⁰ = 2¹⁰ × 2¹⁰.", "2²⁰ = 2¹⁰ × 2¹⁰."),
             P("Exemplo resolvido: ≈ 1.000 × 1.000 = **1** milhão (1.048.576).", "Worked example: ≈ 1,000 × 1,000 = **1** million (1,048,576).")],
            P("Com 40 equipamentos seria 1 trilhão: a poda (ou a PD) vira obrigatória.", "With 40 pieces it'd be a trillion: pruning (or DP) becomes mandatory."), tol=0.1, unidade=P("milhões", "million"),
            erros=[erro(20, "20 é o número de itens; cada um dobra as possibilidades.", "20 is the number of items; each one doubles the possibilities."), erro(400, "Isso é 20²; aqui é 2²⁰.", "That's 20²; here it's 2²⁰.")]),
        esc(P("Montando a carga do bote (10 kg), a solução parcial já pesa 11 kg. O que o backtracking faz?", "Building the boat's load (10 kg), the partial solution already weighs 11 kg. What does backtracking do?"), [
            op("Continua acrescentando itens até o fim, para ver se o valor melhora", "Keeps adding items until the end, to see whether the value improves", False, "Acrescentar só pesa mais: nunca vai caber.", "Adding only weighs more: it'll never fit."),
            op("Poda: abandona esse ramo e volta à última escolha", "Prunes: abandons this branch and goes back to the last choice", True, "Nenhuma continuação desse ramo é válida.", "No continuation of this branch is valid."),
            op("Recomeça do zero", "Starts over from scratch", False, "Basta voltar uma escolha, não tudo.", "Backing up one choice is enough, not everything.")],
            [P("Acrescentar itens pode reduzir o peso?", "Can adding items reduce the weight?"),
             P("Então esse ramo pode dar certo?", "So can this branch work?"),
             P("Exemplo resolvido: 11 > 10 e só pode aumentar: poda e volta.", "Worked example: 11 > 10 and it can only go up: prune and back up.")],
            P("Poda = parar cedo quando o fracasso já é certo.", "Pruning = stopping early when failure is already certain.")),
    ],
    "diario": P("Backtracking: escolha por escolha, volta nos becos (DFS nas escolhas). Poda corta ramos impossíveis. Sem poda: 2ⁿ.", "Backtracking: choice by choice, back up at dead ends (DFS over choices). Pruning cuts impossible branches. Without pruning: 2ⁿ."),
}

CARGA_11D = [{"nome": P("Gerador", "Generator"), "peso": 5, "valor": 26}, {"nome": P("Sonar", "Sonar"), "peso": 4, "valor": 20},
             {"nome": P("Rede de coleta", "Collection net"), "peso": 4, "valor": 19}, {"nome": P("Kit médico", "Medical kit"), "peso": 2, "valor": 8}, {"nome": P("Rádio", "Radio"), "peso": 1, "valor": 3}]
CAP_11D = 8
d_strategies = {
    "id": "desafio-planicie-abissal", "mundo": "11", "tipo": "desafio", "minutos": 7, "quem": "mora",
    "titulo": P("Desafio: a expedição", "Challenge: the expedition"),
    "exercicios": [
        banc(P(f"A expedição tem um bote de **{CAP_11D} kg**. Escolha a carga de maior valor.", f"The expedition has a **{CAP_11D} kg** boat. Choose the most valuable load."),
             {"tipo": "mochila", "capacidade": CAP_11D, "itens": CARGA_11D, "meta": melhor_mochila(CAP_11D, CARGA_11D)},
             [P(f"Guloso por valor/kg dá {guloso_razao(CAP_11D, CARGA_11D)}. Dá para mais?", f"Greedy by value/kg gets {guloso_razao(CAP_11D, CARGA_11D)}. Can you do better?"),
              P(f"Experimente pares e trios que somem perto de {CAP_11D} kg.", f"Try pairs and triples that add up close to {CAP_11D} kg."),
              P(f"Exemplo resolvido: a melhor combinação vale **{melhor_mochila(CAP_11D, CARGA_11D)}**.", f"Worked example: the best combination is worth **{melhor_mochila(CAP_11D, CARGA_11D)}**.")],
             P("Para garantir o ótimo em casos grandes: programação dinâmica sobre a capacidade ou backtracking com poda.", "To guarantee the optimum in big cases: dynamic programming over capacity, or backtracking with pruning.")),
        num(P("Com moedas de 1, 6 e 10, o guloso dá troco de 12 com quantas moedas?", "With 1, 6 and 10 coins, greedy gives change for 12 with how many coins?"), troco_guloso(12, [1, 6, 10]),
            [P("Maior que cabe: 10. Sobram 2.", "Largest that fits: 10. 2 left."),
             P("2 = 1 + 1.", "2 = 1 + 1."),
             P(f"Exemplo resolvido: 10 + 1 + 1 = **{troco_guloso(12, [1, 6, 10])}** moedas (o ótimo seria 6 + 6 = 2).", f"Worked example: 10 + 1 + 1 = **{troco_guloso(12, [1, 6, 10])}** coins (the optimum would be 6 + 6 = 2).")],
            P("Mais um contraexemplo: guloso não é ótimo com essas moedas.", "Another counterexample: greedy isn't optimal with these coins."),
            erros=[erro(troco_otimo(12, [1, 6, 10]), "Esse é o ótimo (6 + 6). O guloso pega o 10 primeiro.", "That's the optimum (6 + 6). Greedy grabs the 10 first.")]),
        banc(P("Associe cada situação à estratégia mais indicada.", "Match each situation to the most suitable strategy."),
             {"tipo": "classificar", "categorias": [{"id": "gul", "texto": P("Guloso", "Greedy")}, {"id": "pd", "texto": P("Programação dinâmica", "Dynamic programming")}, {"id": "bt", "texto": P("Backtracking", "Backtracking")}], "itens": [
                 {"texto": P("Agendar o maior número de palestras sem conflito", "Schedule the most talks without clashes"), "certa": "gul", "fb": P("“Termina primeiro” é guloso e provadamente ótimo.", "“Ends first” is greedy and provably optimal.")},
                 {"texto": P("Troco mínimo com um conjunto qualquer de moedas", "Minimum change with any coin set"), "certa": "pd", "fb": P("mín(v) usa os menores: tabela de subproblemas.", "min(v) uses smaller values: a table of subproblems.")},
                 {"texto": P("Achar todas as formas de pôr 8 rainhas sem ataques num tabuleiro", "Find every way to place 8 queens with no attacks on a board"), "certa": "bt", "fb": P("Tentar posições, podar ataques, voltar.", "Try positions, prune attacks, back up.")}]},
             [P("Há uma escolha local provadamente segura?", "Is there a provably safe local choice?"),
              P("A resposta se escreve com respostas menores que se repetem?", "Is the answer written with smaller, repeating answers?"),
              P("Exemplo resolvido: palestras → guloso; troco → PD; rainhas → backtracking.", "Worked example: talks → greedy; change → DP; queens → backtracking.")],
             P("Estratégia certa = entender a estrutura do problema.", "The right strategy = understanding the problem's structure.")),
    ],
}

# ===================================================================================================
# MUNDO 12 · PROVA (Fossa)
# ===================================================================================================
COD_INV = linhas((0, "menor ← lista[0]", "smallest ← list[0]"), (0, "para i de 1 até n − 1:", "for i from 1 to n − 1:"), (1, "se lista[i] < menor: menor ← lista[i]", "if list[i] < smallest: smallest ← list[i]"), (0, "devolva menor", "return smallest"))


def rastro_menor(lista):
    ps, v = [], {"i": None, "menor": lista[0]}
    ps.append(passo(0, v, f"menor começa com {lista[0]}: é o menor de lista[0..0].", f"smallest starts at {lista[0]}: it's the smallest of list[0..0]."))
    for i in range(1, len(lista)):
        v["i"] = i
        ps.append(passo(1, v, f"Volta com i = {i}. Invariante: menor é o menor de lista[0..{i - 1}].", f"Pass with i = {i}. Invariant: smallest is the smallest of list[0..{i - 1}]."))
        if lista[i] < v["menor"]:
            v["menor"] = lista[i]
        ps.append(passo(2, v, f"Agora menor é o menor de lista[0..{i}] = {v['menor']}.", f"Now smallest is the smallest of list[0..{i}] = {v['menor']}."))
    ps.append(passo(3, v, f"Fim do laço: o invariante vale para a lista toda. Devolve {v['menor']}.", f"Loop ended: the invariant holds for the whole list. Returns {v['menor']}."))
    return ps


R_MENOR = rastro_menor([7, 4, 9, 2, 6])
l_prova = {
    "id": "invariante-e-terminacao", "mundo": "12", "tipo": "licao", "minutos": 7, "quem": "mora",
    "titulo": P("Por que funciona: invariante e terminação", "Why it works: invariant and termination"),
    "seo": {"slug": "corretude-de-algoritmos-invariante", "titulo": P("Como provar que um algoritmo está certo: invariante de laço e terminação", "How to prove an algorithm is correct: loop invariant and termination"),
            "descricao": P("Aprenda a provar a correção de um algoritmo: invariante de laço (vale no início, se mantém e dá a resposta no fim) e terminação (uma medida que diminui sempre), com exemplos rastreados.",
                           "Learn to prove an algorithm correct: loop invariant (holds at the start, is maintained and gives the answer at the end) and termination (a measure that always decreases), with traced examples.")},
    "cartoes": [
        cartao(P("Chegamos à Fossa, o ponto mais fundo. Aqui não basta funcionar nos testes: é preciso **mostrar por que** funciona sempre. Duas perguntas: a resposta está certa quando para? E ele **para**?",
                 "We've reached the Trench, the deepest point. Here it's not enough to pass the tests: you have to **show why** it always works. Two questions: is the answer right when it stops? And does it **stop**?"), quem="mora",
               titulo=P("O fundo do mar", "The bottom of the sea")),
        cartao(P("Para a primeira, use um **invariante** (Mundo 01): uma frase que (1) vale antes do laço, (2) continua valendo depois de cada volta e (3) no fim, junto com a condição de parada, dá exatamente a resposta.",
                 "For the first, use an **invariant** (World 01): a statement that (1) holds before the loop, (2) keeps holding after each pass and (3) at the end, together with the stop condition, gives exactly the answer."),
               titulo=P("Correção", "Correctness"), codigo=COD_INV),
        cartao(P("Para a segunda, ache uma **medida** que é um inteiro ≥ 0 e **diminui** a cada volta (quantos itens faltam, fim − ini, n na recursão). Inteiro que sempre diminui e não fica negativo: uma hora acaba.",
                 "For the second, find a **measure** that's an integer ≥ 0 and **decreases** every pass (items left, end − start, n in recursion). An integer that always decreases and never goes negative: eventually it stops."), quem="octo",
               titulo=P("Terminação", "Termination"),
               termo=(P("Terminação", "Termination"), P("Garantia de que o algoritmo para; mostra-se com uma medida inteira, nunca negativa, que diminui a cada passo.", "A guarantee that the algorithm stops; shown with an integer measure, never negative, that decreases at each step."))),
    ],
    "exercicios": [
        banc(P("Rastreie o “menor da lista” e acompanhe o invariante. Octo vai pedir uma previsão.", "Trace “smallest in the list” and follow the invariant. Octo will ask for a prediction."),
             {"tipo": "rastrear", "codigo": COD_INV, "variaveis": ["i", "menor"], "passos": R_MENOR,
              "paradas": [{"passo": next(k for k, p in enumerate(R_MENOR) if p["vars"]["menor"] == 2), "var": "menor", "valor": 2, "fb": P("lista[3] = 2 é menor que 4.", "list[3] = 2 is smaller than 4.")}]},
             [P("Invariante: menor é o menor dos que já foram vistos.", "Invariant: smallest is the smallest of those seen so far."),
              P("Na volta i = 3, lista[3] = 2.", "On pass i = 3, list[3] = 2."),
              P("Exemplo resolvido: 7 → 4 → 4 → 2 → 2. Devolve 2.", "Worked example: 7 → 4 → 4 → 2 → 2. Returns 2.")],
             P("O invariante explica cada linha: é a prova embutida no código.", "The invariant explains every line: it's the proof built into the code.")),
        esc(P("Na busca binária (Mundo 04), qual medida prova que ela termina?", "In binary search (World 04), which measure proves it terminates?"), [
            op("O valor procurado", "The value being searched for", False, "Ele não muda.", "It doesn't change."),
            op("fim − ini + 1, o tamanho do trecho que ainda pode ter o alvo", "end − start + 1, the size of the range that could still hold the target", True, "Cada volta corta pelo menos o meio: diminui sempre, e para em 0.", "Each pass cuts at least the middle: it always decreases, and stops at 0."),
            op("O número de gavetas do arquivo, que diminui uma a cada volta do laço", "The number of drawers in the archive, which drops by one in each lap of the loop", False, "É fixo.", "It's fixed.")],
            [P("O que diminui a cada volta?", "What decreases every pass?"),
             P("ini sobe ou fim desce.", "start goes up or end goes down."),
             P("Exemplo resolvido: tamanho 15 → 7 → 3 → 1 → 0. Inteiro ≥ 0 que diminui: termina.", "Worked example: size 15 → 7 → 3 → 1 → 0. A non-negative integer that decreases: it stops.")],
            P("Ache o que encolhe: é a prova de que o laço para.", "Find what shrinks: that's the proof the loop stops.")),
        esc(P("Lia escreveu `enquanto ini < fim: meio ← (ini + fim) div 2; se alvo > lista[meio]: ini ← meio; senão: fim ← meio`. O que pode dar errado?", "Lia wrote `while start < end: mid ← (start + end) div 2; if target > list[mid]: start ← mid; else: end ← mid`. What can go wrong?"), [
            op("Nada", "Nothing", False, "Teste com ini = 3, fim = 4 e alvo grande.", "Test with start = 3, end = 4 and a large target."),
            op("Pode nunca terminar: com ini = 3 e fim = 4, meio = 3 e ini ← 3 de novo", "It may never stop: with start = 3 and end = 4, mid = 3 and start ← 3 again", True, "A medida fim − ini não diminuiu: laço infinito. Use ini ← meio + 1.", "The measure end − start didn't decrease: infinite loop. Use start ← mid + 1."),
            op("Fica rápido demais", "It gets too fast", False, "O problema é não parar.", "The problem is not stopping.")],
            [P("Simule com um trecho de 2 gavetas.", "Simulate with a 2-drawer range."),
             P("meio = (3 + 4) div 2 = 3.", "mid = (3 + 4) div 2 = 3."),
             P("Exemplo resolvido: ini fica 3 para sempre. A medida precisa diminuir em toda volta.", "Worked example: start stays 3 forever. The measure must decrease on every pass.")],
            P("Checar a terminação acha bugs que os testes felizes não pegam.", "Checking termination finds bugs that happy-path tests miss."), quem="lia"),
    ],
    "diario": P("Correção: invariante (vale antes, se mantém, dá a resposta no fim). Terminação: medida inteira ≥ 0 que diminui a cada volta.", "Correctness: invariant (holds before, is maintained, gives the answer at the end). Termination: an integer measure ≥ 0 that decreases every pass."),
}

l_borda = {
    "id": "casos-de-borda-e-testes", "mundo": "12", "tipo": "licao", "minutos": 6, "quem": "lia",
    "titulo": P("Casos de borda e testes por propriedade", "Edge cases and property-based tests"),
    "seo": {"slug": "casos-de-borda-testes-por-propriedade", "titulo": P("Casos de borda e testes por propriedade em algoritmos (aula grátis)", "Edge cases and property-based testing for algorithms (free lesson)"),
            "descricao": P("Aprenda a escolher casos de borda (vazio, um item, repetidos, extremos) e a testar propriedades que valem para qualquer entrada, como “a saída está ordenada e tem os mesmos itens”.",
                           "Learn to pick edge cases (empty, one item, duplicates, extremes) and to test properties that hold for any input, such as “the output is sorted and has the same items”.")},
    "cartoes": [
        cartao(P("Bugs moram nas **bordas**: lista vazia, um item só, todos iguais, já ordenada, invertida, números negativos, o maior valor possível. Antes de confiar, teste esses casos de propósito.",
                 "Bugs live at the **edges**: empty list, a single item, all equal, already sorted, reversed, negative numbers, the largest possible value. Before trusting, test those cases on purpose."), quem="lia",
               titulo=P("Onde moram os bugs", "Where bugs live"),
               termo=(P("Caso de borda", "Edge case"), P("Entrada nos limites do que o algoritmo aceita (vazia, um item, extremos, repetidos), onde os erros costumam aparecer.", "Input at the limits of what the algorithm accepts (empty, one item, extremes, duplicates), where errors usually show up."))),
        cartao(P("**Teste por propriedade**: em vez de escrever a resposta de cada exemplo, diga o que vale **sempre**. Para uma ordenação: a saída está em ordem e tem exatamente os mesmos itens da entrada. Depois, gere milhares de entradas aleatórias e confira.",
                 "**Property-based test**: instead of writing the answer to each example, state what **always** holds. For a sort: the output is in order and has exactly the same items as the input. Then generate thousands of random inputs and check."),
               titulo=P("Propriedades", "Properties")),
        cartao(P("Outra propriedade poderosa: compare com uma versão **simples e lenta** que você confia. Busca binária contra busca linear, por exemplo, em mil listas aleatórias.",
                 "Another powerful property: compare against a **simple, slow** version you trust. Binary search against linear search, for example, over a thousand random lists."), quem="mora",
               titulo=P("O oráculo lento", "The slow oracle")),
    ],
    "exercicios": [
        banc(P("Para testar uma função que acha o **maior** de uma lista, classifique cada entrada.", "To test a function that finds the **largest** in a list, classify each input."),
             {"tipo": "classificar", "categorias": [{"id": "borda", "texto": P("Caso de borda", "Edge case")}, {"id": "comum", "texto": P("Caso comum", "Ordinary case")}], "itens": [
                 {"texto": P("[]  (lista vazia)", "[]  (empty list)"), "certa": "borda", "fb": P("Qual é o maior de nada? A função precisa decidir.", "What's the largest of nothing? The function has to decide.")},
                 {"texto": P("[−5, −2, −9]  (todos negativos)", "[−5, −2, −9]  (all negative)"), "certa": "borda", "fb": P("Pega quem começa “maior ← 0”.", "It catches anyone who starts with “largest ← 0”.")},
                 {"texto": P("[3, 8, 5, 1]", "[3, 8, 5, 1]"), "certa": "comum", "fb": P("Lista comum, valores variados.", "An ordinary list, varied values.")},
                 {"texto": P("[7]  (um item)", "[7]  (one item)"), "certa": "borda", "fb": P("O laço nem roda.", "The loop doesn't even run.")}]},
             [P("Borda = nos limites: vazio, um, extremos.", "Edge = at the limits: empty, one, extremes."),
              P("Negativos quebram quem começa com 0.", "Negatives break anyone starting from 0."),
              P("Exemplo resolvido: vazia, negativos e um item são bordas; [3, 8, 5, 1] é comum.", "Worked example: empty, negatives and one item are edges; [3, 8, 5, 1] is ordinary.")],
             P("Um teste de borda vale por dez testes comuns.", "One edge test is worth ten ordinary ones.")),
        esc(P("Qual é uma boa **propriedade** para testar uma função `ordenar(lista)`?", "Which is a good **property** for testing a `sort(list)` function?"), [
            op("ordenar([3, 1, 2]) devolve [1, 2, 3]", "sort([3, 1, 2]) returns [1, 2, 3]", False, "Isso é um exemplo, não uma propriedade geral.", "That's an example, not a general property."),
            op("Para qualquer lista: a saída está em ordem e é uma permutação da entrada", "For any list: the output is in order and is a permutation of the input", True, "Vale sempre e pega muitos bugs (inclusive itens sumindo).", "It always holds and catches many bugs (including items vanishing)."),
            op("A saída tem o mesmo tamanho da entrada e começa pelo menor número da lista", "The output has the same size as the input and starts with its smallest number", False, "Necessário, mas fraco: [9, 9, 9] passaria.", "Necessary, but weak: [9, 9, 9] would pass.")],
            [P("Propriedade = algo que vale para toda entrada.", "Property = something true for every input."),
             P("Só “em ordem” bastaria? E se a função devolvesse []?", "Would “in order” alone be enough? What if the function returned []?"),
             P("Exemplo resolvido: “em ordem” + “mesmos itens” juntos definem ordenar.", "Worked example: “in order” + “same items” together define sorting.")],
            P("Boas propriedades descrevem o que a função é, não um exemplo do que ela faz.", "Good properties describe what the function is, not one example of what it does.")),
        esc(P("A busca binária de Lia passou em 5 testes. Mora sugere comparar com a busca linear em 10.000 listas ordenadas aleatórias. Por quê?", "Lia's binary search passed 5 tests. Mora suggests comparing it with linear search on 10,000 random sorted lists. Why?"), [
            op("Porque a linear é mais rápida", "Because linear is faster", False, "Não é; ela é simples, por isso confiável.", "It isn't; it's simple, which is why it's trustworthy."),
            op("Porque a linear é simples o bastante para servir de referência, e milhares de casos aleatórios acham as bordas que ninguém pensou", "Because linear is simple enough to serve as a reference, and thousands of random cases find the edges nobody thought of", True, "Oráculo confiável + muitos casos = bugs aparecem.", "Trustworthy oracle + many cases = bugs show up."),
            op("Para medir qual das duas é mais rápida e ficar só com ela, já que as duas dão sempre a mesma resposta em qualquer lista", "To measure which of the two is faster and keep only that one, since both always give the same answer on any list", False, "A velocidade já se sabe; o objetivo é achar respostas diferentes.", "Speed is already known; the goal is to find different answers.")],
            [P("Qual das duas é mais difícil de errar?", "Which of the two is harder to get wrong?"),
             P("5 testes cobrem quantas bordas?", "How many edges do 5 tests cover?"),
             P("Exemplo resolvido: se as duas discordarem em algum caso, a binária tem um bug, e o caso mostra qual.", "Worked example: if the two disagree on any case, the binary one has a bug, and the case shows which.")],
            P("Teste contra um oráculo simples: é como os profissionais testam algoritmos espertos.", "Test against a simple oracle: that's how professionals test clever algorithms."), quem="mora"),
    ],
    "diario": P("Bordas: vazio, um, repetidos, ordenado, invertido, negativos, extremos. Propriedades valem para qualquer entrada; compare com um oráculo simples.", "Edges: empty, one, duplicates, sorted, reversed, negatives, extremes. Properties hold for any input; compare against a simple oracle."),
}

l_tradeoffs = {
    "id": "tempo-memoria-simplicidade", "mundo": "12", "tipo": "licao", "minutos": 6, "quem": "octo",
    "titulo": P("Tempo, memória e simplicidade", "Time, memory and simplicity"),
    "seo": {"slug": "tempo-memoria-trade-offs-algoritmos", "titulo": P("Trade-offs em algoritmos: tempo, memória e simplicidade", "Algorithm trade-offs: time, memory and simplicity"),
            "descricao": P("Aprenda a pesar tempo, memória e simplicidade ao escolher um algoritmo: trocar memória por velocidade, quando a solução simples basta e como o tamanho real dos dados decide.",
                           "Learn to weigh time, memory and simplicity when choosing an algorithm: trading memory for speed, when the simple solution is enough, and how the real data size decides.")},
    "cartoes": [
        cartao(P("Quase toda escolha é uma troca. O hash (Mundo 06) gasta memória para consultar em O(1). A memoização (Mundo 08) gasta memória para não recalcular. O merge sort gasta memória para garantir n log n.",
                 "Almost every choice is a trade. Hashing (World 06) spends memory to look up in O(1). Memoization (World 08) spends memory to avoid recomputing. Merge sort spends memory to guarantee n log n."), quem="octo",
               titulo=P("Trocar memória por tempo", "Trading memory for time"),
               termo=(P("Trade-off", "Trade-off"), P("Troca entre qualidades: ganhar em uma (tempo) aceitando perder em outra (memória, simplicidade).", "A trade between qualities: gaining in one (time) by accepting a loss in another (memory, simplicity)."))),
        cartao(P("E a **simplicidade** conta. Com 50 itens, O(n²) são 2.500 passos: instantâneo. Um algoritmo esperto e difícil de ler pode esconder bugs que custam mais que os milissegundos que economiza.",
                 "And **simplicity** counts. With 50 items, O(n²) is 2,500 steps: instant. A clever, hard-to-read algorithm can hide bugs that cost more than the milliseconds it saves."),
               titulo=P("O simples basta?", "Is simple enough?")),
        cartao(P("A regra: meça o **tamanho real** dos dados e quantas vezes a operação roda. Otimize onde o custo aparece; no resto, prefira o que qualquer um entende.",
                 "The rule: measure the **real size** of the data and how often the operation runs. Optimize where the cost shows up; elsewhere, prefer what anyone can understand."), quem="mora",
               titulo=P("Meça antes", "Measure first")),
    ],
    "exercicios": [
        banc(P("Para cada caso, o que Mora escolheria?", "For each case, what would Mora choose?"),
             {"tipo": "classificar", "categorias": [{"id": "simples", "texto": P("A solução simples basta", "The simple solution is enough")}, {"id": "esperta", "texto": P("Vale a solução mais rápida", "The faster solution is worth it")}], "itens": [
                 {"texto": P("Ordenar os 12 mundos do mapa uma vez ao abrir o jogo", "Sort the map's 12 worlds once when the game opens"), "certa": "simples", "fb": P("12 itens, uma vez: qualquer coisa serve.", "12 items, once: anything works.")},
                 {"texto": P("Checar se um usuário existe, 50 mil vezes por segundo, entre 10 milhões", "Check whether a user exists, 50 thousand times a second, among 10 million"), "certa": "esperta", "fb": P("Muitos dados, muitas vezes: hash ou árvore.", "Lots of data, lots of times: hash or tree.")},
                 {"texto": P("Achar repetidos numa lista de 30 nomes digitados à mão", "Find duplicates in a list of 30 hand-typed names"), "certa": "simples", "fb": P("30² = 900 comparações: instantâneo.", "30² = 900 comparisons: instant.")},
                 {"texto": P("Rota mais curta num mapa de 1 milhão de cruzamentos para cada pedido de app", "Shortest route on a 1-million-intersection map for every app request"), "certa": "esperta", "fb": P("Grande e frequente: Dijkstra com heap (ou melhor).", "Big and frequent: Dijkstra with a heap (or better).")}]},
             [P("Pergunte: quantos dados e quantas vezes?", "Ask: how much data and how many times?"),
              P("Pequeno e raro: simples. Grande e frequente: rápido.", "Small and rare: simple. Big and frequent: fast."),
              P("Exemplo resolvido: 12 mundos e 30 nomes → simples; 10 milhões de usuários e 1 milhão de cruzamentos → rápido.", "Worked example: 12 worlds and 30 names → simple; 10 million users and 1 million intersections → fast.")],
             P("Complexidade importa quando n é grande ou a operação é muito repetida.", "Complexity matters when n is large or the operation repeats a lot.")),
        num(P("Um mapa de memoização guarda 1 resultado de 8 bytes para cada n até 10.000.000. Quantos **megabytes** usa, aproximadamente? (1 MB ≈ 1.000.000 bytes)", "A memoization map stores one 8-byte result for each n up to 10,000,000. About how many **megabytes** does it use? (1 MB ≈ 1,000,000 bytes)"), 80,
            [P("10.000.000 × 8 bytes.", "10,000,000 × 8 bytes."),
             P("= 80.000.000 bytes.", "= 80,000,000 bytes."),
             P("Exemplo resolvido: 80.000.000 ÷ 1.000.000 = **80** MB.", "Worked example: 80,000,000 ÷ 1,000,000 = **80** MB.")],
            P("Memória também é custo: às vezes guardar só as últimas respostas (como na escada) basta.", "Memory is a cost too: sometimes keeping only the last answers (as with the stairs) is enough."), tol=1, unidade=P("MB", "MB"),
            erros=[erro(8, "Faltou multiplicar por 10 milhões… e dividir por 1 milhão: 10 × 8.", "Recheck: 10 million × 8 bytes ÷ 1 million.")]),
        esc(P("Na escada (Mundo 11), jeitos(n) só usa as duas respostas anteriores. Como economizar memória?", "On the staircase (World 11), ways(n) only uses the two previous answers. How can you save memory?"), [
            op("Guardar a tabela inteira de 0 a n", "Store the whole table from 0 to n", False, "Funciona, mas gasta O(n) à toa.", "It works, but wastes O(n)."),
            op("Guardar só as duas últimas: O(1) de memória, mesmo tempo O(n)", "Keep only the last two: O(1) memory, same O(n) time", True, "Mesma resposta, memória mínima.", "Same answer, minimal memory."),
            op("Voltar para a recursão sem memoização", "Go back to recursion without memoization", False, "Exponencial de novo.", "Exponential again.")],
            [P("De que respostas cada passo precisa?", "Which answers does each step need?"),
             P("As outras ainda servem para alguma coisa?", "Are the others still useful for anything?"),
             P("Exemplo resolvido: a, b ← 1, 1; repita n vezes: a, b ← b, a + b. Duas variáveis.", "Worked example: a, b ← 1, 1; repeat n times: a, b ← b, a + b. Two variables.")],
            P("Às vezes dá para ganhar nas duas frentes: pense no que realmente precisa ser guardado.", "Sometimes you can win on both fronts: think about what really needs storing.")),
    ],
    "diario": P("Toda escolha troca tempo, memória e simplicidade. Meça o n real e a frequência; otimize onde dói, simplifique o resto.", "Every choice trades time, memory and simplicity. Measure the real n and frequency; optimize where it hurts, keep the rest simple."),
}

l_defender = {
    "id": "defender-uma-solucao", "mundo": "12", "tipo": "licao", "minutos": 6, "quem": "mora",
    "titulo": P("Defender uma solução com evidências", "Defending a solution with evidence"),
    "seo": {"slug": "como-explicar-um-algoritmo", "titulo": P("Como explicar e defender um algoritmo: correção, custo e limites", "How to explain and defend an algorithm: correctness, cost and limits"),
            "descricao": P("Aprenda a defender uma solução como em entrevistas e revisões de código: ideia, por que está certa, quanto custa, casos de borda testados, alternativas comparadas e limites assumidos.",
                           "Learn to defend a solution as in interviews and code reviews: the idea, why it's correct, what it costs, edge cases tested, alternatives compared and stated limits.")},
    "cartoes": [
        cartao(P("O Conselho do arquivo quer saber qual algoritmo usar nas consultas. Uma boa defesa tem cinco partes: **ideia** em uma frase, **por que está certa** (invariante, terminação), **custo** (tempo e memória), **evidências** (testes de borda, propriedade) e **alternativa** comparada.",
                 "The archive's Council wants to know which algorithm to use for lookups. A good defence has five parts: the **idea** in one sentence, **why it's correct** (invariant, termination), **cost** (time and memory), **evidence** (edge tests, properties) and an **alternative** compared."), quem="mora",
               titulo=P("As cinco partes", "The five parts")),
        cartao(P("E diga os **limites**: “exige lista ordenada”, “pesos não podem ser negativos”, “O(1) é média, não garantia”. Assumir limites não enfraquece a defesa; esconder, sim.",
                 "And state the **limits**: “requires a sorted list”, “weights can't be negative”, “O(1) is an average, not a guarantee”. Stating limits doesn't weaken the defence; hiding them does."),
               titulo=P("Limites à vista", "Limits in the open")),
    ],
    "exercicios": [
        banc(P("Monte a defesa da busca binária para o Conselho, na ordem das cinco partes.", "Build the defence of binary search for the Council, in the order of the five parts."),
             {"tipo": "ordenar", "embaralho": [3, 0, 4, 1, 2], "cartoes": [
                 {"texto": P("Ideia: abrir a gaveta do meio e descartar a metade que não pode ter o código.", "Idea: open the middle drawer and discard the half that can't hold the code."), "fb": P("Comece pela ideia em uma frase.", "Start with the idea in one sentence.")},
                 {"texto": P("Correção: invariante “se o código existe, está entre ini e fim”; termina porque fim − ini diminui.", "Correctness: invariant “if the code exists, it's between start and end”; terminates because end − start decreases."), "fb": P("Depois da ideia, por que ela está certa.", "After the idea, why it's correct.")},
                 {"texto": P("Custo: O(log n) aberturas, O(1) de memória extra.", "Cost: O(log n) openings, O(1) extra memory."), "fb": P("Custo vem depois da correção.", "Cost comes after correctness.")},
                 {"texto": P("Evidência: igual à busca linear em 10.000 listas aleatórias, incluindo vazia e um item.", "Evidence: matches linear search on 10,000 random lists, including empty and one item."), "fb": P("Evidências sustentam o que foi dito antes.", "Evidence backs up what was said before.")},
                 {"texto": P("Alternativa e limite: hash seria O(1) em média, mas não lista faixas; a binária exige o índice ordenado.", "Alternative and limit: hashing would be O(1) on average, but can't list ranges; binary search requires a sorted index."), "fb": P("Feche comparando e assumindo os limites.", "Close by comparing and stating the limits.")}]},
             [P("Ideia, correção, custo, evidência, alternativa.", "Idea, correctness, cost, evidence, alternative."),
              P("O limite vai junto com a alternativa, no fim.", "The limit goes with the alternative, at the end."),
              P("Exemplo resolvido: ideia → invariante e terminação → O(log n) → testes contra a linear → hash e o limite da ordem.", "Worked example: idea → invariant and termination → O(log n) → tests against linear → hashing and the order limit.")],
             P("Uma defesa clara é o que separa “funciona na minha máquina” de engenharia.", "A clear defence is what separates “works on my machine” from engineering.")),
        esc(P("Qual frase **enfraquece** uma defesa?", "Which sentence **weakens** a defence?"), [
            op("“Testei com lista vazia, um item e 10 mil casos aleatórios.”", "“I tested with an empty list, one item and 10 thousand random cases.”", False, "Isso é evidência concreta.", "That's concrete evidence."),
            op("“É O(1), sempre.” (sobre uma tabela hash)", "“It's O(1), always.” (about a hash table)", True, "É O(1) em média; com muitas colisões, O(n). Exagerar o custo derruba a confiança.", "It's O(1) on average; with many collisions, O(n). Overstating it destroys trust."),
            op("“Exige pesos não negativos.” (sobre Dijkstra)", "“It requires non-negative weights.” (about Dijkstra)", False, "Assumir o limite fortalece.", "Stating the limit strengthens it.")],
            [P("Qual delas promete mais do que o algoritmo entrega?", "Which one promises more than the algorithm delivers?"),
             P("Lembre do pior caso do hash.", "Remember the hash's worst case."),
             P("Exemplo resolvido: “O(1) sempre” é falso; o certo é “O(1) em média”.", "Worked example: “O(1) always” is false; the right claim is “O(1) on average”.")],
            P("Precisão vale mais que entusiasmo.", "Precision is worth more than enthusiasm.")),
        esc(P("O Conselho pergunta: “e se o índice não estiver ordenado?”. Qual a melhor resposta?", "The Council asks: “what if the index isn't sorted?”. What's the best answer?"), [
            op("“Isso nunca acontece.”", "“That never happens.”", False, "Sem garantia, é aposta.", "Without a guarantee, it's a bet."),
            op("“Então a binária pode errar sem aviso. Garantimos a ordem na inserção (ou usamos uma árvore balanceada) e testamos essa propriedade.”", "“Then binary search can fail silently. We guarantee order on insertion (or use a balanced tree) and test that property.”", True, "Reconhece o limite, mostra a proteção e a evidência.", "It acknowledges the limit, shows the safeguard and the evidence."),
            op("“Aí troca para a linear e pronto: com 1 milhão de registros quase não há diferença, e assim ninguém precisa se preocupar com a ordem deles.”", "“Then we switch to linear and that's it: with 1 million records there's hardly any difference, and nobody has to worry about order.”", False, "Possível, mas joga fora o ganho sem discutir a causa.", "Possible, but throws away the gain without addressing the cause.")],
            [P("Uma boa resposta reconhece o problema.", "A good answer acknowledges the problem."),
             P("E propõe como garantir a pré-condição.", "And proposes how to guarantee the precondition."),
             P("Exemplo resolvido: pré-condição falsa → resposta errada; garanta a ordem e teste.", "Worked example: false precondition → wrong answer; guarantee order and test it.")],
            P("Defender bem é saber onde a solução quebra e como protegê-la.", "Defending well is knowing where the solution breaks and how to protect it."), quem="mora"),
    ],
    "diario": P("Defesa: ideia, correção (invariante + terminação), custo, evidências (bordas, propriedades, oráculo), alternativa e limites assumidos.", "Defence: idea, correctness (invariant + termination), cost, evidence (edges, properties, oracle), alternative and stated limits."),
}

d_proof = {
    "id": "desafio-a-fossa", "mundo": "12", "tipo": "desafio", "minutos": 8, "quem": "mora",
    "titulo": P("Desafio: a defesa no labirinto", "Challenge: the defence in the labyrinth"),
    "exercicios": [
        esc(P("Octo propõe: “Para achar o caminho mais rápido entre duas câmaras, uso BFS”. Os túneis têm tempos diferentes. Qual crítica é a mais certeira?", "Octo proposes: “To find the fastest path between two chambers, I'll use BFS”. Tunnels have different times. Which critique is most on point?"), [
            op("BFS é lenta", "BFS is slow", False, "BFS é O(V + A), rápida; o problema é outro.", "BFS is O(V + E), fast; the problem is something else."),
            op("BFS minimiza túneis, não tempo: com pesos diferentes, use Dijkstra (pesos não negativos)", "BFS minimizes tunnels, not time: with different weights, use Dijkstra (non-negative weights)", True, "Correção primeiro: o algoritmo otimiza a coisa errada.", "Correctness first: the algorithm optimizes the wrong thing."),
            op("BFS não funciona com ciclos: ela ficaria presa entre as duas câmaras; use uma DFS no lugar", "BFS doesn't work with cycles: it would get stuck between the two chambers; use a DFS instead", False, "Funciona, com marcas.", "It does, with marks.")],
            [P("O que a BFS minimiza?", "What does BFS minimize?"),
             P("O que o problema pede?", "What does the problem ask for?"),
             P("Exemplo resolvido: pede tempo; BFS dá número de túneis. Dijkstra.", "Worked example: it asks for time; BFS gives the number of tunnels. Dijkstra.")],
            P("A primeira pergunta de qualquer revisão: ele resolve o problema certo?", "The first question of any review: does it solve the right problem?")),
        banc(P("Classifique cada afirmação sobre os algoritmos da jornada.", "Classify each statement about the journey's algorithms."),
             {"tipo": "classificar", "categorias": [{"id": "v", "texto": P("Verdadeira", "True")}, {"id": "f", "texto": P("Falsa", "False")}], "itens": [
                 {"texto": P("Busca binária funciona em qualquer lista.", "Binary search works on any list."), "certa": "f", "fb": P("Só em lista ordenada.", "Only on a sorted list.")},
                 {"texto": P("Merge sort é O(n log n) mesmo no pior caso.", "Merge sort is O(n log n) even in the worst case."), "certa": "v", "fb": P("Sempre divide ao meio.", "It always halves.")},
                 {"texto": P("Quicksort é O(n log n) no pior caso.", "Quicksort is O(n log n) in the worst case."), "certa": "f", "fb": P("Pior caso O(n²), com pivô ruim.", "Worst case O(n²), with a bad pivot.")},
                 {"texto": P("Consulta em tabela hash é O(1) em média.", "Hash table lookup is O(1) on average."), "certa": "v", "fb": P("Em média; com colisões demais, piora.", "On average; with too many collisions, it degrades.")},
                 {"texto": P("O guloso sempre dá a resposta ótima.", "Greedy always gives the optimal answer."), "certa": "f", "fb": P("Moedas 1, 3, 4 e a mochila provam o contrário.", "The 1, 3, 4 coins and the knapsack prove otherwise.")}]},
             [P("Lembre das pré-condições e dos piores casos.", "Remember the preconditions and worst cases."),
              P("“Sempre” e “qualquer” costumam ser armadilhas.", "“Always” and “any” are often traps."),
              P("Exemplo resolvido: F, V, F, V, F.", "Worked example: F, T, F, T, F.")],
             P("Saber os limites é saber os algoritmos.", "Knowing the limits is knowing the algorithms.")),
        banc(P("Última comporta: ordene a defesa final do projeto do arquivo.", "Last floodgate: order the final defence of the archive project."),
             {"tipo": "ordenar", "embaralho": [2, 4, 0, 3, 1], "cartoes": [
                 {"texto": P("Problema: consultar etiquetas e listar faixas de códigos.", "Problem: look up labels and list code ranges."), "fb": P("Primeiro, o problema que se está resolvendo.", "First, the problem being solved.")},
                 {"texto": P("Solução: árvore de busca balanceada.", "Solution: balanced search tree."), "fb": P("Depois do problema, a solução.", "After the problem, the solution.")},
                 {"texto": P("Por que está certa: invariante “esquerda menor, direita maior” mantido nas rotações.", "Why it's correct: invariant “left smaller, right larger” kept through rotations."), "fb": P("Correção logo após a solução.", "Correctness right after the solution.")},
                 {"texto": P("Custo: buscar, inserir e remover em O(log n); faixa em O(log n + k).", "Cost: search, insert and remove in O(log n); range in O(log n + k)."), "fb": P("Custo depois da correção.", "Cost after correctness.")},
                 {"texto": P("Comparação e limites: hash consulta mais rápido em média, mas não lista faixas; a árvore usa mais memória por item.", "Comparison and limits: hashing looks up faster on average, but can't list ranges; the tree uses more memory per item."), "fb": P("Feche com alternativa e limites.", "Close with the alternative and limits.")}]},
             [P("Problema → solução → correção → custo → alternativa.", "Problem → solution → correctness → cost → alternative."),
              P("O invariante sustenta a correção.", "The invariant backs up correctness."),
              P("Exemplo resolvido: problema, árvore balanceada, invariante, O(log n), hash como alternativa.", "Worked example: problem, balanced tree, invariant, O(log n), hashing as the alternative.")],
             P("Você desceu do recife à fossa: de passos precisos a defender soluções. O arquivo está todo aceso.", "You went down from the reef to the trench: from precise steps to defending solutions. The archive is fully lit.")),
    ],
}

CORES = {"09": "#F07FA8", "10": "#F2A65A", "11": "#8FA6F7", "12": "#C9A0F0"}
TEMAS = {
    "09": (P("Árvores", "Trees"), P("No Bosque de corais, cada galho se divide em outros. Aqui você aprende a percorrer, buscar e manter árvores baixas, e a atender o reparo mais urgente primeiro.",
                                    "In the Coral grove, every branch splits into others. Here you learn to walk, search and keep trees short, and to handle the most urgent repair first.")),
    "10": (P("Grafos", "Graphs"), P("As Fontes termais formam uma rede de túneis com mão dupla, mão única e tempos de nado. Mapeie os oito braços do labirinto e ache a rota mais curta.",
                                     "The Hot springs form a network of two-way and one-way tunnels with swim times. Map the labyrinth's eight arms and find the shortest route.")),
    "11": (P("Estratégias", "Strategies"), P("Na Planície abissal, a expedição tem carga limitada e pouco tempo. Escolher agora, guardar respostas ou tentar e voltar: cada problema pede uma estratégia.",
                                              "On the Abyssal plain, the expedition has limited cargo and little time. Choose now, store answers, or try and back up: each problem calls for a strategy.")),
    "12": (P("Prova", "Proof"), P("Na Fossa, o ponto mais fundo, não basta funcionar: é preciso mostrar por quê. Invariantes, bordas, custos e uma defesa que o Conselho do arquivo aceite.",
                                   "In the Trench, the deepest point, working isn't enough: you have to show why. Invariants, edges, costs and a defence the archive's Council will accept.")),
}
assert guloso_razao(CAP_11D, CARGA_11D) < melhor_mochila(CAP_11D, CARGA_11D)  # o desafio precisa mostrar o guloso falhando
LICOES = {"09": [l_arvore, l_percursos, l_abb, l_heap], "10": [l_grafos, l_bfs, l_dfs, l_dijkstra],
          "11": [l_guloso, l_falha, l_pd, l_backtracking], "12": [l_prova, l_borda, l_tradeoffs, l_defender]}
DESAFIOS = {"09": d_trees, "10": d_graphs, "11": d_strategies, "12": d_proof}
