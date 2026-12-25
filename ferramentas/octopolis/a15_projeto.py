from .base import *

INDEXE = """
função indexe(docs):
  indice ← mapa()
  para i de 0 até tamanho(docs) - 1:
    para cada p em docs[i]:
      se não (p em indice): indice[p] ← []
      l ← indice[p]
      se tamanho(l) = 0 ou l[tamanho(l) - 1] ≠ i: acrescente(l, i)
  devolva indice
"""
CRUZE = """
função cruze(a, b):
  saida ← []; i ← 0; j ← 0
  enquanto i < tamanho(a) e j < tamanho(b):
    se a[i] = b[j]:
      acrescente(saida, a[i]); i ← i + 1; j ← j + 1
    senão se a[i] < b[j]: i ← i + 1
    senão: j ← j + 1
  devolva saida
"""
DIJ = """
função distancias(viz, origem):
  dist ← lista(tamanho(viz), infinito); dist[origem] ← 0
  h ← heap(); ponha(h, 0, origem)
  enquanto tamanho(h) > 0:
    d, x ← tire_menor(h)
    se d = dist[x]:
      para cada y, w em viz[x]:
        se d + w < dist[y]:
          dist[y] ← d + w; ponha(h, d + w, y)
  devolva dist
"""


def planeje(alcance=" e dist[onde[i]] < infinito", chave="[dist[onde[i]], i]", saida="acrescente(resposta, i)"):
    return f"""
função planeje(docs, onde, viz, termos, origem):
  indice ← indexe(docs)
  achados ← nada
  para cada p em termos:
    l ← []
    se p em indice: l ← indice[p]
    se achados = nada: achados ← l
    senão: achados ← cruze(achados, l)
  dist ← distancias(viz, origem)
  pares ← []
  para cada i em achados:
    se verdadeiro{alcance}: acrescente(pares, {chave})
  resposta ← []
  para cada d, i em ordenada(pares): {saida}
  devolva resposta
"""


TUDO = INDEXE + CRUZE + DIJ
BOM = TUDO + planeje().replace("se verdadeiro e ", "se ")

