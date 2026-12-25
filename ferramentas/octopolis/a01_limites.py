from .base import *

LIMITE = """
função limite(v, x):
  ini ← 0; fim ← tamanho(v)
  enquanto ini < fim:
    meio ← (ini + fim) div 2
    se v[meio] < x: ini ← meio + 1
    senão: fim ← meio
  devolva ini
"""

M = missao(
    "a01", "04", "comporta", 45,
    ("Primeira e última ocorrência", "First and last occurrence"),
    ("Buscar a fronteira numa lista com repetidos, provar que a busca está certa e usar a mesma ideia para achar a menor resposta que serve.", "Search for the boundary in a list with repeats, prove the search right, and use the same idea to find the smallest answer that works."),
    [("O marégrafo de Octópolis anota o minuto de cada leitura, em ordem. São quatro milhões de linhas, e muitas repetem o mesmo minuto. A pergunta do plantão é sempre a mesma: **quantas leituras caíram entre 8h e 9h?**", "Octopolis's tide gauge writes down the minute of every reading, in order. That is four million lines, and many repeat the same minute. The night shift always asks the same thing: **how many readings fell between 8 and 9 o'clock?**"),
     ("A busca binária do Mundo 04 responde se 480 está na lista. Aqui isso não basta: é preciso saber onde os 480 **começam** e onde eles **acabam**.", "The binary search from World 04 tells you whether 480 is in the list. That is not enough here: you need to know where the 480s **start** and where they **end**.")],
    [sub("Procure a fronteira", "Look for the boundary"),
     tx("Imagine cada item respondendo a uma pergunta de sim ou não: “você é pelo menos 480?”. Numa lista ordenada, as respostas saem assim: não, não, não, **sim**, sim, sim. Existe um único ponto em que o não vira sim. Achar esse ponto resolve o problema, com ou sem repetidos.", "Picture every item answering a yes or no question: “are you at least 480?”. In a sorted list the answers come out as: no, no, no, **yes**, yes, yes. There is a single point where no turns into yes. Finding that point solves the problem, repeats or not."),
     exemplo("""
função primeira_acesa(luzes):
  ini ← 0; fim ← tamanho(luzes)
  enquanto ini < fim:
    meio ← (ini + fim) div 2
    se luzes[meio] = 0: ini ← meio + 1   # a fronteira está à direita || the boundary is to the right
    senão: fim ← meio                    # meio pode ser a fronteira: fica || mid may be the boundary: keep it
  devolva ini
""", "primeira_acesa([0, 0, 0, 0, 1, 1, 1])", "Um corredor com luzes apagadas (0) e depois acesas (1). Rode e acompanhe `ini` e `fim`: eles se fecham sobre a primeira acesa.", "A corridor with lights off (0) and then on (1). Run it and follow `lo` and `hi`: they close in on the first one that is on."),
     sub("Por que o intervalo é meio aberto", "Why the interval is half open"),
     tx("Aqui `fim` começa em `tamanho(v)`, uma casa **depois** da última. O intervalo `ini..fim` guarda todas as respostas que ainda são possíveis, e `tamanho(v)` é uma delas: quer dizer “ninguém respondeu sim”. Por isso o laço para com `ini = fim`, quando sobra uma resposta só.", "Here `hi` starts at `size(v)`, one slot **past** the last. The interval `lo..hi` holds every answer still possible, and `size(v)` is one of them: it means “nobody said yes”. That is why the loop stops when `lo = hi`, with a single answer left."),
     nota("Regra de bolso contra o laço infinito: a cada volta o intervalo precisa **encolher**. Com `div`, `meio` pode ser igual a `ini`. Então `ini ← meio` pode não mudar nada, e `ini ← meio + 1` sempre muda.", "Rule of thumb against infinite loops: on every pass the interval must **shrink**. With `div`, `mid` can equal `lo`. So `lo ← mid` may change nothing, while `lo ← mid + 1` always does.")],
    [programa(
        ("A primeira de todas", "The very first one"),
        ("`primeira(v, alvo)` devolve a posição da **primeira** vez que `alvo` aparece na lista ordenada `v`, ou `-1` se ele não aparece. O programa abaixo é a busca clássica: acha alguma ocorrência e para nela. Conserte sem perder a velocidade.", "`first(v, target)` returns the position of the **first** time `target` appears in the sorted list `v`, or `-1` if it doesn't. The program below is the classic search: it finds some occurrence and stops there. Fix it without losing speed."),
        """
função primeira(v, alvo):
  ini ← 0; fim ← tamanho(v) - 1
  enquanto ini ≤ fim:
    meio ← (ini + fim) div 2
    se v[meio] = alvo: devolva meio
    se v[meio] < alvo: ini ← meio + 1
    senão: fim ← meio - 1
  devolva -1
""", """
função primeira(v, alvo):
  ini ← 0; fim ← tamanho(v) - 1; achou ← -1
  enquanto ini ≤ fim:
    meio ← (ini + fim) div 2
    se v[meio] = alvo: achou ← meio
    se v[meio] < alvo: ini ← meio + 1
    senão: fim ← meio - 1
  devolva achou
""", "primeira",
        [caso("três repetidos no meio", "three repeats in the middle", "[1, 4, 4, 4, 9], 4"), caso("todos iguais", "all the same", "[7, 7, 7, 7, 7, 7], 7"), caso("não está", "not there", "[1, 3, 5], 4"), caso("lista vazia", "empty list", "[], 4"), caso("o último", "the last one", "[1, 2, 3, 8], 8")],
        [("Quando `v[meio] = alvo`, você já sabe de uma posição boa. O que pode haver de melhor, e de que lado?", "When `v[mid] = target`, you already know one good position. What could be better, and on which side?"),
         ("Guarde a posição achada numa variável e continue procurando à esquerda: `fim ← meio - 1`.", "Store the position you found in a variable and keep searching to the left: `hi ← mid - 1`."),
         ("Crie `achou ← -1` antes do laço. No lugar de devolver, faça `achou ← meio` e deixe o `senão` encolher para a esquerda. No fim, devolva `achou`.", "Create `found ← -1` before the loop. Instead of returning, do `found ← mid` and let the `else` shrink to the left. At the end, return `found`.")],
        ("Achar não é motivo para parar: a ocorrência encontrada só melhora se houver outra à esquerda. Como o intervalo continua caindo pela metade, o custo segue O(log n), mesmo com um milhão de repetidos.", "Finding one is no reason to stop: it can only be improved by another one to its left. Since the interval keeps halving, the cost stays O(log n), even with a million repeats."),
        erradas=[errada("""
função primeira(v, alvo):
  ini ← 0; fim ← tamanho(v) - 1
  enquanto ini ≤ fim:
    meio ← (ini + fim) div 2
    se v[meio] = alvo: devolva meio
    se v[meio] < alvo: ini ← meio + 1
    senão: fim ← meio - 1
  devolva -1
""", "Seu programa devolve a ocorrência em que o `meio` tropeçou, que pode ser qualquer uma. Depois de achar, ainda falta olhar à esquerda.", "Your program returns whichever occurrence `mid` stumbled on. After finding one, you still have to look to the left."),
                 errada("""
função primeira(v, alvo):
  ini ← 0; fim ← tamanho(v) - 1; achou ← -1
  enquanto ini ≤ fim:
    meio ← (ini + fim) div 2
    se v[meio] ≤ alvo:
      se v[meio] = alvo: achou ← meio
      ini ← meio + 1
    senão: fim ← meio - 1
  devolva achou
""", "Essa é a **última** ocorrência. Ao achar, você continua para a direita; aqui o lado é o outro.", "That is the **last** occurrence. After finding one you keep going right; here it is the other side."),
                 errada("""
função primeira(v, alvo):
  ini ← 0; fim ← tamanho(v) - 1
  enquanto ini < fim:
    meio ← (ini + fim) div 2
    se v[meio] < alvo: ini ← meio + 1
    senão: fim ← meio
  se ini < tamanho(v) e v[ini] = alvo: devolva ini
  devolva 0
""", "Quando o alvo não está na lista, a resposta é `-1`. Zero é uma posição de verdade: quem chamou vai acreditar nela.", "When the target is not in the list, the answer is `-1`. Zero is a real position: whoever called it will believe it."),
                 errada("""
função primeira(v, alvo):
  ini ← 0; fim ← tamanho(v) - 1
  enquanto ini ≤ fim:
    meio ← (ini + fim) div 2
    se v[meio] = alvo:
      enquanto meio > 0 e v[meio - 1] = alvo: meio ← meio - 1
      devolva meio
    se v[meio] < alvo: ini ← meio + 1
    senão: fim ← meio - 1
  devolva -1
""", "Voltar de um em um funciona, mas numa lista cheia de repetidos vira uma busca linear. Continue cortando pela metade.", "Walking back one by one works, but in a list full of repeats it becomes a linear search. Keep halving instead.", lenta=True)],
        outras=[LIMITE + """
função primeira(v, alvo):
  p ← limite(v, alvo)
  se p < tamanho(v) e v[p] = alvo: devolva p
  devolva -1
"""],
        sorteio={"g": "ordenada_alvo", "n": [0, 12], "vezes": 60}, grande={"g": "muitos_iguais", "ns": [256, 1024, 4096, 16384], "lim": ["log", 45]},
        exemplo="primeira([1, 4, 4, 4, 4, 9], 4)", intacta=True),

     invariante(
        ("O que nunca deixa de valer", "What never stops being true"),
        ("Esta é a busca da fronteira que as bibliotecas usam: `limite(v, x)` devolve a primeira posição com valor maior ou igual a `x`. Para provar que ela está certa, escreva o **invariante**: o que se sabe sobre a casa logo antes de `ini` e sobre a casa `fim`, em toda volta. A condição é testada a cada passagem pelos dois `garanta`, e precisa também denunciar três versões com defeito.", "This is the boundary search that libraries use: `bound(v, x)` returns the first position whose value is greater than or equal to `x`. To prove it right, write the **invariant**: what is known about the slot just before `lo` and about slot `hi`, on every pass. The condition is tested each time the two `assert` lines run, and it must also expose three faulty versions."),
        """
função limite(v, x):
  ini ← 0; fim ← tamanho(v)
  enquanto ini < fim:
    garanta ___
    meio ← (ini + fim) div 2
    se v[meio] < x: ini ← meio + 1
    senão: fim ← meio
  garanta ___
  devolva ini
""", "(ini = 0 ou v[ini - 1] < x) e (fim = tamanho(v) ou v[fim] ≥ x)", "limite",
        [caso("com repetidos", "with repeats", "[1, 4, 4, 4, 9], 4"), caso("todos menores", "all smaller", "[1, 2, 3], 9"), caso("todos maiores", "all larger", "[5, 6, 7], 1"), caso("vazia", "empty", "[], 3")],
        [("Olhe para o que já foi descartado. O que se sabe sobre **todos** os itens à esquerda de `ini`? E sobre os que estão de `fim` em diante?", "Look at what has been discarded. What do you know about **all** the items to the left of `lo`? And about those from `hi` on?"),
         ("Como a lista está ordenada, basta falar da casa vizinha: `v[ini - 1] < x` e `v[fim] ≥ x`. Mas cuidado com as pontas, onde essas casas não existem.", "Since the list is sorted, it is enough to talk about the neighbouring slot: `v[lo - 1] < x` and `v[hi] ≥ x`. Mind the ends, where those slots don't exist."),
         ("Proteja cada lado com um `ou`: `(ini = 0 ou v[ini - 1] < x) e (fim = tamanho(v) ou ...)`.", "Guard each side with an `or`: `(lo = 0 or v[lo - 1] < x) and (hi = size(v) or ...)`.")],
        ("A prova inteira cabe em três frases. **Começo:** com `ini = 0` e `fim = tamanho(v)`, nada foi descartado e a condição vale. **Volta:** só se descarta à esquerda o que é menor que `x`, e à direita o que é maior ou igual. **Fim:** quando `ini = fim`, a casa antes é menor e a casa em si é maior ou igual, ou seja, ela é a fronteira.", "The whole proof fits in three sentences. **Start:** with `lo = 0` and `hi = size(v)` nothing has been discarded, so the condition holds. **Pass:** only values below `x` are discarded on the left, and only values at or above `x` on the right. **End:** when `lo = hi`, the slot before is smaller and the slot itself is at least `x`, so it is the boundary."),
        [("""
função limite(v, x):
  ini ← 0; fim ← tamanho(v)
  enquanto ini < fim:
    garanta ___
    meio ← (ini + fim) div 2
    se v[meio] ≤ x: ini ← meio + 1
    senão: fim ← meio
  garanta ___
  devolva ini
""", "a versão que usa `≤` e pula os valores iguais a `x`", "the version that uses `≤` and skips values equal to `x`"),
         ("""
função limite(v, x):
  ini ← 0; fim ← tamanho(v)
  enquanto ini < fim:
    garanta ___
    meio ← (ini + fim) div 2
    se v[meio] < x: ini ← meio + 1
    senão: fim ← meio - 1
  garanta ___
  devolva ini
""", "a versão que faz `fim ← meio - 1` e joga fora a própria fronteira", "the version that does `hi ← mid - 1` and throws the boundary itself away"),
         ("""
função limite(v, x):
  ini ← 0; fim ← tamanho(v) - 1
  enquanto ini < fim:
    garanta ___
    meio ← (ini + fim) div 2
    se v[meio] < x: ini ← meio + 1
    senão: fim ← meio
  garanta ___
  devolva ini
""", "a versão que começa com `fim ← tamanho(v) - 1` e esquece a resposta “ninguém”", "the version that starts with `hi ← size(v) - 1` and forgets the “nobody” answer")],
        fracas=["ini ≤ fim", "verdadeiro", "ini = 0 ou v[ini - 1] < x", "0 ≤ ini e fim ≤ tamanho(v)"],
        sorteio={"g": "ordenada_alvo", "n": [0, 10], "vezes": 60}, exemplo="limite([1, 4, 4, 4, 9], 4)"),

     programa(
        ("Quantas entre 8h e 9h", "How many between 8 and 9"),
        ("Escreva `quantos_entre(v, a, b)`: quantos itens da lista ordenada `v` (números inteiros) estão entre `a` e `b`, **contando os dois**. A função `limite`, que você acabou de provar, já está no arquivo.", "Write `how_many(v, a, b)`: how many items of the sorted list `v` (whole numbers) lie between `a` and `b`, **both included**. The `bound` function you have just proved is already in the file."),
        LIMITE + """
função quantos_entre(v, a, b):
  devolva 0
""", LIMITE + """
função quantos_entre(v, a, b):
  se a > b: devolva 0
  devolva limite(v, b + 1) - limite(v, a)
""", "quantos_entre",
        [caso("as duas pontas contam", "both ends count", "[470, 480, 480, 500, 540, 540, 545], 480, 540"), caso("ninguém no intervalo", "nobody in the interval", "[1, 2, 30, 40], 5, 20"), caso("todos", "everyone", "[5, 5, 5], 5, 5"), caso("lista vazia", "empty list", "[], 1, 9"), caso("intervalo invertido", "interval the wrong way round", "[1, 2, 3], 3, 1")],
        [("São duas fronteiras: onde o intervalo começa e onde ele acaba. A resposta é a distância entre elas.", "There are two boundaries: where the interval starts and where it ends. The answer is the distance between them."),
         ("`limite(v, a)` dá o começo. Para o fim, você quer a primeira posição com valor **maior** que `b`.", "`bound(v, a)` gives the start. For the end, you want the first position with a value **greater** than `b`."),
         ("Com números inteiros, o primeiro maior que `b` é o primeiro que é pelo menos `b + 1`.", "With whole numbers, the first one greater than `b` is the first one that is at least `b + 1`.")],
        ("Duas buscas de 22 passos respondem sobre quatro milhões de linhas. É assim que um banco de dados com índice conta um intervalo: acha as duas pontas e mede a distância.", "Two searches of 22 steps answer a question about four million lines. This is how an indexed database counts a range: it finds both ends and measures the distance."),
        erradas=[errada(LIMITE + """
função quantos_entre(v, a, b):
  se a > b: devolva 0
  devolva limite(v, b) - limite(v, a)
""", "Os itens iguais a `b` ficaram de fora: `limite(v, b)` para **antes** deles.", "The items equal to `b` were left out: `bound(v, b)` stops **before** them."),
                 errada(LIMITE + """
função quantos_entre(v, a, b):
  se a > b: devolva 0
  devolva limite(v, b + 1) - limite(v, a) + 1
""", "Há um a mais em toda resposta. A segunda fronteira já está uma casa depois do último: a subtração sozinha dá a quantidade.", "Every answer is one too many. The second boundary is already one slot past the last item: the subtraction alone gives the count."),
                 errada("""
função quantos_entre(v, a, b):
  conta ← 0
  para cada x em v:
    se a ≤ x e x ≤ b: conta ← conta + 1
  devolva conta
""", "O resultado está certo, mas você leu a lista inteira. Ela está ordenada: use isso.", "The result is right, but you read the whole list. It is sorted: use that.", lenta=True)],
        sorteio={"g": "ordenada_faixa", "n": [0, 14], "vezes": 60}, grande={"g": "ordenada_faixa", "ns": [256, 1024, 4096, 16384], "lim": ["log", 45]},
        exemplo="quantos_entre([470, 480, 480, 500, 540, 545], 480, 540)"),

     programa(
        ("A menor bomba que dá conta", "The smallest pump that copes"),
        ("Agora a lista ordenada não existe: você vai buscar na própria **resposta**. Uma bomba esvazia um tanque por vez, e em cada hora trabalha em um tanque só. Com vazão `q`, um tanque de `t` litros leva `teto(t / q)` horas. Escreva `vazao_minima(tanques, horas)`: a menor vazão **inteira** que esvazia todos em até `horas` horas. Sempre há pelo menos uma hora por tanque, e todo tanque tem água.", "Now there is no sorted list: you will search the **answer** itself. A pump empties one tank at a time, and each hour it works on one tank only. At rate `q`, a tank of `t` litres takes `ceil(t / q)` hours. Write `min_rate(tanks, hours)`: the smallest **whole** rate that empties them all within `hours` hours. There is always at least one hour per tank, and every tank has water in it."),
        """
função vazao_minima(tanques, horas):
  devolva 0
""", """
função horas_com(tanques, q):
  t ← 0
  para cada x em tanques: t ← t + teto(x / q)
  devolva t

função vazao_minima(tanques, horas):
  ini ← 1; fim ← máximo(tanques)
  enquanto ini < fim:
    meio ← (ini + fim) div 2
    se horas_com(tanques, meio) ≤ horas: fim ← meio
    senão: ini ← meio + 1
  devolva ini
""", "vazao_minima",
        [caso("tempo justo", "just enough time", "[3, 6, 7, 11], 8"), caso("uma hora por tanque", "one hour per tank", "[30, 11, 23, 4, 20], 5"), caso("tempo de sobra", "time to spare", "[5, 5], 100"), caso("um tanque só", "a single tank", "[10], 3")],
        [("Pergunte a cada vazão: “você dá conta?”. As respostas saem não, não, não, sim, sim. Já viu esse desenho?", "Ask every rate: “can you cope?”. The answers come out no, no, no, yes, yes. Seen that shape before?"),
         ("A menor vazão possível é 1. A maior que faz sentido é o tamanho do maior tanque: acima disso, nenhuma hora é economizada. Faça a busca da fronteira entre esses dois números.", "The smallest possible rate is 1. The largest that makes sense is the size of the biggest tank: beyond it no hour is saved. Run the boundary search between those two numbers."),
         ("Escreva antes uma função que soma as horas para uma vazão `q`. No laço: se `meio` dá conta, `fim ← meio`; se não dá, `ini ← meio + 1`.", "First write a function that adds up the hours for a rate `q`. In the loop: if `mid` copes, `hi ← mid`; if not, `lo ← mid + 1`.")],
        ("A lista de respostas possíveis existe só na imaginação: cada consulta a ela roda uma conta. O que autoriza a busca binária é a resposta virar de não para sim **uma vez só**. Se uma bomba maior pudesse piorar o tempo, a técnica daria resultado errado sem avisar.", "The list of possible answers only exists in the imagination: each lookup runs a computation. What allows the binary search is that the answer flips from no to yes **only once**. If a larger pump could make the time worse, the technique would give a wrong result without warning."),
        erradas=[errada("""
função vazao_minima(tanques, horas):
  devolva teto(soma(tanques) / horas)
""", "Essa conta supõe que a bomba passa de um tanque para outro no meio da hora. Aqui cada tanque ocupa horas inteiras.", "That formula assumes the pump can move to another tank mid-hour. Here each tank takes up whole hours."),
                 errada("""
função vazao_minima(tanques, horas):
  q ← 1
  enquanto verdadeiro:
    t ← 0
    para cada x em tanques: t ← t + teto(x / q)
    se t ≤ horas: devolva q
    q ← q + 1
""", "Testar uma vazão de cada vez dá a resposta certa, mas com tanques grandes são milhares de tentativas. As respostas são ordenadas: corte pela metade.", "Trying one rate at a time gives the right answer, but with large tanks that means thousands of attempts. The answers are ordered: halve them.", lenta=True),
                 errada("""
função vazao_minima(tanques, horas):
  ini ← 1; fim ← máximo(tanques)
  enquanto ini < fim:
    meio ← (ini + fim) div 2
    t ← 0
    para cada x em tanques: t ← t + x div meio
    se t ≤ horas: fim ← meio
    senão: ini ← meio + 1
  devolva ini
""", "Um resto de água também ocupa uma hora inteira. Com `div` você perdeu esse pedaço: a conta das horas arredonda para **cima**.", "Leftover water also takes a whole hour. With `div` you lost that part: the hours round **up**.")],
        sorteio={"g": "tanques", "n": [1, 6], "vezes": 50}, grande={"g": "tanques_grandes", "ns": [16, 64, 256], "lim": ["n", 400], "nome": P("O(n log t)", "O(n log t)"), "onde": P("`t` é o maior tanque", "`t` is the largest tank")},
        exemplo="vazao_minima([3, 6, 7, 11], 8)", sozinho=True)],
    ("A busca binária exige ordem, ou uma pergunta que vire de não para sim uma vez só. Se os dados mudam o tempo todo, manter a lista ordenada custa O(n) por inserção, e aí uma árvore equilibrada (missão “A árvore que se equilibra”) serve melhor.", "Binary search needs order, or a question that flips from no to yes only once. If the data changes all the time, keeping the list sorted costs O(n) per insertion, and a balanced tree (the “The tree that balances itself” mission) is a better fit."),
    ("Em Python, `bisect_left` e `bisect_right` são exatamente estas fronteiras. O `git bisect` usa a mesma ideia para achar a primeira versão com defeito. “Buscar na resposta” aparece no dimensionamento de servidores, filas e prazos.", "In Python, `bisect_left` and `bisect_right` are exactly these boundaries. `git bisect` uses the same idea to find the first faulty version. “Searching the answer” shows up when sizing servers, queues and deadlines."),
    {"primeira_acesa": "first_lit", "luzes": "lights", "primeira": "first", "limite": "bound", "quantos_entre": "how_many", "vazao_minima": "min_rate", "tanques": "tanks", "horas": "hours", "horas_com": "hours_at"},
    pontes=[("Lição do Mundo 04: a busca binária", "World 04 lesson: binary search", "#/licao/busca-binaria"), ("Coral.py: a mesma busca em Python", "Coral.py: the same search in Python", "/coral-py/")],
    fontes=[("Python: módulo bisect", "https://docs.python.org/3/library/bisect.html")],
)
