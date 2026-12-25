from .base import *

JUNTE = """
função conte(v):
  n ← tamanho(v)
  se n ≤ 1: devolva [0, v]
  meio ← n div 2
  ca, a ← conte(pedaço(v, 0, meio - 1))
  cb, b ← conte(pedaço(v, meio, n - 1))
  total ← ca + cb
  i ← 0; j ← 0; saida ← []
  enquanto i < tamanho(a) ou j < tamanho(b):
    se j = tamanho(b) ou (i < tamanho(a) e a[i] ≤ b[j]):
      acrescente(saida, a[i]); i ← i + 1
    senão:
      acrescente(saida, b[j]); j ← j + 1
      total ← total + SOMA
  devolva [total, saida]

função inversoes(v):
  devolva conte(v)[0]
"""

M = missao(
    "a12", "08", "caracol", 60,
    ("O preço da recursão", "The price of recursion"),
    ("Calcular quanto custa um algoritmo que chama a si mesmo e criar os seus próprios: potência rápida, contagem de inversões e o k-ésimo menor.", "Work out how much an algorithm that calls itself costs, and create your own: fast power, inversion counting and the k-th smallest."),
    [("Duas equipes entregaram soluções recursivas para o mesmo problema. A primeira divide em **duas** metades; a segunda também, mas faz **três** chamadas. Com 8 itens, são 32 passos contra 65, e ninguém nota. Com um milhão, uma faz 19 milhões de passos e a outra passa de 5 bilhões.", "Two teams handed in recursive solutions to the same problem. The first splits into **two** halves; the second does too, but makes **three** calls. With 8 items it is 32 steps against 65, and nobody notices. With a million, one takes 19 million steps and the other goes past 5 billion."),
     ("Para saber disso **antes** de rodar, escreva a conta da recursão, que também chama a si mesma.", "To know this **before** running, write down the recursion's cost, which also calls itself.")],
    [sub("A conta que chama a si mesma", "A cost that calls itself"),
     tx("O merge sort de `n` itens resolve duas metades e gasta uns `n` passos para juntar: `T(n) = 2 × T(n div 2) + n`. Isso é uma **recorrência**. Para resolvê-la, desenhe os níveis e some o trabalho de cada um.", "Merge sort on `n` items solves two halves and spends about `n` steps merging: `T(n) = 2 × T(n div 2) + n`. That is a **recurrence**. To solve it, draw the levels and add up the work in each."),
     tab([("Nível", "Level"), ("2 chamadas", "2 calls"), ("3 chamadas", "3 calls"), ("1 chamada", "1 call")], [["0", "n", "n", "n"], ["1", "2 × n/2 = n", "3 × n/2 = 1,5 n", "n/2"], ["2", "4 × n/4 = n", "9 × n/4 = 2,25 n", "n/4"], [("soma dos níveis", "sum of the levels"), "**n × log n**", "**n^1,58**", "**2n**"]], ("Mesma divisão ao meio e mesmo trabalho n por nível; só muda o número de chamadas", "Same halving and same work n per level; only the number of calls changes")),
     tx("Três finais possíveis. Se todos os níveis pesam igual, multiplique pelo número deles. Se o trabalho **cresce** para baixo, quem manda são as folhas. Se **encolhe**, manda o topo.", "Three possible endings. If every level weighs the same, multiply by the number of levels. If the work **grows** downwards, the leaves are in charge. If it **shrinks**, the top is."),
     exemplo("""
função chamadas(n):
  se n ≤ 1: devolva 1
  devolva 1 + chamadas(n div 2) + chamadas(n div 2)
""", "chamadas(8)", "Conta quantas chamadas acontecem com duas metades. Rode com 8 e com 16 e compare. Depois acrescente uma terceira `chamadas(n div 2)`.", "It counts how many calls happen with two halves. Run it with 8 and with 16 and compare. Then add a third `calls(n div 2)`.")],
    [programa(
        ("Calcule a recorrência", "Compute the recurrence"),
        ("Um algoritmo segue `T(n) = 3 × T(n div 2) + n`, com `T(0) = 0`. Escreva `trabalho(n)`, que calcula esse valor. O seu programa não pode gastar o que ele mede: precisa responder para `n` enorme com poucos passos.", "An algorithm follows `T(n) = 3 × T(n div 2) + n`, with `T(0) = 0`. Write `work(n)`, which computes that value. Your program must not spend what it measures: it has to answer for a huge `n` in few steps."),
        """
função trabalho(n):
  se n = 0: devolva 0
  devolva trabalho(n div 2) + trabalho(n div 2) + trabalho(n div 2) + n
""", """
função trabalho(n):
  se n = 0: devolva 0
  devolva 3 × trabalho(n div 2) + n
""", "trabalho",
        [caso("quatro", "four", "4"), caso("ímpar", "odd", "7"), caso("um", "one", "1"), caso("zero", "zero", "0")],
        [("O programa está certo e lento. Quantas vezes ele calcula `T(n div 2)`? O resultado muda de uma vez para outra?", "The program is right and slow. How many times does it compute `T(n div 2)`? Does the result change from one time to the next?"), ("As três chamadas são idênticas. Calcule uma vez só e multiplique.", "The three calls are identical. Compute once and multiply."), ("Escreva como na fórmula: `3 × trabalho(n div 2) + n`.", "Write it as in the formula: `3 × work(n div 2) + n`.")],
        ("Com três chamadas, o programa fazia `n^1,58` passos; com uma, faz `log n`. O algoritmo **medido** continua caro, porque nele as três chamadas resolvem pedaços diferentes. Aqui eram o mesmo pedaço.", "With three calls the program took `n^1.58` steps; with one it takes `log n`. The algorithm being **measured** is still expensive, because its three calls solve different pieces. Here they were the same piece."),
        erradas=[errada("""
função trabalho(n):
  se n = 0: devolva 0
  devolva trabalho(n div 2) + trabalho(n div 2) + trabalho(n div 2) + n
""", "Três chamadas iguais refazem o mesmo cálculo três vezes, em todos os níveis. Chame uma vez e multiplique por 3.", "Three identical calls redo the same calculation three times, at every level. Call once and multiply by 3.", lenta=True),
                 errada("""
função trabalho(n):
  se n = 0: devolva 0
  devolva 3 × (trabalho(n div 2) + n)
""", "O `+ n` é o trabalho deste nível e entra uma vez só. Os parênteses o multiplicaram por 3.", "The `+ n` is this level's work and goes in only once. The brackets multiplied it by 3."),
                 errada("""
função trabalho(n):
  se n ≤ 1: devolva 0
  devolva 3 × trabalho(n div 2) + n
""", "`T(1) = 3 × T(0) + 1 = 1`. O caso base dado é `T(0) = 0`, e você parou um nível antes.", "`T(1) = 3 × T(0) + 1 = 1`. The base case given is `T(0) = 0`, and you stopped one level early.")],
        sorteio={"g": "ate", "n": [0, 60], "vezes": 40}, grande={"g": "ate", "ns": [1000, 30000, 1000000], "lim": ["log", 15]}, exemplo="trabalho(4)"),

     conta(
        ("Some os níveis", "Add up the levels"),
        ("Um merge sort faz exatamente `T(n) = 2 × T(n div 2) + n` passos, com `T(1) = 1`. Quanto dá `T(1024)`? Lembre que 1024 = 2¹⁰.", "A merge sort takes exactly `T(n) = 2 × T(n div 2) + n` steps, with `T(1) = 1`. How much is `T(1024)`? Remember that 1024 = 2¹⁰."),
        11264, [(10240, "Você somou os 10 níveis que dividem, 10 × 1024. Faltaram as folhas: 1024 pedaços de tamanho 1, com 1 passo cada.", "You added the 10 levels that split, 10 × 1024. The leaves are missing: 1024 pieces of size 1, with 1 step each."), (2048, "Você contou só o primeiro nível e as folhas. Cada um dos 10 níveis gasta 1024 passos.", "You counted only the first level and the leaves. Each of the 10 levels takes 1024 steps."), (1024, "Esse é o trabalho de um nível só.", "That is the work of a single level.")],
        [("Quanto custa cada nível? No nível 1 são 2 pedaços de 512; no nível 2, 4 pedaços de 256.", "How much does each level cost? At level 1 there are 2 pieces of 512; at level 2, 4 pieces of 256."), ("Todo nível soma 1024. Quantas vezes dá para dividir 1024 ao meio até chegar a 1?", "Every level adds up to 1024. How many times can you halve 1024 until you get to 1?"), ("São 10 níveis de divisão com 1024 cada, mais o nível das folhas, com 1024 × 1.", "There are 10 splitting levels with 1024 each, plus the level of the leaves, with 1024 × 1.")],
        ("`1024 × 10 + 1024 = 11.264`. Em geral, `T(n) = n × log₂ n + n`. O `+ n` das folhas é o termo que o Big-O deixa de lado, porque o outro cresce mais.", "`1024 × 10 + 1024 = 11,264`. In general, `T(n) = n × log₂ n + n`. The `+ n` from the leaves is the term Big-O leaves out, because the other one grows faster.")),

     programa(
        ("Potência pela metade", "Power by halves"),
        ("`potencia(b, e, m)` devolve o resto de `b` elevado a `e` na divisão por `m`. Com `e` igual a 1 bilhão, multiplicar um por um não termina. Use `b^e = (b^(e div 2))²`, com um `b` a mais se `e` for ímpar. Tire o `mod m` a cada multiplicação, para os números não crescerem. `m` vai de 1 a 30.000.", "`power(b, e, m)` returns the remainder of `b` raised to `e` when divided by `m`. With `e` equal to 1 billion, multiplying one by one never ends. Use `b^e = (b^(e div 2))²`, with one extra `b` if `e` is odd. Take `mod m` at every multiplication, so that the numbers don't grow. `m` goes from 1 to 30,000."),
        """
função potencia(b, e, m):
  r ← 1
  repita e vezes: r ← r × b mod m
  devolva r
""", """
função potencia(b, e, m):
  se e = 0: devolva 1 mod m
  x ← potencia(b, e div 2, m)
  x ← x × x mod m
  se e mod 2 = 1: x ← x × (b mod m) mod m
  devolva x
""", "potencia",
        [caso("expoente ímpar", "odd exponent", "3, 5, 100"), caso("expoente par", "even exponent", "2, 10, 1000"), caso("elevado a zero", "to the power of zero", "7, 0, 5"), caso("resto por 1", "remainder by 1", "7, 0, 1")],
        [("Quanto é `3^8`, se você já sabe que `3^4 = 81`? Uma multiplicação basta.", "How much is `3^8` if you already know that `3^4 = 81`? One multiplication is enough."),
         ("Chame `potencia(b, e div 2, m)` **uma vez**, guarde em `x` e use `x × x`.", "Call `power(b, e div 2, m)` **once**, store it in `x` and use `x × x`."),
         ("Se `e` é ímpar, falta um `b`. O caso base é `e = 0`, com resultado `1 mod m`, que dá 0 quando `m` é 1.", "If `e` is odd, one `b` is missing. The base case is `e = 0`, with result `1 mod m`, which gives 0 when `m` is 1.")],
        ("Um bilhão de multiplicações viram umas 30 voltas. É assim que as chaves de segurança da internet são calculadas, com números de centenas de algarismos. Guardar em `x` é essencial: chamar duas vezes devolve o custo linear.", "A billion multiplications become about 30 rounds. This is how the internet's security keys are computed, with numbers of hundreds of digits. Storing in `x` is essential: calling twice brings the linear cost back."),
        erradas=[errada("""
função potencia(b, e, m):
  se e = 0: devolva 1 mod m
  x ← potencia(b, e div 2, m) × potencia(b, e div 2, m) mod m
  se e mod 2 = 1: x ← x × (b mod m) mod m
  devolva x
""", "Você divide pela metade, mas chama **duas** vezes: `T(e) = 2 × T(e div 2) + 1` volta a ser linear. Guarde o resultado em `x`.", "You halve, but you call **twice**: `T(e) = 2 × T(e div 2) + 1` is linear again. Store the result in `x`.", lenta=True),
                 errada("""
função potencia(b, e, m):
  se e = 0: devolva 1 mod m
  x ← potencia(b, e div 2, m)
  devolva x × x mod m
""", "Quando `e` é ímpar, `e div 2` perde uma unidade: falta multiplicar por `b` mais uma vez.", "When `e` is odd, `e div 2` loses one unit: you still have to multiply by `b` once more."),
                 errada("""
função potencia(b, e, m):
  se e = 0: devolva 0
  x ← potencia(b, e div 2, m)
  x ← x × x mod m
  se e mod 2 = 1: x ← x × (b mod m) mod m
  devolva x
""", "Todo número elevado a 0 dá 1. Com 0 no caso base, tudo o que vem depois é multiplicado por 0.", "Every number to the power of 0 is 1. With 0 in the base case, everything after it is multiplied by 0.")],
        outras=["""
função potencia(b, e, m):
  r ← 1 mod m; b ← b mod m
  enquanto e > 0:
    se e mod 2 = 1: r ← r × b mod m
    b ← b × b mod m
    e ← e div 2
  devolva r
"""],
        sorteio={"g": "potencias", "n": [0, 30], "vezes": 60}, grande={"g": "potencias", "ns": [1000, 1000000, 1000000000], "lim": ["log", 25], "nome": P("O(log e)", "O(log e)"), "eixo": P("e", "e")}, exemplo="potencia(3, 5, 100)"),

     invariante(
        ("O que se conserva na versão com laço", "What is preserved in the loop version"),
        ("Dá para fazer a potência sem recursão. `e0` guarda o expoente do começo e `b0`, a base. A cada volta, `b`, `e` e `r` mudam ao mesmo tempo, e uma quantidade fica **parada**. Escreva essa igualdade; `elevado(x, y)` está pronta para você usar.", "The power can be computed without recursion. `e0` keeps the starting exponent and `b0`, the base. On every pass, `b`, `e` and `r` change at once, and one quantity stays **still**. Write that equality; `raised(x, y)` is ready for you to use."),
        """
função elevado(x, y):
  p ← 1
  repita y vezes: p ← p × x
  devolva p

função potencia(b, e):
  b0 ← b; e0 ← e; r ← 1
  enquanto e > 0:
    garanta ___
    se e mod 2 = 1: r ← r × b
    b ← b × b
    e ← e div 2
  garanta ___
  devolva r
""", "r × elevado(b, e) = elevado(b0, e0)", "potencia",
        [caso("ímpar", "odd", "3, 5"), caso("par", "even", "2, 8"), caso("zero", "zero", "4, 0"), caso("um", "one", "6, 1")],
        [("Rode com `3, 5` e anote `r`, `b` e `e` em cada volta: `1, 3, 5`, depois `3, 9, 2`, depois `3, 81, 1`. O que dá sempre 243?", "Run it with `3, 5` and note `r`, `b` and `e` on each pass: `1, 3, 5`, then `3, 9, 2`, then `3, 81, 1`. What is always 243?"),
         ("`r` é o que já foi feito. `elevado(b, e)` é o que falta fazer. Juntos, dão o total.", "`r` is what has been done. `raised(b, e)` is what is left to do. Together they give the total."),
         ("Do outro lado do `=` está o que a função promete: `elevado(b0, e0)`.", "On the other side of the `=` is what the function promises: `raised(b0, e0)`.")],
        ("**Começo:** `r = 1` e falta tudo. **Volta:** se `e` é par, `b^e = (b²)^(e/2)`; se é ímpar, um `b` passa para `r`. **Fim:** com `e = 0`, falta `elevado(b, 0) = 1`, então `r` é a resposta. “Feito × falta = total” é um molde que serve para muitos laços.", "**Start:** `r = 1` and everything is left. **Pass:** if `e` is even, `b^e = (b²)^(e/2)`; if it is odd, one `b` moves into `r`. **End:** with `e = 0`, what is left is `raised(b, 0) = 1`, so `r` is the answer. “Done × left = total” is a mould that fits many loops."),
        [("""
função elevado(x, y):
  p ← 1
  repita y vezes: p ← p × x
  devolva p

função potencia(b, e):
  b0 ← b; e0 ← e; r ← 1
  enquanto e > 0:
    garanta ___
    b ← b × b
    se e mod 2 = 1: r ← r × b
    e ← e div 2
  garanta ___
  devolva r
""", "a versão que eleva `b` ao quadrado antes de multiplicar `r`", "the version that squares `b` before multiplying `r`"),
         ("""
função elevado(x, y):
  p ← 1
  repita y vezes: p ← p × x
  devolva p

função potencia(b, e):
  b0 ← b; e0 ← e; r ← 1
  enquanto e > 0:
    garanta ___
    b ← b × b
    e ← e div 2
  garanta ___
  devolva r
""", "a versão que esquece o expoente ímpar", "the version that forgets the odd exponent"),
         ("""
função elevado(x, y):
  p ← 1
  repita y vezes: p ← p × x
  devolva p

função potencia(b, e):
  b0 ← b; e0 ← e; r ← 1
  enquanto e > 1:
    garanta ___
    se e mod 2 = 1: r ← r × b
    b ← b × b
    e ← e div 2
  garanta ___ e e = 0
  devolva r
""", "a versão que para com `e = 1`, uma volta antes", "the version that stops at `e = 1`, one pass early")],
        fracas=["r ≥ 1", "e ≤ e0"], outras=["elevado(b0, e0) = elevado(b, e) × r"], sorteio={"g": "base_expoente", "n": [0, 9], "vezes": 40}, exemplo="potencia(3, 5)"),

     programa(
        ("Quão fora de ordem?", "How out of order?"),
        ("Uma **inversão** é um par de posições `i < j` com `v[i] > v[j]`. Zero quer dizer em ordem. `inversoes(v)` conta quantas há. Olhar todos os pares é quadrático; o merge sort esbarra em todas elas enquanto junta, e dá para contar de carona em O(n log n).", "An **inversion** is a pair of positions `i < j` with `v[i] > v[j]`. Zero means sorted. `inversions(v)` counts how many there are. Looking at every pair is quadratic; merge sort bumps into all of them as it merges, and you can count them along the way in O(n log n)."),
        JUNTE.replace("SOMA", "0          # quantas inversões este item revela? || how many inversions does this item reveal?"), JUNTE.replace("SOMA", "tamanho(a) - i"), "inversoes",
        [caso("todas possíveis", "every possible one", "[4, 3, 2, 1]"), caso("em ordem", "in order", "[1, 2, 3]"), caso("iguais não contam", "equal ones don't count", "[2, 2, 2]"), caso("misturada", "mixed", "[3, 1, 4, 1, 5]"), caso("vazia", "empty", "[]")],
        [("Quando um item da metade direita entra na saída, quais itens da metade esquerda ainda estão esperando?", "When an item from the right half goes to the output, which items of the left half are still waiting?"),
         ("Todos os que esperam na esquerda são maiores que ele, e vinham antes. Cada um forma uma inversão.", "All those waiting on the left are larger than it, and came before it. Each one forms an inversion."),
         ("São os itens de `i` até o fim de `a`: `tamanho(a) - i`.", "They are the items from `i` to the end of `a`: `size(a) - i`.")],
        ("Uma inversão está inteira na esquerda, inteira na direita ou **atravessa** o meio. As duas primeiras a recursão conta; a terceira é contada na junção. Esse molde, “esquerda, direita e o que atravessa”, resolve muitos problemas.", "An inversion lies entirely on the left, entirely on the right, or **crosses** the middle. The recursion counts the first two; the third is counted while merging. This mould, “left, right and what crosses”, solves many problems."),
        erradas=[errada(JUNTE.replace("SOMA", "1"), "Você soma 1 por item da direita, mas ele passa na frente de **todos** os que ainda esperam na esquerda.", "You add 1 per item from the right, but it jumps ahead of **all** those still waiting on the left."),
                 errada(JUNTE.replace("SOMA", "i"), "`i` conta os da esquerda que já saíram, e esses são menores ou iguais. As inversões são com os que **faltam** sair.", "`i` counts the left ones already out, and those are smaller or equal. The inversions are with the ones **still to** come out."),
                 errada(JUNTE.replace("SOMA", "tamanho(a) - i").replace("a[i] ≤ b[j]", "a[i] < b[j]"), "Com `<`, um item igual da direita passa na frente e conta como inversão. No empate, a esquerda sai primeiro.", "With `<`, an equal item from the right goes first and counts as an inversion. On a tie, the left goes first."),
                 errada("""
função inversoes(v):
  conta ← 0
  para i de 0 até tamanho(v) - 1:
    para j de i + 1 até tamanho(v) - 1:
      se v[i] > v[j]: conta ← conta + 1
  devolva conta
""", "Certo, comparando todos os pares: `n × (n - 1) / 2`. Conte durante a junção do merge sort.", "Right, by comparing every pair: `n × (n - 1) / 2`. Count during merge sort's merging.", lenta=True)],
        sorteio={"g": "inteiros", "n": [0, 10], "vezes": 60}, grande={"g": "inteiros_grandes", "ns": [128, 512, 2048], "lim": ["nlog", 75]}, exemplo="inversoes([3, 1, 4, 1, 5])"),

     programa(
        ("O k-ésimo menor, sem ordenar", "The k-th smallest, without sorting"),
        ("`kesimo(v, k)` devolve o item que estaria na posição `k` se a lista fosse ordenada; `k = 0` é o menor. Ordenar tudo custa O(n log n) e faz mais do que foi pedido. Escreva uma versão que trabalhe O(n) em média, sem `ordenada` e sem `heap`. A lista pode ter **muitos repetidos**.", "`kth(v, k)` returns the item that would be at position `k` if the list were sorted; `k = 0` is the smallest. Sorting everything costs O(n log n) and does more than was asked. Write a version that works in O(n) on average, without `sorted` and without `heap`. The list may have **many repeats**."),
        """
função kesimo(v, k):
  devolva v[k]
""", """
função kesimo(v, k):
  enquanto verdadeiro:
    p ← v[tamanho(v) div 2]
    menores ← []; iguais ← 0; maiores ← []
    para cada x em v:
      se x < p: acrescente(menores, x)
      senão se x > p: acrescente(maiores, x)
      senão: iguais ← iguais + 1
    se k < tamanho(menores): v ← menores
    senão se k < tamanho(menores) + iguais: devolva p
    senão:
      k ← k - tamanho(menores) - iguais
      v ← maiores
""", "kesimo",
        [caso("o do meio", "the middle one", "[7, 2, 9, 4, 1], 2"), caso("o menor", "the smallest", "[5, 3, 8], 0"), caso("o maior", "the largest", "[5, 3, 8], 2"), caso("todos iguais", "all equal", "[4, 4, 4, 4], 3"), caso("um item", "one item", "[6], 0")],
        [("O quicksort escolhe um pivô e separa menores e maiores. Depois disso, em qual dos lados está o item da posição `k`?", "Quicksort picks a pivot and separates smaller from larger. After that, on which side is the item at position `k`?"),
         ("Só um lado interessa: jogue o outro fora. Se for o lado dos maiores, quantos itens ficaram para trás? Desconte de `k`.", "Only one side matters: throw the other away. If it is the larger side, how many items were left behind? Subtract them from `k`."),
         ("Separe em três: menores, iguais, maiores. Se `k < tamanho(menores)`, siga nos menores; se cair entre os iguais, a resposta é o pivô; senão, siga nos maiores com `k` descontado.", "Split into three: smaller, equal, larger. If `k < size(smaller)`, go on with the smaller; if it falls among the equal ones, the answer is the pivot; otherwise, go on with the larger, with `k` reduced.")],
        ("O quicksort segue os dois lados; aqui segue-se um só: `n + n/2 + n/4 + ...`, que não passa de `2n` quando o pivô divide bem. Com azar, a cada volta sai um item e o custo é quadrático. Um pivô sorteado torna esse azar raro em qualquer entrada. O `nth_element` do C++ costuma usar a mediana de alguns itens e trocar de método se a divisão vai mal.", "Quicksort follows both sides; here you follow only one: `n + n/2 + n/4 + ...`, which never exceeds `2n` when the pivot splits well. With bad luck, one item goes per pass and the cost is quadratic. A random pivot makes that bad luck rare on any input. C++'s `nth_element` usually takes the median of a few items and switches method if the splits go badly."),
        erradas=[errada("""
função kesimo(v, k):
  enquanto verdadeiro:
    p ← v[tamanho(v) div 2]
    menores ← []; iguais ← 0; maiores ← []
    para cada x em v:
      se x < p: acrescente(menores, x)
      senão se x > p: acrescente(maiores, x)
      senão: iguais ← iguais + 1
    se k < tamanho(menores): v ← menores
    senão se k < tamanho(menores) + iguais: devolva p
    senão se k < tamanho(maiores): v ← maiores
    senão: devolva p
""", "Ao seguir pelos maiores, a posição procurada mudou: os menores e os iguais ficaram para trás. Desconte-os de `k`.", "When you go on with the larger ones, the position you want has changed: the smaller and the equal ones stayed behind. Subtract them from `k`."),
                 errada("""
função kesimo(v, k):
  v ← copie(v)
  para i de 0 até k:
    m ← i
    para j de i + 1 até tamanho(v) - 1:
      se v[j] < v[m]: m ← j
    troque(v, i, m)
  devolva v[k]
""", "Certo: você escolheu o menor `k` vezes, o que custa `k × n`. Com `k` no meio da lista, é quadrático.", "Right: you picked the smallest `k` times, which costs `k × n`. With `k` in the middle of the list, that is quadratic.", lenta=True),
                 errada("""
função kesimo(v, k):
  para cada p em v:
    menores ← 0
    para cada x em v:
      se x < p: menores ← menores + 1
    se menores = k: devolva p
  devolva v[0]
""", "Com repetidos, pode não haver ninguém com exatamente `k` menores antes: em `[4, 4, 4, 4]`, todos têm zero. Conte também os iguais.", "With repeats, there may be nobody with exactly `k` smaller ones before it: in `[4, 4, 4, 4]`, they all have zero. Count the equal ones too.")],
        proibe=("ordenada", "heap"), sorteio={"g": "kesimo", "n": [1, 10], "vezes": 80}, grande={"g": "kesimo", "ns": [256, 1024, 4096], "lim": ["n", 100], "onde": P("em média", "on average")}, exemplo="kesimo([7, 2, 9, 4, 1], 2)", sozinho=True)],
    ("Dividir só compensa quando juntar é barato e os pedaços são independentes. Quando os mesmos pedaços se repetem, dividir explode, e o remédio é guardar respostas: programação dinâmica, na próxima missão. Para listas pequenas, um laço simples ganha.", "Dividing only pays when merging is cheap and the pieces are independent. When the same pieces repeat, dividing explodes, and the cure is to store answers: dynamic programming, in the next mission. For small lists, a simple loop wins."),
    ("Multiplicar números enormes com três chamadas em vez de quatro (Karatsuba) está dentro do Python. A potência rápida está em toda conexão segura. O k-ésimo é a mediana e os percentis dos painéis, como o `nth_element` do C++.", "Multiplying huge numbers with three calls instead of four (Karatsuba) is inside Python. Fast power is in every secure connection. The k-th smallest is the median and the percentiles on dashboards, like C++'s `nth_element`."),
    {"conte": "count_in", "ca": "ca", "cb": "cb", "inversoes": "inversions", "chamadas": "calls", "trabalho": "work", "potencia": "power", "elevado": "raised", "b0": "b0", "e0": "e0", "kesimo": "kth", "menores": "smaller", "iguais": "equal", "maiores": "larger"},
    quem="lia", pontes=[("Lição do Mundo 08: dividir e conquistar", "World 08 lesson: divide and conquer", "#/licao/dividir-e-conquistar"), ("Nautilus.math: potências e logaritmos", "Nautilus.math: powers and logarithms", "/nautilus-math/")],
)
