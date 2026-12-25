from .base import *

COMP = """
função comprimento(rota, d):
  n ← tamanho(rota); total ← 0
  para i de 0 até n - 1:
    total ← total + d[rota[i]][rota[(i + 1) mod n]]
  devolva total
"""
VIZ = """
função vizinho(d):
  n ← tamanho(d)
  rota ← [0]; visto ← lista(n, falso); visto[0] ← verdadeiro
  repita n - 1 vezes:
    x ← rota[tamanho(rota) - 1]; melhor ← -1
    para y de 0 até n - 1:
      se não visto[y] e (melhor = -1 ou d[x][y] < d[x][melhor]): melhor ← y
    acrescente(rota, melhor); visto[melhor] ← verdadeiro
  devolva rota
"""
EXATA = COMP + """
função tente(rota, usado, custo, d, melhor):
  n ← tamanho(d); x ← rota[tamanho(rota) - 1]
  se custo ≥ melhor: devolva melhor
  se tamanho(rota) = n: devolva mínimo(melhor, custo + d[x][0])
  para y de 1 até n - 1:
    se não usado[y]:
      usado[y] ← verdadeiro; acrescente(rota, y)
      melhor ← tente(rota, usado, custo + d[x][y], d, melhor)
      retire(rota); usado[y] ← falso
  devolva melhor
"""
LINHA = """
função volta(p):
  devolva 2 × (máximo(p) - mínimo(p))
"""

