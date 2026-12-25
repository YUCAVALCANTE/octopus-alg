from .base import *
from .a09_uniao import UNA

KRUSKAL = UNA + """
função rede_minima(n, arestas):
  pai ← []; tam ← lista(n, 1); total ← 0
  para i de 0 até n - 1: acrescente(pai, i)
  para cada c, a, b em ordenada(arestas):
    se una(pai, tam, a, b): total ← total + c
  devolva total
"""

M = missao(
    "a10", "10", "torres", 55,
    ("A rede mais barata", "The cheapest network"),
    ("Ligar tudo gastando o mínimo, por dois caminhos diferentes, e entender por que escolher sempre o mais barato dá certo aqui.", "Connect everything at minimum cost, in two different ways, and understand why always picking the cheapest works here."),
    [("Oito torres de luz precisam de energia. Cada par vizinho tem um orçamento para o cabo, e basta que todas fiquem ligadas, direta ou indiretamente. Qual é a obra mais barata?", "Eight light towers need power. Each neighbouring pair has a quote for the cable, and all that matters is that every tower ends up connected, directly or not. What is the cheapest job?"),
     ("Com 8 torres e 16 cabos possíveis, há milhares de redes diferentes. No Mundo 11 você viu o guloso falhar com moedas. Aqui ele acerta sempre, e dá para provar.", "With 8 towers and 16 possible cables there are thousands of different networks. In World 11 you saw greedy fail with coins. Here it is always right, and that can be proved.")],
    [sub("Uma árvore, e nada mais", "A tree, and nothing more"),
     tx("A rede mais barata nunca tem ciclo: num ciclo dá para tirar um cabo e todos continuam ligados. Sem ciclo e com tudo ligado, ela é uma **árvore**, com exatamente `n - 1` cabos. O nome completo é árvore geradora mínima.", "The cheapest network never has a cycle: in a cycle you can remove a cable and everyone stays connected. With no cycle and everything connected, it is a **tree**, with exactly `n - 1` cables. The full name is minimum spanning tree."),
     sub("Por que o mais barato é seguro", "Why the cheapest is safe"),
     tx("Separe as torres em dois lados, de qualquer jeito. Alguma ligação tem de atravessar. Seja `e` o cabo **mais barato** entre os que atravessam. Se uma rede ótima não usa `e`, coloque-o: fecha-se um ciclo, que atravessa a divisa também por outro cabo, igual ou mais caro. Tire esse outro. A rede continua ligando tudo e não ficou mais cara. Então sempre existe uma rede ótima com `e`.", "Split the towers into two sides, any way you like. Some link has to cross. Let `e` be the **cheapest** cable among those that cross. If an optimal network doesn't use `e`, add it: a cycle closes, and it crosses the border through some other cable too, which costs the same or more. Remove that other one. The network still connects everything and got no more expensive. So there is always an optimal network with `e`."),
     exemplo("""
função travessias(arestas, dentro):
  saida ← []
  para cada c, a, b em arestas:
    se (a em dentro) ≠ (b em dentro): acrescente(saida, [c, a, b])
  devolva saida
""", "travessias([[4, 0, 1], [2, 1, 2], [7, 0, 2], [3, 2, 3]], [0, 1])", "Cada aresta é `[custo, a, b]`. Atravessa quem tem **uma** ponta de cada lado.", "Each edge is `[cost, a, b]`. It crosses if it has **one** end on each side.", desenho={"tipo": "grafo", "de": "arestas"}),
     nota("Kruskal e Prim usam essa mesma prova. Kruskal olha todos os cabos do mais barato ao mais caro. Prim cresce uma rede só, a partir de uma torre.", "Kruskal and Prim both use this same proof. Kruskal looks at all the cables from cheapest to dearest. Prim grows a single network, starting from one tower.")],
    [programa(
        ("O cabo mais barato que atravessa", "The cheapest cable across"),
        ("`mais_barata(arestas, dentro)` recebe as arestas `[custo, a, b]` e a lista das torres que já estão na rede. Devolva a aresta de menor custo com **exatamente uma** ponta dentro, ou `nada` se nenhuma atravessa. As provas não usam custos empatados.", "`cheapest(edges, inside)` takes the edges `[cost, a, b]` and the list of towers already in the network. Return the lowest-cost edge with **exactly one** end inside, or `none` if none crosses. The tests use no tied costs."),
        """
função mais_barata(arestas, dentro):
  melhor ← nada
  devolva melhor
""", """
função mais_barata(arestas, dentro):
  melhor ← nada
  para cada c, a, b em arestas:
    se (a em dentro) ≠ (b em dentro):
      se melhor = nada ou c < melhor[0]: melhor ← [c, a, b]
  devolva melhor
""", "mais_barata",
        [caso("a mais barata está dentro", "the cheapest is inside", "[[1, 0, 1], [5, 1, 2], [4, 0, 3]], [0, 1]"), caso("ponta dentro em segundo", "inside end comes second", "[[3, 2, 0], [6, 0, 1]], [0]"), caso("a mais barata está longe", "the cheapest is far away", "[[1, 2, 3], [2, 0, 1], [6, 1, 2]], [0, 1]"), caso("nenhuma atravessa", "none crosses", "[[2, 0, 1], [3, 2, 3]], [0, 1]"), caso("sem arestas", "no edges", "[], [0]")],
        [("Duas perguntas por aresta: `a em dentro` e `b em dentro`. Que combinações interessam?", "Two questions per edge: `a in inside` and `b in inside`. Which combinations matter?"), ("Atravessa quando as respostas são **diferentes**: `(a em dentro) ≠ (b em dentro)`.", "It crosses when the answers are **different**: `(a in inside) ≠ (b in inside)`."), ("Guarde a melhor até agora, começando em `nada`: `se melhor = nada ou c < melhor[0]`.", "Keep the best so far, starting at `none`: `if best = none or c < best[0]`.")],
        ("Se você repetir isso `n - 1` vezes, pondo para dentro a torre alcançada, já tem o algoritmo de Prim, na versão lenta. As próximas etapas fazem a mesma escolha sem reler todas as arestas.", "If you repeat this `n - 1` times, bringing in the tower you reached, you already have Prim's algorithm, in its slow version. The next stages make the same choice without rereading every edge."),
        erradas=[errada("""
função mais_barata(arestas, dentro):
  melhor ← nada
  para cada c, a, b em arestas:
    se melhor = nada ou c < melhor[0]: melhor ← [c, a, b]
  devolva melhor
""", "Você pegou a mais barata de todas, mesmo que ela não atravesse. Com as duas pontas dentro, ela só fecharia um ciclo.", "You took the cheapest of all, even if it doesn't cross. With both ends inside, it would only close a cycle."),
                 errada("""
função mais_barata(arestas, dentro):
  melhor ← nada
  para cada c, a, b em arestas:
    se a em dentro e não (b em dentro):
      se melhor = nada ou c < melhor[0]: melhor ← [c, a, b]
  devolva melhor
""", "Os cabos não têm direção: a ponta de dentro pode ser a segunda.", "Cables have no direction: the inside end may be the second one."),
                 errada("""
função mais_barata(arestas, dentro):
  melhor ← nada
  para cada c, a, b em arestas:
    se a em dentro ou b em dentro:
      se melhor = nada ou c < melhor[0]: melhor ← [c, a, b]
  devolva melhor
""", "Com `ou`, passam também as arestas com as duas pontas dentro, que não levam a nenhuma torre nova.", "With `or`, edges with both ends inside also get through, and those lead to no new tower.")],
        sorteio={"g": "corte", "n": [2, 7], "vezes": 60}, exemplo="mais_barata([[1, 0, 1], [5, 1, 2], [4, 0, 3]], [0, 1])", desenho={"tipo": "grafo", "de": "arestas", "marca": "dentro"}),

     programa(
        ("Kruskal: do mais barato ao mais caro", "Kruskal: from cheapest to dearest"),
        ("`rede_minima(n, arestas)` devolve o custo total da rede mais barata que liga todas as torres. As provas garantem que dá para ligar todas. Sua `una`, da missão anterior, já está no arquivo.", "`cheapest_network(n, edges)` returns the total cost of the cheapest network that connects every tower. The tests guarantee that connecting them all is possible. Your `join`, from the previous mission, is already in the file."),
        UNA + """
função rede_minima(n, arestas):
  total ← 0
  devolva total
""", KRUSKAL, "rede_minima",
        [caso("com ciclo barato", "with a cheap cycle", "4, [[1, 0, 1], [2, 1, 2], [3, 0, 2], [9, 2, 3]]"), caso("dois cabos no mesmo par", "two cables for the same pair", "2, [[7, 0, 1], [4, 0, 1]]"), caso("uma torre", "one tower", "1, []"), caso("custos empatados", "tied costs", "3, [[2, 0, 1], [2, 1, 2], [2, 0, 2]]")],
        [("Olhe os cabos do mais barato ao mais caro. `ordenada(arestas)` compara primeiro o custo, que vem na frente.", "Look at the cables from cheapest to dearest. `sorted(edges)` compares the cost first, since it comes first."),
         ("Um cabo entra se ligar dois grupos ainda separados. Quem responde isso é o valor devolvido por `una`.", "A cable goes in if it links two groups still apart. The value returned by `join` tells you that."),
         ("Monte `pai` e `tam`, percorra `ordenada(arestas)` e some `c` só quando `una(pai, tam, a, b)` devolver verdadeiro.", "Build `parent` and `sizes`, walk `sorted(edges)` and add `c` only when `join(parent, sizes, a, b)` returns true.")],
        ("Quando um cabo liga dois grupos, ele é o mais barato entre os que saem de um deles: os mais baratos já foram olhados. É a prova do guia, aplicada a cada passo. O custo é o da ordenação: O(m log m).", "When a cable links two groups, it is the cheapest of those leaving one of them: the cheaper ones have already been looked at. It is the guide's proof, applied at every step. The cost is that of sorting: O(m log m)."),
        erradas=[errada("""
função rede_minima(n, arestas):
  total ← 0; ligadas ← 0
  para cada c, a, b em ordenada(arestas):
    se ligadas < n - 1:
      total ← total + c; ligadas ← ligadas + 1
  devolva total
""", "Você somou os `n - 1` cabos mais baratos sem olhar se fecham ciclo. Três cabos baratos entre três torres deixam a quarta no escuro.", "You added up the `n - 1` cheapest cables without checking whether they close a cycle. Three cheap cables among three towers leave the fourth in the dark."),
                 errada(UNA + """
função rede_minima(n, arestas):
  pai ← []; tam ← lista(n, 1); total ← 0
  para i de 0 até n - 1: acrescente(pai, i)
  para cada c, a, b em arestas:
    se una(pai, tam, a, b): total ← total + c
  devolva total
""", "A rede liga tudo, mas os cabos entraram na ordem em que vieram. O guloso só acerta do mais barato ao mais caro.", "The network connects everything, but the cables went in in the order they came. Greedy is only right from cheapest to dearest."),
                 errada("""
função rede_minima(n, arestas):
  dentro ← conjunto([0]); total ← 0
  repita n - 1 vezes:
    melhor ← nada
    para cada c, a, b em arestas:
      se (a em dentro) ≠ (b em dentro):
        se melhor = nada ou c < melhor[0]: melhor ← [c, a, b]
    total ← total + melhor[0]
    acrescente(dentro, melhor[1]); acrescente(dentro, melhor[2])
  devolva total
""", "Certo: é o Prim que relê todas as arestas a cada torre, `n × m`. Ordene uma vez só e use os grupos.", "Right: it is the Prim that rereads every edge for each tower, `n × m`. Sort just once and use the groups.", lenta=True)],
        sorteio={"g": "rede", "n": [1, 7], "vezes": 60}, grande={"g": "rede", "ns": [64, 256, 1024], "lim": ["nlog", 90], "nome": P("O(m log m)", "O(m log m)"), "onde": P("`m` é o número de cabos", "`m` is the number of cables")}, exemplo="rede_minima(4, [[1, 0, 1], [2, 1, 2], [3, 0, 2], [9, 2, 3]])", desenho={"tipo": "grafo", "de": "arestas"}),

     contraexemplo(
        ("Cada torre escolhe a sua", "Each tower picks its own"),
        ("Alguém simplificou: “cada torre puxa o seu cabo mais barato, e pronto”. Em muitos mapas dá certo. Escreva um mapa `n, arestas` em que essa regra **não** liga todas as torres pelo menor custo. Use de 2 a 7 torres, custos de 1 a 99, e um mapa em que seja possível ligar todas.", "Someone simplified it: “each tower pulls its own cheapest cable, and that's it”. On many maps it works. Write a map `n, edges` for which this rule does **not** connect all the towers at the lowest cost. Use 2 to 7 towers, costs from 1 to 99, and a map where connecting them all is possible."),
        [("""
função rede_minima(n, arestas):
  escolhe ← lista(n, -1)
  para i de 0 até tamanho(arestas) - 1:
    para cada x em [arestas[i][1], arestas[i][2]]:
      se escolhe[x] = -1 ou arestas[i][0] < arestas[escolhe[x]][0]: escolhe[x] ← i
  usadas ← conjunto(); total ← 0
  para cada i em escolhe:
    se i ≥ 0 e não (i em usadas):
      acrescente(usadas, i); total ← total + arestas[i][0]
  devolva total
""", "cada torre com o seu cabo mais barato", "each tower with its own cheapest cable", "Dois pares de torres muito próximas escolhem uma à outra, e ninguém paga a ligação entre os pares: a cidade fica dividida.", "Two pairs of very close towers choose each other, and nobody pays for the link between the pairs: the city stays split.")],
        KRUSKAL, "rede_minima", "4, [[1, 0, 1], [1, 2, 3], [9, 1, 2]]", "mapa_ligado",
        [("Quantos cabos a regra compra, no mínimo? Quando duas torres escolhem **o mesmo** cabo, ela compra menos.", "How many cables does the rule buy, at least? When two towers choose **the same** cable, it buys fewer."), ("Procure um mapa em que as torres formam casais: a 0 com a 1, a 2 com a 3.", "Look for a map where the towers form couples: 0 with 1, 2 with 3."), ("Dois cabos baratos, um em cada casal, e um cabo caro entre os casais. Ninguém escolhe o caro.", "Two cheap cables, one per couple, and an expensive cable between the couples. Nobody chooses the expensive one.")],
        ("Cada escolha era segura, e faltou **repetir**. Junte os grupos formados e deixe cada **grupo** escolher seu cabo mais barato para fora, até sobrar um: esse é o algoritmo de Borůvka, de 1926, o mais antigo dos três e um favorito para rodar em paralelo. Com custos empatados, ele precisa de um desempate fixo, como o número do cabo; sem isso, as escolhas podem fechar um ciclo.", "Every choice was safe; what was missing was to **repeat**. Merge the groups formed and let each **group** choose its cheapest cable going out, until one is left: that is Borůvka's algorithm, from 1926, the oldest of the three and a favourite for running in parallel. When costs tie, it needs a fixed tie-break, such as the cable's number; without one, the choices may close a cycle."),
        base="3, [[2, 0, 1], [3, 1, 2]]", fracas=["3, [[2, 0, 1], [3, 1, 2]]", "4, [[1, 0, 1], [2, 1, 2], [3, 2, 3]]"], forma=("O número de torres, uma vírgula e a lista de cabos `[custo, a, b]`.", "The number of towers, a comma and the list of cables `[cost, a, b]`.")),

     programa(
        ("Prim: crescer a partir de uma torre", "Prim: growing from one tower"),
        ("Agora o mapa chega como lista de vizinhos: `viz[x]` tem pares `[y, custo]`. Escreva `rede_prim(viz)`, que devolve o custo da rede mais barata crescendo a partir da torre 0. Use o heap pronto: `ponha(h, custo, torre)` e `tire_menor(h)`, que devolve `[custo, torre]`.", "Now the map arrives as an adjacency list: `adj[x]` has pairs `[y, cost]`. Write `prim_network(adj)`, which returns the cost of the cheapest network, growing from tower 0. Use the ready-made heap: `push(h, cost, tower)` and `pop_min(h)`, which returns `[cost, tower]`."),
        """
função rede_prim(viz):
  dentro ← conjunto(); total ← 0
  h ← heap(); ponha(h, 0, 0)
  devolva total
""", """
função rede_prim(viz):
  dentro ← conjunto(); total ← 0
  h ← heap(); ponha(h, 0, 0)
  enquanto tamanho(h) > 0:
    c, x ← tire_menor(h)
    se não (x em dentro):
      acrescente(dentro, x)
      total ← total + c
      para cada y, w em viz[x]:
        se não (y em dentro): ponha(h, w, y)
  devolva total
""", "rede_prim",
        [caso("a menor rota não serve", "the shortest route won't do", "[[[1, 2], [2, 3]], [[0, 2], [2, 2]], [[0, 3], [1, 2]]]"), caso("com ciclo", "with a cycle", "[[[1, 1], [2, 3]], [[0, 1], [2, 2]], [[1, 2], [0, 3], [3, 9]], [[2, 9]]]"), caso("uma torre", "one tower", "[[]]")],
        [("É quase o Dijkstra do Mundo 10. O que muda é o número que vai para o heap.", "It is almost the Dijkstra from World 10. What changes is the number that goes into the heap."),
         ("Tire o cabo mais barato. Se a torre já está dentro, ignore. Se não, ela entra, e os cabos dela vão para o heap.", "Take the cheapest cable. If the tower is already inside, skip it. If not, it comes in, and its cables go into the heap."),
         ("Ponha no heap só o preço do **cabo**, `ponha(h, w, y)`, sem somar o caminho desde a origem.", "Push only the price of the **cable**, `push(h, w, y)`, without adding the path from the start.")],
        ("Uma letra separa os dois algoritmos: Prim guarda `w`, Dijkstra guarda `d + w`. O primeiro minimiza a obra inteira; o segundo, a viagem de cada torre até a origem. No mesmo mapa, os dois podem dar árvores diferentes.", "A single term separates the two algorithms: Prim stores `w`, Dijkstra stores `d + w`. The first minimises the whole job; the second, each tower's trip to the source. On the same map, the two can give different trees."),
        erradas=[errada("""
função rede_prim(viz):
  dentro ← conjunto(); total ← 0; dist ← lista(tamanho(viz), infinito); dist[0] ← 0
  h ← heap(); ponha(h, 0, [0, 0])
  enquanto tamanho(h) > 0:
    d, q ← tire_menor(h)
    x ← q[0]
    se não (x em dentro):
      acrescente(dentro, x)
      total ← total + q[1]
      para cada y, w em viz[x]:
        se não (y em dentro): ponha(h, d + w, [y, w])
  devolva total
""", "Você pôs no heap a distância desde a torre 0. Isso é Dijkstra: cada torre fica perto da origem, e a obra sai mais cara.", "You pushed the distance from tower 0. That is Dijkstra: each tower ends up close to the source, and the job costs more."),
                 errada("""
função rede_prim(viz):
  dentro ← conjunto(); total ← 0
  h ← heap(); ponha(h, 0, 0)
  enquanto tamanho(h) > 0:
    c, x ← tire_menor(h)
    total ← total + c
    se não (x em dentro):
      acrescente(dentro, x)
      para cada y, w em viz[x]:
        se não (y em dentro): ponha(h, w, y)
  devolva total
""", "Uma torre pode estar no heap mais de uma vez. Some o custo só quando ela **entra**, depois de conferir `dentro`.", "A tower may be in the heap more than once. Add the cost only when it **comes in**, after checking `inside`.")],
        sorteio={"g": "rede_viz", "n": [1, 7], "vezes": 60}, grande={"g": "rede_viz", "ns": [64, 256, 1024], "lim": ["nlog", 60], "nome": P("O(m log m)", "O(m log m)"), "onde": P("`m` é o número de cabos", "`m` is the number of cables")}, exemplo="rede_prim([[[1, 2], [2, 3]], [[0, 2], [2, 2]], [[0, 3], [1, 2]]])", desenho={"tipo": "vizinhos", "de": "viz", "marca": "dentro"}),

     programa(
        ("Com k geradores", "With k generators"),
        ("A cidade comprou `k` geradores. Uma torre com gerador ilumina todas as que estiverem ligadas a ela. Escreva `com_geradores(n, arestas, k)`: o menor gasto em cabos para que nenhuma torre fique no escuro. O mapa permite ligar todas, e `k` é pelo menos 1. Monte tudo do zero.", "The city bought `k` generators. A tower with a generator lights every tower connected to it. Write `with_generators(n, edges, k)`: the lowest spending on cables such that no tower is left in the dark. The map allows connecting them all, and `k` is at least 1. Build everything from scratch."),
        """
função com_geradores(n, arestas, k):
  devolva 0
""", UNA + """
função com_geradores(n, arestas, k):
  pai ← []; tam ← lista(n, 1); total ← 0; redes ← n
  para i de 0 até n - 1: acrescente(pai, i)
  para cada c, a, b em ordenada(arestas):
    se redes ≤ k: pare
    se una(pai, tam, a, b):
      total ← total + c; redes ← redes - 1
  devolva total
""", "com_geradores",
        [caso("dois geradores", "two generators", "4, [[1, 0, 1], [2, 1, 2], [3, 0, 2], [9, 2, 3]], 2"), caso("um gerador só", "a single generator", "4, [[1, 0, 1], [2, 1, 2], [3, 0, 2], [9, 2, 3]], 1"), caso("um para cada torre", "one for each tower", "3, [[4, 0, 1], [5, 1, 2]], 3"), caso("sobram geradores", "generators to spare", "2, [[4, 0, 1]], 5")],
        [("Com `k` geradores, a cidade pode ficar dividida em até `k` redes. O que o Kruskal faz com o número de redes a cada cabo aceito?", "With `k` generators, the city can stay split into up to `k` networks. What does Kruskal do to the number of networks at each accepted cable?"),
         ("Comece com `n` redes. Cada cabo aceito tira uma. Quando dá para parar?", "Start with `n` networks. Each accepted cable removes one. When can you stop?"),
         ("É o Kruskal da etapa 2 com uma linha a mais: `se redes ≤ k: pare`, **antes** de aceitar o próximo cabo.", "It is the Kruskal from stage 2 with one more line: `if networks ≤ k: break`, **before** accepting the next cable.")],
        ("Parar o Kruskal cedo gasta o mínimo para ficar com `k` grupos e ainda deixa os grupos o mais longe possível uns dos outros. É um método clássico de agrupar dados, o da ligação simples: troque “custo do cabo” por “diferença entre dois clientes” e você separa clientes parecidos em `k` famílias.", "Stopping Kruskal early spends the least to end up with `k` groups, and it also leaves the groups as far apart as possible. It is a classic way to cluster data, called single linkage: swap “cable cost” for “difference between two customers” and you split similar customers into `k` families."),
        erradas=[errada("""
função com_geradores(n, arestas, k):
  total ← 0; usadas ← 0
  para cada c, a, b em ordenada(arestas):
    se usadas < n - k:
      total ← total + c; usadas ← usadas + 1
  devolva total
""", "São `n - k` cabos, sim, mas não os `n - k` mais baratos quaisquer: um cabo dentro de um grupo já ligado não ilumina ninguém.", "It is `n - k` cables, yes, but not just any `n - k` cheapest ones: a cable inside a connected group lights nobody."),
                 errada(KRUSKAL + """
função com_geradores(n, arestas, k):
  devolva rede_minima(n, arestas)
""", "Você ligou tudo numa rede só. Com `k` geradores, os cabos aceitos mais caros não são necessários.", "You connected everything into a single network. With `k` generators, the most expensive accepted cables are not needed."),
                 errada(UNA + """
função com_geradores(n, arestas, k):
  pai ← []; tam ← lista(n, 1); total ← 0; redes ← n
  para i de 0 até n - 1: acrescente(pai, i)
  para cada c, a, b em ordenada(arestas):
    se una(pai, tam, a, b):
      total ← total + c; redes ← redes - 1
      se redes ≤ k: pare
  devolva total
""", "A parada vem tarde: quando já há geradores para todas as torres, você ainda compra um cabo. Confira antes de unir.", "The stop comes too late: when there are already generators for every tower, you still buy a cable. Check before joining.")],
        sorteio={"g": "rede_k", "n": [1, 7], "vezes": 80}, grande={"g": "rede_k", "ns": [64, 256, 1024], "lim": ["nlog", 90], "nome": P("O(m log m)", "O(m log m)"), "onde": P("`m` é o número de cabos", "`m` is the number of cables")}, exemplo="com_geradores(4, [[1, 0, 1], [2, 1, 2], [3, 0, 2], [9, 2, 3]], 2)", sozinho=True, desenho={"tipo": "grafo", "de": "arestas"})],
    ("A rede mínima não aguenta falhas: tirar qualquer cabo divide a cidade. Redes de verdade gastam mais para ter caminhos de reserva. E ela não serve para achar a menor rota entre dois pontos.", "The minimum network can't take failures: removing any cable splits the city. Real networks spend more to have spare paths. And it is no good for finding the shortest route between two points."),
    ("Projeto de redes de água, luz e fibra, agrupamento de dados e aproximações para o problema do caixeiro-viajante, que aparece na Missão 14. Em Python, `networkx.minimum_spanning_tree` faz o trabalho.", "Designing water, power and fibre networks, clustering data and approximations for the travelling salesman problem, which shows up in Mission 14. In Python, `networkx.minimum_spanning_tree` does the job."),
    {"travessias": "crossings", "dentro": "inside", "mais_barata": "cheapest", "una": "join", "tam": "sizes", "rede_minima": "cheapest_network", "ligadas": "linked", "escolhe": "choice", "usadas": "used", "rede_prim": "prim_network", "com_geradores": "with_generators", "redes": "networks"},
    pontes=[("Lição do Mundo 11: quando o guloso falha", "World 11 lesson: when greedy fails", "#/licao/quando-o-guloso-falha"), ("Lição do Mundo 10: Dijkstra", "World 10 lesson: Dijkstra", "#/licao/dijkstra")],
)
