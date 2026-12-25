from .base import *

MENOR = """
função menor_trecho(v, alvo):
  ini ← 0; total ← 0; melhor ← 0
  para fim de 0 até tamanho(v) - 1:
    total ← total + v[fim]
    enquanto total ≥ alvo:
      se melhor = 0 ou fim - ini + 1 < melhor: melhor ← fim - ini + 1
      total ← total - v[ini]
      ini ← ini + 1
  devolva melhor
"""
BRUTO = """
função menor_trecho(v, alvo):
  melhor ← 0
  para i de 0 até tamanho(v) - 1:
    total ← 0
    para j de i até tamanho(v) - 1:
      total ← total + v[j]
      se total ≥ alvo e (melhor = 0 ou j - i + 1 < melhor): melhor ← j - i + 1
  devolva melhor
"""

M = missao(
    "a02", "03", "janela", 50,
    ("Dois ponteiros e janela", "Two pointers and a window"),
    ("Trocar dois laços encaixados por dois índices que só andam para a frente, e saber dizer por que nenhum par bom é pulado.", "Swap two nested loops for two indices that only move forward, and be able to say why no good pair is skipped."),
    [("A balsa de Octópolis leva duas caixas por viagem, e só parte quando as duas somam exatamente o peso de equilíbrio. Com 20 mil caixas na doca, testar todos os pares dá quase **200 milhões** de somas.", "Octopolis's ferry carries two crates per trip, and it only leaves when the two add up to exactly the balance weight. With 20 thousand crates on the dock, trying every pair takes almost **200 million** sums."),
     ("As caixas já estão em ordem de peso. Com dois ponteiros, um em cada ponta da fila, bastam 20 mil passos.", "The crates are already sorted by weight. With two pointers, one at each end of the line, 20 thousand steps are enough.")],
    [sub("Dois ponteiros: cada soma descarta uma caixa", "Two pointers: every sum rules out a crate"),
     exemplo("""
função existe_par(v, alvo):
  i ← 0; j ← tamanho(v) - 1
  enquanto i < j:
    total ← v[i] + v[j]
    se total = alvo: devolva verdadeiro
    se total < alvo: i ← i + 1   # v[i] é leve demais até com a mais pesada || v[i] is too light even with the heaviest
    senão: j ← j - 1             # v[j] é pesada demais até com a mais leve || v[j] is too heavy even with the lightest
  devolva falso
""", "existe_par([2, 3, 5, 8, 13, 21], 16)", "A soma 2 + 21 passa de 16. Se 21 não cabe nem com a caixa **mais leve** que resta, ela não cabe com nenhuma: sai da busca com um teste só.", "The sum 2 + 21 exceeds 16. If 21 does not fit even with the **lightest** crate left, it fits with none: it leaves the search after a single test."),
     tx("Esse é o argumento que faz a técnica valer: cada passo elimina um item com **todos** os seus pares. São no máximo `n` passos, porque os ponteiros nunca voltam.", "That is the argument that makes the technique work: each step rules out an item together with **all** of its pairs. There are at most `n` steps, because the pointers never go back."),
     sub("Janela: um trecho que estica e encolhe", "Window: a stretch that grows and shrinks"),
     tx("Para perguntas sobre **trechos seguidos**, os dois ponteiros andam no mesmo sentido. A ponta da direita estica o trecho; quando ele quebra a regra, a ponta da esquerda anda até a regra voltar a valer. O laço de dentro assusta, mas somando a execução toda a ponta esquerda anda no máximo `n` casas. O total fica perto de `2n`, e não de `n²`.", "For questions about **consecutive stretches**, both pointers move the same way. The right end grows the stretch; when it breaks the rule, the left end moves until the rule holds again. The inner loop looks scary, but over the whole run the left end moves at most `n` slots. The total is close to `2n`, nowhere near `n²`."),
     nota("Quando não usar: a janela só funciona se esticar sempre empurra a medida para um lado e encolher sempre empurra para o outro. Na etapa 4 você vai derrubar um programa que esqueceu isso.", "When not to use it: the window only works if growing always pushes the measure one way and shrinking always pushes it the other. In stage 4 you will break a program that forgot this.")],
    [programa(
        ("O par da balsa", "The ferry pair"),
        ("`par(v, alvo)` recebe os pesos em ordem crescente e devolve `[i, j]`, com `i < j`, de duas caixas que somam `alvo`. Se não houver, devolve `[]`. Qualquer par certo serve. O programa abaixo acerta, mas testa tudo: deixe-o linear, sem criar outra lista.", "`pair(v, target)` receives the weights in increasing order and returns `[i, j]`, with `i < j`, for two crates that add up to `target`. If there are none, it returns `[]`. Any correct pair will do. The program below is right but tries everything: make it linear, without building another list."),
        """
função par(v, alvo):
  para i de 0 até tamanho(v) - 1:
    para j de i + 1 até tamanho(v) - 1:
      se v[i] + v[j] = alvo: devolva [i, j]
  devolva []
""", """
função par(v, alvo):
  i ← 0; j ← tamanho(v) - 1
  enquanto i < j:
    total ← v[i] + v[j]
    se total = alvo: devolva [i, j]
    se total < alvo: i ← i + 1
    senão: j ← j - 1
  devolva []
""", "par",
        [caso("par no meio", "pair in the middle", "[1, 3, 4, 6, 10], 10"), caso("a mesma caixa não vale duas vezes", "the same crate can't count twice", "[1, 5, 9], 18"), caso("pesos iguais", "equal weights", "[4, 4], 8"), caso("sem par", "no pair", "[1, 2, 3], 100"), caso("uma caixa só", "a single crate", "[5], 10")],
        [("Comece com um ponteiro em cada ponta. Se a soma é pequena, qual dos dois precisa andar?", "Start with a pointer at each end. If the sum is too small, which one has to move?"),
         ("Soma menor que o alvo: `i` anda para a direita. Soma maior: `j` anda para a esquerda.", "Sum below the target: `i` moves right. Sum above it: `j` moves left."),
         ("O laço é `enquanto i < j:`. Com `≤`, a mesma caixa seria somada a ela mesma.", "The loop is `while i < j:`. With `≤`, a crate would be added to itself.")],
        ("Cada comparação elimina uma caixa de vez. A lista em ordem é o que autoriza o descarte: sem ela, uma soma pequena não diz nada sobre os outros pares.", "Each comparison rules a crate out for good. The sorted order is what allows it: without it, a small sum says nothing about the other pairs."),
        erradas=[errada("""
função par(v, alvo):
  i ← 0; j ← tamanho(v) - 1
  enquanto i ≤ j:
    total ← v[i] + v[j]
    se total = alvo: devolva [i, j]
    se total < alvo: i ← i + 1
    senão: j ← j - 1
  devolva []
""", "Com `i ≤ j`, os dois ponteiros chegam a apontar para a mesma caixa, e ela é somada a si mesma.", "With `i ≤ j`, both pointers end up on the same crate, and it gets added to itself."),
                 errada("""
função par(v, alvo):
  para i de 0 até tamanho(v) - 1:
    para j de i + 1 até tamanho(v) - 1:
      se v[i] + v[j] = alvo: devolva [i, j]
  devolva []
""", "Certo, mas testa todos os pares. A lista está em ordem: uma soma já diz qual ponta pode ser descartada.", "Right, but it tries every pair. The list is sorted: one sum already tells you which end can be ruled out.", lenta=True),
                 errada("""
função par(v, alvo):
  i ← 0; j ← tamanho(v) - 1
  enquanto i < j:
    total ← v[i] + v[j]
    se total = alvo: devolva [i, j]
    se total < alvo: j ← j - 1
    senão: i ← i + 1
  devolva []
""", "Os lados estão trocados: soma pequena pede uma caixa mais pesada, e as mais pesadas estão à direita de `i`.", "The sides are swapped: a small sum calls for a heavier crate, and the heavier ones are to the right of `i`.")],
        sorteio={"g": "ordenada_soma", "n": [0, 9], "vezes": 60}, grande={"g": "sem_par", "ns": [128, 512, 2048], "lim": ["n", 30], "cel": ["1", 30]},
        confere="par", exemplo="par([1, 3, 4, 6, 10, 15], 13)", intacta=True, desenho={"de": "v"}),

     programa(
        ("O maior trecho sem repetir", "The longest stretch with no repeat"),
        ("Uma mensagem chega como texto. Escreva `maior_sem_repetir(s)`: o tamanho do maior trecho **seguido** em que nenhuma letra aparece duas vezes. Em `\"abba\"`, a resposta é 2.", "A message arrives as text. Write `longest_unique(s)`: the size of the longest **consecutive** stretch in which no letter appears twice. In `\"abba\"`, the answer is 2."),
        """
função maior_sem_repetir(s):
  dentro ← conjunto()
  ini ← 0; melhor ← 0
  para fim de 0 até tamanho(s) - 1:
    # s[fim] quer entrar. O que precisa sair antes? || s[hi] wants in. What has to leave first?
    acrescente(dentro, s[fim])
    melhor ← máximo(melhor, fim - ini + 1)
  devolva melhor
""", """
função maior_sem_repetir(s):
  dentro ← conjunto()
  ini ← 0; melhor ← 0
  para fim de 0 até tamanho(s) - 1:
    enquanto s[fim] em dentro:
      remova(dentro, s[ini])
      ini ← ini + 1
    acrescente(dentro, s[fim])
    melhor ← máximo(melhor, fim - ini + 1)
  devolva melhor
""", "maior_sem_repetir",
        [caso("o repetido está colado", "the repeat is right next to it", '"abba"'), caso("nada repete", "nothing repeats", '"coral"'), caso("tudo igual", "all the same", '"aaaa"'), caso("texto vazio", "empty text", '""'), caso("o melhor está no fim", "the best is at the end", '"aabacde"')],
        [("Se `s[fim]` já está na janela, a janela precisa encolher pela esquerda até essa letra sair.", "If `s[hi]` is already in the window, the window must shrink from the left until that letter leaves."),
         ("Um `se` tira uma letra só. Pode ser preciso tirar várias: use `enquanto s[fim] em dentro`.", "An `if` removes a single letter. You may need to remove several: use `while s[hi] in inside`."),
         ("Dentro do laço: `remova(dentro, s[ini])` e `ini ← ini + 1`. Depois dele, a letra nova entra.", "Inside the loop: `remove(inside, s[lo])` and `lo ← lo + 1`. After it, the new letter comes in.")],
        ("O conjunto guarda exatamente as letras de `s[ini..fim]`: esse é o invariante. Cada letra entra uma vez e sai no máximo uma vez, então o trabalho todo é proporcional a `n`.", "The set holds exactly the letters of `s[lo..hi]`: that is the invariant. Each letter comes in once and leaves at most once, so the total work is proportional to `n`."),
        erradas=[errada("""
função maior_sem_repetir(s):
  dentro ← conjunto()
  ini ← 0; melhor ← 0
  para fim de 0 até tamanho(s) - 1:
    se s[fim] em dentro:
      remova(dentro, s[ini])
      ini ← ini + 1
    acrescente(dentro, s[fim])
    melhor ← máximo(melhor, fim - ini + 1)
  devolva melhor
""", "Seu programa tira uma letra só quando acha repetição. A repetida pode estar mais à frente, e a janela continua com duas iguais.", "Your program removes a single letter when it finds a repeat. The repeated one may be further along, and the window still holds two of the same."),
                 errada("""
função maior_sem_repetir(s):
  ultimo ← mapa()
  ini ← 0; melhor ← 0
  para fim de 0 até tamanho(s) - 1:
    se s[fim] em ultimo: ini ← ultimo[s[fim]] + 1
    ultimo[s[fim]] ← fim
    melhor ← máximo(melhor, fim - ini + 1)
  devolva melhor
""", "Pular para depois da última vez é uma boa ideia, mas assim `ini` pode andar para **trás**. Em \"abba\", o segundo `a` leva a janela de volta ao começo. Use o maior entre os dois.", "Jumping past the last time is a good idea, but this way `lo` can move **backwards**. In \"abba\", the second `a` takes the window back to the start. Use the larger of the two."),
                 errada("""
função maior_sem_repetir(s):
  vistos ← conjunto(); conta ← 0; melhor ← 0
  para cada c em s:
    se c em vistos:
      vistos ← conjunto(); conta ← 0
    acrescente(vistos, c)
    conta ← conta + 1
    melhor ← máximo(melhor, conta)
  devolva melhor
""", "Ao achar uma repetição você joga a janela inteira fora. As letras entre a repetida antiga e a nova continuam boas.", "When you find a repeat you throw the whole window away. The letters between the old one and the new one are still good."),
                 errada("""
função maior_sem_repetir(s):
  melhor ← 0
  para i de 0 até tamanho(s) - 1:
    vistos ← conjunto()
    j ← i
    enquanto j < tamanho(s) e não (s[j] em vistos):
      acrescente(vistos, s[j]); j ← j + 1
    melhor ← máximo(melhor, j - i)
  devolva melhor
""", "Certo, mas recomeça do zero a cada letra. Aproveite a janela que já estava montada.", "Right, but it starts over at every letter. Reuse the window you had already built.", lenta=True)],
        outras=["""
função maior_sem_repetir(s):
  ultimo ← mapa()
  ini ← 0; melhor ← 0
  para fim de 0 até tamanho(s) - 1:
    se s[fim] em ultimo: ini ← máximo(ini, ultimo[s[fim]] + 1)
    ultimo[s[fim]] ← fim
    melhor ← máximo(melhor, fim - ini + 1)
  devolva melhor
"""],
        sorteio={"g": "palavra", "n": [0, 12], "vezes": 60}, grande={"g": "texto_variado", "ns": [128, 512, 2048], "lim": ["n", 60]},
        exemplo='maior_sem_repetir("abcbdaef")'),

     programa(
        ("O menor trecho que enche o porão", "The shortest stretch that fills the hold"),
        ("As caixas agora vêm na ordem de chegada, todas com peso maior que zero. Escreva `menor_trecho(v, alvo)`: o tamanho do menor trecho seguido com soma **maior ou igual** a `alvo`. Se nem a lista toda chega lá, devolva 0.", "The crates now come in order of arrival, all heavier than zero. Write `shortest_run(v, target)`: the size of the shortest consecutive stretch whose sum is **greater than or equal to** `target`. If not even the whole list gets there, return 0."),
        """
função menor_trecho(v, alvo):
  devolva 0
""", MENOR, "menor_trecho",
        [caso("vários trechos servem", "several stretches work", "[2, 3, 1, 2, 4, 3], 7"), caso("uma caixa resolve", "one crate is enough", "[1, 1, 9, 1], 8"), caso("precisa de todas", "it takes them all", "[1, 1, 1, 1], 4"), caso("não chega", "never gets there", "[1, 2], 10"), caso("sem caixas", "no crates", "[], 3")],
        [("Estique pela direita somando. Quando a soma alcança o alvo, a janela serve: dá para fazer o mesmo com menos caixas?", "Grow to the right, adding. When the sum reaches the target the window works: could fewer crates do the same?"),
         ("Enquanto a soma continuar maior ou igual ao alvo, anote o tamanho e tire a caixa da esquerda.", "While the sum stays at or above the target, record the size and remove the crate on the left."),
         ("O tamanho da janela é `fim - ini + 1`. Use `melhor = 0` para dizer “ainda não achei nenhuma”.", "The window size is `hi - lo + 1`. Use `best = 0` to mean “none found yet”.")],
        ("Aqui a janela encolhe enquanto **serve**, e não quando quebra. Com pesos positivos, tirar uma caixa sempre diminui a soma, então o primeiro momento em que ela deixa de servir encerra a conta para aquele `fim`.", "Here the window shrinks while it **works**, rather than when it breaks. With positive weights, removing a crate always lowers the sum, so the first moment it stops working settles the matter for that `hi`."),
        erradas=[errada("""
função menor_trecho(v, alvo):
  ini ← 0; total ← 0; melhor ← 0
  para fim de 0 até tamanho(v) - 1:
    total ← total + v[fim]
    se total ≥ alvo:
      se melhor = 0 ou fim - ini + 1 < melhor: melhor ← fim - ini + 1
      total ← total - v[ini]
      ini ← ini + 1
  devolva melhor
""", "Uma caixa pesada no fim pode dispensar **várias** do começo. Encolha com `enquanto`, até a soma ficar abaixo do alvo.", "A heavy crate at the end can make **several** at the start unnecessary. Shrink with `while`, until the sum drops below the target."),
                 errada(MENOR.replace("total ≥ alvo", "total > alvo"), "O enunciado aceita soma **igual** ao alvo, e seu programa só aceita maior.", "The task accepts a sum **equal** to the target, and your program only accepts a larger one."),
                 errada(BRUTO, "O resultado está certo, mas cada começo refaz as somas do anterior. Com pesos positivos, `ini` nunca precisa voltar.", "The result is right, but every start redoes the previous one's sums. With positive weights, `lo` never has to go back.", lenta=True)],
        sorteio={"g": "positivos_alvo", "n": [0, 10], "vezes": 60}, grande={"g": "positivos_grande", "ns": [128, 512, 2048], "lim": ["n", 45], "cel": ["1", 30]},
        exemplo="menor_trecho([2, 3, 1, 2, 4, 3], 7)", desenho={"de": "v"}),

     contraexemplo(
        ("Quebre a janela", "Break the window"),
        ("O porão ganhou balões, que têm peso **negativo**. Alguém reaproveitou a sua janela da etapa 3 sem mudar nada. Escreva uma entrada `[pesos], alvo` em que ela dá a resposta errada. O alvo precisa ser pelo menos 1.", "The hold now has balloons, which have **negative** weight. Someone reused your window from stage 3 without changing anything. Write an input `[weights], target` for which it gives the wrong answer. The target must be at least 1."),
        [(MENOR, "a janela da etapa 3, agora com pesos negativos", "the stage 3 window, now with negative weights", "Um peso negativo no começo esconde uma soma boa: a janela só encolhe depois de alcançar o alvo, e ele não é alcançado.", "A negative weight at the start hides a good sum: the window only shrinks after reaching the target, and the target is never reached.")],
        BRUTO, "menor_trecho", "[-1, 5], 5", "com_negativo",
        [("A janela só tira caixas da esquerda **depois** que a soma alcança o alvo. O que acontece se a primeira caixa puxa a soma para baixo?", "The window only removes crates from the left **after** the sum reaches the target. What happens if the first crate pulls the sum down?"),
         ("Procure uma lista em que uma caixa sozinha já serve, mas a soma desde o começo não chega lá.", "Look for a list where a single crate is enough, but the sum from the start never gets there."),
         ("Experimente duas caixas: a primeira negativa, a segunda igual ao alvo.", "Try two crates: the first negative, the second equal to the target.")],
        ("Com negativos, esticar pode **diminuir** a soma, e o argumento da etapa 3 cai. Guardar a condição (“todos positivos”) junto do código vale tanto quanto o código. Para somas com negativos, a próxima missão tem outra ferramenta: os prefixos.", "With negatives, growing can **lower** the sum, and the argument from stage 3 falls apart. Keeping the condition (“all positive”) next to the code is worth as much as the code. For sums with negatives, the next mission has another tool: prefixes."),
        base="[4, -2, 3], 5", fracas=["[4, 1], 5", "[5, -1], 5"], forma=("Uma lista de até 12 números, uma vírgula e o alvo.", "A list of up to 12 numbers, a comma and the target.")),

     programa(
        ("O maior tanque entre duas paredes", "The largest tank between two walls"),
        ("`paredes[i]` é a altura da parede na posição `i`. Escolhendo duas paredes, a água entre elas ocupa `mínimo(altura das duas) × distância`. As paredes do meio não atrapalham. Escreva `maior_tanque(paredes)`, que devolve a maior área possível, ou 0 se houver menos de duas paredes. A lista **não** está em ordem, e mesmo assim dá para fazer em tempo linear.", "`walls[i]` is the height of the wall at position `i`. If you pick two walls, the water between them takes up `min(the two heights) × distance`. The walls in the middle don't get in the way. Write `largest_tank(walls)`, which returns the largest possible area, or 0 if there are fewer than two walls. The list is **not** sorted, and it can still be done in linear time."),
        """
função maior_tanque(paredes):
  devolva 0
""", """
função maior_tanque(paredes):
  i ← 0; j ← tamanho(paredes) - 1; melhor ← 0
  enquanto i < j:
    melhor ← máximo(melhor, mínimo(paredes[i], paredes[j]) × (j - i))
    se paredes[i] < paredes[j]: i ← i + 1
    senão: j ← j - 1
  devolva melhor
""", "maior_tanque",
        [caso("as mais altas estão perto", "the tallest are close together", "[1, 8, 6, 2, 5, 4, 8, 3, 7]"), caso("duas paredes", "two walls", "[3, 5]"), caso("uma parede", "one wall", "[9]"), caso("nenhuma", "none", "[]"), caso("todas iguais", "all equal", "[4, 4, 4, 4]")],
        [("Comece com a maior largura possível: uma parede em cada ponta. Para achar algo melhor, a largura só diminui. O que precisa aumentar?", "Start with the greatest possible width: a wall at each end. To find anything better, the width can only shrink. What has to grow?"),
         ("A área é limitada pela parede **mais baixa**. Ficando com ela e trocando a outra, a altura não sobe e a largura cai.", "The area is limited by the **shorter** wall. If you keep it and change the other one, the height can't rise and the width drops."),
         ("Então a parede mais baixa já deu o melhor que podia: anote a área e ande com ela.", "So the shorter wall has already given its best: record the area and move that one.")],
        ("A prova é por descarte: fixada a parede mais baixa, qualquer parceira mais próxima dá largura menor e altura no máximo igual. Nenhum par dela pode ganhar do que já foi anotado, e ela sai sem risco.", "The proof is by elimination: with the shorter wall fixed, any closer partner gives less width and at most the same height. None of its pairs can beat what was already recorded, so it can leave safely."),
        erradas=[errada("""
função maior_tanque(paredes):
  i ← 0; j ← tamanho(paredes) - 1; melhor ← 0
  enquanto i < j:
    melhor ← máximo(melhor, mínimo(paredes[i], paredes[j]) × (j - i))
    se paredes[i] > paredes[j]: i ← i + 1
    senão: j ← j - 1
  devolva melhor
""", "Você está andando com a parede **mais alta**. A mais baixa continua limitando a água, e a largura só cai.", "You are moving the **taller** wall. The shorter one still limits the water, and the width only drops."),
                 errada("""
função maior_tanque(paredes):
  i ← 0; j ← tamanho(paredes) - 1; melhor ← 0
  enquanto i < j:
    melhor ← máximo(melhor, mínimo(paredes[i], paredes[j]) × (j - i + 1))
    se paredes[i] < paredes[j]: i ← i + 1
    senão: j ← j - 1
  devolva melhor
""", "A distância entre as posições `i` e `j` é `j - i`. O `+ 1` conta paredes, e aqui interessa o espaço entre elas.", "The distance between positions `i` and `j` is `j - i`. The `+ 1` counts walls, and here the space between them is what matters."),
                 errada("""
função maior_tanque(paredes):
  melhor ← 0
  para i de 0 até tamanho(paredes) - 1:
    para j de i + 1 até tamanho(paredes) - 1:
      melhor ← máximo(melhor, mínimo(paredes[i], paredes[j]) × (j - i))
  devolva melhor
""", "Certo, mas são todos os pares. Pense em qual das duas paredes das pontas já deu o melhor que podia.", "Right, but that is every pair. Think about which of the two end walls has already given its best.", lenta=True)],
        sorteio={"g": "alturas", "n": [0, 10], "vezes": 60}, grande={"g": "alturas", "ns": [128, 512, 2048], "lim": ["n", 40]},
        exemplo="maior_tanque([1, 8, 6, 2, 5, 4, 8, 3, 7])", sozinho=True, desenho={"de": "paredes", "tipo": "barras"})],
    ("Dois ponteiros pedem um motivo para descartar: ordem, ou uma medida que só cresce ou só cai. Sem isso, a técnica roda, termina e erra em silêncio. Para pares numa lista fora de ordem, um conjunto dos valores vistos resolve em O(n) gastando memória.", "Two pointers need a reason to discard: order, or a measure that only grows or only falls. Without it, the technique runs, finishes and is silently wrong. For pairs in an unsorted list, a set of seen values does it in O(n) at the cost of memory."),
    ("Janelas aparecem em limite de pedidos por minuto, detecção de fraude em sequência e no controle de fluxo do TCP. Dois ponteiros são o coração da intercalação e da junção de tabelas já ordenadas nos bancos de dados.", "Windows show up in per-minute rate limits, fraud detection over sequences and TCP flow control. Two pointers are the heart of merging and of joining pre-sorted tables in databases."),
    {"existe_par": "pair_exists", "par": "pair", "maior_sem_repetir": "longest_unique", "dentro": "inside", "ultimo": "last", "menor_trecho": "shortest_run", "maior_tanque": "largest_tank", "paredes": "walls"},
    quem="lia", pontes=[("Lição do Mundo 02: contar passos", "World 02 lesson: counting steps", "#/licao/contar-passos")],
)