M = missao(
    "a14", "11", "bussola", 65,
    ("Quando ninguém sabe resolver rápido", "When nobody knows a fast way"),
    ("Reconhecer um problema difícil de verdade, resolvê-lo exato quando é pequeno e chegar perto quando é grande, sabendo o que se perde.", "Recognise a truly hard problem, solve it exactly when it is small and get close when it is large, knowing what you give up."),
    [("O carteiro de Octópolis precisa passar uma vez em cada uma das 20 grutas e voltar para casa pelo menor caminho. São 19 × 18 × ... × 1 ÷ 2 voltas possíveis: cerca de 60 quatrilhões.", "Octopolis's mail carrier must visit each of the 20 caves once and return home by the shortest route. There are 19 × 18 × ... × 1 ÷ 2 possible tours: about 60 quadrillion."),
     ("Este é o problema do caixeiro-viajante. Ninguém no mundo conhece um algoritmo rápido que acerte sempre, e ninguém provou que ele não existe. O carteiro sai amanhã cedo mesmo assim.", "This is the travelling salesman problem. Nobody in the world knows a fast algorithm that is always right, and nobody has proved that there isn't one. The mail carrier leaves tomorrow morning all the same.")],
    [sub("Fácil de conferir, difícil de achar", "Easy to check, hard to find"),
     tx("Se alguém entrega uma rota e diz “mede menos de 100”, você confere em `n` passos. **Achar** essa rota parece exigir tentar quase tudo. Os problemas de sim ou não cuja resposta “sim” se confere rápido formam a classe **NP**. Os que se **resolvem** rápido formam a classe **P**. Se as duas são iguais é a pergunta aberta mais famosa da computação, com prêmio de um milhão de dólares.", "If someone hands you a route and says “it measures less than 100”, you check it in `n` steps. **Finding** that route seems to require trying almost everything. Yes-or-no problems whose “yes” can be checked quickly form the class **NP**. Those that can be **solved** quickly form the class **P**. Whether the two are equal is the most famous open question in computing, with a million-dollar prize."),
     tx("Alguns problemas de NP são **NP-completos**: um algoritmo rápido para um deles daria um algoritmo rápido para todos os de NP. A pergunta “existe uma volta com menos de `x`?” é um deles. Reconhecer isso no trabalho poupa meses.", "Some NP problems are **NP-complete**: a fast algorithm for one of them would give a fast algorithm for all of NP. The question “is there a tour shorter than `x`?” is one of them. Recognising this at work saves months."),
     tab([("Você precisa de...", "You need..."), ("Saída honesta", "Honest way out")], [[("resposta exata, `n` pequeno", "an exact answer, small `n`"), ("busca exaustiva com cortes", "exhaustive search with pruning")], [("algo bom, agora", "something good, now"), ("heurística: um guloso e melhorias", "a heuristic: greedy plus improvements")], [("garantia de distância do ótimo", "a guarantee of closeness"), ("algoritmo de aproximação", "an approximation algorithm")], [("um caso especial", "a special case"), ("procurar a estrutura que o torna fácil", "look for the structure that makes it easy")]], ("O que fazer diante de um problema NP-completo", "What to do when facing an NP-complete problem")),
     exemplo("""
função voltas(n):
  total ← 1
  para i de 2 até n - 1: total ← total × i
  devolva total div 2
""", "voltas(10)", "Quantas voltas diferentes há com `n` lugares, sem contar o sentido. Rode com 10, 15 e 20.", "How many different tours there are with `n` places, ignoring direction. Run it with 10, 15 and 20.")],
    [programa(
        ("Conferir é fácil", "Checking is easy"),
        ("`d[i][j]` é a distância entre as grutas `i` e `j`. `comprimento(rota, d)` devolve o tamanho da volta completa: passa pelas grutas na ordem da lista e **volta** da última para a primeira.", "`d[i][j]` is the distance between caves `i` and `j`. `length(route, d)` returns the size of the complete tour: it visits the caves in the order of the list and **returns** from the last to the first."),
        """
função comprimento(rota, d):
  total ← 0
  devolva total
""", COMP, "comprimento",
        [caso("três grutas", "three caves", "[0, 2, 1], [[0, 3, 4], [3, 0, 5], [4, 5, 0]]"), caso("duas grutas: ida e volta", "two caves: there and back", "[0, 1], [[0, 7], [7, 0]]"), caso("uma gruta", "one cave", "[0], [[0]]")],
        [("Some `d[rota[i]][rota[i + 1]]` para cada par de vizinhas. O que falta?", "Add `d[route[i]][route[i + 1]]` for each pair of neighbours. What is missing?"), ("Falta o último trecho, da última gruta para a primeira.", "The last leg is missing, from the last cave back to the first."), ("Com `(i + 1) mod n`, a vizinha da última é a de posição 0, e um laço só resolve tudo.", "With `(i + 1) mod n`, the neighbour of the last one is position 0, and a single loop handles everything.")],
        ("São `n` somas. É isto que “fácil de conferir” quer dizer: com a rota na mão, a verificação é linear, mesmo com quatrilhões de rotas possíveis.", "That is `n` additions. This is what “easy to check” means: with the route in hand, checking is linear, even with quadrillions of possible routes."),
        erradas=[errada("""
função comprimento(rota, d):
  total ← 0
  para i de 0 até tamanho(rota) - 2:
    total ← total + d[rota[i]][rota[i + 1]]
  devolva total
""", "Faltou o trecho de volta para casa, da última gruta para a primeira.", "The leg back home is missing, from the last cave to the first."),
                 errada("""
função comprimento(rota, d):
  n ← tamanho(rota); total ← 0
  para i de 0 até n - 1:
    total ← total + d[i][(i + 1) mod n]
  devolva total
""", "Você mediu a volta 0, 1, 2, 3... Use as grutas da rota: `d[rota[i]][...]`.", "You measured the tour 0, 1, 2, 3... Use the caves of the route: `d[route[i]][...]`.")],
        sorteio={"g": "rota_mapa", "n": [1, 7], "vezes": 50}, exemplo="comprimento([0, 2, 1], [[0, 3, 4], [3, 0, 5], [4, 5, 0]])", desenho={"de": "rota"}),

     programa(
        ("Sempre a mais próxima", "Always the nearest"),
        ("Uma heurística rápida: saia da gruta 0 e vá sempre para a mais próxima ainda não visitada. `vizinho(d)` devolve a rota, uma lista que começa em 0 e tem cada gruta uma vez. No empate, vá para a de **menor número**.", "A quick heuristic: leave cave 0 and always go to the nearest one not yet visited. `nearest(d)` returns the route, a list that starts at 0 and has each cave once. On a tie, go to the one with the **lowest number**."),
        """
função vizinho(d):
  rota ← [0]
  devolva rota
""", VIZ, "vizinho",
        [caso("vai e volta", "back and forth", "[[0, 2, 3, 6], [2, 0, 5, 4], [3, 5, 0, 9], [6, 4, 9, 0]]"), caso("com empate", "with a tie", "[[0, 5, 5], [5, 0, 5], [5, 5, 0]]"), caso("uma gruta", "one cave", "[[0]]")],
        [("Você precisa saber onde está e quem já visitou. Quantas vezes escolhe a próxima?", "You need to know where you are and who has been visited. How many times do you choose the next one?"), ("`repita n - 1 vezes:` procure entre as não visitadas a de menor `d[x][y]`, com `x` sendo a última da rota.", "`repeat n - 1 times:` look among the unvisited for the smallest `d[x][y]`, where `x` is the last one in the route."), ("Comece com `melhor ← -1` a cada volta e troque só quando for **menor**: assim o empate fica com o menor número.", "Start each pass with `best ← -1` and replace only when it is **smaller**: that way a tie keeps the lowest number.")],
        ("O(n²), contra quatrilhões de tentativas. Em mapas comuns, essa rota costuma ficar uns 25% acima da melhor. Mas não há garantia de ficar perto: a perda muda de mapa para mapa, e você vai desenhar um que a engana.", "O(n²), against quadrillions of attempts. On ordinary maps this route tends to be about 25% above the best. But there is no guarantee of staying close: the loss changes from map to map, and you are about to draw one that fools it."),
        erradas=[errada("""
função vizinho(d):
  n ← tamanho(d); pares ← []
  para y de 1 até n - 1: acrescente(pares, [d[0][y], y])
  rota ← [0]
  para cada c, y em ordenada(pares): acrescente(rota, y)
  devolva rota
""", "Você ordenou pela distância até a gruta 0. A mais próxima muda a cada passo: ela é medida de onde o carteiro **está**.", "You sorted by distance from cave 0. The nearest one changes at every step: it is measured from where the carrier **is**."),
                 errada(VIZ.replace("d[x][y] < d[x][melhor]", "d[x][y] ≤ d[x][melhor]"), "No empate, você ficou com a de maior número. Troque só quando for estritamente menor.", "On a tie, you kept the one with the highest number. Replace only when it is strictly smaller.")],
        sorteio={"g": "mapa", "n": [1, 7], "vezes": 60}, grande={"g": "mapa", "ns": [8, 16, 32], "lim": ["n2", 20]}, exemplo="vizinho([[0, 2, 3, 6], [2, 0, 5, 4], [3, 5, 0, 9], [6, 4, 9, 0]])", desenho={"de": "rota"}),

     contraexemplo(
        ("Desenhe um mapa que engana", "Draw a map that deceives"),
        ("Todas as grutas ficam numa **linha reta**: a entrada é a lista das posições, e o carteiro sai da primeira. A melhor volta numa linha é simples: ir até uma ponta, depois até a outra, e voltar. Escreva posições em que “sempre a mais próxima” faz uma volta **pelo menos 20% maior**. Use de 3 a 8 números inteiros diferentes.", "All the caves lie on a **straight line**: the input is the list of positions, and the carrier leaves from the first. The best tour on a line is simple: go to one end, then to the other, and come back. Write positions for which “always the nearest” makes a tour **at least 20% longer**. Use 3 to 8 different whole numbers."),
        [("""
função volta(p):
  n ← tamanho(p); x ← 0; total ← 0
  visto ← lista(n, falso); visto[0] ← verdadeiro
  repita n - 1 vezes:
    y ← -1
    para i de 0 até n - 1:
      se não visto[i] e (y = -1 ou abs(p[i] - p[x]) < abs(p[y] - p[x])): y ← i
    total ← total + abs(p[y] - p[x])
    x ← y; visto[x] ← verdadeiro
  devolva total + abs(p[x] - p[0])
""", "sempre a mais próxima", "always the nearest", "O carteiro foi para um lado, para o outro e de novo para o primeiro: passou várias vezes pelo mesmo trecho.", "The carrier went one way, then the other, then back again: the same stretch was crossed several times.")],
        LINHA, "volta", "[0, 1, -2, 4, -9]", "na_linha",
        [("Na linha, a volta ótima passa por cada trecho duas vezes. Para gastar mais, o carteiro precisa ficar indo e voltando.", "On a line, the best tour crosses each stretch twice. To spend more, the carrier has to keep going back and forth."), ("Comece no meio. Ponha a segunda gruta um pouco à direita e a terceira à esquerda, de modo que a mais próxima mude de lado a cada passo.", "Start in the middle. Put the second cave a little to the right and the third to the left, so that the nearest one switches sides at each step."), ("Cada nova gruta fica do outro lado, a cerca do dobro da distância: 0, depois 1, depois -2, depois...", "Each new cave goes on the other side, about twice as far: 0, then 1, then -2, then...")],
        ("Continue dobrando as distâncias e a perda se aproxima de um terço da melhor volta. Isso na linha, que é um mapa bonzinho. No plano existem mapas em que a razão entre as duas voltas cresce sem parar, no ritmo de `log n`. E se as distâncias não respeitarem “ir direto nunca é mais longo que passar por outro lugar”, a perda não tem limite nenhum. Uma heurística sem garantia pode ser ótima no teste de hoje e péssima no cliente de amanhã. Por isso se mede em casos parecidos com os reais.", "Keep doubling the distances and the loss approaches one third of the best tour. That is on a line, which is a gentle map. On the plane there are maps where the ratio between the two tours keeps growing, at the pace of `log n`. And if the distances break the rule “going straight is never longer than passing through somewhere else”, there is no limit to the loss at all. A heuristic with no guarantee can be great in today's test and awful with tomorrow's customer. That is why you measure on cases like the real ones."),
        base="[0, 2, 5]", confere="vinte", fracas=["[0, 2, 5]", "[0, 1, 2, 3]"], forma=("Uma lista de 3 a 8 números inteiros, com a partida em primeiro lugar.", "A list of 3 to 8 whole numbers, with the starting point first.")),

     programa(
        ("A melhor de todas, com cortes", "The best of all, with pruning"),
        ("Com até 8 grutas dá para achar a resposta **exata**. `melhor_volta(d)` devolve o comprimento da menor volta que sai de 0, passa em todas e retorna. Use a busca com retrocesso do Mundo 11. As provas têm um mapa de 8 grutas e exigem cortar os caminhos que já ficaram compridos demais.", "With up to 8 caves you can find the **exact** answer. `best_tour(d)` returns the length of the shortest tour that leaves 0, visits every cave and returns. Use the backtracking from World 11. The tests include a map with 8 caves and require you to cut paths that are already too long."),
        """
função tente(rota, usado, custo, d, melhor):
  # rota: por onde passou; custo: quanto andou; melhor: a menor volta completa até agora || route: where it has been; cost: how far; best: the shortest full tour so far
  devolva melhor

função melhor_volta(d):
  usado ← lista(tamanho(d), falso)
  devolva tente([0], usado, 0, d, infinito)
""", EXATA.replace(COMP, "") + """
função melhor_volta(d):
  usado ← lista(tamanho(d), falso)
  devolva tente([0], usado, 0, d, infinito)
""", "melhor_volta",
        [caso("quatro grutas", "four caves", "[[0, 1, 9, 9], [1, 0, 9, 1], [9, 9, 0, 1], [9, 1, 1, 0]]"), caso("três grutas", "three caves", "[[0, 3, 4], [3, 0, 5], [4, 5, 0]]"), caso("duas grutas", "two caves", "[[0, 7], [7, 0]]"), caso("uma gruta", "one cave", "[[0]]")],
        [("Se a rota já tem todas as grutas, feche a volta: `custo + d[x][0]`, com `x` sendo a última.", "If the route already has every cave, close the tour: `cost + d[x][0]`, where `x` is the last one."),
         ("Senão, para cada gruta não usada: marque, acrescente, chame `tente` com o custo novo, e **desfaça** as duas coisas depois.", "Otherwise, for each unused cave: mark it, append it, call `try_from` with the new cost, and **undo** both afterwards."),
         ("O corte vai no começo: `se custo ≥ melhor: devolva melhor`. E guarde o que volta: `melhor ← tente(...)`.", "The cut goes at the start: `if cost ≥ best: return best`. And keep what comes back: `best ← try_from(...)`.")],
        ("O corte não muda a resposta: se o começo já custa tanto quanto a melhor volta, completar só piora, porque distância não é negativa. Ele evita muito trabalho e o pior caso continua explodindo. Com 20 grutas, nem assim.", "Pruning doesn't change the answer: if the beginning already costs as much as the best tour, completing it only makes it worse, since distances are never negative. It saves a lot of work, and the worst case still explodes. With 20 caves, not even this is enough."),
        erradas=[errada("""
função tente(rota, usado, custo, d, melhor):
  n ← tamanho(d); x ← rota[tamanho(rota) - 1]
  se custo ≥ melhor: devolva melhor
  se tamanho(rota) = n: devolva mínimo(melhor, custo)
  para y de 1 até n - 1:
    se não usado[y]:
      usado[y] ← verdadeiro; acrescente(rota, y)
      melhor ← tente(rota, usado, custo + d[x][y], d, melhor)
      retire(rota); usado[y] ← falso
  devolva melhor

função melhor_volta(d):
  usado ← lista(tamanho(d), falso)
  devolva tente([0], usado, 0, d, infinito)
""", "Faltou somar a volta para casa, `d[x][0]`, quando a rota se completa.", "The way back home, `d[x][0]`, was not added when the route is complete."),
                 errada("""
função tente(rota, usado, custo, d, melhor):
  n ← tamanho(d); x ← rota[tamanho(rota) - 1]
  se custo ≥ melhor: devolva melhor
  se tamanho(rota) = n: devolva mínimo(melhor, custo + d[x][0])
  para y de 1 até n - 1:
    se não usado[y]:
      usado[y] ← verdadeiro; acrescente(rota, y)
      melhor ← tente(rota, usado, custo + d[x][y], d, melhor)
      retire(rota)
  devolva melhor

função melhor_volta(d):
  usado ← lista(tamanho(d), falso)
  devolva tente([0], usado, 0, d, infinito)
""", "Você tirou a gruta da rota e esqueceu de liberar `usado[y]`. Depois da primeira tentativa, não sobra ninguém para as outras.", "You took the cave off the route and forgot to free `used[y]`. After the first attempt, there is nobody left for the others."),
                 errada(VIZ + COMP + """
função melhor_volta(d):
  devolva comprimento(vizinho(d), d)
""", "Essa é a heurística da etapa 2: boa e rápida, e nem sempre a melhor. Aqui se pede a resposta exata.", "That is the heuristic from stage 2: good and fast, and not always the best. The exact answer is needed here."),
                 errada("""
função tente(rota, usado, custo, d, melhor):
  n ← tamanho(d); x ← rota[tamanho(rota) - 1]
  se tamanho(rota) = n: devolva mínimo(melhor, custo + d[x][0])
  para y de 1 até n - 1:
    se não usado[y]:
      usado[y] ← verdadeiro; acrescente(rota, y)
      melhor ← tente(rota, usado, custo + d[x][y], d, melhor)
      retire(rota); usado[y] ← falso
  devolva melhor

função melhor_volta(d):
  usado ← lista(tamanho(d), falso)
  devolva tente([0], usado, 0, d, infinito)
""", "Certo, mas você completa todas as 5.040 voltas. Quando o começo já custa tanto quanto a melhor, desista dele.", "Right, but you complete all 5,040 tours. When the beginning already costs as much as the best one, give up on it.", lenta=True)],
        sorteio={"g": "mapa", "n": [1, 5], "vezes": 50}, grande={"g": "mapa_cortes", "ns": [6, 7, 8], "lim": ["1", 200000], "nome": P("de uma busca com cortes", "pruned search")}, exemplo="melhor_volta([[0, 1, 9, 9], [1, 0, 9, 1], [9, 9, 0, 1], [9, 1, 1, 0]])", desenho={"de": "rota"}),

     decisao(
        ("A resposta para a chefia", "The answer for the boss"),
        ("A empresa pede: “um programa que ache a **menor** volta por 300 entregas, em 1 segundo, garantido”. O que você responde?", "The company asks: “a program that finds the **shortest** tour through 300 deliveries, in 1 second, guaranteed”. What do you answer?"),
        [op("“Preciso de um servidor maior: com 100 vezes mais velocidade, a busca exata que já temos dá conta das 300 entregas.”", "“I need a bigger server: with 100 times the speed, the exact search we already have will handle the 300 deliveries.”", "Uma máquina 100 vezes mais rápida permite acrescentar uma ou duas entregas à busca exaustiva. O problema é o crescimento, e não a velocidade.", "A machine 100 times faster lets you add one or two deliveries to the exhaustive search. The problem is the growth, not the speed."),
         op("“Garantir a melhor em 1 segundo, sempre, ninguém sabe como. Entrego uma rota boa e mostro a distância dela até um limite mínimo.”", "“Nobody knows how to guarantee the best in 1 second, every time. I'll deliver a good route and show how far it is from a lower bound.”", "Você diz o que não dá, por quê, e oferece algo útil com uma medida honesta de qualidade.", "You say what can't be done and why, and offer something useful with an honest measure of its quality.", True),
         op("“Não dá: como o problema é NP-completo, está provado que nenhum programa resolve nem um caso com 300 entregas.”", "“It can't be done: since the problem is NP-complete, it is proven that no program can solve even one case with 300 deliveries.”", "Não está provado, e casos com milhares de cidades já foram resolvidos com programas especiais e muito tempo. O que falta é garantia para **todos** os casos.", "It is not proven, and cases with thousands of cities have been solved with special programs and a lot of time. What is missing is a guarantee for **every** case.")],
        [("NP-completo não quer dizer impossível. O que quer dizer?", "NP-complete doesn't mean impossible. What does it mean?"), ("Procure a resposta que não promete o que ninguém sabe fazer e também não desiste.", "Look for the answer that doesn't promise what nobody can do, and doesn't give up either."), ("Um limite mínimo mostra quanto, no pior caso, ainda dá para melhorar. A rede mais barata da Missão 10 é um: toda volta custa pelo menos aquilo.", "A lower bound shows how much, at worst, could still be gained. The cheapest network from Mission 10 is one: every tour costs at least that much.")],
        ("Tire um trecho de qualquer volta e sobra uma árvore que liga tudo. Logo, a volta nunca custa menos que a árvore mínima. Se a sua rota é 20% maior que a árvore, ela está a no máximo 20% do ótimo, e isso se prova sem conhecer o ótimo. Quando ir direto nunca é mais longo que desviar, existe garantia antes mesmo de rodar: contornar a árvore mínima dá no máximo o **dobro** do ótimo, e o algoritmo de Christofides, no máximo **1,5 vez**. Para distâncias quaisquer, nenhum algoritmo rápido garante um fator fixo, a menos que P = NP.", "Remove one leg from any tour and what is left is a tree connecting everything. So a tour never costs less than the minimum tree. If your route is 20% longer than the tree, it is at most 20% above the best, and you can prove it without knowing the best. When going straight is never longer than a detour, there is a guarantee before you even run it: walking around the minimum tree gives at most **twice** the best, and Christofides's algorithm at most **1.5 times**. For arbitrary distances, no fast algorithm guarantees a fixed factor, unless P = NP.")),

     programa(
        ("Desfazer os cruzamentos", "Undoing the crossings"),
        ("`melhore(rota, d)` recebe uma rota e devolve outra, com as mesmas grutas, começando na mesma, em que **nenhuma troca simples** melhora mais nada. A troca simples escolhe dois trechos da volta, `a→b` e `c→e`, e os substitui por `a→c` e `b→e`, invertendo o que está no meio. A rota devolvida nunca pode ser pior que a recebida.", "`improve(route, d)` takes a route and returns another one, with the same caves, starting at the same one, in which **no simple swap** improves anything any more. A simple swap picks two legs of the tour, `a→b` and `c→e`, and replaces them with `a→c` and `b→e`, reversing what is in between. The returned route must never be worse than the one received."),
        """
função melhore(rota, d):
  devolva rota
""", """
função melhore(rota, d):
  rota ← copie(rota); n ← tamanho(rota); mudou ← verdadeiro
  enquanto mudou:
    mudou ← falso
    para i de 1 até n - 2:
      para j de i + 1 até n - 1:
        a ← rota[i - 1]; b ← rota[i]; c ← rota[j]; e1 ← rota[(j + 1) mod n]
        se d[a][c] + d[b][e1] < d[a][b] + d[c][e1]:
          x ← i; y ← j
          enquanto x < y:
            troque(rota, x, y); x ← x + 1; y ← y - 1
          mudou ← verdadeiro
  devolva rota
""", "melhore",
        [caso("um cruzamento", "one crossing", "[0, 2, 1, 3], [[0, 3, 5, 4], [3, 0, 4, 5], [5, 4, 0, 3], [4, 5, 3, 0]]"), caso("já está boa", "already good", "[0, 1, 2], [[0, 3, 4], [3, 0, 5], [4, 5, 0]]"), caso("duas grutas", "two caves", "[0, 1], [[0, 7], [7, 0]]"), caso("uma gruta", "one cave", "[0], [[0]]")],
        [("Para trocar, inverta o pedaço entre as posições `i` e `j`. Que dois trechos somem? `rota[i - 1]→rota[i]` e `rota[j]→` a seguinte.", "To swap, reverse the piece between positions `i` and `j`. Which two legs disappear? `route[i - 1]→route[i]` and `route[j]→` the next one."),
         ("Só compare quatro distâncias: as duas que saem e as duas que entram. Inverta quando a soma **diminuir** de verdade.", "Compare only four distances: the two that go and the two that come. Reverse when the sum really **drops**."),
         ("Uma troca pode abrir caminho para outra. Repita tudo `enquanto mudou`, com `i` a partir de 1, para a primeira gruta ficar no lugar.", "One swap may open the way for another. Repeat everything `while changed`, with `i` from 1, so that the first cave stays in place.")],
        ("Termina porque a rota só encurta e o número de rotas é finito. O resultado é um **ótimo local**: nenhum passo pequeno melhora, e pode haver uma volta melhor longe dali. Em mapas comuns, isto costuma parar a uns 5% do ótimo.", "It ends because the route only gets shorter and the number of routes is finite. The result is a **local optimum**: no small step improves it, and there may be a better tour far away. On ordinary maps, this usually stops about 5% above the best."),
        erradas=[errada("""
função melhore(rota, d):
  rota ← copie(rota); n ← tamanho(rota)
  para i de 1 até n - 2:
    para j de i + 1 até n - 1:
      a ← rota[i - 1]; b ← rota[i]; c ← rota[j]; e1 ← rota[(j + 1) mod n]
      se d[a][c] + d[b][e1] < d[a][b] + d[c][e1]:
        x ← i; y ← j
        enquanto x < y:
          troque(rota, x, y); x ← x + 1; y ← y - 1
  devolva rota
""", "Uma passada só não basta: a última troca pode criar uma chance que já ficou para trás. Repita enquanto algo mudar.", "A single pass isn't enough: the last swap may create a chance that you already went past. Repeat while something changes."),
                 errada("""
função melhore(rota, d):
  rota ← copie(rota); n ← tamanho(rota); mudou ← verdadeiro
  enquanto mudou:
    mudou ← falso
    para i de 1 até n - 2:
      para j de i + 1 até n - 1:
        a ← rota[i - 1]; b ← rota[i]; c ← rota[j]; e1 ← rota[(j + 1) mod n]
        se d[a][c] + d[b][e1] ≤ d[a][b] + d[c][e1]:
          x ← i; y ← j
          enquanto x < y:
            troque(rota, x, y); x ← x + 1; y ← y - 1
          mudou ← verdadeiro
  devolva rota
""", "Com `≤`, uma troca que empata é feita e desfeita para sempre. Exija que a soma **diminua**: é isso que garante o fim.", "With `≤`, a swap that ties is done and undone forever. Demand that the sum **drops**: that is what guarantees the end."),
                 errada("""
função melhore(rota, d):
  rota ← copie(rota); n ← tamanho(rota)
  para i de 1 até n - 2:
    para j de i + 1 até n - 1:
      a ← rota[i - 1]; b ← rota[i]; c ← rota[j]
      se d[a][c] < d[a][b]: troque(rota, i, j)
  devolva rota
""", "Trocar duas grutas de lugar mexe em até quatro trechos, e você olhou um só. A rota pode até piorar. Compare os trechos que saem com os que entram.", "Swapping two caves changes up to four legs, and you looked at just one. The route may even get worse. Compare the legs that go with the ones that come.")],
        confere="melhoria", intacta=True, sorteio={"g": "rota_mapa_fixa", "n": [1, 9], "vezes": 80}, exemplo="melhore([0, 2, 1, 3], [[0, 3, 5, 4], [3, 0, 4, 5], [5, 4, 0, 3], [4, 5, 3, 0]])", sozinho=True, desenho={"de": "rota"})],
    ("Antes de desistir, confira se o seu caso é mesmo o difícil. Grutas em linha, poucas paradas ou janelas de horário apertadas podem tornar o problema fácil. NP-completo fala do pior caso de um problema **geral**.", "Before giving up, check whether your case really is the hard one. Caves on a line, few stops or tight time windows can make the problem easy. NP-complete is about the worst case of a **general** problem."),
    ("Rotas de entrega, horários de escola, empacotar caixas e escalas de plantão são todos assim. Ferramentas como o OR-Tools partem de uma solução gulosa e a melhoram com trocas, exatamente como você fez.", "Delivery routes, school timetables, packing boxes and shift rosters are all like this. Tools such as OR-Tools start from a greedy solution and improve it with swaps, just as you did."),
    {"voltas": "tours", "comprimento": "length", "rota": "route", "vizinho": "nearest", "visto": "visited", "pares": "pairs", "volta": "tour", "tente": "try_from", "usado": "used", "melhor_volta": "best_tour", "melhore": "improve", "mudou": "changed", "e1": "e1"},
    pontes=[("Lição do Mundo 11: backtracking", "World 11 lesson: backtracking", "#/licao/backtracking")], fontes=[("Hougardy e Wilde: a regra do vizinho mais próximo", "https://arxiv.org/abs/1401.2071"), ("Clay Mathematics Institute: P vs NP", "https://www.claymath.org/millennium/p-vs-np/")],
)
