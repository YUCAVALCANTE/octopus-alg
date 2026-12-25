from .base import *

BF = """
função distancias(n, arestas, origem):
  dist ← lista(n, infinito)
  dist[origem] ← 0
  repita n - 1 vezes:
    para cada w, a, b em arestas:
      se dist[a] + w < dist[b]: dist[b] ← dist[a] + w
  devolva dist
"""

M = missao(
    "a11", "10", "canal", 60,
    ("Quando o peso é negativo", "When weights go negative"),
    ("Ver o Dijkstra errar, escrever o Bellman-Ford, detectar ciclos que rendem para sempre e usar isso para achar lucro no câmbio.", "Watch Dijkstra fail, write Bellman-Ford, detect cycles that pay forever and use that to find profit in currency exchange."),
    [("Nos canais de Octópolis, nadar gasta energia e algumas correntes **devolvem** energia: o custo delas é negativo. O painel de rotas usa Dijkstra e às vezes indica um caminho pior.", "In Octopolis's canals, swimming takes energy and some currents **give energy back**: their cost is negative. The route panel uses Dijkstra and sometimes suggests a worse path."),
     ("O defeito não está no código. Está na suposição por trás dele: “um caminho só pode ficar mais caro quando cresce”.", "The bug is not in the code. It is in the assumption behind it: “a path can only get more expensive as it grows”.")],
    [sub("Relaxar uma aresta", "Relaxing an edge"),
     tx("Guarde em `dist[x]` o custo do melhor caminho conhecido até `x`. Relaxar a aresta `[w, a, b]`, que vai de `a` para `b` com peso `w`, é perguntar: chegar em `b` passando por `a` é melhor? Se for, atualize.", "Keep in `dist[x]` the cost of the best known path to `x`. Relaxing the edge `[w, a, b]`, which goes from `a` to `b` with weight `w`, means asking: is it better to reach `b` through `a`? If so, update."),
     exemplo("""
função uma_rodada(n, arestas):
  dist ← lista(n, infinito); dist[0] ← 0
  para cada w, a, b em arestas:
    se dist[a] + w < dist[b]: dist[b] ← dist[a] + w
  devolva dist
""", "uma_rodada(4, [[-5, 2, 1], [2, 0, 2], [4, 0, 1], [1, 1, 3]])", "Uma rodada passa por todas as arestas, na ordem em que vieram. O melhor custo de 1 é -3, passando por 2, e uma rodada não bastou para achá-lo.", "One round goes through every edge, in the order they came. The best cost of 1 is -3, through 2, and one round wasn't enough to find it.", desenho={"tipo": "setas", "de": "arestas"}),
     sub("Quantas rodadas bastam", "How many rounds are enough"),
     tx("Depois da rodada `r`, estão certos todos os melhores caminhos de até `r` arestas, qualquer que seja a ordem delas. Um caminho sem repetir pontos tem no máximo `n - 1` arestas. Então `n - 1` rodadas bastam, e o custo é O(n × m).", "After round `r`, every best path of up to `r` edges is right, whatever order the edges come in. A path that repeats no point has at most `n - 1` edges. So `n - 1` rounds are enough, and the cost is O(n × m)."),
     nota("E se a rodada `n` ainda melhorar alguma coisa? Então existe um caminho cada vez mais barato, que só pode vir de um **ciclo negativo**: dar voltas nele rende para sempre, e “o menor caminho” deixa de existir.", "What if round `n` still improves something? Then there is a path that keeps getting cheaper, which can only come from a **negative cycle**: going round it pays forever, and “the shortest path” no longer exists.")],
    [contraexemplo(
        ("Faça o Dijkstra errar", "Make Dijkstra fail"),
        ("O Dijkstra fecha o ponto mais próximo e nunca mais volta nele. Escreva um mapa `n, arestas` em que isso dá errado, saindo do ponto 0. As arestas são `[peso, de, para]`, de mão única. Use pelo menos um peso negativo e nenhum ciclo negativo.", "Dijkstra closes the nearest point and never returns to it. Write a map `n, edges` where that goes wrong, starting from point 0. Edges are `[weight, from, to]`, one way. Use at least one negative weight and no negative cycle."),
        [("""
função menores(n, arestas):
  dist ← lista(n, infinito); dist[0] ← 0; fechado ← lista(n, falso)
  repita n vezes:
    x ← -1
    para i de 0 até n - 1:
      se não fechado[i] e dist[i] < infinito e (x = -1 ou dist[i] < dist[x]): x ← i
    se x = -1: pare
    fechado[x] ← verdadeiro
    para cada w, a, b em arestas:
      se a = x e não fechado[b] e dist[x] + w < dist[b]: dist[b] ← dist[x] + w
  devolva dist
""", "o Dijkstra do Mundo 10", "the Dijkstra from World 10", "O ponto foi fechado cedo com o caminho direto. Depois apareceu um desvio que custa mais no começo e devolve no fim, e já era tarde.", "The point was closed early with the direct path. Later a detour appeared that costs more at first and pays back at the end, and it was too late.")],
        BF.replace("distancias(n, arestas, origem)", "menores(n, arestas)").replace("dist[origem]", "dist[0]"), "menores", "3, [[2, 0, 1], [5, 0, 2], [-4, 2, 1]]", "setas_negativas",
        [("O Dijkstra só erra num ponto que ele fechou **cedo demais**. Que ponto ele fecha primeiro, depois da origem?", "Dijkstra only fails on a point it closed **too early**. Which point does it close first, after the source?"), ("Faça um ponto parecer próximo pelo caminho direto e ficar mais próximo ainda por um desvio que passa por um ponto distante.", "Make a point look close by the direct path and be closer still through a detour via a distant point."), ("Três pontos: 0→1 barato, 0→2 caro, e 2→1 bem negativo, com caro + negativo menor que barato.", "Three points: 0→1 cheap, 0→2 expensive, and 2→1 very negative, with expensive + negative less than cheap.")],
        ("Somar uma constante a todos os pesos, para acabar com os negativos, não conserta: caminhos com mais arestas recebem mais constante, e a comparação muda. É preciso outro algoritmo.", "Adding a constant to every weight, to get rid of the negatives, is no fix: paths with more edges get more of the constant, and the comparison changes. You need another algorithm."),
        base="3, [[2, 0, 1], [3, 1, 2], [-1, 0, 2]]", fracas=["3, [[2, 0, 1], [3, 1, 2], [-1, 0, 2]]", "2, [[-5, 0, 1]]"], forma=("De 2 a 6 pontos, uma vírgula e a lista de arestas `[peso, de, para]`.", "From 2 to 6 points, a comma and the list of edges `[weight, from, to]`.")),

     programa(
        ("Rodadas suficientes", "Enough rounds"),
        ("`distancias(n, arestas, origem)` devolve a lista com o menor custo da origem até cada ponto, e `infinito` para quem não se alcança. Não há ciclo negativo. As arestas podem vir em **qualquer ordem**.", "`distances(n, edges, source)` returns the list with the lowest cost from the source to each point, and `infinity` for those out of reach. There is no negative cycle. The edges may come in **any order**."),
        """
função distancias(n, arestas, origem):
  dist ← lista(n, infinito)
  dist[origem] ← 0
  para cada w, a, b em arestas:
    se dist[a] + w < dist[b]: dist[b] ← dist[a] + w
  devolva dist
""", BF, "distancias",
        [caso("arestas na pior ordem", "edges in the worst order", "4, [[1, 2, 3], [1, 1, 2], [1, 0, 1]], 0"), caso("desvio que compensa", "a detour that pays", "3, [[2, 0, 1], [5, 0, 2], [-4, 2, 1]], 0"), caso("ponto fora de alcance", "a point out of reach", "3, [[-2, 1, 2]], 0"), caso("outra origem", "another source", "3, [[4, 2, 0], [-1, 0, 1]], 2")],
        [("O programa faz uma rodada. Na ordem `2→3, 1→2, 0→1`, o que ela consegue descobrir?", "The program does one round. In the order `2→3, 1→2, 0→1`, what can it find out?"), ("Cada rodada garante mais uma aresta de caminho. Quantas arestas tem o caminho mais longo sem repetir pontos?", "Each round guarantees one more edge of the path. How many edges does the longest path without repeated points have?"), ("Ponha o laço das arestas dentro de `repita n - 1 vezes:`.", "Put the edge loop inside `repeat n - 1 times:`.")],
        ("Oito linhas, e a prova está na contagem de rodadas. Se uma rodada inteira não muda nada, dá para parar antes: em mapas comuns isso acontece cedo. O pior caso continua `n × m`, bem mais caro que o Dijkstra.", "Eight lines, and the proof lies in the number of rounds. If a whole round changes nothing, you can stop early: on ordinary maps that happens soon. The worst case is still `n × m`, far more expensive than Dijkstra."),
        erradas=[errada("""
função distancias(n, arestas, origem):
  dist ← lista(n, infinito)
  dist[origem] ← 0
  para cada w, a, b em arestas:
    se dist[a] + w < dist[b]: dist[b] ← dist[a] + w
  devolva dist
""", "Uma rodada só funciona se as arestas vierem na ordem certa por sorte. Repita a rodada.", "One round only works if the edges happen to come in the right order. Repeat the round."),
                 errada("""
função distancias(n, arestas, origem):
  dist ← lista(n, infinito)
  dist[0] ← 0
  repita n - 1 vezes:
    para cada w, a, b em arestas:
      se dist[a] + w < dist[b]: dist[b] ← dist[a] + w
  devolva dist
""", "A saída nem sempre é o ponto 0: quem começa com distância 0 é a `origem`.", "The start is not always point 0: the one that begins with distance 0 is the `source`."),
                 errada("""
função distancias(n, arestas, origem):
  dist ← lista(n, infinito)
  dist[origem] ← 0
  repita n - 1 vezes:
    para cada w, a, b em arestas:
      se dist[a] + w < dist[b]: dist[b] ← dist[a] + w
      se dist[b] + w < dist[a]: dist[a] ← dist[b] + w
  devolva dist
""", "As arestas são de mão única. Relaxando nos dois sentidos, uma corrente negativa vira um vaivém que rende sem parar.", "Edges are one way. If you relax both ways, a negative current becomes a shuttle that pays endlessly.")],
        outras=["""
função distancias(n, arestas, origem):
  dist ← lista(n, infinito); dist[origem] ← 0; mudou ← verdadeiro
  enquanto mudou:
    mudou ← falso
    para cada w, a, b em arestas:
      se dist[a] + w < dist[b]:
        dist[b] ← dist[a] + w; mudou ← verdadeiro
  devolva dist
"""],
        sorteio={"g": "setas", "n": [1, 7], "vezes": 60}, grande={"g": "setas_grande", "ns": [16, 32, 64], "lim": ["n", 25], "nome": P("O(n × m)", "O(n × m)"), "eixo": P("n × m", "n × m"), "onde": P("`m` é o número de arestas", "`m` is the number of edges")}, exemplo="distancias(4, [[1, 2, 3], [1, 1, 2], [1, 0, 1]], 0)", desenho={"tipo": "setas", "de": "arestas"}),

     programa(
        ("O ciclo que rende para sempre", "The cycle that pays forever"),
        ("`tem_ciclo(n, arestas)` devolve verdadeiro se existe algum ciclo de peso total negativo, em **qualquer** parte do mapa. Ele pode estar num canto que o ponto 0 não alcança.", "`has_cycle(n, edges)` returns true if there is any cycle with negative total weight, **anywhere** on the map. It may be in a corner that point 0 can't reach."),
        """
função tem_ciclo(n, arestas):
  dist ← lista(n, infinito); dist[0] ← 0
  repita n - 1 vezes:
    para cada w, a, b em arestas:
      se dist[a] + w < dist[b]: dist[b] ← dist[a] + w
  devolva falso
""", """
função tem_ciclo(n, arestas):
  dist ← lista(n, 0)
  repita n - 1 vezes:
    para cada w, a, b em arestas:
      se dist[a] + w < dist[b]: dist[b] ← dist[a] + w
  para cada w, a, b em arestas:
    se dist[a] + w < dist[b]: devolva verdadeiro
  devolva falso
""", "tem_ciclo",
        [caso("ciclo que rende", "a cycle that pays", "3, [[1, 0, 1], [-3, 1, 2], [1, 2, 0]]"), caso("ciclo que soma zero", "a cycle that adds to zero", "3, [[1, 0, 1], [-3, 1, 2], [2, 2, 0]]"), caso("longe do ponto 0", "far from point 0", "4, [[1, 0, 1], [-2, 2, 3], [1, 3, 2]]"), caso("negativo sem ciclo", "negative with no cycle", "2, [[-9, 0, 1]]"), caso("volta em si mesmo", "a loop on itself", "1, [[-1, 0, 0]]")],
        [("Depois de `n - 1` rodadas, tudo que é caminho já está certo. O que quer dizer uma aresta que **ainda** melhora?", "After `n - 1` rounds, every proper path is right. What does it mean if an edge **still** improves something?"),
         ("Falta uma rodada extra que só pergunta: se alguma aresta melhora, há ciclo negativo.", "One extra round is missing, which only asks: if any edge improves, there is a negative cycle."),
         ("Para enxergar os cantos, comece com **todos** em 0, como se houvesse uma origem extra ligada a todos de graça: `dist ← lista(n, 0)`.", "To see the corners, start with **every** point at 0, as if there were an extra source linked to them all for free: `dist ← list(n, 0)`.")],
        ("Começar todos em zero é um truque que vale guardar: uma origem imaginária, com arestas de peso 0 para todos. Ela não cria ciclo nenhum, e faz tudo ficar ao alcance.", "Starting everyone at zero is a trick worth keeping: an imaginary source with weight-0 edges to every point. It creates no cycle, and it puts everything within reach."),
        erradas=[errada("""
função tem_ciclo(n, arestas):
  dist ← lista(n, infinito); dist[0] ← 0
  repita n - 1 vezes:
    para cada w, a, b em arestas:
      se dist[a] + w < dist[b]: dist[b] ← dist[a] + w
  para cada w, a, b em arestas:
    se dist[a] + w < dist[b]: devolva verdadeiro
  devolva falso
""", "Você só enxerga ciclos que o ponto 0 alcança. Para o resto do mapa, `infinito` nunca melhora. Comece todos em 0.", "You only see cycles that point 0 can reach. For the rest of the map, `infinity` never improves. Start them all at 0."),
                 errada("""
função tem_ciclo(n, arestas):
  para cada w, a, b em arestas:
    se w < 0: devolva verdadeiro
  devolva falso
""", "Uma aresta negativa não é um ciclo negativo. O que importa é a **soma** da volta inteira.", "A negative edge is not a negative cycle. What matters is the **sum** all the way round."),
                 errada("""
função tem_ciclo(n, arestas):
  dist ← lista(n, 0)
  repita n - 1 vezes:
    para cada w, a, b em arestas:
      se dist[a] + w < dist[b]: dist[b] ← dist[a] + w
  para cada w, a, b em arestas:
    se dist[a] + w ≤ dist[b]: devolva verdadeiro
  devolva falso
""", "Empate não é melhora. Com `≤`, qualquer aresta de um menor caminho vira alarme falso.", "A tie is not an improvement. With `≤`, any edge on a shortest path raises a false alarm.")],
        sorteio={"g": "setas_ciclo", "n": [1, 6], "vezes": 80}, exemplo="tem_ciclo(4, [[1, 0, 1], [-2, 2, 3], [1, 3, 2]])", desenho={"tipo": "setas", "de": "arestas"}),

     programa(
        ("Mostre a rota", "Show the route"),
        ("Saber o custo não basta: o mergulhador quer o caminho. `rota(n, arestas, a, b)` devolve a lista de pontos de `a` até `b` pelo menor custo, incluindo os dois, ou `[]` se não houver caminho. Se houver empate, qualquer uma das melhores vale. Não há ciclo negativo.", "Knowing the cost is not enough: the diver wants the path. `route(n, edges, a, b)` returns the list of points from `a` to `b` at the lowest cost, both included, or `[]` if there is no path. In case of a tie, any of the best will do. There is no negative cycle."),
        """
função rota(n, arestas, a, b):
  dist ← lista(n, infinito); dist[a] ← 0
  devolva []
""", """
função rota(n, arestas, a, b):
  dist ← lista(n, infinito); dist[a] ← 0
  veio ← lista(n, -1)
  repita n - 1 vezes:
    para cada w, x, y em arestas:
      se dist[x] + w < dist[y]:
        dist[y] ← dist[x] + w; veio[y] ← x
  se dist[b] = infinito: devolva []
  caminho ← [b]
  enquanto b ≠ a:
    b ← veio[b]; acrescente(caminho, b)
  devolva invertida(caminho)
""", "rota",
        [caso("pelo desvio", "by the detour", "3, [[2, 0, 1], [5, 0, 2], [-4, 2, 1]], 0, 1"), caso("sem caminho", "no path", "3, [[1, 1, 0]], 0, 2"), caso("já chegou", "already there", "2, [[1, 0, 1]], 1, 1"), caso("três trechos", "three legs", "4, [[1, 2, 3], [1, 1, 2], [1, 0, 1], [9, 0, 3]], 0, 3")],
        [("Sempre que `dist[y]` melhora passando por `x`, anote: `veio[y] ← x`.", "Whenever `dist[y]` improves by going through `x`, write it down: `came_from[y] ← x`."),
         ("No fim, siga as anotações **de trás para a frente**: de `b` para quem trouxe a `b`, até chegar em `a`.", "At the end, follow the notes **backwards**: from `b` to whoever led to `b`, until you reach `a`."),
         ("O caminho sai invertido: use `invertida`. Antes de seguir, devolva `[]` se `dist[b] = infinito`.", "The path comes out reversed: use `reversed`. Before following it, return `[]` if `dist[b] = infinity`.")],
        ("Guardar “de onde vim” no momento da melhora serve para qualquer algoritmo que escolhe o melhor: busca em largura, Dijkstra e a programação dinâmica da Missão 13. Sem ciclo negativo, a trilha sempre termina na origem.", "Recording “where I came from” at the moment of improvement works for any algorithm that picks the best: breadth-first search, Dijkstra and the dynamic programming of Mission 13. With no negative cycle, the trail always ends at the source."),
        erradas=[errada("""
função rota(n, arestas, a, b):
  dist ← lista(n, infinito); dist[a] ← 0
  veio ← lista(n, -1)
  repita n - 1 vezes:
    para cada w, x, y em arestas:
      se dist[x] + w < dist[y]:
        dist[y] ← dist[x] + w; veio[y] ← x
  se dist[b] = infinito: devolva []
  caminho ← [b]
  enquanto b ≠ a:
    b ← veio[b]; acrescente(caminho, b)
  devolva caminho
""", "O caminho está certo, só que de trás para a frente: começa em `b`. Inverta antes de devolver.", "The path is right, only backwards: it starts at `b`. Reverse it before returning."),
                 errada("""
função rota(n, arestas, a, b):
  dist ← lista(n, infinito); dist[a] ← 0
  veio ← lista(n, -1)
  repita n - 1 vezes:
    para cada w, x, y em arestas:
      se dist[x] + w < dist[y]: dist[y] ← dist[x] + w
      se dist[x] < infinito: veio[y] ← x
  se dist[b] = infinito: devolva []
  caminho ← [b]; passos ← 0
  enquanto b ≠ a e passos < n:
    b ← veio[b]; acrescente(caminho, b); passos ← passos + 1
  devolva invertida(caminho)
""", "Você anota a origem de toda aresta, mesmo quando ela não melhora nada. Anote só junto com a melhora.", "You record the origin of every edge, even when it improves nothing. Record it only along with an improvement.")],
        confere="rota", sorteio={"g": "setas_rota", "n": [1, 7], "vezes": 80}, grande={"g": "setas_rota_grande", "ns": [16, 32, 64], "lim": ["n", 30], "nome": P("O(n × m)", "O(n × m)"), "eixo": P("n × m", "n × m"), "onde": P("`m` é o número de arestas", "`m` is the number of edges")}, exemplo="rota(3, [[2, 0, 1], [5, 0, 2], [-4, 2, 1]], 0, 1)", desenho={"tipo": "setas", "de": "arestas"}),

     programa(
        ("Lucro sem sair do lugar", "Profit without going anywhere"),
        ("Na bolsa de conchas, `taxas[i][j]` diz quantas moedas `j` você recebe por 1 moeda `i`. Às vezes uma volta por várias moedas devolve **mais** do que saiu. `ha_lucro(taxas)` devolve verdadeiro se existe alguma volta assim, de qualquer tamanho. Ignore ganhos menores que uma parte em um bilhão, que são só arredondamento.", "On the shell exchange, `rates[i][j]` says how many coins `j` you get for 1 coin `i`. Sometimes a round trip through several currencies gives back **more** than went in. `has_profit(rates)` returns true if any such round trip exists, of any length. Ignore gains smaller than one part in a billion, which are just rounding."),
        """
função ha_lucro(taxas):
  devolva falso
""", """
função ha_lucro(taxas):
  n ← tamanho(taxas)
  tenho ← lista(n, 1)
  para rodada de 1 até n:
    mudou ← falso
    para i de 0 até n - 1:
      para j de 0 até n - 1:
        se tenho[i] × taxas[i][j] > tenho[j] × 1.000000001:
          tenho[j] ← tenho[i] × taxas[i][j]; mudou ← verdadeiro
    se não mudou: devolva falso
  devolva verdadeiro
""", "ha_lucro",
        [caso("volta por três moedas", "a round trip through three currencies", "[[1, 2, 0.5], [0.4, 1, 0.6], [1.5, 0.3, 1]]"), caso("ida e volta em duas", "there and back in two", "[[1, 2], [0.6, 1]]"), caso("ninguém ganha", "nobody gains", "[[1, 2], [0.45, 1]]"), caso("uma moeda", "one currency", "[[1]]")],
        [("É a etapa 3 com outra roupa. Lá você **somava** pesos e procurava um total menor que 0. Aqui você **multiplica** taxas e procura um total maior que 1.", "It is stage 3 in other clothes. There you **added** weights and looked for a total below 0. Here you **multiply** rates and look for a total above 1."),
         ("Comece com 1 de cada moeda: `tenho ← lista(n, 1)`. Relaxar é perguntar se `tenho[i] × taxas[i][j]` é maior que `tenho[j]`.", "Start with 1 of each currency: `have ← list(n, 1)`. Relaxing means asking whether `have[i] × rates[i][j]` is greater than `have[j]`."),
         ("Faça `n` rodadas. Se alguma não muda nada, não há lucro. Se até a rodada `n` ainda muda, há. Compare com `× 1.000000001` para ignorar o arredondamento.", "Do `n` rounds. If one changes nothing, there is no profit. If even round `n` still changes something, there is. Compare with `× 1.000000001` to ignore rounding.")],
        ("O logaritmo mostra que são o mesmo problema: `log(a × b) = log a + log b`. Com peso `-log(taxa)`, um produto maior que 1 vira uma soma negativa. Reconhecer um problema conhecido em outra roupa vale mais que decorar vinte algoritmos.", "Logarithms show that they are the same problem: `log(a × b) = log a + log b`. With weight `-log(rate)`, a product above 1 becomes a negative sum. Recognising a known problem in other clothes is worth more than memorising twenty algorithms."),
        erradas=[errada("""
função ha_lucro(taxas):
  n ← tamanho(taxas)
  para i de 0 até n - 1:
    para j de 0 até n - 1:
      se taxas[i][j] × taxas[j][i] > 1.000000001: devolva verdadeiro
  devolva falso
""", "Você só testou ida e volta entre duas moedas. O lucro pode exigir uma volta por três ou mais.", "You only tested there-and-back trips between two currencies. The profit may need a round trip through three or more."),
                 errada("""
função ha_lucro(taxas):
  n ← tamanho(taxas)
  tenho ← lista(n, 0); tenho[0] ← 1
  para i de 0 até n - 1:
    para j de 0 até n - 1:
      tenho[j] ← máximo(tenho[j], tenho[i] × taxas[i][j])
  devolva tenho[0] > 1.000000001
""", "Uma rodada só, e só pela moeda 0, não acha todas as voltas. Repita e pergunte se ainda melhora.", "A single round, and only through currency 0, doesn't find every round trip. Repeat, and ask whether it still improves."),
                 errada("""
função ha_lucro(taxas):
  para cada linha em taxas:
    para cada x em linha:
      se x > 1: devolva verdadeiro
  devolva falso
""", "Uma taxa maior que 1 só diz que a outra moeda vale menos. Lucro é voltar à moeda de partida com mais.", "A rate above 1 only says the other currency is worth less. Profit means coming back to the starting currency with more.")],
        sorteio={"g": "cambio", "n": [1, 5], "vezes": 80}, grande={"g": "cambio_grande", "ns": [6, 12, 24], "lim": ["n3", 45]}, exemplo="ha_lucro([[1, 2, 0.5], [0.4, 1, 0.6], [1.5, 0.3, 1]])", sozinho=True, desenho={"de": "taxas"})],
    ("Se todos os pesos são positivos, use Dijkstra: é muito mais rápido. E, com um ciclo negativo no caminho, nenhum algoritmo dá “o menor caminho”, porque ele não existe. O máximo que se pode fazer é avisar.", "If every weight is positive, use Dijkstra: it is much faster. And with a negative cycle on the way, no algorithm gives “the shortest path”, because there isn't one. The most you can do is warn."),
    ("Protocolos de rede como o RIP usam esta ideia de rodadas entre vizinhos. A detecção de ciclo aparece em sistemas de câmbio e em prazos que se contradizem. Na bolsa de verdade, taxas e milésimos de segundo comem quase todo lucro desse tipo.", "Network protocols such as RIP use this idea of rounds between neighbours. Cycle detection shows up in currency systems and in deadlines that contradict one another. On a real exchange, fees and milliseconds eat up almost all profit of this kind."),
    {"uma_rodada": "one_round", "menores": "lowest", "fechado": "closed", "distancias": "distances", "mudou": "changed", "tem_ciclo": "has_cycle", "rota": "route", "veio": "came_from", "caminho": "path", "passos": "steps", "ha_lucro": "has_profit", "taxas": "rates", "tenho": "have", "rodada": "round", "linha": "row"},
    pontes=[("Lição do Mundo 10: Dijkstra", "World 10 lesson: Dijkstra", "#/licao/dijkstra"), ("Nautilus.math: logaritmos", "Nautilus.math: logarithms", "/nautilus-math/")],
)
