from .base import *

DESCA = """
função desca(h, i, n):
  enquanto 2 × i + 1 < n:
    f ← 2 × i + 1
    se f + 1 < n e h[f + 1] < h[f]: f ← f + 1
    se h[i] ≤ h[f]: devolva h
    troque(h, i, f)
    i ← f
  devolva h
"""

M = missao(
    "a05", "09", "piramide", 55,
    ("Heap por dentro", "Inside a heap"),
    ("Escrever o sobe e desce que mantém uma fila de prioridade, montar um heap em tempo linear e achar os maiores de um fluxo sem guardar tudo.", "Write the sift up and sift down that keep a priority queue going, build a heap in linear time and find the largest values in a stream without storing it all."),
    [("O posto de reparos de Octópolis atende sempre o caso **mais urgente**: quanto menor o número, mais grave. Chegam e saem casos o dia todo. Uma lista em ordem obriga a empurrar metade dela a cada chegada; uma lista fora de ordem obriga a ler tudo a cada saída.", "Octopolis's repair station always handles the **most urgent** case: the smaller the number, the more serious. Cases come and go all day. A sorted list means pushing half of it along at every arrival; an unsorted one means reading it all at every departure."),
     ("O heap fica no meio do caminho: arrumado o bastante para saber quem é o primeiro, solto o bastante para aceitar gente nova em poucos passos.", "A heap sits in between: tidy enough to know who comes first, loose enough to take newcomers in a few steps.")],
    [sub("Uma árvore dentro de uma lista", "A tree inside a list"),
     tx("O heap de mínimo tem uma regra só: **nenhum filho é menor que o pai**. Como a árvore é preenchida nível por nível, sem buracos, ela cabe numa lista comum. O pai da posição `i` está em `(i - 1) div 2`, e os filhos em `2 × i + 1` e `2 × i + 2`.", "A min-heap has a single rule: **no child is smaller than its parent**. Since the tree is filled level by level, with no gaps, it fits in an ordinary list. The parent of position `i` is at `(i - 1) div 2`, and the children are at `2 × i + 1` and `2 × i + 2`."),
     exemplo("""
função eh_heap(h):
  para i de 1 até tamanho(h) - 1:
    pai ← (i - 1) div 2
    se h[i] < h[pai]: devolva falso
  devolva verdadeiro
""", "eh_heap([2, 5, 3, 9, 6, 8])", "A lista não está em ordem, e é um heap válido: 5 e 3 estão abaixo do 2, 9 e 6 abaixo do 5, 8 abaixo do 3.", "The list is not sorted, and it is a valid heap: 5 and 3 are below 2, 9 and 6 below 5, 8 below 3.", desenho={"tipo": "heap", "de": "h"}),
     sub("Consertar um caminho, e só ele", "Repair one path, and only that one"),
     tx("Quem chega entra na última posição e **sobe** enquanto for menor que o pai. Quando o primeiro sai, o último ocupa o lugar dele e **desce**, trocando com o **menor** dos filhos. Cada troca muda de nível, e uma árvore com um milhão de nós tem 20 níveis. Por isso as duas operações custam O(log n).", "A newcomer goes into the last position and **moves up** while it is smaller than its parent. When the first one leaves, the last takes its place and **moves down**, swapping with the **smaller** of its children. Each swap changes level, and a tree with a million nodes has 20 levels. That is why both operations cost O(log n)."),
     nota("Depois desta missão, as outras podem usar o heap pronto: `heap()`, `ponha(h, prioridade, item)` e `tire_menor(h)`, que devolve `[prioridade, item]`.", "After this mission, the others can use the ready-made heap: `heap()`, `push(h, priority, item)` and `pop_min(h)`, which returns `[priority, item]`.")],
    [programa(
        ("Suba até o lugar certo", "Move up to the right place"),
        ("O caso na posição `i` acabou de ficar mais urgente: `h[i]` diminuiu e agora pode ser menor que o pai. Todo o resto já é um heap. Escreva `suba(h, i)`, que arruma a própria lista `h` e a devolve.", "The case at position `i` has just become more urgent: `h[i]` went down and may now be smaller than its parent. Everything else is already a heap. Write `sift_up(h, i)`, which tidies the list `h` itself and returns it."),
        """
função suba(h, i):
  pai ← (i - 1) div 2
  se h[i] < h[pai]: troque(h, i, pai)
  devolva h
""", """
função suba(h, i):
  enquanto i > 0:
    pai ← (i - 1) div 2
    se h[pai] ≤ h[i]: devolva h
    troque(h, i, pai)
    i ← pai
  devolva h
""", "suba",
        [caso("sobe até o topo", "moves up to the top", "[2, 5, 3, 9, 1], 4"), caso("para no meio", "stops halfway", "[1, 5, 3, 9, 6, 8, 7, 2], 7"), caso("já está bom", "already fine", "[1, 2, 3], 2"), caso("é o topo", "it is the top", "[4, 7], 0")],
        [("Uma troca pode não bastar: no lugar novo, ele também tem um pai.", "One swap may not be enough: in its new place it has a parent too."),
         ("Repita enquanto `i > 0`. Depois de trocar, o item está na posição do pai: `i ← pai`.", "Repeat while `i > 0`. After swapping, the item is at the parent's position: `i ← parent`."),
         ("Dentro do laço: calcule o pai; se `h[pai] ≤ h[i]`, acabou; senão, troque e suba.", "Inside the loop: compute the parent; if `h[parent] ≤ h[i]`, you are done; otherwise swap and move up.")],
        ("O caminho até o topo é o único lugar onde a regra pode estar quebrada. Ao trocar, o pai antigo desce para um lugar cujos filhos já eram maiores que ele, então nada mais se estraga.", "The path to the top is the only place where the rule can be broken. When you swap, the old parent moves down to a spot whose children were already larger than it, so nothing else gets spoiled."),
        erradas=[errada("""
função suba(h, i):
  pai ← (i - 1) div 2
  se i > 0 e h[i] < h[pai]: troque(h, i, pai)
  devolva h
""", "Você subiu um nível só. No lugar novo ele pode continuar menor que o próximo pai: precisa de um laço.", "You moved up a single level. In its new place it may still be smaller than the next parent: you need a loop."),
                 errada("""
função suba(h, i):
  enquanto i > 0:
    pai ← i div 2
    se h[pai] ≤ h[i]: devolva h
    troque(h, i, pai)
    i ← pai
  devolva h
""", "O pai de `i` é `(i - 1) div 2` quando a lista começa em 0. Com `i div 2`, o filho da direita procura o pai errado.", "The parent of `i` is `(i - 1) div 2` when the list starts at 0. With `i div 2`, the right child looks at the wrong parent.")],
        sorteio={"g": "heap_sobe", "n": [1, 12], "vezes": 60}, grande={"g": "heap_sobe", "ns": [256, 1024, 4096], "lim": ["log", 30]}, confere="heap", olha="arg0", exemplo="suba([2, 5, 3, 9, 6, 8, 1], 6)", desenho={"tipo": "heap", "de": "h"}),

     programa(
        ("Desça pelo filho certo", "Move down through the right child"),
        ("O primeiro foi atendido e o último ocupou o lugar dele. Escreva `desca(h, i, n)`: o item da posição `i` desce até a regra valer. Só as `n` primeiras posições fazem parte do heap. Arrume a própria `h` e a devolva.", "The first case was handled and the last one took its place. Write `sift_down(h, i, n)`: the item at position `i` moves down until the rule holds. Only the first `n` positions belong to the heap. Tidy `h` itself and return it."),
        """
função desca(h, i, n):
  f ← 2 × i + 1            # filho da esquerda || left child
  devolva h
""", DESCA, "desca",
        [caso("desce pela direita", "moves down on the right", "[9, 5, 3, 8, 6, 4], 0, 6"), caso("desce até a folha", "moves down to a leaf", "[9, 1, 2, 3, 4], 0, 5"), caso("um filho só", "a single child", "[7, 2], 0, 2"), caso("o que passa de n não conta", "beyond n does not count", "[5, 6, 7, 1], 0, 3"), caso("já está bom", "already fine", "[1, 2, 3], 0, 3")],
        [("Se ele trocar com qualquer filho menor, o outro filho pode ficar abaixo de um pai maior que ele. Com qual dos dois trocar?", "If it swaps with just any smaller child, the other child may end up below a parent larger than itself. Which of the two should it swap with?"),
         ("Ache o **menor** dos filhos que existem: comece com `f ← 2 × i + 1` e passe para `f + 1` se ele existir (`f + 1 < n`) e for menor.", "Find the **smaller** of the children that exist: start with `f ← 2 × i + 1` and move to `f + 1` if it exists (`f + 1 < n`) and is smaller."),
         ("Laço: `enquanto 2 × i + 1 < n:` escolha `f`; se `h[i] ≤ h[f]`, acabou; senão troque e faça `i ← f`.", "Loop: `while 2 × i + 1 < n:` choose `f`; if `h[i] ≤ h[f]`, you are done; otherwise swap and set `i ← f`.")],
        ("Trocar com o menor filho resolve os dois lados de uma vez: ele fica acima do irmão, que é maior ou igual, e acima do item que desceu.", "Swapping with the smaller child settles both sides at once: it ends up above its sibling, which is larger or equal, and above the item that moved down."),
        erradas=[errada("""
função desca(h, i, n):
  enquanto 2 × i + 1 < n:
    f ← 2 × i + 1
    se h[i] ≤ h[f]: devolva h
    troque(h, i, f)
    i ← f
  devolva h
""", "Você só olha o filho da esquerda. Se o da direita for menor, a regra fica quebrada do outro lado.", "You only look at the left child. If the right one is smaller, the rule stays broken on the other side."),
                 errada("""
função desca(h, i, n):
  enquanto 2 × i + 1 < n:
    f ← 2 × i + 1
    se h[f + 1] < h[f]: f ← f + 1
    se h[i] ≤ h[f]: devolva h
    troque(h, i, f)
    i ← f
  devolva h
""", "O último pai pode ter **um filho só**. Antes de ler `h[f + 1]`, confira se `f + 1 < n`.", "The last parent may have **a single child**. Before reading `h[f + 1]`, check that `f + 1 < n`."),
                 errada("""
função desca(h, i, n):
  se 2 × i + 1 < n:
    f ← 2 × i + 1
    se f + 1 < n e h[f + 1] < h[f]: f ← f + 1
    se h[i] > h[f]: troque(h, i, f)
  devolva h
""", "Um nível só não basta: no lugar novo, o item pode continuar maior que os filhos.", "One level is not enough: in its new place the item may still be larger than its children.")],
        sorteio={"g": "heap_desce", "n": [1, 12], "vezes": 60}, grande={"g": "heap_desce", "ns": [255, 1023, 4095], "lim": ["log", 40]}, confere="heap_n", olha="arg0", exemplo="desca([9, 5, 3, 8, 6, 4], 0, 6)", desenho={"tipo": "heap", "de": "h"}),

     programa(
        ("Um heap em tempo linear", "A heap in linear time"),
        ("Chegou uma lista inteira de casos, fora de ordem. `monte(v)` transforma a própria `v` num heap de mínimo e a devolve. Subir um por um custa O(n log n) no pior caso; usando `desca`, que já está no arquivo, dá para fazer em O(n).", "A whole list of cases has arrived, out of order. `build(v)` turns `v` itself into a min-heap and returns it. Moving them up one by one costs O(n log n) in the worst case; using `sift_down`, already in the file, it can be done in O(n)."),
        DESCA + """
função monte(v):
  devolva v
""", DESCA + """
função monte(v):
  n ← tamanho(v)
  para i de n div 2 - 1 até 0 passo -1:
    desca(v, i, n)
  devolva v
""", "monte",
        [caso("em ordem inversa", "in reverse order", "[9, 8, 7, 6, 5, 4, 3, 2, 1]"), caso("com repetidos", "with repeats", "[3, 1, 3, 1, 2]"), caso("um item", "one item", "[4]"), caso("vazia", "empty", "[]")],
        [("As folhas já são heaps de um item. Quem precisa de conserto são os pais.", "Leaves are already one-item heaps. The parents are the ones that need repair."),
         ("`desca(v, i, n)` só funciona se os filhos de `i` **já forem** heaps. Isso decide a ordem do laço: de baixo para cima.", "`sift_down(v, i, n)` only works if the children of `i` **are already** heaps. That settles the order of the loop: from the bottom up."),
         ("O último pai está em `n div 2 - 1`. Vá dele até 0, com `passo -1`.", "The last parent is at `n div 2 - 1`. Go from there to 0, with `step -1`.")],
        ("Por que sai linear? Metade dos nós são folhas e não descem nada. Um quarto desce no máximo 1 nível, um oitavo no máximo 2... A soma `n/4 × 1 + n/8 × 2 + n/16 × 3 + ...` não passa de `n`. Poucos nós fazem o caminho longo.", "Why is it linear? Half the nodes are leaves and don't move at all. A quarter move down at most 1 level, an eighth at most 2... The sum `n/4 × 1 + n/8 × 2 + n/16 × 3 + ...` never exceeds `n`. Few nodes take the long path."),
        erradas=[errada(DESCA + """
função monte(v):
  n ← tamanho(v)
  para i de 0 até n div 2 - 1:
    desca(v, i, n)
  devolva v
""", "De cima para baixo, `desca` roda quando os filhos ainda estão bagunçados. Um item pequeno lá no fundo nunca chega ao topo.", "From the top down, `sift_down` runs while the children are still a mess. A small item at the bottom never reaches the top."),
                 errada(DESCA + """
função monte(v):
  n ← tamanho(v)
  para i de n div 2 - 1 até 1 passo -1:
    desca(v, i, n)
  devolva v
""", "Faltou consertar a posição 0, o topo. O laço precisa ir **até 0**.", "Position 0, the top, was not repaired. The loop must go **down to 0**."),
                 errada("""
função suba(h, i):
  enquanto i > 0:
    pai ← (i - 1) div 2
    se h[pai] ≤ h[i]: devolva h
    troque(h, i, pai)
    i ← pai
  devolva h

função monte(v):
  para i de 1 até tamanho(v) - 1: suba(v, i)
  devolva v
""", "O heap sai certo, mas subir um por um custa O(n log n): quase todos os itens estão no fundo e fazem o caminho longo. Faça os poucos de cima descerem.", "The heap is right, but moving up one by one costs O(n log n): almost all items are at the bottom and take the long path. Make the few at the top move down instead.", lenta=True)],
        proibe=("ordenada", "heap"), sorteio={"g": "inteiros", "n": [0, 12], "vezes": 60}, grande={"g": "decrescente", "ns": [512, 2048, 8192], "lim": ["n", 60]}, confere="heap", olha="arg0", exemplo="monte([9, 8, 7, 6, 5, 4, 3])", desenho={"tipo": "heap", "de": "v"}),

     programa(
        ("Os maiores de um rio de dados", "The largest in a river of data"),
        ("Um sensor manda milhões de leituras, e você só precisa das `k` maiores. Escreva `maiores(v, k)`: as `k` maiores leituras, da **maior para a menor**, com repetidos. Se houver menos de `k`, devolva todas. Regra do jogo: nunca guarde mais do que cerca de `k` leituras ao mesmo tempo, e não use `ordenada`. O heap pronto está liberado.", "A sensor sends millions of readings and you only need the `k` largest. Write `largest_k(v, k)`: the `k` largest readings, from **largest to smallest**, repeats included. If there are fewer than `k`, return them all. The rule of the game: never store more than about `k` readings at a time, and don't use `sorted`. The ready-made heap is allowed."),
        """
função maiores(v, k):
  devolva []
""", """
função maiores(v, k):
  h ← heap()
  para cada x em v:
    ponha(h, x, nada)
    se tamanho(h) > k: tire_menor(h)
  saida ← []
  enquanto tamanho(h) > 0:
    p ← tire_menor(h)
    acrescente(saida, p[0])
  devolva invertida(saida)
""", "maiores",
        [caso("três maiores", "three largest", "[4, 9, 1, 7, 9, 3], 3"), caso("menos que k", "fewer than k", "[2, 5], 4"), caso("k igual a zero", "k equal to zero", "[1, 2], 0"), caso("negativos", "negatives", "[-5, -1, -3], 2")],
        [("Guarde os `k` melhores vistos até agora. Quando chega um novo, qual deles corre risco de sair?", "Keep the `k` best seen so far. When a new one arrives, which of them is at risk of leaving?"),
         ("Quem sai é o **menor** dos guardados, e o heap de mínimo entrega justamente ele. Um heap de mínimo para achar os maiores!", "The one to leave is the **smallest** of those kept, and a min-heap hands you exactly that one. A min-heap to find the largest!"),
         ("Para cada leitura: `ponha(h, x, nada)`; se passou de `k`, `tire_menor(h)`. No fim, esvazie o heap: sai do menor para o maior, então inverta.", "For each reading: `push(h, x, none)`; if it exceeds `k`, `pop_min(h)`. At the end, empty the heap: it comes out from smallest to largest, so reverse it.")],
        ("São O(n log k) passos e memória O(k): com 10 milhões de leituras e k = 100, o heap tem 100 itens e 7 níveis. Ordenar tudo exigiria guardar os 10 milhões.", "That is O(n log k) steps and O(k) memory: with 10 million readings and k = 100, the heap has 100 items and 7 levels. Sorting everything would mean storing all 10 million."),
        erradas=[errada("""
função maiores(v, k):
  h ← heap()
  para cada x em v:
    ponha(h, x, nada)
    se tamanho(h) > k: tire_menor(h)
  saida ← []
  enquanto tamanho(h) > 0:
    p ← tire_menor(h)
    acrescente(saida, p[0])
  devolva saida
""", "Os números estão certos, mas o heap esvazia do menor para o maior. O pedido é da maior para a menor.", "The numbers are right, but the heap empties from smallest to largest. The task asks for largest to smallest."),
                 errada("""
função maiores(v, k):
  h ← heap()
  para cada x em v: ponha(h, 0 - x, x)
  saida ← []
  enquanto tamanho(h) > 0 e tamanho(saida) < k:
    p ← tire_menor(h)
    acrescente(saida, p[1])
  devolva saida
""", "A resposta está certa, mas o heap guardou o rio inteiro. Assim que passar de `k`, jogue fora o menor.", "The answer is right, but the heap stored the whole river. As soon as it exceeds `k`, throw the smallest away.", lenta=True)],
        proibe=("ordenada",), sorteio={"g": "maiores_k", "n": [0, 9], "vezes": 60}, grande={"g": "maiores_k", "ns": [512, 2048, 8192], "lim": ["n", 60], "cel": ["1", 60], "nome": P("O(n log k)", "O(n log k)"), "nome_cel": P("O(k)", "O(k)")}, exemplo="maiores([4, 9, 1, 7, 9, 3], 3)", sozinho=True, desenho={"tipo": "heap", "de": "h"})],
    ("O heap só sabe quem é o **primeiro**. Procurar um item qualquer nele custa O(n), e ele não lista em ordem sem se esvaziar. Para as duas coisas ao mesmo tempo, existe a árvore equilibrada, que é a próxima missão.", "A heap only knows who comes **first**. Looking for some other item in it costs O(n), and it can't list in order without emptying itself. For both at once there is the balanced tree, which is the next mission."),
    ("Agendadores de sistemas, filas de tarefas com prioridade, `ORDER BY ... LIMIT 10` nos bancos de dados e o Dijkstra usam heaps. Em Python é o módulo `heapq`; `heapq.nlargest` é a etapa 4.", "System schedulers, priority task queues, `ORDER BY ... LIMIT 10` in databases and Dijkstra all use heaps. In Python it is the `heapq` module; `heapq.nlargest` is stage 4."),
    {"eh_heap": "is_heap", "suba": "sift_up", "desca": "sift_down", "monte": "build", "maiores": "largest_k"},
    pontes=[("Lição do Mundo 09: heaps", "World 09 lesson: heaps", "#/licao/heaps-fila-de-prioridade")], fontes=[("Python: módulo heapq", "https://docs.python.org/3/library/heapq.html")],
)
