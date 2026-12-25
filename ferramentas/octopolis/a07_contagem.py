from .base import *

M = missao(
    "a07", "07", "silos", 50,
    ("Contagem e o limite n log n", "Counting and the n log n limit"),
    ("Entender por que nenhuma ordenação que só compara escapa de n log n no pior caso, e como ordenar mais rápido quando os valores são poucos.", "Understand why no comparison sort can beat n log n in the worst case, and how to sort faster when there are few possible values."),
    [("O celeiro de conchas separa 3 milhões de conchas por tamanho, e só existem tamanhos de 0 a 99. O merge sort faria cerca de 60 milhões de comparações.", "The shell barn sorts 3 million shells by size, and sizes only go from 0 to 99. Merge sort would do about 60 million comparisons."),
     ("Quem trabalha lá não compara nada: tem 100 silos e joga cada concha no seu. Uma passada para guardar, outra para recolher.", "The people who work there compare nothing: they have 100 silos and drop each shell into its own. One pass to put them away, another to collect them.")],
    [sub("Por que comparar tem um preço mínimo", "Why comparing has a minimum price"),
     tx("Três itens podem chegar em 6 ordens diferentes (3 × 2 × 1). Uma comparação só tem duas respostas, então ela separa as ordens possíveis em dois grupos. Para sobrar uma ordem só, no pior caso, são precisas pelo menos `log₂ 6 ≈ 2,6`, ou seja, **3** comparações.", "Three items can arrive in 6 different orders (3 × 2 × 1). A comparison only has two answers, so it splits the possible orders into two groups. To be left with a single order, in the worst case, you need at least `log₂ 6 ≈ 2.6`, that is, **3** comparisons."),
     tx("Com `n` itens são `n!` ordens, e `log₂(n!)` cresce como `n log n`. No pior caso, esse piso vale para **qualquer** algoritmo que só compara, inclusive os que ninguém inventou ainda. Para ganhar disso, é preciso usar outra informação: o próprio valor como endereço.", "With `n` items there are `n!` orders, and `log₂(n!)` grows like `n log n`. In the worst case, that floor holds for **any** algorithm that only compares, including the ones nobody has invented yet. To beat it, you must use other information: the value itself as an address."),
     sub("Contar no lugar de comparar", "Counting instead of comparing"),
     exemplo("""
função mais_comum(v, k):
  quantos ← lista(k, 0)
  para cada x em v:
    quantos[x] ← quantos[x] + 1   # o valor é o endereço || the value is the address
  melhor ← 0
  para x de 0 até k - 1:
    se quantos[x] > quantos[melhor]: melhor ← x
  devolva melhor
""", "mais_comum([2, 0, 3, 2, 1, 2, 0], 4)", "Uma casa para cada valor possível, de 0 a `k - 1`. Contar custa `n`; percorrer as casas custa `k`.", "One slot for each possible value, from 0 to `k - 1`. Counting costs `n`; walking the slots costs `k`."),
     nota("Estável quer dizer: quem empata sai na mesma ordem em que entrou. Se você ordena por nome e depois por setor, a segunda ordenação só preserva os nomes se for estável.", "Stable means: ties come out in the same order they went in. If you sort by name and then by department, the second sort only preserves the names if it is stable.")],
    [programa(
        ("Os cem silos", "The hundred silos"),
        ("`ordene(v, k)` devolve uma lista nova com os valores de `v` em ordem crescente. Todos são inteiros de 0 a `k - 1`. Sem `ordenada` e sem comparar item com item: o trabalho precisa ser proporcional a `n + k`.", "`counting_sort(v, k)` returns a new list with the values of `v` in increasing order. They are all whole numbers from 0 to `k - 1`. No `sorted` and no comparing item to item: the work must be proportional to `n + k`."),
        """
função ordene(v, k):
  quantos ← lista(k, 0)
  saida ← []
  devolva saida
""", """
função ordene(v, k):
  quantos ← lista(k, 0)
  para cada x em v: quantos[x] ← quantos[x] + 1
  saida ← []
  para x de 0 até k - 1:
    repita quantos[x] vezes: acrescente(saida, x)
  devolva saida
""", "ordene",
        [caso("com repetidos", "with repeats", "[2, 0, 3, 2, 1, 2, 0], 4"), caso("o maior valor possível", "the largest possible value", "[4, 4, 0], 5"), caso("lista vazia", "empty list", "[], 3"), caso("já em ordem", "already sorted", "[0, 1, 2], 3")],
        [("Primeiro conte quantas vezes cada valor aparece, como no exemplo do guia.", "First count how many times each value appears, as in the guide's example."),
         ("Depois percorra os valores de 0 a `k - 1`, em ordem, e escreva cada um tantas vezes quantas ele apareceu.", "Then walk the values from 0 to `k - 1`, in order, writing each as many times as it appeared."),
         ("O segundo laço: `para x de 0 até k - 1:` e, dentro, `repita quantos[x] vezes: acrescente(saida, x)`.", "The second loop: `for x from 0 to k - 1:` and, inside, `repeat counts[x] times: append(out, x)`.")],
        ("São dois laços encaixados, e mesmo assim o custo é `n + k`: somando todas as voltas do laço de dentro, dá exatamente `n`. Conte o trabalho **total**, e não a profundidade dos laços.", "There are two nested loops, and the cost is still `n + k`: adding up all the passes of the inner loop gives exactly `n`. Count the **total** work, not how deep the loops go."),
        erradas=[errada("""
função ordene(v, k):
  quantos ← lista(k, 0)
  para cada x em v: quantos[x] ← quantos[x] + 1
  saida ← []
  para x de 0 até k - 1:
    se quantos[x] > 0: acrescente(saida, x)
  devolva saida
""", "Cada valor saiu uma vez só: os repetidos sumiram. Escreva o valor tantas vezes quantas ele foi contado.", "Each value came out only once: the repeats are gone. Write the value as many times as it was counted."),
                 errada("""
função ordene(v, k):
  quantos ← lista(k - 1, 0)
  para cada x em v: quantos[x] ← quantos[x] + 1
  saida ← []
  para x de 0 até k - 2:
    repita quantos[x] vezes: acrescente(saida, x)
  devolva saida
""", "De 0 a `k - 1` são `k` valores. Com `k - 1` casas, o maior valor não tem onde cair.", "From 0 to `k - 1` there are `k` values. With `k - 1` slots, the largest value has nowhere to go."),
                 errada("""
função ordene(v, k):
  saida ← []
  para x de 0 até k - 1:
    para cada y em v:
      se y = x: acrescente(saida, x)
  devolva saida
""", "Certo, mas você releu a lista inteira para cada valor possível: `n × k`. Conte tudo em uma passada.", "Right, but you reread the whole list for every possible value: `n × k`. Count everything in a single pass.", lenta=True)],
        proibe=("ordenada", "heap"), sorteio={"g": "faixa_k", "n": [0, 10], "vezes": 50}, grande={"g": "faixa_k", "ns": [128, 512, 2048], "lim": ["n", 30], "nome": P("O(n + k)", "O(n + k)")}, exemplo="ordene([2, 0, 3, 2, 1, 2, 0], 4)", desenho={"de": "quantos"}),

     conta(
        ("O piso das comparações", "The floor on comparisons"),
        ("Um algoritmo ordena **4 itens** diferentes só fazendo comparações de dois em dois. No **pior caso**, qual é o menor número de comparações que ele precisa garantir, por melhor que seja?", "An algorithm sorts **4 distinct items** using only pairwise comparisons. In the **worst case**, what is the smallest number of comparisons it must be prepared to make, however good it is?"),
        5, [(4, "Com 4 comparações, cada uma com 2 respostas, dá para separar 2⁴ = 16 situações. As ordens possíveis são 24.", "With 4 comparisons, each with 2 answers, you can tell 2⁴ = 16 situations apart. There are 24 possible orders."), (6, "Comparar todos os pares dá 6, mas dá para fazer melhor: o merge sort ordena 4 itens com no máximo 5.", "Comparing every pair gives 6, but you can do better: merge sort sorts 4 items with at most 5."), (24, "24 é a quantidade de **ordens** possíveis. Cada comparação corta esse número pela metade, no melhor dos casos.", "24 is the number of possible **orders**. Each comparison halves that number, at best."), (3, "Com 3 comparações você separa 2³ = 8 situações. As ordens possíveis são 24.", "With 3 comparisons you tell 2³ = 8 situations apart. There are 24 possible orders.")],
        [("Quantas ordens diferentes 4 itens podem ter?", "How many different orders can 4 items have?"), ("São 4 × 3 × 2 × 1 = 24. Cada comparação separa em dois grupos: depois de `c` comparações, no máximo 2ᶜ situações diferentes.", "4 × 3 × 2 × 1 = 24. Each comparison splits into two groups: after `c` comparisons, at most 2ᶜ different situations."), ("Procure o menor `c` com 2ᶜ ≥ 24. Já se sabe que 2⁴ = 16.", "Look for the smallest `c` with 2ᶜ ≥ 24. You know that 2⁴ = 16.")],
        ("2⁵ = 32 é a primeira potência que cobre as 24 ordens. O argumento não olha para nenhum algoritmo em particular, e por isso vale para todos. É assim que se prova que n log n não pode ser vencido por comparação.", "2⁵ = 32 is the first power that covers the 24 orders. The argument looks at no particular algorithm, which is why it holds for all of them. That is how one proves that n log n can't be beaten by comparing.")),

     programa(
        ("Sem furar a fila", "No jumping the queue"),
        ("Agora cada pedido é `[prioridade, nome]`, com prioridade de 0 a `k - 1`. `por_prioridade(pedidos, k)` devolve os pedidos em ordem de prioridade, e quem empata sai **na ordem em que chegou**. O trabalho continua proporcional a `n + k`.", "Now each order is `[priority, name]`, with priority from 0 to `k - 1`. `by_priority(orders, k)` returns the orders sorted by priority, and ties come out **in the order they arrived**. The work is still proportional to `n + k`."),
        """
função por_prioridade(pedidos, k):
  devolva pedidos
""", """
função por_prioridade(pedidos, k):
  silos ← lista()
  repita k vezes: acrescente(silos, lista())
  para cada q em pedidos: acrescente(silos[q[0]], q)
  saida ← []
  para cada s em silos:
    para cada q em s: acrescente(saida, q)
  devolva saida
""", "por_prioridade",
        [caso("empates em ordem de chegada", "ties in order of arrival", '[[1, "Ana"], [0, "Beto"], [1, "Caio"], [0, "Davi"]], 2'), caso("prioridade sem ninguém", "a priority with nobody", '[[2, "Eva"], [0, "Fábio"]], 4'), caso("todos iguais", "all the same", '[[0, "x"], [0, "y"], [0, "z"]], 1'), caso("nenhum pedido", "no orders", "[], 3")],
        [("Contar não basta: agora os itens têm nome. Guarde os próprios pedidos em cada silo.", "Counting is not enough: the items have names now. Store the orders themselves in each silo."),
         ("Crie `k` listas **diferentes**. Já viu o que acontece com `lista(k, lista())`?", "Create `k` **different** lists. Have you seen what `list(k, list())` does?"),
         ("Percorra os pedidos na ordem de chegada, acrescentando cada um ao fim do seu silo. Depois recolha os silos do 0 ao `k - 1`.", "Walk the orders as they arrived, appending each to the end of its silo. Then collect the silos from 0 to `k - 1`.")],
        ("Acrescentar no fim e recolher do começo é o que dá a estabilidade, de graça. A versão clássica faz o mesmo com contagens e posições, sem listas dentro de listas.", "Appending at the end and collecting from the start is what gives you stability, for free. The classic version does the same with counts and positions, with no lists inside lists."),
        erradas=[errada("""
função por_prioridade(pedidos, k):
  silos ← lista(k, lista())
  para cada q em pedidos: acrescente(silos[q[0]], q)
  saida ← []
  para cada s em silos:
    para cada q em s: acrescente(saida, q)
  devolva saida
""", "`lista(k, lista())` cria um silo só, com `k` nomes: cada pedido aparece em todos. Crie uma lista nova para cada um.", "`list(k, list())` creates a single silo with `k` names: every order shows up in all of them. Create a new list for each."),
                 errada("""
função por_prioridade(pedidos, k):
  silos ← lista()
  repita k vezes: acrescente(silos, lista())
  para cada q em pedidos: acrescente(silos[q[0]], q)
  saida ← []
  para cada s em silos:
    enquanto tamanho(s) > 0: acrescente(saida, retire(s))
  devolva saida
""", "As prioridades estão certas, mas quem chegou por último no silo saiu primeiro. `retire` tira do fim: percorra o silo do começo.", "The priorities are right, but the last to enter the silo came out first. `pop` takes from the end: walk the silo from the start."),
                 errada("""
função por_prioridade(pedidos, k):
  saida ← []
  para p de 0 até k - 1:
    para cada q em pedidos:
      se q[0] = p: acrescente(saida, q)
  devolva saida
""", "Certo e estável, mas relê todos os pedidos para cada prioridade. Distribua em uma passada só.", "Right and stable, but it rereads every order for each priority. Distribute them in a single pass.", lenta=True)],
        proibe=("ordenada", "heap"), sorteio={"g": "pedidos", "n": [0, 9], "vezes": 50}, grande={"g": "pedidos", "ns": [128, 512, 2048], "lim": ["n", 55], "nome": P("O(n + k)", "O(n + k)")}, exemplo='por_prioridade([[1, "Ana"], [0, "Beto"], [1, "Caio"], [0, "Davi"]], 2)', desenho={"de": "silos"}),

     decisao(
        ("Quando o silo não compensa", "When the silo isn't worth it"),
        ("Em qual destes casos a ordenação por contagem é a **pior** escolha?", "In which of these cases is counting sort the **worst** choice?"),
        [op("200 códigos de barras de 13 algarismos, que precisam sair em ordem crescente uma vez por dia", "200 barcodes of 13 digits each, which must come out in increasing order once a day", "Seriam 10 trilhões de casas para 200 valores. O custo é `n + k`, e aqui `k` engole tudo. Qualquer ordenação comum faz isso em menos de 2 mil comparações.", "That would be 10 trillion slots for 200 values. The cost is `n + k`, and here `k` swallows everything. Any ordinary sort does it in fewer than 2 thousand comparisons.", True),
         op("8 milhões de idades de pacientes, de 0 a 120 anos, para montar um gráfico por faixa etária", "8 million patients' ages, from 0 to 120 years, to build a chart by age group", "Este é o caso ideal: 121 casas para 8 milhões de valores.", "This is the ideal case: 121 slots for 8 million values."),
         op("50 mil notas de 0 a 1.000, em que os empates precisam manter a ordem de entrega das provas", "50 thousand scores from 0 to 1,000, where ties must keep the order in which the exams were handed in", "São 1.001 casas para 50 mil valores, e a contagem com silos é estável. Funciona muito bem.", "That is 1,001 slots for 50 thousand values, and counting with silos is stable. It works very well.")],
        [("O custo é `n + k`. Em cada caso, quem é `n` e quem é `k`?", "The cost is `n + k`. In each case, which is `n` and which is `k`?"), ("O método ganha quando `k` é parecido com `n` ou menor.", "The method wins when `k` is about the same as `n` or smaller."), ("Quantos códigos de 13 algarismos existem? Compare com 200.", "How many 13-digit codes exist? Compare that with 200.")],
        ("A regra: contagem vale a pena quando a **faixa** de valores não é muito maior que a quantidade de itens. Fora disso, ou você compara, ou quebra a chave em pedaços pequenos, que é a próxima etapa.", "The rule: counting pays off when the **range** of values is not much larger than the number of items. Otherwise, either you compare or you break the key into small pieces, which is the next stage.")),

     programa(
        ("Algarismo por algarismo", "Digit by digit"),
        ("Os códigos do porto vão de 0 a 999.999: um silo para cada valor não cabe na memória. Mas cada **algarismo** só vai de 0 a 9. Escreva `ordene_codigos(v)`: devolve os números em ordem crescente, sem `ordenada`, sem `heap` e sem gastar mais memória do que uma quantidade proporcional a `n`.", "The harbour codes go from 0 to 999,999: one silo per value won't fit in memory. But each **digit** only goes from 0 to 9. Write `sort_codes(v)`: it returns the numbers in increasing order, without `sorted`, without `heap` and without using more memory than an amount proportional to `n`."),
        """
função ordene_codigos(v):
  devolva v
""", """
função ordene_codigos(v):
  casa ← 1
  repita 6 vezes:
    silos ← lista()
    repita 10 vezes: acrescente(silos, lista())
    para cada x em v: acrescente(silos[x div casa mod 10], x)
    v ← []
    para cada s em silos:
      para cada x em s: acrescente(v, x)
    casa ← casa × 10
  devolva v
""", "ordene_codigos",
        [caso("tamanhos diferentes", "different lengths", "[170, 45, 75, 90, 802, 24, 2, 66]"), caso("com zeros à esquerda", "with leading zeros", "[100000, 1, 10, 999999, 0]"), caso("repetidos", "repeats", "[5, 5, 3, 5]"), caso("vazia", "empty", "[]")],
        [("Ordene pelo **último** algarismo usando dez silos. Depois pelo penúltimo, e assim até o primeiro. Por que a ordem anterior não se perde?", "Sort by the **last** digit using ten silos. Then by the second to last, and so on up to the first. Why isn't the earlier order lost?"),
         ("Porque cada passada é estável: quem empata neste algarismo mantém a ordem dos algarismos já vistos. O algarismo da casa `c` (1, 10, 100...) é `x div c mod 10`.", "Because each pass is stable: ties on this digit keep the order of the digits already seen. The digit at place `c` (1, 10, 100...) is `x div c mod 10`."),
         ("São 6 passadas. Em cada uma: crie 10 listas novas, distribua, junte tudo de volta em `v` e multiplique a casa por 10.", "That is 6 passes. In each: create 10 new lists, distribute, gather everything back into `v` and multiply the place by 10.")],
        ("São 6 passadas de custo `n + 10`. Em troca de comparar, você usou os algarismos como endereço. O invariante: depois da passada `p`, a lista está em ordem pelos últimos `p` algarismos. Um merge sort escrito por você também passaria aqui; a conta das operações mostra a diferença.", "Six passes costing `n + 10` each. Instead of comparing, you used the digits as an address. The invariant: after pass `p`, the list is sorted by its last `p` digits. A merge sort of your own would pass here too; the operation count shows the difference."),
        erradas=[errada("""
função ordene_codigos(v):
  casa ← 100000
  repita 6 vezes:
    silos ← lista()
    repita 10 vezes: acrescente(silos, lista())
    para cada x em v: acrescente(silos[x div casa mod 10], x)
    v ← []
    para cada s em silos:
      para cada x em s: acrescente(v, x)
    casa ← casa div 10
  devolva v
""", "Começando pelo primeiro algarismo, cada passada seguinte desfaz a anterior. A última passada é a que manda: ela precisa ser a do algarismo mais importante.", "Starting from the first digit, every later pass undoes the previous one. The last pass has the final say: it must be the one for the most significant digit."),
                 errada("""
função ordene_codigos(v):
  casa ← 1
  repita 3 vezes:
    silos ← lista()
    repita 10 vezes: acrescente(silos, lista())
    para cada x em v: acrescente(silos[x div casa mod 10], x)
    v ← []
    para cada s em silos:
      para cada x em s: acrescente(v, x)
    casa ← casa × 10
  devolva v
""", "Três passadas ordenam só pelos três últimos algarismos. Os códigos têm até seis.", "Three passes only sort by the last three digits. Codes have up to six."),
                 errada("""
função ordene_codigos(v):
  v ← copie(v)
  para i de 1 até tamanho(v) - 1:
    j ← i
    enquanto j > 0 e v[j - 1] > v[j]:
      troque(v, j - 1, j); j ← j - 1
  devolva v
""", "A ordenação por inserção acerta, mas é quadrática. Use os algarismos como endereço: dez silos por passada.", "Insertion sort gets it right, but it is quadratic. Use the digits as an address: ten silos per pass.", lenta=True)],
        proibe=("ordenada", "heap"), sorteio={"g": "codigos", "n": [0, 10], "vezes": 40}, grande={"g": "codigos", "ns": [256, 1024, 4096], "lim": ["nlog", 40], "cel": ["n", 40]}, exemplo="ordene_codigos([170, 45, 75, 802, 24, 2])", sozinho=True, desenho={"de": "silos"})],
    ("A contagem exige chaves inteiras numa faixa conhecida, ou que possam ser quebradas em pedaços assim. Para textos longos, decimais ou regras de comparação inventadas pelo usuário, a ordenação por comparação continua sendo a resposta.", "Counting needs whole-number keys in a known range, or keys that can be broken into such pieces. For long texts, decimals or comparison rules made up by the user, comparison sorting is still the answer."),
    ("No dia a dia você chama `sorted`, que em Python é o Timsort: por comparação, estável e quase linear em dados já meio arrumados. A ordenação por algarismos aparece em bancos colunares, placas de vídeo e processamento de textos em massa.", "Day to day you call `sorted`, which in Python is Timsort: comparison based, stable and almost linear on data that is already partly sorted. Digit sorting shows up in columnar databases, graphics cards and bulk text processing."),
    {"mais_comum": "most_common", "quantos": "counts", "ordene": "counting_sort", "por_prioridade": "by_priority", "pedidos": "orders", "silos": "silos", "ordene_codigos": "sort_codes", "casa": "place"},
    quem="lia", pontes=[("Lição do Mundo 07: estabilidade", "World 07 lesson: stability", "#/licao/estabilidade"), ("Nautilus.math: logaritmos e contagem", "Nautilus.math: logarithms and counting", "/nautilus-math/")],
)
