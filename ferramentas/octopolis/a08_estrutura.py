from .base import *

M = missao(
    "a08", "06", "armazem", 55,
    ("Qual estrutura aguenta?", "Which structure holds up?"),
    ("Olhar para as operações que o caso repete, escolher a estrutura por elas e medir a diferença trocando uma linha.", "Look at the operations a case repeats, choose the structure by them, and measure the difference made by a single line."),
    [("O armazém central tem quatro programas lentos. Nenhum tem defeito de lógica: todos dão a resposta certa. O que está errado é **onde** eles guardam as coisas.", "The central warehouse has four slow programs. None has a logic bug: they all give the right answer. What is wrong is **where** they keep things."),
     ("Escolher estrutura é responder a uma pergunta: que operação se repete dentro do laço? É ela que precisa ser barata, mesmo que as outras fiquem um pouco mais caras.", "Choosing a structure means answering one question: which operation is repeated inside the loop? That is the one that must be cheap, even if the others get a little more expensive.")],
    [sub("O que cada operação custa", "What each operation costs"),
     tab([("Operação", "Operation"), ("lista", "list"), ("conjunto / mapa", "set / map"), ("fila", "queue"), "heap"],
         [[("pôr no fim", "add at the end"), "1", "1", "1", "log n"], [("tirar do fim", "take from the end"), "1", "–", "1", "–"], [("tirar da frente", "take from the front"), "**n**", "–", "1", ("log n (o menor)", "log n (the smallest)")], [("ler a posição i", "read position i"), "1", "–", "–", "–"], [("perguntar “x está aqui?”", "ask “is x here?”"), "**n**", "1", "**n**", "**n**"]],
         ("Os números em negrito são os que afundam programas. Hash: em média, como você viu no Mundo 06", "The numbers in bold are the ones that sink programs. Hash: on average, as you saw in World 06")),
     sub("Uma linha, mil vezes", "One line, a thousand times"),
     exemplo("""
função em_comum(a, b):
  la ← conjunto(b)          # troque por  la ← b  e rode de novo || change to  there ← b  and run again
  conta ← 0
  para cada x em a:
    se x em la: conta ← conta + 1
  devolva conta
""", "em_comum([4, 8, 15, 16], [16, 23, 42, 4, 9, 11])", "A pergunta `x em la` está dentro do laço. Com lista, cada pergunta percorre `b`; com conjunto, ela vai direto ao balde.", "The question `x in there` is inside the loop. With a list, each question walks through `b`; with a set, it goes straight to the bucket."),
     nota("Memória também é custo. O conjunto acima guarda `b` inteiro mais uma vez. Quando isso não cabe, a saída costuma ser ordenar e usar dois ponteiros.", "Memory is a cost too. The set above stores all of `b` once more. When that doesn't fit, the usual way out is to sort and use two pointers.")],
    [programa(
        ("O primeiro crachá repetido", "The first repeated badge"),
        ("`primeiro_repetido(v)` percorre os crachás na ordem de entrada e devolve o primeiro que **já tinha passado** antes. Se ninguém repete, devolve `nada`. O programa abaixo acerta e é lento. Descubra qual linha custa caro e troque a estrutura.", "`first_repeat(v)` goes through the badges in order of entry and returns the first one that **had already passed** before. If nobody repeats, it returns `none`. The program below is right and slow. Find out which line is expensive and change the structure."),
        """
função primeiro_repetido(v):
  vistos ← []
  para cada x em v:
    se x em vistos: devolva x
    acrescente(vistos, x)
  devolva nada
""", """
função primeiro_repetido(v):
  vistos ← conjunto()
  para cada x em v:
    se x em vistos: devolva x
    acrescente(vistos, x)
  devolva nada
""", "primeiro_repetido",
        [caso("repete no meio", "repeats in the middle", "[4, 7, 2, 7, 4]"), caso("ninguém repete", "nobody repeats", "[1, 2, 3]"), caso("textos", "texts", '["lia", "mora", "lia"]'), caso("vazia", "empty", "[]")],
        [("O laço anda `n` vezes. Que linha de dentro dele também anda pela lista toda, sem parecer?", "The loop runs `n` times. Which line inside it also walks through the whole list, without looking like it?"),
         ("`x em vistos` com lista compara um por um. Que estrutura responde a essa pergunta em um passo?", "`x in seen` with a list compares one by one. Which structure answers that question in one step?"),
         ("Troque `vistos ← []` por `vistos ← conjunto()`. O resto do programa continua igual.", "Change `seen ← []` to `seen ← set()`. The rest of the program stays the same.")],
        ("Uma linha mudou o programa de quadrático para linear. O `em` parece um comando só, mas quem decide o preço dele é o que está do lado direito.", "One line took the program from quadratic to linear. `in` looks like a single command, but its price is set by what stands on its right."),
        erradas=[errada("""
função primeiro_repetido(v):
  vistos ← []
  para cada x em v:
    se x em vistos: devolva x
    acrescente(vistos, x)
  devolva nada
""", "O laço de dentro está escondido no `x em vistos`: com lista, ele compara item por item.", "The inner loop is hidden in `x in seen`: with a list, it compares item by item.", lenta=True),
                 errada("""
função primeiro_repetido(v):
  quantos ← mapa()
  para cada x em v:
    se x em quantos: quantos[x] ← quantos[x] + 1
    senão: quantos[x] ← 1
  para cada x em v:
    se quantos[x] > 1: devolva x
  devolva nada
""", "Você devolve o primeiro que **vai** repetir. O pedido é o primeiro que, ao passar, já tinha passado: em `[4, 7, 2, 7, 4]`, é o 7.", "You return the first one that **will** repeat. The task asks for the first one that, on passing, had already passed: in `[4, 7, 2, 7, 4]`, it is 7.")],
        sorteio={"g": "crachas", "n": [0, 9], "vezes": 60}, grande={"g": "sem_repetir", "ns": [128, 512, 2048], "lim": ["n", 15]}, exemplo="primeiro_repetido([4, 7, 2, 9, 7, 4])"),

     programa(
        ("A roda do plantão", "The duty wheel"),
        ("`n` guardas, de 0 a `n - 1`, formam uma roda. A cada rodada, `k - 1` guardas passam da frente para o fim da fila, e o seguinte vai para casa. `ultimo_da_roda(n, k)` devolve quem fica por último. O programa está certo e fica quadrático com a roda grande. Conserte trocando a estrutura.", "`n` guards, from 0 to `n - 1`, form a wheel. In each round, `k - 1` guards move from the front to the back of the line, and the next one goes home. `last_on_duty(n, k)` returns who is left at the end. The program is right and becomes quadratic with a large wheel. Fix it by changing the structure."),
        """
função ultimo_da_roda(n, k):
  roda ← []
  para i de 0 até n - 1: acrescente(roda, i)
  enquanto tamanho(roda) > 1:
    repita k - 1 vezes:
      acrescente(roda, retire_frente(roda))
    retire_frente(roda)
  devolva retire_frente(roda)
""", """
função ultimo_da_roda(n, k):
  roda ← fila()
  para i de 0 até n - 1: acrescente(roda, i)
  enquanto tamanho(roda) > 1:
    repita k - 1 vezes:
      acrescente(roda, retire_frente(roda))
    retire_frente(roda)
  devolva retire_frente(roda)
""", "ultimo_da_roda",
        [caso("sete guardas", "seven guards", "7, 3"), caso("um guarda só", "a single guard", "1, 5"), caso("k igual a 1", "k equal to 1", "4, 1"), caso("k maior que n", "k larger than n", "3, 8")],
        [("Tirar da **frente** de uma lista empurra todos os outros uma casa. Veja na tabela do guia.", "Taking from the **front** of a list pushes everyone else one slot. See the table in the guide."),
         ("Que estrutura tira da frente em um passo?", "Which structure takes from the front in one step?"),
         ("Só a primeira linha muda: `roda ← fila()`.", "Only the first line changes: `wheel ← queue()`.")],
        ("A fila só anda com a marca de “onde começa”, sem empurrar ninguém. É a fila circular do Mundo 05 em ação. Em Python, a troca é de `list` para `collections.deque`.", "The queue just moves its “where it starts” mark, without pushing anyone. It is World 05's circular queue in action. In Python, the change is from `list` to `collections.deque`."),
        erradas=[errada("""
função ultimo_da_roda(n, k):
  roda ← []
  para i de 0 até n - 1: acrescente(roda, i)
  enquanto tamanho(roda) > 1:
    repita k - 1 vezes:
      acrescente(roda, retire_frente(roda))
    retire_frente(roda)
  devolva retire_frente(roda)
""", "`retire_frente` numa lista custa o tamanho dela, e acontece `n × k` vezes.", "`pop_front` on a list costs its whole length, and it happens `n × k` times.", lenta=True),
                 errada("""
função ultimo_da_roda(n, k):
  roda ← fila()
  para i de 0 até n - 1: acrescente(roda, i)
  enquanto tamanho(roda) > 1:
    repita k vezes:
      acrescente(roda, retire_frente(roda))
    retire_frente(roda)
  devolva retire_frente(roda)
""", "Passam para o fim `k - 1` guardas, e o `k`-ésimo sai. Você deixou passar um a mais.", "`k - 1` guards move to the back, and the `k`-th leaves. You let one too many pass.")],
        outras=["""
função ultimo_da_roda(n, k):
  r ← 0
  para m de 2 até n: r ← (r + k) mod m
  devolva r
"""],
        sorteio={"g": "roda", "n": [1, 9], "vezes": 40}, grande={"g": "roda_grande", "ns": [128, 512, 2048], "lim": ["n", 40]}, exemplo="ultimo_da_roda(7, 3)", desenho={"de": "roda"}),

     decisao(
        ("Três pedidos, uma estrutura", "Three requests, one structure"),
        ("O catálogo de naufrágios cresce o dia todo. As telas pedem: achar um registro pelo código, listar os registros **entre dois códigos** em ordem e mostrar o de menor código. Qual estrutura atende bem aos três?", "The shipwreck catalogue grows all day. The screens need to: find a record by code, list the records **between two codes** in order, and show the one with the smallest code. Which structure handles all three well?"),
        [op("Um mapa com o código como chave, porque a busca exata custa um passo e o resto se resolve ordenando as chaves na hora", "A map keyed by code, because an exact lookup takes one step and the rest is solved by sorting the keys on the spot", "A busca exata fica ótima. Mas cada listagem ordena o catálogo inteiro, O(n log n), porque o hash espalha as chaves de propósito.", "Exact lookups are great. But every listing sorts the whole catalogue, O(n log n), because the hash scatters the keys on purpose."),
         op("Uma árvore de busca equilibrada, em que achar, inserir, ver o menor e entrar num intervalo custam O(log n)", "A balanced search tree, where finding, inserting, seeing the smallest and entering a range all cost O(log n)", "Nenhuma operação é a mais rápida possível, e nenhuma é ruim. Depois de achar o começo do intervalo, listar custa um passo por registro.", "No operation is as fast as possible, and none is bad. Once you find the start of the range, listing costs one step per record.", True),
         op("Um heap de mínimo, que entrega o menor código em um passo e aceita registros novos em O(log n) o dia inteiro", "A min-heap, which hands over the smallest code in one step and takes new records in O(log n) all day long", "Ele resolve um dos três pedidos. Achar um código qualquer ou listar um intervalo obriga a olhar tudo.", "It solves one of the three requests. Finding an arbitrary code or listing a range means looking at everything.")],
        [("Faça uma linha para cada pedido e uma coluna para cada estrutura. Onde aparece um O(n)?", "Make a row for each request and a column for each structure. Where does an O(n) show up?"), ("O pedido que elimina candidatos é o do intervalo em ordem.", "The request that eliminates candidates is the range in order."), ("Quem mantém as chaves em ordem **enquanto** o catálogo cresce?", "Which one keeps the keys in order **while** the catalogue grows?")],
        ("Escolha pelo conjunto das operações, e não pela mais frequente isolada. É o motivo de os bancos de dados criarem índices em árvore por padrão, mesmo o hash sendo mais rápido na busca exata.", "Choose by the whole set of operations, not just the most frequent one. That is why databases create tree indexes by default, even though a hash is faster for exact lookups.")),

     programa(
        ("Os avisos que mais tocam", "The loudest alerts"),
        ("`mais_frequentes(avisos, k)` recebe nomes de avisos e devolve os `k` nomes que mais aparecem, do mais frequente para o menos. Empate se resolve por ordem alfabética. Se houver menos de `k` nomes diferentes, devolva todos.", "`most_frequent(alerts, k)` receives alert names and returns the `k` names that appear most, from the most to the least frequent. Ties are settled alphabetically. If there are fewer than `k` distinct names, return them all."),
        """
função mais_frequentes(avisos, k):
  devolva []
""", """
função mais_frequentes(avisos, k):
  quantos ← mapa()
  para cada x em avisos:
    se x em quantos: quantos[x] ← quantos[x] + 1
    senão: quantos[x] ← 1
  pares ← []
  para cada x em quantos: acrescente(pares, [0 - quantos[x], x])
  saida ← []
  para cada c, x em ordenada(pares):
    se tamanho(saida) = k: pare
    acrescente(saida, x)
  devolva saida
""", "mais_frequentes",
        [caso("com empate", "with a tie", '["mare", "luz", "luz", "sal", "mare", "gelo"], 3'), caso("k maior que os nomes", "k larger than the names", '["luz", "luz"], 5'), caso("nenhum aviso", "no alerts", "[], 2"), caso("k zero", "k zero", '["luz"], 0')],
        [("São dois problemas: contar cada nome e depois escolher os maiores. Que estrutura conta por nome?", "There are two problems: counting each name and then picking the largest. Which structure counts by name?"),
         ("Conte num mapa. Depois monte pares `[contagem, nome]` e use `ordenada`, que compara o primeiro valor e desempata pelo segundo.", "Count in a map. Then build pairs `[count, name]` and use `sorted`, which compares the first value and breaks ties by the second."),
         ("`ordenada` vai do menor para o maior, e você quer a contagem **maior** primeiro com o nome em ordem normal. Guarde `0 - contagem`.", "`sorted` goes from smallest to largest, and you want the **largest** count first with names in normal order. Store `0 - count`.")],
        ("Cada estrutura fez o que sabe: o mapa juntou, a ordenação classificou. O truque do sinal trocado inverte uma chave sem inverter a outra. Com muitos nomes e `k` pequeno, um heap de tamanho `k` seria ainda melhor.", "Each structure did what it is good at: the map grouped, the sort ranked. The flipped-sign trick reverses one key without reversing the other. With many names and a small `k`, a heap of size `k` would be even better."),
        erradas=[errada("""
função mais_frequentes(avisos, k):
  quantos ← mapa()
  para cada x em avisos:
    se x em quantos: quantos[x] ← quantos[x] + 1
    senão: quantos[x] ← 1
  pares ← []
  para cada x em quantos: acrescente(pares, [quantos[x], x])
  saida ← []
  para cada c, x em invertida(ordenada(pares)):
    se tamanho(saida) = k: pare
    acrescente(saida, x)
  devolva saida
""", "As contagens estão certas, mas inverter a lista toda também inverteu a ordem alfabética dos empates.", "The counts are right, but reversing the whole list also reversed the alphabetical order of the ties."),
                 errada("""
função mais_frequentes(avisos, k):
  pares ← []; vistos ← []
  para cada x em avisos:
    se não (x em vistos):
      acrescente(vistos, x)
      conta ← 0
      para cada y em avisos:
        se y = x: conta ← conta + 1
      acrescente(pares, [0 - conta, x])
  saida ← []
  para cada c, x em ordenada(pares):
    se tamanho(saida) = k: pare
    acrescente(saida, x)
  devolva saida
""", "Certo, mas para cada nome você relê todos os avisos. Um mapa conta todos os nomes em uma passada.", "Right, but for each name you reread every alert. A map counts all the names in a single pass.", lenta=True)],
        sorteio={"g": "avisos", "n": [0, 14], "vezes": 60}, grande={"g": "avisos_grande", "ns": [128, 512, 2048], "lim": ["nlog", 25]}, exemplo='mais_frequentes(["mare", "luz", "luz", "sal", "mare"], 2)'),

     programa(
        ("O cofre dos recentes", "The vault of recent items"),
        ("Um cache guarda no máximo `cap` páginas. Quando pedem uma página que **está** nele, é um acerto, e ela passa a ser a mais recente. Quando não está, ela entra; se o cache já está cheio, sai a página usada **há mais tempo**. Escreva `acertos(cap, pedidos)`: quantos acertos houve. `cap` é pelo menos 1. O trabalho precisa ser linear no número de pedidos, qualquer que seja `cap`.", "A cache holds at most `cap` pages. When a page that **is** in it is requested, that is a hit, and the page becomes the most recent. When it isn't, it goes in; if the cache is already full, the page used **longest ago** leaves. Write `hits(cap, requests)`: how many hits there were. `cap` is at least 1. The work must be linear in the number of requests, whatever `cap` is."),
        """
função acertos(cap, pedidos):
  devolva 0
""", """
função acertos(cap, pedidos):
  hora ← mapa()          # página -> quando foi usada pela última vez || page -> when it was last used
  ordem ← fila()         # [página, quando], do mais antigo ao mais novo || [page, when], oldest to newest
  conta ← 0; agora ← 0
  para cada x em pedidos:
    agora ← agora + 1
    se x em hora: conta ← conta + 1
    hora[x] ← agora
    acrescente(ordem, [x, agora])
    enquanto tamanho(hora) > cap:
      q ← retire_frente(ordem)
      se hora[q[0]] = q[1]: remova(hora, q[0])
  devolva conta
""", "acertos",
        [caso("usar renova", "using renews", "2, [1, 2, 1, 3, 1, 2]"), caso("cabe uma só", "room for one", "1, [5, 5, 6, 5]"), caso("cabe tudo", "everything fits", "9, [1, 2, 3, 1, 2, 3]"), caso("nenhum pedido", "no requests", "3, []")],
        [("O mapa responde “está aqui?”. Falta responder “quem é o mais antigo?” sem procurar em todos.", "The map answers “is it here?”. What is missing is “which is the oldest?” without searching them all."),
         ("Ponha cada uso no fim de uma fila, com a hora. A mesma página pode aparecer várias vezes nela, e só o registro **mais novo** vale.", "Put every use at the back of a queue, with the time. The same page may appear in it several times, and only the **newest** record counts."),
         ("Para tirar o mais antigo, retire da frente. Se a hora do registro não é a última hora daquela página, ele está vencido: jogue fora e retire o próximo.", "To remove the oldest, take from the front. If the record's time is not that page's last time, it is stale: throw it away and take the next one.")],
        ("Há um `enquanto` dentro do laço, e o total é linear: cada registro entra uma vez na fila e sai no máximo uma vez. Deixar o vencido na fila e só conferir na saída é uma técnica com nome, remoção preguiçosa. A solução clássica usa um mapa com uma lista duplamente encadeada.", "There is a `while` inside the loop, and the total is linear: each record enters the queue once and leaves at most once. Leaving stale records in and only checking on the way out is a technique with a name, lazy deletion. The classic solution uses a map with a doubly linked list."),
        erradas=[errada("""
função acertos(cap, pedidos):
  dentro ← conjunto(); ordem ← fila(); conta ← 0
  para cada x em pedidos:
    se x em dentro: conta ← conta + 1
    senão:
      se tamanho(dentro) = cap: remova(dentro, retire_frente(ordem))
      acrescente(dentro, x); acrescente(ordem, x)
  devolva conta
""", "Você tira quem **entrou** há mais tempo, mesmo que tenha sido usado agora há pouco. Um acerto também precisa renovar a página.", "You remove whichever **came in** longest ago, even if it was used just now. A hit must renew the page too."),
                 errada("""
função acertos(cap, pedidos):
  hora ← mapa(); conta ← 0; agora ← 0
  para cada x em pedidos:
    agora ← agora + 1
    se x em hora: conta ← conta + 1
    senão se tamanho(hora) = cap:
      velho ← nada
      para cada y em hora:
        se velho = nada ou hora[y] < hora[velho]: velho ← y
      remova(hora, velho)
    hora[x] ← agora
  devolva conta
""", "Os acertos estão certos, mas achar o mais antigo percorre o cache inteiro a cada troca. Mantenha os usos numa fila.", "The hits are right, but finding the oldest walks the whole cache at every replacement. Keep the uses in a queue.", lenta=True)],
        sorteio={"g": "cache", "n": [0, 12], "vezes": 80}, grande={"g": "cache_grande", "ns": [128, 512, 2048], "lim": ["n", 50]}, exemplo="acertos(2, [1, 2, 1, 3, 1, 2])", sozinho=True, desenho={"de": "ordem"})],
    ("As contas da tabela são médias e supõem uma boa função hash. E, com 30 itens, tudo é rápido: uma lista simples vence por ser fácil de ler. Troque de estrutura quando a **medida** mostrar, não por palpite.", "The figures in the table are averages and assume a good hash function. And with 30 items everything is fast: a plain list wins for being easy to read. Change structures when a **measurement** says so, not on a hunch."),
    ("O cache da última etapa (LRU) está em navegadores, bancos de dados e no `functools.lru_cache` do Python. Procurar `in` com lista dentro de laço é um dos primeiros itens de qualquer revisão de código por desempenho.", "The cache in the last stage (LRU) is found in browsers, databases and Python's `functools.lru_cache`. Looking for `in` on a list inside a loop is one of the first items in any performance code review."),
    {"em_comum": "in_common", "la": "there", "primeiro_repetido": "first_repeat", "quantos": "counts", "ultimo_da_roda": "last_on_duty", "roda": "wheel", "mais_frequentes": "most_frequent", "avisos": "alerts", "pares": "pairs", "acertos": "hits", "cap": "cap", "pedidos": "requests", "hora": "last_used", "ordem": "order", "agora": "now", "dentro": "inside", "velho": "oldest"},
    pontes=[("Lição do Mundo 06: conjuntos e mapas", "World 06 lesson: sets and maps", "#/licao/conjuntos-e-mapas"), ("Bison.sys: caches e filas em sistemas", "Bison.sys: caches and queues in systems", "/bison-sys/")],
)