M = missao(
    "a15", "12", "farol", 80,
    ("O Grande Farol: índice e rotas do recife", "The Great Lighthouse: the reef's index and routes"),
    ("Projeto final: juntar índice, cruzamento de listas, menor caminho e ordenação num programa só, atacar o próprio programa e defender as escolhas.", "Final project: combine an index, list intersection, shortest path and sorting in one program, attack your own program and defend your choices."),
    [("O Grande Farol guarda diários de bordo. Cada diário fica numa gruta, e as grutas são ligadas por canais. Um mergulhador pede: “todos os diários que falam de **coral** e de **tubarão**, do mais perto para o mais longe de onde estou”.", "The Great Lighthouse looks after ships' logs. Each log is kept in a cave, and the caves are linked by canals. A diver asks: “every log that mentions **coral** and **shark**, from the nearest to the farthest from where I am”."),
     ("Ninguém vai dizer qual algoritmo usar. As três primeiras etapas são peças que você pode aproveitar; a quarta é o projeto, com o arquivo quase vazio.", "Nobody will tell you which algorithm to use. The first three stages are parts you can reuse; the fourth is the project, with an almost empty file.")],
    [sub("Antes do código: quatro perguntas", "Before the code: four questions"),
     tx("**1. O que entra e o que sai?** Escreva um exemplo pequeno e a resposta dele à mão. **2. O que se repete?** Muitas perguntas sobre os mesmos diários pedem um índice. **3. Quais são as bordas?** Palavra que ninguém usou, gruta sem canal, dois diários na mesma gruta. **4. Quanto pode custar?** Conte antes de escrever.", "**1. What goes in and what comes out?** Write a small example and work out its answer by hand. **2. What is repeated?** Many questions about the same logs call for an index. **3. What are the edges?** A word nobody used, a cave with no canal, two logs in the same cave. **4. How much may it cost?** Count before you write."),
     sub("O índice ao contrário", "The inverted index"),
     tx("O diário diz quais palavras tem. O índice diz, para cada palavra, **em quais diários** ela aparece. É o que permite responder sem reler tudo.", "The log says which words it has. The index says, for each word, **which logs** it appears in. That is what lets you answer without rereading everything."),
     exemplo("""
função procure(docs, p):
  achados ← []
  para i de 0 até tamanho(docs) - 1:
    se p em docs[i]: acrescente(achados, i)
  devolva achados
""", 'procure([["coral", "sal"], ["mar"], ["mar", "coral"]], "coral")', "Sem índice: cada pergunta relê todos os diários. Com mil perguntas por minuto, isso não se sustenta.", "Without an index: every question rereads all the logs. With a thousand questions a minute, that can't hold."),
     tab([("Peça", "Part"), ("Entra", "In"), ("Sai", "Out")], [[("`indexe(docs)`", "`index_logs(docs)`"), ("listas de palavras", "lists of words"), ("mapa: palavra → diários, em ordem", "map: word → logs, in order")], [("`cruze(a, b)`", "`intersect(a, b)`"), ("duas listas em ordem", "two sorted lists"), ("os números que estão nas duas", "the numbers in both")], [("`distancias(viz, origem)`", "`distances(adj, source)`"), ("canais e a gruta de partida", "canals and the starting cave"), ("distância até cada gruta", "distance to each cave")]], ("As três peças", "The three parts"))],
    [programa(
        ("Peça 1: o índice", "Part 1: the index"),
        ("`indexe(docs)` recebe uma lista de diários, cada um com sua lista de palavras, e devolve um mapa: para cada palavra, os números dos diários em que ela aparece, em ordem crescente e **sem repetir**.", "`index_logs(docs)` takes a list of logs, each with its list of words, and returns a map: for each word, the numbers of the logs in which it appears, in increasing order and **without repeats**."),
        """
função indexe(docs):
  indice ← mapa()
  devolva indice
""", INDEXE, "indexe",
        [caso("palavra em dois diários", "a word in two logs", '[["coral", "sal"], ["mar"], ["mar", "coral"]]'), caso("palavra repetida no mesmo", "a word repeated in one log", '[["mar", "mar", "sal"]]'), caso("diário vazio", "an empty log", '[[], ["mar"]]'), caso("nenhum diário", "no logs", "[]")],
        [("Percorra os diários pelo número e, dentro de cada um, as palavras.", "Walk through the logs by number and, inside each, the words."), ("Se a palavra ainda não está no mapa, crie uma lista **nova** para ela. Depois acrescente o número do diário.", "If the word is not in the map yet, create a **new** list for it. Then append the log's number."), ("A repetição só pode vir do mesmo diário, que seria o **último** da lista. Compare com ele antes de acrescentar.", "A repeat can only come from the same log, which would be the **last** in the list. Compare with it before appending.")],
        ("Percorrendo os diários em ordem, as listas já nascem ordenadas, e isso vai valer ouro na próxima peça. Conferir só o último evita procurar na lista inteira.", "By walking the logs in order, the lists are born sorted, and that will be worth gold in the next part. Checking only the last one avoids searching the whole list."),
        erradas=[errada("""
função indexe(docs):
  indice ← mapa()
  para i de 0 até tamanho(docs) - 1:
    para cada p em docs[i]:
      se não (p em indice): indice[p] ← []
      acrescente(indice[p], i)
  devolva indice
""", "Quando a palavra aparece duas vezes no mesmo diário, o número entra duas vezes.", "When a word appears twice in the same log, the number goes in twice."),
                 errada("""
função indexe(docs):
  indice ← mapa()
  para i de 0 até tamanho(docs) - 1:
    para cada p em docs[i]: indice[p] ← [i]
  devolva indice
""", "Cada diário apaga o anterior: só ficou o último. Crie a lista uma vez e depois acrescente.", "Each log erases the previous one: only the last remains. Create the list once and then append."),
                 errada("""
função indexe(docs):
  indice ← mapa()
  para i de 0 até tamanho(docs) - 1:
    para cada p em docs[i]:
      se não (p em indice): indice[p] ← []
      se não (i em indice[p]): acrescente(indice[p], i)
  devolva indice
""", "Certo, mas `i em indice[p]` percorre a lista inteira. Para palavras muito comuns fica quadrático. Só o último pode ser repetido.", "Right, but `i in index[p]` walks the whole list. For very common words it becomes quadratic. Only the last one can be a repeat.", lenta=True)],
        sorteio={"g": "diarios", "n": [0, 5], "vezes": 50}, grande={"g": "diarios_grandes", "ns": [64, 256, 1024], "lim": ["n", 90], "nome": P("O(p)", "O(p)"), "eixo": P("p", "p"), "onde": P("`p` é o total de palavras", "`p` is the total number of words")}, exemplo='indexe([["coral", "sal"], ["mar"], ["mar", "coral"]])', desenho={"de": "indice"}),

     programa(
        ("Peça 2: os que estão nas duas listas", "Part 2: those in both lists"),
        ("`cruze(a, b)` recebe duas listas em ordem crescente, sem repetidos, e devolve os números que estão nas **duas**, em ordem. Trabalho linear.", "`intersect(a, b)` takes two lists in increasing order, without repeats, and returns the numbers that are in **both**, in order. Linear work."),
        """
função cruze(a, b):
  saida ← []; i ← 0; j ← 0
  devolva saida
""", CRUZE, "cruze",
        [caso("alguns em comum", "some in common", "[1, 3, 5, 8], [3, 4, 8, 9]"), caso("nenhum", "none", "[1, 2], [3, 4]"), caso("uma vazia", "one empty", "[], [1]"), caso("iguais", "identical", "[2, 4], [2, 4]")],
        [("Um ponteiro em cada lista. Se os dois números são diferentes, qual deles nunca mais vai aparecer na outra?", "One pointer in each list. If the two numbers differ, which of them will never show up in the other again?"), ("O **menor** está descartado: avance o ponteiro dele.", "The **smaller** is ruled out: move its pointer."), ("Iguais: acrescente e avance os dois. O laço para quando qualquer uma acaba.", "Equal: append and move both. The loop stops when either one runs out.")],
        ("É a janela de dois ponteiros da Missão 2 em outra roupa. Cada volta descarta pelo menos um número: no máximo `tamanho(a) + tamanho(b)` voltas.", "It is the two pointers from Mission 2 in other clothes. Each pass rules out at least one number: at most `size(a) + size(b)` passes."),
        erradas=[errada("""
função cruze(a, b):
  saida ← []
  para cada x em a:
    se x em b: acrescente(saida, x)
  devolva saida
""", "Certo, mas `x em b` percorre a lista `b` para cada `x`: quadrático. As duas estão em ordem: ande com dois ponteiros.", "Right, but `x in b` walks list `b` for every `x`: quadratic. Both are sorted: move along with two pointers.", lenta=True),
                 errada("""
função cruze(a, b):
  saida ← []
  para i de 0 até mínimo(tamanho(a), tamanho(b)) - 1:
    se a[i] = b[i]: acrescente(saida, a[i])
  devolva saida
""", "Você só compara números na mesma posição. O mesmo diário pode estar em posições diferentes nas duas listas.", "You only compare numbers at the same position. The same log may be at different positions in the two lists.")],
        outras=["""
função cruze(a, b):
  tem ← conjunto(b); saida ← []
  para cada x em a:
    se x em tem: acrescente(saida, x)
  devolva saida
"""],
        sorteio={"g": "duas_sem_repetir", "n": [0, 8], "vezes": 50}, grande={"g": "duas_sem_repetir", "ns": [128, 512, 2048], "lim": ["n", 40]}, exemplo="cruze([1, 3, 5, 8], [3, 4, 8, 9])"),

     programa(
        ("Peça 3: de onde estou até cada gruta", "Part 3: from here to every cave"),
        ("`viz[x]` é a lista de canais da gruta `x`: pares `[y, distância]`, com distâncias positivas. `distancias(viz, origem)` devolve a menor distância até cada gruta, e `infinito` para as que não se alcançam. O heap está liberado.", "`adj[x]` is the list of canals from cave `x`: pairs `[y, distance]`, with positive distances. `distances(adj, source)` returns the shortest distance to each cave, and `infinity` for those out of reach. The heap is allowed."),
        """
função distancias(viz, origem):
  dist ← lista(tamanho(viz), infinito); dist[origem] ← 0
  devolva dist
""", DIJ, "distancias",
        [caso("desvio mais curto", "a shorter detour", "[[[1, 9], [2, 2]], [[0, 9], [2, 3]], [[0, 2], [1, 3]]], 0"), caso("gruta isolada", "an isolated cave", "[[[1, 4]], [[0, 4]], []], 1"), caso("uma gruta", "one cave", "[[]], 0")],
        [("Pesos positivos, uma origem só: qual algoritmo do Mundo 10 serve?", "Positive weights, a single source: which algorithm from World 10 fits?"), ("Dijkstra com heap: `ponha(h, 0, origem)`; tire a menor; relaxe os canais dela.", "Dijkstra with a heap: `push(h, 0, source)`; pop the smallest; relax its canals."), ("A mesma gruta pode estar no heap com distâncias velhas. Ignore quando o `d` retirado não é mais igual a `dist[x]`.", "The same cave may be in the heap with old distances. Skip it when the popped `d` no longer equals `dist[x]`.")],
        ("Conferir `d = dist[x]` é a remoção preguiçosa da Missão 8: o registro vencido fica no heap e é jogado fora na saída. O custo é O(m log m).", "Checking `d = dist[x]` is the lazy deletion from Mission 8: the stale record stays in the heap and is thrown away on the way out. The cost is O(m log m)."),
        erradas=[errada("""
função distancias(viz, origem):
  dist ← lista(tamanho(viz), infinito); dist[origem] ← 0
  f ← fila([origem])
  enquanto tamanho(f) > 0:
    x ← retire_frente(f)
    para cada y, w em viz[x]:
      se dist[y] = infinito:
        dist[y] ← dist[x] + w; acrescente(f, y)
  devolva dist
""", "A busca em largura acha o caminho com menos **canais**, e não o mais curto. Um desvio com mais trechos pode ser menor.", "Breadth-first search finds the path with the fewest **canals**, not the shortest. A detour with more legs may be shorter."),
                 errada("""
função distancias(viz, origem):
  dist ← lista(tamanho(viz), infinito); dist[origem] ← 0
  h ← heap(); ponha(h, 0, origem)
  enquanto tamanho(h) > 0:
    d, x ← tire_menor(h)
    para cada y, w em viz[x]:
      se w < dist[y]:
        dist[y] ← w; ponha(h, w, y)
  devolva dist
""", "Você guardou só o último canal. A distância até `y` é a distância até `x` **mais** o canal: `d + w`.", "You stored only the last canal. The distance to `y` is the distance to `x` **plus** the canal: `d + w`.")],
        sorteio={"g": "grutas_origem", "n": [1, 7], "vezes": 60}, grande={"g": "grutas_origem", "ns": [64, 256, 1024], "lim": ["nlog", 70], "nome": P("O(m log m)", "O(m log m)"), "onde": P("`m` é o número de canais", "`m` is the number of canals")}, exemplo="distancias([[[1, 9], [2, 2]], [[0, 9], [2, 3]], [[0, 2], [1, 3]]], 0)", desenho={"tipo": "vizinhos", "de": "viz"}),

     programa(
        ("O projeto: planeje o mergulho", "The project: plan the dive"),
        ("`planeje(docs, onde, viz, termos, origem)` devolve os números dos diários que têm **todas** as palavras de `termos`, do mais perto ao mais longe da gruta `origem`. O diário `i` está na gruta `onde[i]`. Empate de distância: o de menor número primeiro. Diário em gruta que não se alcança fica de fora. `termos` tem pelo menos uma palavra. Organize o arquivo como quiser.", "`plan(docs, where, adj, terms, source)` returns the numbers of the logs that contain **all** the words in `terms`, from the nearest to the farthest from cave `source`. Log `i` is in cave `where[i]`. If distances tie, the lower number goes first. A log in a cave that can't be reached is left out. `terms` has at least one word. Organise the file as you like."),
        """
função planeje(docs, onde, viz, termos, origem):
  # traga as suas peças, ou comece de outro jeito || bring your parts, or start some other way
  devolva []
""", BOM, "planeje",
        [caso("duas palavras", "two words", '[["coral", "sal"], ["mar"], ["sal", "coral"]], [0, 1, 1], [[[1, 4]], [[0, 4]]], ["coral", "sal"], 1'),
         caso("empate na mesma gruta", "a tie in the same cave", '[["mar"], ["mar"], ["mar"]], [1, 0, 1], [[[1, 2]], [[0, 2]]], ["mar"], 1'),
         caso("gruta sem canal", "a cave with no canal", '[["mar"], ["mar"]], [0, 1], [[], []], ["mar"], 0'),
         caso("palavra que ninguém usou", "a word nobody used", '[["mar"]], [0], [[]], ["mar", "lua"], 0'),
         caso("palavra pedida duas vezes", "a word asked for twice", '[["mar"], ["sal"]], [0, 0], [[]], ["mar", "mar"], 0')],
        [("Faça à mão o primeiro caso das provas. Depois liste os passos em português, sem código: achar os diários, medir as distâncias, ordenar.", "Work out the first test case by hand. Then list the steps in plain words, without code: find the logs, measure the distances, sort."),
         ("Diários: índice e cruzamento palavra por palavra. Distâncias: **uma** chamada de Dijkstra, da origem, serve para todos os diários.", "Logs: the index, then intersect word by word. Distances: **one** Dijkstra call, from the source, serves all the logs."),
         ("Para ordenar com desempate, monte pares `[distância, número]` só com os alcançáveis e use `ordenada`. A palavra que não está no índice vale lista vazia.", "To sort with the tiebreak, build pairs `[distance, number]` only for the reachable ones and use `sorted`. A word not in the index counts as an empty list.")],
        ("Cada peça é um algoritmo que você já escreveu, e o projeto é a costura. O custo total é a soma das partes: ler os textos uma vez, um Dijkstra e uma ordenação dos achados. Se as perguntas forem muitas, guarde o índice pronto entre uma e outra.", "Each part is an algorithm you have already written, and the project is the stitching. The total cost is the sum of the parts: reading the texts once, one Dijkstra and one sort of the results. If there are many questions, keep the index ready between one and the next."),
        erradas=[errada(TUDO + planeje(alcance="").replace("se verdadeiro: ", ""), "Um diário numa gruta sem caminho apareceu na resposta. Deixe de fora quem tem distância `infinito`.", "A log in a cave with no path showed up in the answer. Leave out those with distance `infinity`."),
                 errada(TUDO + planeje(chave="[dist[onde[i]], 0 - i]", saida="acrescente(resposta, 0 - i)").replace("se verdadeiro e ", "se "), "No empate de distância, o diário de **menor** número vem primeiro.", "When distances tie, the log with the **lower** number comes first."),
                 errada(TUDO + planeje(chave="[i, i]").replace("se verdadeiro e ", "se "), "Os diários são os certos, mas saíram na ordem dos números. O pedido é do mais perto para o mais longe.", "The logs are the right ones, but they came out in number order. The task asks for nearest to farthest."),
                 errada(TUDO + """
função planeje(docs, onde, viz, termos, origem):
  indice ← indexe(docs)
  achados ← conjunto()
  para cada p em termos:
    se p em indice:
      para cada i em indice[p]: acrescente(achados, i)
  dist ← distancias(viz, origem)
  pares ← []
  para cada i em achados:
    se dist[onde[i]] < infinito: acrescente(pares, [dist[onde[i]], i])
  resposta ← []
  para cada d, i em ordenada(pares): acrescente(resposta, i)
  devolva resposta
""", "Entraram diários que têm **alguma** das palavras. O pedido é que tenham **todas**.", "Logs with **any** of the words got in. The task asks for those with **all** of them."),
                 errada(TUDO + planeje().replace("se verdadeiro e ", "se ").replace("    se p em indice: l ← indice[p]\n    se achados = nada", "    se p em indice: l ← indice[p]\n    senão: l ← achados\n    se l = nada: l ← []\n    se achados = nada"), "Uma palavra que ninguém escreveu foi ignorada. Se um dos termos não existe, nenhum diário tem todos, e a resposta é vazia.", "A word nobody wrote was ignored. If one of the terms doesn't exist, no log has them all, and the answer is empty."),
                 errada(DIJ + """
função planeje(docs, onde, viz, termos, origem):
  pares ← []
  para i de 0 até tamanho(docs) - 1:
    serve ← verdadeiro
    para cada p em termos:
      se não (p em docs[i]): serve ← falso
    d ← distancias(viz, origem)[onde[i]]
    se serve e d < infinito: acrescente(pares, [d, i])
  resposta ← []
  para cada d, i em ordenada(pares): acrescente(resposta, i)
  devolva resposta
""", "Certo, mas você refaz o Dijkstra para cada diário. A origem não muda: calcule uma vez, fora do laço.", "Right, but you redo Dijkstra for every log. The source doesn't change: compute it once, outside the loop.", lenta=True)],
        outras=[DIJ + """
função planeje(docs, onde, viz, termos, origem):
  dist ← distancias(viz, origem); pares ← []
  para i de 0 até tamanho(docs) - 1:
    tem ← conjunto(docs[i]); serve ← dist[onde[i]] < infinito
    para cada p em termos: serve ← serve e p em tem
    se serve: acrescente(pares, [dist[onde[i]], i])
  resposta ← []
  para cada d, i em ordenada(pares): acrescente(resposta, i)
  devolva resposta
"""],
        sorteio={"g": "mergulho", "n": [1, 6], "vezes": 120}, grande={"g": "mergulho_grande", "ns": [32, 128, 512], "lim": ["nlog", 130], "nome": P("O(t log t)", "O(t log t)"), "onde": P("`t` é o tamanho de toda a entrada", "`t` is the size of the whole input")}, exemplo='planeje([["coral", "sal"], ["mar"], ["sal", "coral"]], [0, 1, 1], [[[1, 4]], [[0, 4]]], ["coral", "sal"], 1)', sozinho=True, desenho={"tipo": "vizinhos", "de": "viz"}),

     contraexemplo(
        ("Ataque o programa dos outros", "Attack other people's programs"),
        ("Cinco equipes entregaram o mesmo projeto, e todas dizem “funcionou no meu teste”. Escreva **até quatro** entradas, uma por linha, que juntas derrubem as cinco. Cada linha tem `docs, onde, viz, termos, origem`. Use no máximo 6 diários e 5 grutas.", "Five teams handed in the same project, and all of them say “it worked on my test”. Write **up to four** inputs, one per line, that together bring all five down. Each line has `docs, where, adj, terms, source`. Use at most 6 logs and 5 caves."),
        [(TUDO + planeje(alcance="").replace("se verdadeiro: ", ""), "equipe Bolha", "team Bubble", "Ela lista diários de grutas que não se alcançam.", "It lists logs in caves that can't be reached."),
         (TUDO + planeje(chave="[dist[onde[i]], 0 - i]", saida="acrescente(resposta, 0 - i)").replace("se verdadeiro e ", "se "), "equipe Âncora", "team Anchor", "No empate, ela põe o diário de maior número na frente.", "On a tie, it puts the log with the higher number first."),
         (TUDO + planeje().replace("se verdadeiro e ", "se ").replace("achados ← cruze(achados, l)", "achados ← l"), "equipe Remo", "team Oar", "Ela só respeita a última palavra pedida.", "It only honours the last word asked for."),
         (TUDO.replace("dist[y] ← d + w; ponha(h, d + w, y)", "dist[y] ← d + 1; ponha(h, d + 1, y)").replace("se d + w < dist[y]", "se d + 1 < dist[y]") + planeje().replace("se verdadeiro e ", "se "), "equipe Leme", "team Rudder", "Ela conta canais no lugar de somar as distâncias.", "It counts canals instead of adding distances."),
         (TUDO + planeje(alcance=" e dist[onde[i]] > 0").replace("se verdadeiro e ", "se dist[onde[i]] < infinito e "), "equipe Vela", "team Sail", "Ela esquece os diários da própria gruta de partida, que estão a distância 0.", "It forgets the logs in the starting cave itself, which are at distance 0.")],
        BOM, "planeje",
        '[["mar"], ["mar"], ["mar"]], [0, 0, 1], [[], []], ["mar"], 0\n[["mar", "sal"], ["sal"]], [0, 1], [[[1, 2]], [[0, 2]]], ["mar", "sal"], 0\n[["mar"], ["mar"]], [1, 2], [[[1, 9], [2, 2]], [[0, 9], [2, 3]], [[0, 2], [1, 3]]], ["mar"], 0', "mergulho",
        [("Volte à lista de bordas do guia: gruta sem canal, dois diários na mesma gruta, mais de uma palavra, diário na própria gruta de partida.", "Go back to the guide's list of edges: a cave with no canal, two logs in the same cave, more than one word, a log in the starting cave itself."),
         ("Uma entrada pode derrubar várias equipes. Dois diários iguais na gruta de partida e um numa gruta sem canal já pegam três.", "One input can bring down several teams. Two identical logs in the starting cave and one in a cave with no canal already catch three."),
         ("Para a equipe Leme, use um triângulo de grutas em que o canal direto é longo e o desvio é curto: `[[[1, 9], [2, 2]], [[0, 9], [2, 3]], [[0, 2], [1, 3]]]`.", "For team Rudder, use a triangle of caves where the direct canal is long and the detour is short: `[[[1, 9], [2, 2]], [[0, 9], [2, 3]], [[0, 2], [1, 3]]]`.")],
        ("Um bom conjunto de testes é pequeno e certeiro: cada entrada existe por causa de um erro que ela pega. Guarde essas entradas junto do código, e elas continuam trabalhando a cada mudança.", "A good test suite is small and sharp: each input exists because of a mistake it catches. Keep these inputs next to the code, and they go on working at every change."),
        base='[["mar"], ["sal"]], [0, 1], [[[1, 2]], [[0, 2]]], ["mar"], 1', quantas=4, fracas=['[["mar"], ["sal"]], [0, 1], [[[1, 2]], [[0, 2]]], ["mar"], 1'], forma=("Até quatro linhas. Em cada uma, os cinco valores separados por vírgula.", "Up to four lines. In each one, the five values separated by commas.")),

     decisao(
        ("Defenda a escolha", "Defend the choice"),
        ("O farol cresceu: 2 milhões de diários, que quase não mudam, e 500 perguntas por segundo, quase sempre das mesmas 12 grutas de partida. Qual proposta você leva para a reunião?", "The lighthouse has grown: 2 million logs, which hardly ever change, and 500 questions a second, almost always from the same 12 starting caves. Which proposal do you take to the meeting?"),
        [op("Montar o índice uma vez e guardar as distâncias das 12 partidas; ao mudar um diário ou um canal, refazer só o que ele afeta", "Build the index once and keep the distances for the 12 starting points; when a log or a canal changes, redo only what it affects", "O que se repete é calculado uma vez. A proposta também diz o que acontece quando os dados mudam, que é a pergunta seguinte de qualquer revisão.", "What repeats is computed once. The proposal also says what happens when the data changes, which is the next question in any review.", True),
         op("Manter o programa do projeto como está e rodá-lo inteiro a cada pergunta, porque ele já passou em todas as provas de custo", "Keep the project's program as it is and run all of it for every question, since it has already passed every cost test", "Ele é O(n log n) **por pergunta**, e refaz o índice de 2 milhões de diários 500 vezes por segundo. O custo certo de medir é o do sistema em uso.", "It is O(n log n) **per question**, and it rebuilds the index of 2 million logs 500 times a second. The cost worth measuring is that of the system in use."),
         op("Guardar pronta a resposta de cada combinação possível de palavras e partida, para que toda pergunta custe um passo só", "Store ready-made answers for every possible combination of words and starting point, so that every question costs a single step", "Com 10 mil palavras, só os pares já são 50 milhões, vezes 12 partidas. A memória e a atualização explodem.", "With 10 thousand words, the pairs alone are 50 million, times 12 starting points. Memory and updates explode.")],
        [("Separe o que muda pouco do que muda muito. O que dá para calcular uma vez e usar muitas?", "Separate what rarely changes from what changes a lot. What can be computed once and used many times?"), ("São só 12 partidas diferentes. Quantas vezes o Dijkstra precisa rodar por segundo?", "There are only 12 different starting points. How many times a second does Dijkstra need to run?"), ("Desconfie dos extremos: refazer tudo sempre, ou guardar tudo que existe.", "Be wary of extremes: redoing everything every time, or storing everything there is.")],
        ("Defender uma solução é dizer o que se repete, o que se guarda, quanto custa em tempo e em memória e o que acontece quando os dados mudam. Foi esse o caminho das quinze missões. Boa viagem.", "Defending a solution means saying what repeats, what you keep, what it costs in time and memory, and what happens when the data changes. That has been the path of all fifteen missions. Safe travels."))],
    ("O projeto trata palavras como iguais ou diferentes: “coral” e “corais” não se encontram. Buscadores de verdade tratam plurais, acentos e relevância, e guardam o índice em disco, em pedaços. A estrutura por baixo continua a mesma.", "The project treats words as either equal or different: “coral” and “corals” don't match. Real search engines deal with plurals, spelling and relevance, and keep the index on disk, in pieces. The structure underneath is still the same."),
    ("Isto é um buscador com mapa em miniatura: “restaurantes com varanda perto de mim” é a mesma pergunta. Guarde o projeto, refaça-o na linguagem que você usa e leve-o para uma conversa de emprego, com as entradas que derrubam as versões erradas.", "This is a miniature search engine with a map: “restaurants with a terrace near me” is the same question. Keep the project, redo it in the language you use and take it to a job interview, along with the inputs that break the wrong versions."),
    {"indexe": "index_logs", "docs": "docs", "indice": "index", "cruze": "intersect", "distancias": "distances", "planeje": "plan", "onde": "where", "termos": "terms", "achados": "hits", "pares": "pairs", "procure": "search", "serve": "ok", "tem": "has"},
    quem="lia", pontes=[("Lição do Mundo 12: defender uma solução", "World 12 lesson: defending a solution", "#/licao/defender-uma-solucao"), ("Coral.py: escrever isto em Python", "Coral.py: write this in Python", "/coral-py/"), ("Bison.sys: o sistema em volta", "Bison.sys: the system around it", "/bison-sys/")],
)
