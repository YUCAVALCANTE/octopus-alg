from .base import *

SEGUNDO = """
função segundo(v):
  a ← nada; b ← nada
  para cada x em v:
    se a = nada ou x > a: b ← a; a ← x
    senão se x < a e (b = nada ou x > b): b ← x
  devolva b
"""
SEPARE = """
função menores(v, a, b, p):   # todos de v[a] até v[b] são menores que p? || are all of v[a] to v[b] smaller than p?
  para j de a até b:
    se v[j] ≥ p: devolva falso
  devolva verdadeiro

função maiores(v, a, b, p):   # todos de v[a] até v[b] são pelo menos p? || are all of v[a] to v[b] at least p?
  para j de a até b:
    se v[j] < p: devolva falso
  devolva verdadeiro

função separe(v, p):
  k ← 0
  para i de 0 até tamanho(v) - 1:
    garanta ___
    se v[i] < p:
      troque(v, i, k)
      k ← k + 1
  devolva k
"""

M = missao(
    "a04", "04", "guindaste", 55,
    ("Conserte o programa", "Fix the program"),
    ("Receber código de outra pessoa, achar a entrada que o derruba, provar o conserto e reconhecer o defeito que se esconde na memória compartilhada.", "Take over someone else's code, find the input that breaks it, prove the fix, and recognise the bug that hides in shared memory."),
    [("O estaleiro herdou cinco programas de uma equipe que já foi embora. Todos rodam. Todos passaram no teste que alguém fez à mão. E todos dão resposta errada em alguma terça-feira.", "The shipyard inherited five programs from a team that has since left. They all run. They all passed the test someone did by hand. And they all give a wrong answer on some Tuesday."),
     ("Consertar começa antes de mexer: primeiro uma **entrada pequena** que mostra o defeito, depois a causa, depois a mudança. Quem pula a primeira parte costuma trocar um defeito por outro.", "Fixing starts before touching anything: first a **small input** that shows the bug, then the cause, then the change. People who skip the first part tend to swap one bug for another.")],
    [sub("As entradas que derrubam programas", "The inputs that break programs"),
     tab([("Tente", "Try"), ("Porque costuma quebrar", "Because it often breaks")],
         [[("lista vazia ou com um item", "an empty or one-item list"), ("`v[0]` ou `v[1]` que não existe", "`v[0]` or `v[1]` that does not exist")], [("valores repetidos", "repeated values"), ("comparações com `<` no lugar de `≤`, e o contrário", "comparisons with `<` instead of `≤`, and the other way round")], [("tudo negativo", "all negatives"), ("quem começou o máximo em 0", "whoever started the maximum at 0")], [("em ordem, e na ordem inversa", "in order, and in reverse order"), ("quem só atualiza uma das variáveis", "whoever updates only one of the variables")]],
         ("Uma lista curta para levar no bolso", "A short list to keep in your pocket")),
     sub("Um conserto do começo ao fim", "A fix from start to finish"),
     exemplo("""
função maior_salto(v):
  # deveria achar a maior diferença entre vizinhos || should find the largest difference between neighbours
  melhor ← 0
  para i de 1 até tamanho(v) - 1:
    melhor ← máximo(melhor, v[i] - v[i - 1])
  devolva melhor
""", "maior_salto([9, 2, 3])", "Com `[9, 2, 3]` ele devolve 1, e o maior salto é de 9 para 2, que vale 7. **Causa:** a conta sem `abs` dá -7 e perde para o 1. **Conserto:** `abs(v[i] - v[i - 1])`. Um teste só com listas crescentes jamais mostraria isso.", "With `[9, 2, 3]` it returns 1, while the largest jump is from 9 to 2, worth 7. **Cause:** without `abs` the result is -7, which loses to 1. **Fix:** `abs(v[i] - v[i - 1])`. A test with increasing lists only would never have shown it."),
     sub("A lista que mora em dois lugares", "The list that lives in two places"),
     tx("Guardar uma lista numa variável guarda um **caminho** até ela, e não uma cópia. Se dois nomes levam à mesma lista, mudar por um muda pelo outro. `lista(3, 0)` cria três zeros independentes. Já `lista(3, lista())` cria **uma** lista vazia e três caminhos até ela.", "Storing a list in a variable stores a **path** to it, not a copy. If two names lead to the same list, changing it through one changes it through the other. `list(3, 0)` creates three independent zeros. But `list(3, list())` creates **one** empty list and three paths to it.")],
    [contraexemplo(
        ("A entrada que derruba", "The input that breaks it"),
        ("`segundo(v)` deveria devolver o **segundo maior valor diferente** da lista: em `[7, 9, 9, 3]`, é 7. Se não existe um segundo valor, devolve `nada`. Este programa passou no teste `[1, 5, 8]`. Encontre uma lista em que ele erra.", "`second(v)` should return the **second largest distinct value** in the list: in `[7, 9, 9, 3]` it is 7. If there is no second value, it returns `none`. This program passed the test `[1, 5, 8]`. Find a list for which it is wrong."),
        [("""
função segundo(v):
  a ← v[0]; b ← v[0]
  para cada x em v:
    se x > a: b ← a; a ← x
    senão se x > b: b ← x
  devolva b
""", "o programa herdado", "the inherited program", "`a` e `b` começam no mesmo item. Se ele já é o maior, nada menor que ele consegue entrar em `b`.", "`a` and `b` start at the same item. If it is already the largest, nothing smaller can ever get into `b`.")],
        SEGUNDO, "segundo", "[5, 3]", "lista_curta",
        [("O teste que passou estava em ordem crescente. Que outra ordem você pode tentar?", "The test that passed was in increasing order. What other order can you try?"),
         ("Olhe a primeira linha: `a` e `b` começam com o mesmo valor. Quando esse valor é o maior de todos, quem consegue trocar `b`?", "Look at the first line: `a` and `b` start with the same value. When that value is the largest of all, who can replace `b`?"),
         ("Dois itens bastam: o maior primeiro.", "Two items are enough: the largest first.")],
        ("Uma entrada mínima vale ouro: com dois itens dá para seguir o programa inteiro na mão e ver o defeito nascer. Ela também vira o teste que impede o defeito de voltar.", "A minimal input is worth gold: with two items you can follow the whole program by hand and watch the bug appear. It also becomes the test that keeps the bug from coming back."),
        base="[1, 5, 8]", fracas=["[1, 2, 3]", "[1, 5, 8]"], forma=("Uma lista com 1 a 8 números.", "A list with 1 to 8 numbers.")),

     programa(
        ("Conserte sem trocar de defeito", "Fix it without swapping bugs"),
        ("Conserte `segundo(v)`. Vale para lista de qualquer tamanho, com repetidos e com negativos. Sem segundo valor diferente, devolva `nada`. Uma passada basta, sem ordenar.", "Fix `second(v)`. It must work for lists of any size, with repeats and with negatives. With no second distinct value, return `none`. One pass is enough, without sorting."),
        """
função segundo(v):
  a ← v[0]; b ← v[0]
  para cada x em v:
    se x > a: b ← a; a ← x
    senão se x > b: b ← x
  devolva b
""", SEGUNDO, "segundo",
        [caso("o maior vem primeiro", "the largest comes first", "[5, 3]"), caso("o maior se repete", "the largest repeats", "[7, 9, 9, 3]"), caso("todos iguais", "all equal", "[4, 4, 4]"), caso("tudo negativo", "all negative", "[-5, -2, -9]"), caso("lista vazia", "empty list", "[]")],
        [("Comece sem mentir: antes de ver qualquer item, não há maior nem segundo. Que valor diz isso?", "Start without lying: before seeing any item, there is no largest and no second. Which value says so?"),
         ("Com `a ← nada` e `b ← nada`, teste primeiro se ainda é `nada`: `se a = nada ou x > a`.", "With `a ← none` and `b ← none`, first check whether it is still `none`: `if a = none or x > a`."),
         ("Para o segundo, o valor precisa ser menor que `a`, porque repetido não conta, e maior que `b` ou o primeiro a entrar ali.", "For the second one, the value must be smaller than `a`, since repeats don't count, and larger than `b` or the first one to get in.")],
        ("Começar em `nada` obriga o programa a tratar o caso “ainda não vi”. Começar em 0 ou em `v[0]` inventa um dado que talvez nem esteja na lista.", "Starting at `none` forces the program to handle the “haven't seen any yet” case. Starting at 0 or at `v[0]` makes up a piece of data that may not even be in the list."),
        erradas=[errada("""
função segundo(v):
  a ← 0; b ← 0
  para cada x em v:
    se x > a: b ← a; a ← x
    senão se x < a e x > b: b ← x
  se b = 0: devolva nada
  devolva b
""", "Começar em 0 supõe que todos os valores são positivos. Com uma lista de negativos, ninguém ganha do zero.", "Starting at 0 assumes every value is positive. With a list of negatives, nobody beats zero."),
                 errada("""
função segundo(v):
  a ← nada; b ← nada
  para cada x em v:
    se a = nada ou x > a: b ← a; a ← x
    senão se b = nada ou x > b: b ← x
  devolva b
""", "Quando o maior se repete, ele mesmo entra como segundo. O enunciado pede o segundo valor **diferente**.", "When the largest repeats, it gets in as the second one too. The task asks for the second **distinct** value."),
                 errada("""
função segundo(v):
  a ← infinito × -1; b ← infinito × -1
  para cada x em v:
    se x > a: a ← x
    senão se x < a e x > b: b ← x
  se b = infinito × -1: devolva nada
  devolva b
""", "Quando aparece um novo maior, o antigo maior vira segundo. Seu programa joga o antigo fora.", "When a new largest shows up, the old largest becomes the second. Your program throws the old one away.")],
        outras=["""
função segundo(v):
  c ← conjunto(v)
  se tamanho(c) < 2: devolva nada
  remova(c, máximo(c))
  devolva máximo(c)
"""],
        proibe=("ordenada",), sorteio={"g": "poucos_valores", "n": [0, 6], "vezes": 80}, exemplo="segundo([7, 9, 9, 3])"),

     programa(
        ("A cauda perdida", "The lost tail"),
        ("`junte(a, b)` recebe duas listas em ordem e devolve uma só, também em ordem, com todos os itens. O herdado perde itens. Conserte em tempo linear, sem `ordenada`.", "`merge(a, b)` receives two sorted lists and returns a single one, also sorted, with every item. The inherited one loses items. Fix it in linear time, without `sorted`."),
        """
função junte(a, b):
  saida ← []; i ← 0; j ← 0
  enquanto i < tamanho(a) e j < tamanho(b):
    se a[i] ≤ b[j]:
      acrescente(saida, a[i]); i ← i + 1
    senão:
      acrescente(saida, b[j]); j ← j + 1
  devolva saida
""", """
função junte(a, b):
  saida ← []; i ← 0; j ← 0
  enquanto i < tamanho(a) e j < tamanho(b):
    se a[i] ≤ b[j]:
      acrescente(saida, a[i]); i ← i + 1
    senão:
      acrescente(saida, b[j]); j ← j + 1
  enquanto i < tamanho(a): acrescente(saida, a[i]); i ← i + 1
  enquanto j < tamanho(b): acrescente(saida, b[j]); j ← j + 1
  devolva saida
""", "junte",
        [caso("sobram os de b", "b's are left over", "[1, 4], [2, 3, 5, 6]"), caso("sobram os de a", "a's are left over", "[5, 6, 7], [1]"), caso("uma vazia", "one empty", "[], [1, 2]"), caso("as duas vazias", "both empty", "[], []"), caso("empates", "ties", "[2, 2], [2]")],
        [("O laço para quando **uma** das listas acaba. O que acontece com o resto da outra?", "The loop stops when **one** of the lists runs out. What happens to the rest of the other?"),
         ("Depois do laço, copie o que sobrou de `a` e o que sobrou de `b`. Só um dos dois terá sobra.", "After the loop, copy what is left of `a` and what is left of `b`. Only one of them will have leftovers."),
         ("Dois laços curtos: `enquanto i < tamanho(a):` e `enquanto j < tamanho(b):`.", "Two short loops: `while i < size(a):` and `while j < size(b):`.")],
        ("O `e` do laço está certo: com `ou`, uma das leituras cairia fora da lista. O que faltava era o depois do laço. Todo laço que para “quando um dos dois acaba” deixa essa pergunta no ar.", "The `and` in the loop is right: with `or`, one of the reads would fall off the list. What was missing is what comes after the loop. Every loop that stops “when either one runs out” leaves that question hanging."),
        erradas=[errada("""
função junte(a, b):
  saida ← []; i ← 0; j ← 0
  enquanto i < tamanho(a) e j < tamanho(b):
    se a[i] ≤ b[j]:
      acrescente(saida, a[i]); i ← i + 1
    senão:
      acrescente(saida, b[j]); j ← j + 1
  devolva saida
""", "Quando uma lista acaba, o resto da outra fica para trás. O laço principal não dá conta dessa cauda.", "When one list runs out, the rest of the other is left behind. The main loop doesn't handle that tail."),
                 errada("""
função junte(a, b):
  saida ← []; i ← 0; j ← 0
  enquanto i < tamanho(a) ou j < tamanho(b):
    se a[i] ≤ b[j]:
      acrescente(saida, a[i]); i ← i + 1
    senão:
      acrescente(saida, b[j]); j ← j + 1
  devolva saida
""", "Com `ou`, o laço continua depois que uma lista acaba e lê uma posição que não existe. O `e` estava certo; falta copiar a sobra depois do laço.", "With `or`, the loop goes on after one list runs out and reads a position that doesn't exist. The `and` was right; what is missing is copying the leftovers after the loop."),
                 errada("""
função junte(a, b):
  saida ← copie(a)
  para cada x em b:
    k ← 0
    enquanto k < tamanho(saida) e saida[k] ≤ x: k ← k + 1
    insira(saida, k, x)
  devolva saida
""", "Certo, mas cada inserção procura desde o começo e empurra os vizinhos. As duas listas já estão em ordem: basta comparar as frentes.", "Right, but each insertion searches from the start and pushes the neighbours along. Both lists are already sorted: comparing the fronts is enough.", lenta=True)],
        proibe=("ordenada",), sorteio={"g": "duas_ordenadas", "n": [0, 6], "vezes": 60}, grande={"g": "duas_ordenadas", "ns": [128, 512, 2048], "lim": ["n", 50]}, exemplo="junte([1, 4], [2, 3, 5, 6])", desenho={"de": "saida"}),

     invariante(
        ("A prova da separação", "Proving the split"),
        ("`separe(v, p)` põe os menores que `p` na frente e devolve quantos são: é o passo central do quicksort. Escreva o **invariante** do laço. Use `menores(v, a, b, p)` e `maiores(v, a, b, p)`, que já estão no arquivo; para um trecho vazio, as duas dão verdadeiro. O invariante também precisa denunciar três versões com defeito.", "`split(v, p)` moves the values smaller than `p` to the front and returns how many there are: it is the core step of quicksort. Write the loop's **invariant**. Use `smaller(v, a, b, p)` and `larger(v, a, b, p)`, which are already in the file; for an empty stretch, both give true. The invariant must also expose three faulty versions."),
        SEPARE, "menores(v, 0, k - 1, p) e maiores(v, k, i - 1, p)", "separe",
        [caso("misturados", "mixed", "[5, 1, 8, 2, 9, 3], 4"), caso("todos menores", "all smaller", "[1, 2, 3], 9"), caso("todos maiores", "all larger", "[7, 8, 9], 1"), caso("valores iguais a p", "values equal to p", "[4, 4, 1, 4], 4")],
        [("No meio do laço a lista tem três regiões: já separados pequenos, já separados grandes e ainda não vistos. Onde cada uma começa e acaba?", "In the middle of the loop the list has three regions: small ones already placed, large ones already placed, and not yet seen. Where does each start and end?"),
         ("Os pequenos vão de 0 até `k - 1`. Os grandes vão de `k` até `i - 1`. De `i` em diante, nada se sabe.", "The small ones go from 0 to `k - 1`. The large ones go from `k` to `i - 1`. From `i` on, nothing is known."),
         ("Junte as duas afirmações com `e`: `menores(v, 0, k - 1, p) e maiores(v, k, ..., p)`.", "Join the two statements with `and`: `smaller(v, 0, k - 1, p) and larger(v, k, ..., p)`.")],
        ("Quando o laço acaba, `i` passou por tudo e a região “não vistos” sumiu. O que sobra do invariante é exatamente o que se queria: menores à esquerda de `k`, o resto à direita. O invariante bom é aquele que, no fim, **vira** a resposta.", "When the loop ends, `i` has gone through everything and the “not seen” region is gone. What is left of the invariant is exactly what we wanted: smaller ones to the left of `k`, the rest to the right. A good invariant is one that, at the end, **becomes** the answer."),
        [(SEPARE.replace("      troque(v, i, k)\n      k ← k + 1", "      k ← k + 1\n      se k < tamanho(v): troque(v, i, k)"), "a versão que anda com `k` antes de trocar", "the version that moves `k` before swapping"),
         (SEPARE.replace("se v[i] < p:", "se v[i] ≤ p:"), "a versão que também leva os iguais a `p` para a frente", "the version that also moves values equal to `p` to the front"),
         (SEPARE.replace("      troque(v, i, k)\n", "      v[k] ← v[i]\n"), "a versão que copia no lugar de trocar e perde um valor", "the version that copies instead of swapping and loses a value")],
        fracas=["k ≤ i", "menores(v, 0, k - 1, p)", "maiores(v, k, i - 1, p)"],
        sorteio={"g": "separar", "n": [0, 9], "vezes": 60}, exemplo="separe([5, 1, 8, 2, 9, 3], 4)", desenho={"de": "v"}),

     programa(
        ("As caixas que se copiam", "The boxes that copy each other"),
        ("`distribua(n, entregas)` tem `n` caixas numeradas a partir de 0 e uma lista de entregas `[caixa, item]`. Devolve a lista das caixas, cada uma com os seus itens na ordem de chegada. O herdado faz algo assombrado: o item posto numa caixa aparece em todas. Ache a causa e conserte.", "`distribute(n, deliveries)` has `n` boxes numbered from 0 and a list of deliveries `[box, item]`. It returns the list of boxes, each with its items in order of arrival. The inherited one does something spooky: an item put in one box shows up in all of them. Find the cause and fix it."),
        """
função distribua(n, entregas):
  caixas ← lista(n, lista())
  para cada c, x em entregas:
    acrescente(caixas[c], x)
  devolva caixas
""", """
função distribua(n, entregas):
  caixas ← lista()
  repita n vezes: acrescente(caixas, lista())
  para cada c, x em entregas:
    acrescente(caixas[c], x)
  devolva caixas
""", "distribua",
        [caso("duas caixas", "two boxes", "2, [[0, 5], [1, 7], [0, 9]]"), caso("caixa sem entrega", "a box with no delivery", "3, [[2, 1]]"), caso("nenhuma entrega", "no deliveries", "2, []"), caso("nenhuma caixa", "no boxes", "0, []")],
        [("Rode o rastro com duas caixas e olhe as duas depois da primeira entrega. Quantas listas existem de verdade?", "Run the trace with two boxes and look at both after the first delivery. How many lists really exist?"),
         ("`lista(n, lista())` calcula `lista()` **uma vez** e repete o caminho até ela `n` vezes.", "`list(n, list())` computes `list()` **once** and repeats the path to it `n` times."),
         ("Crie cada caixa no seu próprio momento: comece com `caixas ← lista()` e repita `n` vezes `acrescente(caixas, lista())`.", "Create each box in its own moment: start with `boxes ← list()` and repeat `n` times `append(boxes, list())`.")],
        ("O programa nunca errou uma conta: ele tinha uma lista só, com `n` nomes. Esse defeito é famoso em Python (`[[]] * n`) e aparece igual em JavaScript, Java e C#. O sinal é sempre o mesmo: mudar um lugar muda outros.", "The program never got a sum wrong: it had a single list with `n` names. This bug is famous in Python (`[[]] * n`) and looks the same in JavaScript, Java and C#. The sign is always the same: changing one place changes others."),
        erradas=[errada("""
função distribua(n, entregas):
  caixas ← lista(n, lista())
  para cada c, x em entregas:
    acrescente(caixas[c], x)
  devolva caixas
""", "Todas as caixas são a **mesma** lista. `lista(n, lista())` cria uma lista e guarda o caminho até ela `n` vezes.", "All the boxes are the **same** list. `list(n, list())` creates one list and stores the path to it `n` times.")],
        outras=["""
função distribua(n, entregas):
  caixas ← lista(n, nada)
  para i de 0 até n - 1: caixas[i] ← lista()
  para cada c, x em entregas: acrescente(caixas[c], x)
  devolva caixas
"""],
        sorteio={"g": "entregas", "n": [1, 5], "vezes": 30}, exemplo="distribua(3, [[0, 5], [1, 7], [0, 9]])", desenho={"de": "caixas"}),

     programa(
        ("A roda no mesmo lugar", "The wheel that stays put"),
        ("O quinto programa se perdeu, e você vai escrevê-lo. `gire(v, k)` roda a lista `k` casas para a direita: `[1, 2, 3, 4, 5]` com `k = 2` vira `[4, 5, 1, 2, 3]`. A lista é enorme e **não cabe uma segunda cópia** na memória: mexa na própria `v` e devolva-a. `k` pode ser maior que o tamanho, e a lista pode estar vazia.", "The fifth program was lost, and you will write it. `rotate(v, k)` turns the list `k` slots to the right: `[1, 2, 3, 4, 5]` with `k = 2` becomes `[4, 5, 1, 2, 3]`. The list is huge and a **second copy won't fit** in memory: work on `v` itself and return it. `k` can be larger than the size, and the list can be empty."),
        """
função gire(v, k):
  devolva v
""", """
função vire(v, i, j):
  enquanto i < j:
    troque(v, i, j)
    i ← i + 1; j ← j - 1

função gire(v, k):
  n ← tamanho(v)
  se n = 0: devolva v
  k ← k mod n
  vire(v, 0, n - 1)
  vire(v, 0, k - 1)
  vire(v, k, n - 1)
  devolva v
""", "gire",
        [caso("o exemplo", "the example", "[1, 2, 3, 4, 5], 2"), caso("volta completa", "a full turn", "[1, 2, 3], 3"), caso("k maior que n", "k larger than n", "[1, 2, 3], 7"), caso("lista vazia", "empty list", "[], 4"), caso("não gira", "no turn", "[8, 9], 0")],
        [("Girar `n` casas não muda nada. Então `k` pode virar `k mod n`, desde que `n` não seja zero.", "Turning `n` slots changes nothing. So `k` can become `k mod n`, as long as `n` is not zero."),
         ("Vire a lista inteira de trás para a frente e olhe o resultado: os `k` primeiros já são os certos, só que invertidos.", "Reverse the whole list and look at the result: the first `k` are already the right ones, only reversed."),
         ("São três viradas: a lista toda, depois de 0 a `k - 1`, depois de `k` a `n - 1`. Cada virada troca pontas com dois ponteiros.", "It takes three reversals: the whole list, then 0 to `k - 1`, then `k` to `n - 1`. Each reversal swaps ends with two pointers.")],
        ("Três viradas mexem em cada item no máximo duas vezes, e a memória extra são três variáveis. O caso vazio não é detalhe: sem o teste, `k mod 0` derruba o programa.", "Three reversals touch each item at most twice, and the extra memory is three variables. The empty case is no detail: without the check, `k mod 0` brings the program down."),
        erradas=[errada("""
função gire(v, k):
  n ← tamanho(v)
  se n = 0: devolva v
  k ← k mod n
  repita k vezes:
    x ← retire(v)
    insira(v, 0, x)
  devolva v
""", "Certo e sem cópia, mas cada casa girada empurra a lista inteira: são `n × k` movimentos.", "Right and with no copy, but every slot turned pushes the whole list: that is `n × k` moves.", lenta=True),
                 errada("""
função vire(v, i, j):
  enquanto i < j:
    troque(v, i, j)
    i ← i + 1; j ← j - 1

função gire(v, k):
  n ← tamanho(v)
  se n = 0 ou k ≥ n: devolva v
  vire(v, 0, n - 1)
  vire(v, 0, k - 1)
  vire(v, k, n - 1)
  devolva v
""", "Quando `k` passa do tamanho, a roda deu voltas completas e ainda anda o resto: `k mod n`.", "When `k` exceeds the size, the wheel made full turns and still moves the remainder: `k mod n`."),
                 errada("""
função vire(v, i, j):
  enquanto i < j:
    troque(v, i, j)
    i ← i + 1; j ← j - 1

função gire(v, k):
  n ← tamanho(v)
  se n = 0: devolva v
  k ← k mod n
  vire(v, 0, k - 1)
  vire(v, k, n - 1)
  vire(v, 0, n - 1)
  devolva v
""", "As três viradas estão aí, mas nessa ordem a lista gira para a **esquerda**. Comece pela virada inteira.", "All three reversals are there, but in this order the list turns to the **left**. Start with the full reversal.")],
        sorteio={"g": "girar", "n": [0, 8], "vezes": 60}, grande={"g": "girar", "ns": [128, 512, 2048], "lim": ["n", 40], "cel": ["1", 40]}, exemplo="gire([1, 2, 3, 4, 5], 2)", sozinho=True, desenho={"de": "v"})],
    ("Testes mostram que há defeito; não provam que não há. O invariante prova, desde que você acredite nele para **toda** entrada. Na prática as duas coisas andam juntas: invariante para o laço difícil, testes de borda para o resto.", "Tests show that there is a bug; they don't prove there isn't one. An invariant does, as long as you believe it for **every** input. In practice the two go together: an invariant for the tricky loop, edge tests for the rest."),
    ("Todo relato de defeito que se preza traz uma entrada mínima que o reproduz. Ferramentas de teste por propriedades, como o Hypothesis em Python, sorteiam entradas e depois as **encolhem** até a menor que falha, como você fez na etapa 1.", "Every bug report worth its name comes with a minimal input that reproduces it. Property-based testing tools, such as Hypothesis in Python, draw inputs and then **shrink** them to the smallest one that fails, just as you did in stage 1."),
    {"maior_salto": "largest_jump", "segundo": "second", "junte": "merge", "menores": "smaller", "maiores": "larger", "separe": "split", "distribua": "distribute", "entregas": "deliveries", "caixas": "boxes", "vire": "flip", "gire": "rotate"},
    quem="mora", pontes=[("Lição do Mundo 12: invariante e terminação", "World 12 lesson: invariant and termination", "#/licao/invariante-e-terminacao"), ("Coral.py: testes com pytest", "Coral.py: tests with pytest", "/coral-py/")],
    fontes=[("Hypothesis: testes por propriedades", "https://hypothesis.readthedocs.io/")],
)
