from .base import *

TAB = """
função monte(itens, cap):
  n ← tamanho(itens)
  t ← tabela(n + 1, cap + 1, 0)
  para i de 1 até n:
    peso, valor ← itens[i - 1]
    para c de 0 até cap:
      t[i][c] ← t[i - 1][c]
      se peso ≤ c: t[i][c] ← máximo(t[i][c], t[i - 1][c - peso] + valor)
  devolva t
"""
LCS = """
função monte(a, b):
  t ← tabela(tamanho(a) + 1, tamanho(b) + 1, 0)
  para i de 1 até tamanho(a):
    para j de 1 até tamanho(b):
      se a[i - 1] = b[j - 1]: t[i][j] ← t[i - 1][j - 1] + 1
      senão: t[i][j] ← máximo(t[i - 1][j], t[i][j - 1])
  devolva t
"""

M = missao(
    "a13", "11", "tear", 65,
    ("Tabelas que lembram", "Tables that remember"),
    ("Montar programação dinâmica em duas dimensões e percorrer a tabela de volta para dizer qual foi a escolha, e não só quanto ela vale.", "Build dynamic programming in two dimensions and walk the table back to say which choice was made, not just what it is worth."),
    [("O saveiro leva 50 quilos. Há 40 objetos, cada um com peso e valor. Testar todas as combinações dá um trilhão de tentativas. Pegar o de melhor valor por quilo dá respostas erradas, como você viu no Mundo 11.", "The sloop carries 50 kilos. There are 40 objects, each with a weight and a value. Trying every combination means a trillion attempts. Taking the best value per kilo gives wrong answers, as you saw in World 11."),
     ("A tabela resolve em 40 × 51 casas. E a mesma técnica, com outra regra, mostra o que mudou entre duas versões de um arquivo.", "The table solves it in 40 × 51 cells. And the same technique, with another rule, shows what changed between two versions of a file.")],
    [sub("Três perguntas antes de escrever", "Three questions before writing"),
     tx("**O que uma casa guarda?** Uma frase completa: “`t[i][c]` é o maior valor usando só os `i` primeiros objetos, com até `c` quilos”. **De que casas ela depende?** Pense na última decisão: levar ou não o objeto `i`. **Em que ordem preencher?** Uma em que essas casas já estejam prontas.", "**What does a cell hold?** One full sentence: “`t[i][c]` is the greatest value using only the first `i` objects, with up to `c` kilos”. **Which cells does it depend on?** Think about the last decision: taking object `i` or not. **In what order do you fill it?** One in which those cells are already done."),
     exemplo("""
função caminhos(linhas, colunas):
  t ← tabela(linhas, colunas, 1)
  para i de 1 até linhas - 1:
    para j de 1 até colunas - 1:
      t[i][j] ← t[i - 1][j] + t[i][j - 1]   # veio de cima ou da esquerda || came from above or from the left
  devolva t[linhas - 1][colunas - 1]
""", "caminhos(3, 4)", "`t[i][j]` é a quantidade de caminhos até a casa, andando só para a direita e para baixo. O último passo veio de cima ou da esquerda.", "`t[i][j]` is the number of paths to the cell, moving only right and down. The last step came from above or from the left.", desenho={"tipo": "tabela", "de": "t"}),
     sub("Voltar pela tabela", "Walking the table back"),
     tx("O último número diz **quanto**. Para saber **quais**, volte da última casa à primeira perguntando em cada uma: “de qual casa este valor veio?”. A resposta é a decisão tomada ali.", "The last number says **how much**. To know **which**, go back from the last cell to the first, asking at each one: “which cell did this value come from?”. The answer is the decision made there."),
     nota("A linha 0 e a coluna 0 representam “nenhum objeto” e “nenhum quilo”. Elas evitam vários `se` no meio do laço. O preço é que o objeto da linha `i` está em `itens[i - 1]`.", "Row 0 and column 0 stand for “no objects” and “no kilos”. They save several `if`s inside the loop. The price is that the object of row `i` is in `items[i - 1]`.")],
    [conta(
        ("Uma casa à mão", "One cell by hand"),
        ("Os objetos são `[peso, valor]`: `[3, 4]`, `[4, 5]`, `[2, 3]`. Já se sabe que, usando só os dois primeiros, o maior valor é 5 com até 4 quilos e 5 com até 6 quilos. Quanto vale `t[3][6]`, o maior valor com os três objetos e até 6 quilos?", "The objects are `[weight, value]`: `[3, 4]`, `[4, 5]`, `[2, 3]`. You already know that, using only the first two, the greatest value is 5 with up to 4 kilos and 5 with up to 6 kilos. What is `t[3][6]`, the greatest value with all three objects and up to 6 kilos?"),
        8, [(5, "5 é o valor **sem** levar o terceiro. Compare com levar: sobram 6 - 2 = 4 quilos para os dois primeiros.", "5 is the value **without** taking the third. Compare with taking it: 6 - 2 = 4 kilos are left for the first two."), (9, "4 + 5 pesaria 7 quilos, e o limite é 6.", "4 + 5 would weigh 7 kilos, and the limit is 6."), (12, "Os três juntos pesam 9 quilos, e o limite é 6.", "All three together weigh 9 kilos, and the limit is 6."), (7, "4 + 3 pesa 5 quilos e vale 7. Há uma combinação melhor com 6 quilos.", "4 + 3 weighs 5 kilos and is worth 7. There is a better combination with 6 kilos."), (3, "3 é só o valor do terceiro objeto. Ainda sobram 4 quilos para os dois primeiros.", "3 is only the value of the third object. There are still 4 kilos left for the first two.")],
        [("A última decisão é sobre o terceiro objeto, `[2, 3]`. São duas opções.", "The last decision is about the third object, `[2, 3]`. There are two options."), ("Sem ele: `t[2][6] = 5`. Com ele: sobram 4 quilos para os dois primeiros, mais o valor 3.", "Without it: `t[2][6] = 5`. With it: 4 kilos are left for the first two, plus the value 3."), ("Com ele dá `t[2][4] + 3`, e `t[2][4]` foi dado no enunciado.", "With it you get `t[2][4] + 3`, and `t[2][4]` was given in the question.")],
        ("`máximo(5, 5 + 3) = 8`: uma comparação entre duas casas da linha de cima. Cada uma das `n × cap` casas se resolve assim, em um passo.", "`max(5, 5 + 3) = 8`: one comparison between two cells of the row above. Each of the `n × cap` cells is solved this way, in one step.")),

     programa(
        ("A carga mais valiosa", "The most valuable cargo"),
        ("`mochila(itens, cap)` recebe objetos `[peso, valor]` e devolve o maior valor total que cabe em `cap` quilos. Cada objeto existe **uma vez** e não pode ser partido.", "`knapsack(items, cap)` takes objects `[weight, value]` and returns the greatest total value that fits in `cap` kilos. Each object exists **once** and can't be cut."),
        """
função mochila(itens, cap):
  n ← tamanho(itens)
  t ← tabela(n + 1, cap + 1, 0)
  devolva t[n][cap]
""", TAB + """
função mochila(itens, cap):
  devolva monte(itens, cap)[tamanho(itens)][cap]
""", "mochila",
        [caso("o guloso erra", "greedy gets it wrong", "[[10, 60], [20, 100], [30, 120]], 50"), caso("um só de cada", "only one of each", "[[2, 3]], 6"), caso("nada cabe", "nothing fits", "[[5, 9]], 4"), caso("nenhum objeto", "no objects", "[], 10"), caso("cap zero", "cap zero", "[[1, 5]], 0")],
        [("Para cada objeto `i` e cada capacidade `c`, há duas opções. Quanto vale não levar?", "For each object `i` and each capacity `c` there are two options. What is not taking it worth?"),
         ("Não levar: `t[i - 1][c]`. Levar, se couber: `t[i - 1][c - peso] + valor`. Fique com a maior.", "Not taking it: `t[i - 1][c]`. Taking it, if it fits: `t[i - 1][c - weight] + value`. Keep the larger."),
         ("Dois laços: `para i de 1 até n:` e, dentro, `para c de 0 até cap:`. Leia o objeto com `peso, valor ← itens[i - 1]`.", "Two loops: `for i from 1 to n:` and, inside, `for c from 0 to cap:`. Read the object with `weight, value ← items[i - 1]`.")],
        ("O custo é `n × cap`, e não uma função só de `n`. Com capacidade de um bilhão de gramas, a tabela não cabe. Medir em quilos no lugar de gramas também é uma decisão de algoritmo.", "The cost is `n × cap`, and not a function of `n` alone. With a capacity of a billion grams, the table won't fit. Measuring in kilos instead of grams is an algorithmic decision too."),
        erradas=[errada("""
função mochila(itens, cap):
  t ← lista(cap + 1, 0)
  para cada peso, valor em itens:
    para c de peso até cap:
      t[c] ← máximo(t[c], t[c - peso] + valor)
  devolva t[cap]
""", "O mesmo objeto entrou várias vezes: com uma linha só e `c` crescendo, `t[c - peso]` já pode ter o próprio objeto. Olhe para a linha **anterior**, ou percorra `c` de `cap` para baixo.", "The same object went in several times: with a single row and `c` going up, `t[c - weight]` may already contain the object itself. Look at the **previous** row, or walk `c` from `cap` down."),
                 errada("""
função mochila(itens, cap):
  n ← tamanho(itens)
  t ← tabela(n + 1, cap + 1, 0)
  para i de 1 até n:
    peso, valor ← itens[i - 1]
    para c de 0 até cap:
      se peso ≤ c: t[i][c] ← t[i - 1][c - peso] + valor
      senão: t[i][c] ← t[i - 1][c]
  devolva t[n][cap]
""", "Você leva o objeto sempre que ele cabe, mesmo quando deixar valeria mais. Compare as duas opções com `máximo`.", "You take the object whenever it fits, even when leaving it would be worth more. Compare the two options with `max`."),
                 errada("""
função mochila(itens, cap):
  razao ← []
  para cada peso, valor em itens: acrescente(razao, [0 - valor / peso, peso, valor])
  total ← 0
  para cada r, peso, valor em ordenada(razao):
    se peso ≤ cap:
      cap ← cap - peso; total ← total + valor
  devolva total
""", "Pegar primeiro o melhor valor por quilo pode deixar um buraco que ninguém preenche. É o exemplo dos três objetos com 50 quilos.", "Taking the best value per kilo first may leave a gap that nothing fills. That is the example with three objects and 50 kilos."),
                 errada("""
função melhor_de(itens, i, cap):
  se i = tamanho(itens): devolva 0
  sem ← melhor_de(itens, i + 1, cap)
  peso, valor ← itens[i]
  se peso > cap: devolva sem
  devolva máximo(sem, melhor_de(itens, i + 1, cap - peso) + valor)

função mochila(itens, cap):
  devolva melhor_de(itens, 0, cap)
""", "Certo, mas testa todas as combinações: cada objeto novo dobra o trabalho. Os mesmos `(i, cap)` se repetem; guarde-os numa tabela.", "Right, but it tries every combination: each new object doubles the work. The same `(i, cap)` pairs repeat; store them in a table.", lenta=True)],
        outras=["""
função mochila(itens, cap):
  t ← lista(cap + 1, 0)
  para cada peso, valor em itens:
    para c de cap até peso passo -1:
      t[c] ← máximo(t[c], t[c - peso] + valor)
  devolva t[cap]
"""],
        sorteio={"g": "mochila", "n": [0, 6], "vezes": 80}, grande={"g": "mochila_grande", "ns": [10, 20, 40], "lim": ["n", 60], "nome": P("O(n × cap)", "O(n × cap)"), "eixo": P("n × cap", "n × cap")}, exemplo="mochila([[3, 4], [4, 5], [2, 3]], 6)", desenho={"tipo": "tabela", "de": "t"}),

     programa(
        ("Quais objetos?", "Which objects?"),
        ("O capitão não quer o número, quer a lista. `escolhidos(itens, cap)` devolve as **posições** dos objetos de uma carga de valor máximo, em ordem crescente. Se houver mais de uma carga ótima, qualquer uma vale. `monte` já preenche a tabela.", "The captain doesn't want the number, but the list. `chosen(items, cap)` returns the **positions** of the objects in a cargo of maximum value, in increasing order. If there is more than one optimal cargo, any will do. `build` already fills the table."),
        TAB + """
função escolhidos(itens, cap):
  t ← monte(itens, cap)
  saida ← []
  devolva saida
""", TAB + """
função escolhidos(itens, cap):
  t ← monte(itens, cap)
  saida ← []; c ← cap
  para i de tamanho(itens) até 1 passo -1:
    se t[i][c] ≠ t[i - 1][c]:
      acrescente(saida, i - 1)
      c ← c - itens[i - 1][0]
  devolva invertida(saida)
""", "escolhidos",
        [caso("dois dos três", "two of the three", "[[10, 60], [20, 100], [30, 120]], 50"), caso("nada cabe", "nothing fits", "[[5, 9]], 4"), caso("cabe tudo", "everything fits", "[[1, 1], [2, 2]], 9"), caso("nenhum objeto", "no objects", "[], 3")],
        [("Comece na última casa, `t[n][cap]`. Se ela é igual à de cima, o último objeto fez falta?", "Start at the last cell, `t[n][cap]`. If it equals the one above, was the last object needed?"),
         ("Igual à de cima: o objeto não foi. Diferente: foi, e a capacidade que sobra para os outros é `c - peso`.", "Equal to the one above: the object stayed behind. Different: it went, and the capacity left for the others is `c - weight`."),
         ("`para i de tamanho(itens) até 1 passo -1:` se `t[i][c] ≠ t[i - 1][c]`, anote `i - 1` e tire o peso de `c`. No fim, inverta.", "`for i from size(items) to 1 step -1:` if `t[i][c] ≠ t[i - 1][c]`, note `i - 1` and take the weight off `c`. At the end, reverse.")],
        ("A volta custa só `n` passos, porque a tabela já tem as respostas. É o motivo de não jogar as linhas fora: a versão com uma linha só economiza memória e perde esta informação.", "Walking back costs only `n` steps, because the table already has the answers. That is the reason not to throw the rows away: the single-row version saves memory and loses this information."),
        erradas=[errada(TAB + """
função escolhidos(itens, cap):
  t ← monte(itens, cap)
  saida ← []
  para i de tamanho(itens) até 1 passo -1:
    se t[i][cap] ≠ t[i - 1][cap]: acrescente(saida, i - 1)
  devolva invertida(saida)
""", "Depois de levar um objeto, a coluna muda: os outros dispõem de menos quilos. Desconte o peso de `c`.", "After taking an object, the column changes: the others have fewer kilos available. Take the weight off `c`."),
                 errada(TAB + """
função escolhidos(itens, cap):
  t ← monte(itens, cap)
  saida ← []; c ← cap
  para i de tamanho(itens) até 1 passo -1:
    se t[i][c] ≠ t[i - 1][c]:
      acrescente(saida, i)
      c ← c - itens[i - 1][0]
  devolva invertida(saida)
""", "A linha `i` da tabela fala do objeto `i - 1`, porque a linha 0 é “nenhum objeto”. As posições saíram uma acima.", "Row `i` of the table is about object `i - 1`, because row 0 is “no objects”. The positions came out one too high.")],
        confere="carga", sorteio={"g": "mochila", "n": [0, 6], "vezes": 80}, exemplo="escolhidos([[3, 4], [4, 5], [2, 3]], 6)", desenho={"tipo": "tabela", "de": "t"}),

     programa(
        ("O que as duas têm em comum", "What the two have in common"),
        ("`comum(a, b)` recebe duas listas (ou dois textos) e devolve o tamanho da maior **subsequência comum**: itens que aparecem nas duas na mesma ordem, sem precisar estar grudados. Em `\"polvo\"` e `\"povo\"`, é 4.", "`common(a, b)` takes two lists (or two texts) and returns the length of the longest **common subsequence**: items that appear in both in the same order, not necessarily side by side. For `\"polvo\"` and `\"povo\"`, it is 4."),
        """
função comum(a, b):
  t ← tabela(tamanho(a) + 1, tamanho(b) + 1, 0)
  devolva t[tamanho(a)][tamanho(b)]
""", LCS + """
função comum(a, b):
  devolva monte(a, b)[tamanho(a)][tamanho(b)]
""", "comum",
        [caso("letras no meio", "letters in the middle", '"polvo", "povo"'), caso("mesmas letras, outra ordem", "same letters, another order", '"abc", "cba"'), caso("nada em comum", "nothing in common", '"abc", "xyz"'), caso("uma vazia", "one empty", '"", "abc"'), caso("listas", "lists", "[1, 2, 3, 2, 1], [2, 1, 2]")],
        [("`t[i][j]` compara só os `i` primeiros de `a` com os `j` primeiros de `b`. Olhe para os últimos de cada um: são iguais ou não?", "`t[i][j]` compares only the first `i` of `a` with the first `j` of `b`. Look at the last of each: are they equal or not?"),
         ("Iguais: use os dois, `t[i - 1][j - 1] + 1`. Diferentes: um dos dois sobra. Qual? Tente os dois.", "Equal: use both, `t[i - 1][j - 1] + 1`. Different: one of them is spare. Which? Try both."),
         ("Diferentes: `máximo(t[i - 1][j], t[i][j - 1])`. Os últimos itens são `a[i - 1]` e `b[j - 1]`.", "Different: `max(t[i - 1][j], t[i][j - 1])`. The last items are `a[i - 1]` and `b[j - 1]`.")],
        ("Sempre a mesma pergunta: “o que acontece com o último?”. Ela serviu para a mochila e serve para quase toda programação dinâmica.", "Always the same question: “what happens to the last one?”. It worked for the knapsack, and it works for almost all dynamic programming."),
        erradas=[errada("""
função comum(a, b):
  t ← tabela(tamanho(a) + 1, tamanho(b) + 1, 0)
  para i de 1 até tamanho(a):
    para j de 1 até tamanho(b):
      se a[i - 1] = b[j - 1]: t[i][j] ← t[i - 1][j - 1] + 1
  devolva t[tamanho(a)][tamanho(b)]
""", "Quando os últimos são diferentes, a casa ficou em 0 e esqueceu o que já havia. Ela herda a melhor entre a de cima e a da esquerda.", "When the last ones differ, the cell stayed at 0 and forgot what was already there. It inherits the better of the one above and the one to the left."),
                 errada("""
função comum(a, b):
  j ← 0; conta ← 0
  para cada x em a:
    k ← j
    enquanto k < tamanho(b) e b[k] ≠ x: k ← k + 1
    se k < tamanho(b):
      conta ← conta + 1; j ← k + 1
  devolva conta
""", "Você casa cada item com o primeiro que encontra. Um casamento apressado lá na frente bloqueia vários bons. Compare as duas opções.", "You match each item with the first one you find. A hasty match far ahead blocks several good ones. Compare both options."),
                 errada("""
função comum(a, b):
  conta ← 0; resto ← mapa()
  para cada y em b:
    se y em resto: resto[y] ← resto[y] + 1
    senão: resto[y] ← 1
  para cada x em a:
    se x em resto e resto[x] > 0:
      resto[x] ← resto[x] - 1; conta ← conta + 1
  devolva conta
""", "Você contou os itens em comum sem olhar a **ordem**. `\"abc\"` e `\"cba\"` têm as mesmas letras, e a subsequência comum tem tamanho 1.", "You counted the items in common without looking at the **order**. `\"abc\"` and `\"cba\"` have the same letters, and the common subsequence has length 1."),
                 errada("""
função c2(a, b, i, j):
  se i = 0 ou j = 0: devolva 0
  se a[i - 1] = b[j - 1]: devolva c2(a, b, i - 1, j - 1) + 1
  devolva máximo(c2(a, b, i - 1, j), c2(a, b, i, j - 1))

função comum(a, b):
  devolva c2(a, b, tamanho(a), tamanho(b))
""", "A regra está perfeita, mas a recursão refaz os mesmos pares `(i, j)` muitas vezes. Guarde-os na tabela.", "The rule is perfect, but the recursion redoes the same pairs `(i, j)` many times over. Store them in the table.", lenta=True)],
        sorteio={"g": "duas_palavras", "n": [0, 7], "vezes": 80}, grande={"g": "duas_listas", "ns": [16, 32, 64], "lim": ["n2", 65], "nome": P("O(n × m)", "O(n × m)"), "onde": P("`n` e `m` são os tamanhos das duas", "`n` and `m` are the two sizes")}, exemplo='comum("polvo", "povo")', desenho={"tipo": "tabela", "de": "t"}),

     programa(
        ("O que mudou no arquivo?", "What changed in the file?"),
        ("É a ferramenta que todo programador usa. `diferencas(a, b)` recebe as linhas da versão antiga e da nova e devolve pares `[sinal, linha]`: `\"=\"` para a que ficou, `\"-\"` para a que saiu, `\"+\"` para a que entrou. Lendo `=` e `-`, tem de sair `a`; lendo `=` e `+`, tem de sair `b`. Mantenha o **maior número possível** de linhas com `=`.", "It is the tool every programmer uses. `diff(a, b)` takes the lines of the old version and of the new one and returns pairs `[sign, line]`: `\"=\"` for one that stayed, `\"-\"` for one that left, `\"+\"` for one that came in. Reading `=` and `-` must give `a`; reading `=` and `+` must give `b`. Keep as **many** lines with `=` as possible."),
        """
função diferencas(a, b):
  devolva []
""", LCS + """
função diferencas(a, b):
  t ← monte(a, b)
  i ← tamanho(a); j ← tamanho(b); saida ← []
  enquanto i > 0 ou j > 0:
    se i > 0 e j > 0 e a[i - 1] = b[j - 1]:
      i ← i - 1; j ← j - 1
      acrescente(saida, ["=", a[i]])
    senão se j = 0 ou (i > 0 e t[i - 1][j] ≥ t[i][j - 1]):
      i ← i - 1; acrescente(saida, ["-", a[i]])
    senão:
      j ← j - 1; acrescente(saida, ["+", b[j]])
  devolva invertida(saida)
""", "diferencas",
        [caso("uma linha trocada", "one line changed", '["ola", "mar", "fim"], ["ola", "sal", "fim"]'), caso("linhas novas no começo", "new lines at the start", '["a", "b"], ["x", "a", "b"]'), caso("arquivo apagado", "file emptied", '["a", "b"], []'), caso("tudo igual", "all the same", '["a"], ["a"]'), caso("dois vazios", "two empty ones", "[], []")],
        [("As linhas que ficam são a maior subsequência comum: traga a tabela da etapa anterior. Falta **voltar** por ela, como na mochila.", "The lines that stay are the longest common subsequence: bring the table from the previous stage. What is left is to **walk back** through it, as in the knapsack."),
         ("De `(i, j)`: se os últimos são iguais, é `=` e os dois andam. Senão, vá para a vizinha de **maior** valor: a de cima apaga uma linha de `a`; a da esquerda acrescenta uma de `b`.", "From `(i, j)`: if the last ones are equal, it is `=` and both move. Otherwise, go to the neighbour with the **larger** value: the one above deletes a line of `a`; the one to the left adds a line of `b`."),
         ("O laço é `enquanto i > 0 ou j > 0`. Quando um dos dois acaba, o que sobra do outro é só `-` ou só `+`. No fim, inverta a saída.", "The loop is `while i > 0 or j > 0`. When one of them runs out, what is left of the other is all `-` or all `+`. At the end, reverse the output.")],
        ("Você escreveu o coração do `git diff`. As ferramentas reais usam o algoritmo de Myers, que é rápido quando as versões são parecidas, e a resposta é a mesma ideia: a maior subsequência comum fica, o resto entra ou sai.", "You wrote the heart of `git diff`. Real tools use Myers's algorithm, which is fast when the versions are similar, and the answer is the same idea: the longest common subsequence stays, the rest comes or goes."),
        erradas=[errada("""
função diferencas(a, b):
  saida ← []
  para cada x em a: acrescente(saida, ["-", x])
  para cada x em b: acrescente(saida, ["+", x])
  devolva saida
""", "As duas versões saem certas, mas você apagou tudo e escreveu de novo. As linhas comuns precisam ficar com `=`.", "Both versions come out right, but you deleted everything and wrote it again. The lines in common must stay with `=`."),
                 errada("""
função diferencas(a, b):
  saida ← []; n ← mínimo(tamanho(a), tamanho(b))
  para i de 0 até n - 1:
    se a[i] = b[i]: acrescente(saida, ["=", a[i]])
    senão:
      acrescente(saida, ["-", a[i]]); acrescente(saida, ["+", b[i]])
  para i de n até tamanho(a) - 1: acrescente(saida, ["-", a[i]])
  para i de n até tamanho(b) - 1: acrescente(saida, ["+", b[i]])
  devolva saida
""", "Comparando posição com posição, uma linha nova no começo desloca tudo e nada mais combina. Use a tabela para achar o que ficou.", "Comparing position by position, one new line at the start shifts everything and nothing matches any more. Use the table to find what stayed."),
                 errada(LCS + """
função diferencas(a, b):
  t ← monte(a, b)
  i ← tamanho(a); j ← tamanho(b); saida ← []
  enquanto i > 0 e j > 0:
    se a[i - 1] = b[j - 1]:
      i ← i - 1; j ← j - 1
      acrescente(saida, ["=", a[i]])
    senão se t[i - 1][j] ≥ t[i][j - 1]:
      i ← i - 1; acrescente(saida, ["-", a[i]])
    senão:
      j ← j - 1; acrescente(saida, ["+", b[j]])
  devolva invertida(saida)
""", "O laço parou quando um dos arquivos acabou, e as primeiras linhas do outro sumiram. Continue enquanto `i > 0 ou j > 0`.", "The loop stopped when one of the files ran out, and the first lines of the other vanished. Go on while `i > 0 or j > 0`.")],
        confere="diferencas", sorteio={"g": "duas_versoes", "n": [0, 7], "vezes": 80}, grande={"g": "duas_listas", "ns": [16, 32, 64], "lim": ["n2", 70], "nome": P("O(n × m)", "O(n × m)"), "onde": P("`n` e `m` são os tamanhos das duas", "`n` and `m` are the two sizes")}, exemplo='diferencas(["ola", "mar", "fim"], ["ola", "sal", "fim"])', sozinho=True, desenho={"tipo": "tabela", "de": "t"})],
    ("A tabela pede memória: comparar dois textos de um milhão de letras exigiria um trilhão de casas. E ela só vale quando o melhor do todo é feito dos melhores dos pedaços. Quando nem os pedaços ajudam, você chega à próxima missão.", "The table needs memory: comparing two texts of a million letters would take a trillion cells. And it only works when the best of the whole is made of the bests of the pieces. When not even the pieces help, you reach the next mission."),
    ("Diferença entre versões de arquivos, comparação de sequências de DNA, corretores ortográficos, carga de caminhões e divisão de orçamento. Em entrevistas, escrever a frase “`t[i][j]` é...” antes do código vale metade da resposta.", "Differences between file versions, DNA sequence comparison, spell checkers, truck loading and budget splitting. In interviews, writing the sentence “`t[i][j]` is...” before the code is half the answer."),
    {"monte": "build", "itens": "items", "cap": "cap", "valor": "value", "caminhos": "paths", "linhas": "rows", "colunas": "cols", "mochila": "knapsack", "razao": "ratio", "melhor_de": "best_from", "sem": "without", "escolhidos": "chosen", "comum": "common", "c2": "c2", "diferencas": "diff"},
    pontes=[("Lição do Mundo 11: programação dinâmica", "World 11 lesson: dynamic programming", "#/licao/programacao-dinamica")], fontes=[("Git: a opção --diff-algorithm", "https://git-scm.com/docs/git-diff")],
)
