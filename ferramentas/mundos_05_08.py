"""Octopus.alg · mundos 05 a 08: pilhas e filas, consulta (hash), ordenação e recursão.

Lido por gerar_conteudo.py. Mesmo formato dos mundos 01 a 04: cartões (uma ideia por tela) e exercícios com
três pistas em degraus (a última é um exemplo resolvido). Os rastros e as metas das bancadas são calculados aqui,
executando o algoritmo de verdade, nunca escritos à mão.
"""
from licao_base import P, op, cartao, esc, num, banc, prev, erro, linhas, passo


# ---------- simulações usadas para gerar e conferir as bancadas ----------
def saida_pilha(chegada, plano):
    """plano: string de 'g' (guardar) e 't' (tirar). Devolve a ordem de saída de uma pilha."""
    resto, dentro, out = list(chegada), [], []
    for c in plano:
        if c == "g":
            dentro.append(resto.pop(0))
        else:
            out.append(dentro.pop())
    return out


def balde_sondagem(codigos, m):
    ocup = [None] * m
    for c in codigos:
        b = c % m
        while ocup[b] is not None:
            b = (b + 1) % m
        ocup[b] = c
    return ocup


def rastro_fatorial(n0):
    """Pilha de chamadas de fat(n): cada passo mostra a pilha (de baixo para cima) e o valor devolvido."""
    ps, v = [], {"pilha": [], "devolve": None}

    def fat(n):
        v["pilha"] = v["pilha"] + [f"fat({n})"]
        v["devolve"] = None
        ps.append(passo(0, v, f"Chamou fat({n}): um quadro novo vai para o topo da pilha.", f"Called fat({n}): a new frame goes on top of the stack."))
        if n <= 1:
            ps.append(passo(1, v, f"n = {n} ≤ 1: caso base, devolve 1 sem chamar ninguém.", f"n = {n} ≤ 1: base case, returns 1 without calling anyone."))
            r = 1
        else:
            ps.append(passo(2, v, f"n = {n}: precisa de fat({n - 1}) antes de terminar. fat({n}) fica esperando.", f"n = {n}: needs fat({n - 1}) before it can finish. fat({n}) waits."))
            r = n * fat(n - 1)
        v["pilha"] = v["pilha"][:-1]
        v["devolve"] = r
        ps.append(passo(3, v, f"fat({n}) termina e devolve {r}; seu quadro sai da pilha.", f"fat({n}) finishes and returns {r}; its frame leaves the stack."))
        return r

    fat(n0)
    return ps


def melhor_mochila(cap, itens):
    melhor = (0, ())
    n = len(itens)
    for mask in range(1 << n):
        p = sum(itens[i][1] for i in range(n) if mask >> i & 1)
        v = sum(itens[i][2] for i in range(n) if mask >> i & 1)
        if p <= cap and v > melhor[0]:
            melhor = (v, tuple(i for i in range(n) if mask >> i & 1))
    return melhor


def trocas_selecao(v):
    v, t = list(v), 0
    for i in range(len(v)):
        j = min(range(i, len(v)), key=lambda k: v[k])
        if j != i:
            v[i], v[j] = v[j], v[i]
            t += 1
    return t


def comparacoes_insercao(v):
    v, c = list(v), 0
    for i in range(1, len(v)):
        j = i
        while j > 0:
            c += 1
            if v[j - 1] > v[j]:
                v[j - 1], v[j] = v[j], v[j - 1]
                j -= 1
            else:
                break
    return c


# ===================================================================================================
# MUNDO 05 · PILHAS E FILAS (Torres de coral)
# ===================================================================================================
l_pilha = {
    "id": "pilha-lifo", "mundo": "05", "tipo": "licao", "minutos": 5, "quem": "octo",
    "titulo": P("Pilha: o último que entra é o primeiro que sai", "Stack: last in, first out"),
    "seo": {"slug": "pilha-estrutura-de-dados", "titulo": P("Pilha (LIFO) em estrutura de dados: aula grátis com exercícios", "Stack (LIFO) data structure: free lesson with exercises"),
            "descricao": P("Entenda a pilha (LIFO): empilhar, desempilhar e olhar o topo, por que cada operação custa O(1) e onde ela aparece, do botão desfazer à pilha de chamadas, com uma bancada interativa.",
                           "Understand the stack (LIFO): push, pop and peek, why each operation costs O(1) and where it shows up, from the undo button to the call stack, with an interactive bench.")},
    "cartoes": [
        cartao(P("Nas Torres de coral, os pedidos de passagem chegam em fichas e são empilhados num tubo estreito. Só dá para mexer na ficha de **cima**. Isso é uma **pilha**.",
                 "In the Coral towers, passage requests arrive on cards and get stacked in a narrow tube. You can only touch the card on **top**. That's a **stack**."), quem="octo",
               titulo=P("O tubo das fichas", "The card tube")),
        cartao(P("Uma pilha tem três operações: **empilhar** (pôr no topo), **desempilhar** (tirar do topo) e **olhar o topo**. O último que entrou é o primeiro que sai: em inglês, *LIFO* (last in, first out).",
                 "A stack has three operations: **push** (put on top), **pop** (take from the top) and **peek** (look at the top). The last one in is the first one out: *LIFO*."),
               titulo=P("Três operações", "Three operations"),
               termo=(P("Pilha (LIFO)", "Stack (LIFO)"), P("Estrutura em que só se mexe no topo: o último a entrar é o primeiro a sair.", "A structure where you only touch the top: the last one in is the first one out."))),
        cartao(P("Como só se mexe no topo, nenhuma operação precisa percorrer o resto: empilhar e desempilhar custam **O(1)**, tenha a pilha 3 ou 3 milhões de fichas.",
                 "Since you only touch the top, no operation has to walk through the rest: push and pop cost **O(1)**, whether the stack has 3 or 3 million cards."), quem="mora",
               titulo=P("Rápida de propósito", "Fast on purpose")),
    ],
    "exercicios": [
        esc(P("Octo empilhou A, depois B, depois C. Qual sai primeiro ao desempilhar?", "Octo pushed A, then B, then C. Which comes out first on a pop?"), [
            op("A", "A", False, "A foi o primeiro a entrar: está no fundo.", "A went in first: it's at the bottom."),
            op("C", "C", True, "C foi o último a entrar, está no topo.", "C went in last, it's on top."),
            op("B", "B", False, "B está no meio, embaixo do C.", "B is in the middle, under C.")],
            [P("Desenhe o tubo: cada ficha nova fica por cima.", "Draw the tube: each new card goes on top."),
             P("Quem está em cima depois do C entrar?", "Who's on top after C goes in?"),
             P("Exemplo resolvido: fundo A, B, C topo. Desempilhar tira o **C**.", "Worked example: bottom A, B, C top. Pop removes **C**.")],
            P("Pilha devolve na ordem inversa da chegada.", "A stack gives things back in reverse arrival order.")),
        banc(P("Chegam as fichas 1, 2, 3, 4, nessa ordem. Faça elas saírem do tubo como **2, 4, 3, 1**.", "Cards 1, 2, 3, 4 arrive in that order. Make them leave the tube as **2, 4, 3, 1**."),
             {"tipo": "pilha", "modo": "pilha", "chegada": ["1", "2", "3", "4"], "meta": saida_pilha("1234", "ggtggttt")},
             [P("O 2 sai primeiro, mas o 1 chega antes dele. Onde o 1 espera?", "2 leaves first, but 1 arrives before it. Where does 1 wait?"),
              P("Empilhe 1 e 2, desempilhe o 2. Depois o 4 precisa sair antes do 3.", "Push 1 and 2, pop 2. Then 4 must leave before 3."),
              P("Exemplo resolvido: empilhar 1, empilhar 2, desempilhar (2), empilhar 3, empilhar 4, desempilhar (4), desempilhar (3), desempilhar (1).", "Worked example: push 1, push 2, pop (2), push 3, push 4, pop (4), pop (3), pop (1).")],
             P("Com uma pilha dá para inverter trechos de uma sequência: guardar até a hora certa de tirar.", "With a stack you can reverse parts of a sequence: hold until the right moment to take out."),
             previsao=prev(P("Dá para fazer sair 3, 1, 2 com essas mesmas fichas?", "Could you make them leave as 3, 1, 2 with the same cards?"),
                           [P("Sim", "Yes"), P("Não: o 1 fica embaixo do 2", "No: 1 is stuck under 2")], 1,
                           P("Para o 3 sair primeiro, 1 e 2 já estão empilhados, com o 2 por cima. O 1 não sai antes do 2.", "For 3 to leave first, 1 and 2 are already stacked, with 2 on top. 1 can't come out before 2."))),
        num(P("Uma pilha tem 1.000.000 fichas. Quantas fichas é preciso mexer para desempilhar uma?", "A stack has 1,000,000 cards. How many cards do you have to touch to pop one?"), 1,
            [P("Desempilhar tira de onde?", "Where does pop take from?"),
             P("As outras fichas precisam se mover?", "Do the other cards have to move?"),
             P("Exemplo resolvido: só a do topo sai; as outras ficam onde estão. **1**.", "Worked example: only the top one leaves; the others stay put. **1**.")],
            P("Pilha: empilhar e desempilhar em O(1).", "Stack: push and pop in O(1)."),
            erros=[erro(1000000, "Isso seria percorrer tudo. Na pilha você só toca o topo.", "That would be walking through everything. In a stack you only touch the top.")]),
    ],
    "diario": P("Pilha (LIFO): empilhar, desempilhar e olhar o topo, tudo em O(1). Sai na ordem inversa da chegada.", "Stack (LIFO): push, pop and peek, all O(1). Things leave in reverse arrival order."),
}

l_fila = {
    "id": "fila-fifo", "mundo": "05", "tipo": "licao", "minutos": 5, "quem": "lia",
    "titulo": P("Fila: quem chega primeiro passa primeiro", "Queue: first come, first served"),
    "seo": {"slug": "fila-estrutura-de-dados", "titulo": P("Fila (FIFO) em estrutura de dados: aula grátis e interativa", "Queue (FIFO) data structure: free interactive lesson"),
            "descricao": P("Aprenda a fila (FIFO): enfileirar no fim, atender na frente, por que é justa, quando usar fila em vez de pilha e como ela organiza pedidos, impressoras e servidores.",
                           "Learn the queue (FIFO): enqueue at the back, dequeue at the front, why it's fair, when to use a queue instead of a stack, and how it organizes requests, printers and servers.")},
    "cartoes": [
        cartao(P("Na comporta principal das Torres, os peixes esperam em fila. Quem chegou primeiro passa primeiro: ninguém fura. Isso é uma **fila**, *FIFO* (first in, first out).",
                 "At the Towers' main floodgate, the fish wait in line. Whoever arrived first goes through first: nobody cuts in. That's a **queue**, *FIFO* (first in, first out)."), quem="lia",
               titulo=P("A fila da comporta", "The floodgate line"),
               termo=(P("Fila (FIFO)", "Queue (FIFO)"), P("Estrutura em que se entra pelo fim e se sai pela frente: o primeiro a chegar é o primeiro a sair.", "A structure you enter at the back and leave from the front: first to arrive, first to leave."))),
        cartao(P("Fila tem **enfileirar** (entra no fim) e **atender** (sai da frente). Bem feita, as duas custam **O(1)**: guarda-se onde fica a frente e onde fica o fim.",
                 "A queue has **enqueue** (join the back) and **dequeue** (leave from the front). Done right, both cost **O(1)**: you keep track of where the front and the back are."),
               titulo=P("Duas pontas", "Two ends")),
        cartao(P("Pilha ou fila? Pergunte: **quem deve sair primeiro?** O mais recente (desfazer, voltar uma página) pede pilha. O mais antigo (pedidos, impressora, atendimento) pede fila.",
                 "Stack or queue? Ask: **who should leave first?** The most recent (undo, go back a page) calls for a stack. The oldest (requests, printer, help desk) calls for a queue."), quem="mora",
               titulo=P("Como escolher", "How to choose")),
    ],
    "exercicios": [
        banc(P("Os peixes P, Q, R e S chegam nessa ordem. Atenda todos do jeito justo.", "Fish P, Q, R and S arrive in that order. Serve them all, fairly."),
             {"tipo": "pilha", "modo": "fila", "chegada": ["P", "Q", "R", "S"], "meta": ["P", "Q", "R", "S"]},
             [P("Numa fila, quem sai é sempre o da frente.", "In a queue, the one who leaves is always at the front."),
              P("Enfileire e atenda; a ordem de saída é a de chegada.", "Enqueue and dequeue; the leaving order is the arrival order."),
              P("Exemplo resolvido: enfileirar P, Q, R, S e atender quatro vezes: P, Q, R, S.", "Worked example: enqueue P, Q, R, S and dequeue four times: P, Q, R, S.")],
             P("Fila preserva a ordem de chegada; é por isso que ela é justa.", "A queue preserves arrival order; that's why it's fair.")),
        esc(P("Qual destas situações pede uma **fila**?", "Which of these situations calls for a **queue**?"), [
            op("O botão “desfazer” de um editor", "An editor's “undo” button", False, "Desfazer tira a ação mais recente: pilha.", "Undo removes the most recent action: stack."),
            op("Os documentos esperando a impressora", "Documents waiting for the printer", True, "Quem mandou primeiro imprime primeiro.", "First sent, first printed."),
            op("O botão “voltar” do navegador", "The browser's “back” button", False, "Volta para a página mais recente: pilha.", "It goes to the most recent page: stack.")],
            [P("Em cada caso, quem deve sair primeiro: o mais novo ou o mais antigo?", "In each case, who should leave first: the newest or the oldest?"),
             P("O mais antigo primeiro é fila.", "Oldest first is a queue."),
             P("Exemplo resolvido: a impressora atende na ordem de chegada; desfazer e voltar pegam o mais recente.", "Worked example: the printer serves in arrival order; undo and back take the most recent.")],
            P("Mais recente primeiro: pilha. Mais antigo primeiro: fila.", "Most recent first: stack. Oldest first: queue.")),
        esc(P("Lia guardou a fila num vetor e atende tirando sempre a gaveta 0 e deslocando todo mundo para a esquerda. Com n peixes, quanto custa atender um?", "Lia stored the queue in an array and serves by always taking drawer 0 and shifting everyone left. With n fish, how much does serving one cost?"), [
            op("O(1)", "O(1)", False, "Lembre do Mundo 03: tirar do começo de um vetor desloca todos os outros.", "Remember World 03: removing from the start of an array shifts all the others."),
            op("O(n)", "O(n)", True, "Cada atendimento desloca os n − 1 que ficaram.", "Each dequeue shifts the n − 1 who stayed."),
            op("O(log n)", "O(log n)", False, "Não há metades sendo descartadas aqui.", "No halves are being discarded here.")],
            [P("O que acontece com as outras gavetas quando a 0 esvazia?", "What happens to the other drawers when drawer 0 empties?"),
             P("Quantos deslocamentos com n peixes?", "How many shifts with n fish?"),
             P("Exemplo resolvido: 1.000 peixes → 999 deslocamentos por atendimento: **O(n)**. A fila circular (próxima lição) resolve.", "Worked example: 1,000 fish → 999 shifts per dequeue: **O(n)**. The circular queue (next lesson) fixes it.")],
            P("A ideia certa na estrutura errada fica lenta. Fila boa guarda onde está a frente em vez de deslocar.", "The right idea in the wrong structure gets slow. A good queue remembers where the front is instead of shifting."), quem="lia"),
    ],
    "diario": P("Fila (FIFO): entra no fim, sai da frente, em O(1) se você guardar as duas pontas. Escolha pela pergunta “quem sai primeiro?”.", "Queue (FIFO): join at the back, leave from the front, O(1) if you track both ends. Choose by asking “who leaves first?”."),
}

l_deque = {
    "id": "deque-fila-circular", "mundo": "05", "tipo": "licao", "minutos": 6, "quem": "mora",
    "titulo": P("Deque e fila circular", "Deque and circular queue"),
    "seo": {"slug": "fila-circular-e-deque", "titulo": P("Fila circular e deque: como implementar fila em vetor (aula grátis)", "Circular queue and deque: how to build a queue on an array (free lesson)"),
            "descricao": P("Veja como a fila circular usa um vetor com índices que dão a volta (mod n) para atender em O(1), e o que é um deque, a fila que aceita entrar e sair pelas duas pontas.",
                           "See how a circular queue uses an array with wrap-around indices (mod n) to dequeue in O(1), and what a deque is: the queue that accepts entering and leaving at both ends.")},
    "cartoes": [
        cartao(P("A fila circular não desloca ninguém. Ela guarda dois números: **frente** (quem é atendido) e **fim** (onde entra o próximo). Atender só avança a frente.",
                 "The circular queue shifts nobody. It keeps two numbers: **front** (who gets served) and **back** (where the next one goes). Serving just moves the front forward."), quem="mora",
               titulo=P("Só os índices andam", "Only the indices move")),
        cartao(P("Quando um índice chega ao fim do vetor, ele **dá a volta** para a gaveta 0. A conta é `próximo ← (i + 1) mod capacidade`. Com capacidade 5, depois da gaveta 4 vem a 0.",
                 "When an index reaches the end of the array, it **wraps around** to drawer 0. The formula is `next ← (i + 1) mod capacity`. With capacity 5, drawer 4 is followed by 0."),
               titulo=P("Dar a volta", "Wrapping around"),
               termo=(P("Fila circular", "Circular queue"), P("Fila num vetor de tamanho fixo em que frente e fim avançam e dão a volta (mod capacidade), sem deslocar ninguém.", "A queue on a fixed-size array where front and back advance and wrap around (mod capacity), without shifting anyone."))),
        cartao(P("E se precisar entrar e sair **pelas duas pontas**? É um **deque** (fila de duas pontas). Ele faz o papel de pilha e de fila ao mesmo tempo, tudo em O(1).",
                 "And if you need to enter and leave **at both ends**? That's a **deque** (double-ended queue). It plays stack and queue at once, all in O(1)."),
               titulo=P("Deque", "Deque"),
               termo=(P("Deque", "Deque"), P("Fila de duas pontas: dá para pôr e tirar na frente e no fim.", "Double-ended queue: you can add and remove at the front and at the back."))),
    ],
    "exercicios": [
        num(P("Uma fila circular tem capacidade 6. O fim está na gaveta 5. Em que gaveta entra o próximo?", "A circular queue has capacity 6. The back is at drawer 5. Which drawer does the next one go into?"), 0,
            [P("Use `(i + 1) mod capacidade`.", "Use `(i + 1) mod capacity`."),
             P("(5 + 1) mod 6 = ?", "(5 + 1) mod 6 = ?"),
             P("Exemplo resolvido: 6 mod 6 = **0**. Dá a volta para o começo.", "Worked example: 6 mod 6 = **0**. It wraps around to the start.")],
            P("O mod faz o vetor virar um círculo.", "The mod turns the array into a circle."),
            erros=[erro(6, "Não existe gaveta 6 numa fila de capacidade 6 (vão de 0 a 5).", "There's no drawer 6 in a capacity-6 queue (they go 0 to 5)."), erro(1, "(5 + 1) mod 6 é 0, não 1.", "(5 + 1) mod 6 is 0, not 1.")]),
        num(P("Frente na gaveta 4, capacidade 5. Depois de atender **3** peixes, onde está a frente?", "Front at drawer 4, capacity 5. After serving **3** fish, where is the front?"), 2,
            [P("Cada atendimento avança a frente uma gaveta.", "Each dequeue moves the front one drawer."),
             P("4 → 0 → 1 → …", "4 → 0 → 1 → …"),
             P("Exemplo resolvido: (4 + 3) mod 5 = 7 mod 5 = **2**.", "Worked example: (4 + 3) mod 5 = 7 mod 5 = **2**.")],
            P("Avançar k casas num círculo de c: (i + k) mod c.", "Moving k places around a circle of c: (i + k) mod c."),
            erros=[erro(7, "Sem o mod, passou do fim do vetor. Dê a volta.", "Without the mod, you went past the end of the array. Wrap around."), erro(1, "Conte de novo: 4 → 0 é o primeiro avanço.", "Count again: 4 → 0 is the first step.")]),
        esc(P("Mora quer uma estrutura para o histórico de comandos: volta para o mais recente, mas apaga os mais antigos quando passa de 100. O que usar?", "Mora wants a structure for command history: going back gets the most recent, but the oldest are deleted past 100. What should she use?"), [
            op("Só uma pilha: quando ela enche, os comandos do fundo somem sozinhos", "Just a stack: when it fills up, the ones at the bottom disappear by themselves", False, "A pilha não deixa tirar o mais antigo, que está no fundo.", "A stack doesn't let you remove the oldest, which is at the bottom."),
            op("Só uma fila", "Just a queue", False, "A fila não devolve o mais recente.", "A queue doesn't give back the most recent."),
            op("Um deque: tira o recente de uma ponta e o antigo da outra", "A deque: take the recent from one end and the old from the other", True, "As duas pontas em O(1).", "Both ends in O(1).")],
            [P("Ela precisa mexer em quantas pontas?", "How many ends does she need to touch?"),
             P("Recente numa ponta, antigo na outra.", "Recent at one end, old at the other."),
             P("Exemplo resolvido: novo comando entra no fim; “voltar” tira do fim; passou de 100, tira da frente. Deque.", "Worked example: a new command goes on the back; “back” takes from the back; past 100, remove from the front. Deque.")],
            P("Precisou das duas pontas, pense em deque.", "Needed both ends? Think deque."), quem="mora"),
    ],
    "diario": P("Fila circular: frente e fim avançam com (i + 1) mod capacidade, sem deslocar. Deque: entra e sai pelas duas pontas, tudo O(1).", "Circular queue: front and back advance with (i + 1) mod capacity, no shifting. Deque: in and out at both ends, all O(1)."),
}

COD_PAR = linhas((0, "pilha ← vazia", "stack ← empty"), (0, "para cada símbolo s:", "for each symbol s:"), (1, "se s abre: empilhar s", "if s opens: push s"),
                 (1, "senão, se a pilha está vazia ou o topo não fecha com s: ERRO", "else, if the stack is empty or the top doesn't match s: ERROR"), (1, "senão: desempilhar", "else: pop"),
                 (0, "no fim, a pilha precisa estar vazia", "at the end, the stack must be empty"))


def rastro_parenteses(txt):
    pares = {")": "(", "]": "[", "}": "{"}
    ps, v = [], {"s": None, "pilha": [], "tamanho": 0}
    ps.append(passo(0, v, "A pilha começa vazia.", "The stack starts empty."))
    for s in txt:
        v["s"] = s
        ps.append(passo(1, v, f"Lê {s}.", f"Reads {s}."))
        if s in "([{":
            v["pilha"] = v["pilha"] + [s]
            v["tamanho"] = len(v["pilha"])
            ps.append(passo(2, v, f"{s} abre: vai para o topo.", f"{s} opens: it goes on top."))
        elif not v["pilha"] or v["pilha"][-1] != pares[s]:
            ps.append(passo(3, v, f"{s} não fecha com o topo: erro.", f"{s} doesn't match the top: error."))
            return ps
        else:
            v["pilha"] = v["pilha"][:-1]
            v["tamanho"] = len(v["pilha"])
            ps.append(passo(4, v, f"{s} fecha o topo: desempilha.", f"{s} closes the top: pop."))
    ps.append(passo(5, v, "Acabou com a pilha vazia: tudo fechado na ordem certa." if not v["pilha"] else "Sobrou algo na pilha: falta fechar.",
                    "Ended with an empty stack: everything closed in the right order." if not v["pilha"] else "Something is left on the stack: something wasn't closed."))
    return ps


def _passo_par(rastro, simbolo, linha):
    """Índice do passo em que o símbolo é empilhado (linha 2) ou desempilhado (linha 4)."""
    return next(k for k, p in enumerate(rastro) if p["linha"] == linha and p["vars"]["s"] == simbolo)


R_PAR = rastro_parenteses("([]{})")
l_parenteses = {
    "id": "parenteses-e-desfazer", "mundo": "05", "tipo": "licao", "minutos": 6, "quem": "octo",
    "titulo": P("Parênteses balanceados e o botão desfazer", "Balanced brackets and the undo button"),
    "seo": {"slug": "parenteses-balanceados-pilha", "titulo": P("Parênteses balanceados com pilha: algoritmo explicado passo a passo", "Balanced brackets with a stack: algorithm explained step by step"),
            "descricao": P("Aprenda o algoritmo clássico que confere parênteses, colchetes e chaves com uma pilha, rastreie cada passo e veja como o mesmo princípio faz funcionar o botão desfazer.",
                           "Learn the classic algorithm that checks parentheses, brackets and braces with a stack, trace each step and see how the same idea powers the undo button.")},
    "cartoes": [
        cartao(P("Os túneis das Torres se abrem e se fecham como parênteses: quem abriu por último tem que fechar primeiro. `( [ ] )` está certo; `( [ ) ]` deixa um túnel cruzado.",
                 "The Towers' tunnels open and close like brackets: whoever opened last must close first. `( [ ] )` is right; `( [ ) ]` leaves a crossed tunnel."), quem="octo",
               titulo=P("Túneis aninhados", "Nested tunnels")),
        cartao(P("O algoritmo: ao ver um símbolo que **abre**, empilhe. Ao ver um que **fecha**, o topo tem que ser o par dele; desempilhe. No fim, a pilha tem que estar vazia.",
                 "The algorithm: when you see an **opening** symbol, push it. When you see a **closing** one, the top must be its pair; pop it. At the end, the stack must be empty."),
               titulo=P("A pilha confere", "The stack checks"), codigo=COD_PAR),
        cartao(P("O botão **desfazer** é a mesma ideia: cada ação vai para uma pilha; desfazer tira a mais recente. Editores, compiladores e navegadores usam pilhas o tempo todo.",
                 "The **undo** button is the same idea: each action goes on a stack; undo takes the most recent. Editors, compilers and browsers use stacks all the time."), quem="mora",
               titulo=P("Desfazer", "Undo")),
    ],
    "exercicios": [
        banc(P("Rastreie a conferência de `([]{})`. Em dois momentos, Octo vai pedir para você prever o tamanho da pilha (a variável `tamanho`).", "Trace the check of `([]{})`. At two moments, Octo will ask you to predict the size of the stack (the variable `tamanho`, Portuguese for size)."),
             {"tipo": "rastrear", "codigo": COD_PAR, "variaveis": ["s", "pilha", "tamanho"], "passos": R_PAR,
              "paradas": [{"passo": _passo_par(R_PAR, "[", 2), "var": "tamanho", "valor": 2, "fb": P("O ( continua lá embaixo e o [ abre: vai para cima dele. Conte os dois.", "The ( is still at the bottom and [ opens: it goes on top of it. Count both.")},
                          {"passo": _passo_par(R_PAR, "}", 4), "var": "tamanho", "valor": 1, "fb": P("O } fecha o { do topo, que sai. Quem ainda espera para fechar?", "The } closes the { on top, which leaves. Who is still waiting to close?")}]},
             [P("Abre: empilha. Fecha: confere o topo e desempilha.", "Opens: push. Closes: check the top and pop."),
              P("Depois de `([`, a pilha tem dois símbolos.", "After `([`, the stack has two symbols."),
              P("Exemplo resolvido: ( → [( [] → ]fecha → [(] → {→ [( {] → }fecha → [(] → )fecha → vazia.", "Worked example: ( → [( [] → ] closes → [(] → { → [( {] → } closes → [(] → ) closes → empty.")],
             P("Cada símbolo é visto uma vez: O(n) para conferir um texto de n símbolos.", "Each symbol is seen once: O(n) to check a text of n symbols.")),
        esc(P("Qual destes está **balanceado**?", "Which of these is **balanced**?"), [
            op("( [ ) ]", "( [ ) ]", False, "Quando chega o `)`, o topo é `[`: não fecha.", "When `)` arrives, the top is `[`: no match."),
            op("{ ( [ ] ) }", "{ ( [ ] ) }", True, "Cada um fecha o mais recente aberto.", "Each one closes the most recently opened."),
            op("( ( )", "( ( )", False, "Sobra um `(` na pilha no fim.", "A `(` is left on the stack at the end.")],
            [P("Simule a pilha para cada um.", "Simulate the stack for each one."),
             P("No fecha, o topo tem que ser o par.", "On a close, the top must be the pair."),
             P("Exemplo resolvido: { ( [ → ] fecha [ → ) fecha ( → } fecha { → vazia. Balanceado.", "Worked example: { ( [ → ] closes [ → ) closes ( → } closes { → empty. Balanced.")],
            P("Balanceado = todo fecha bate com o topo e a pilha termina vazia.", "Balanced = every close matches the top and the stack ends empty.")),
        num(P("Lia escreveu “polvo”, apagou “o”, escreveu “s” e apertou **desfazer duas vezes**. Quantas letras ficam?", "Lia typed “polvo”, deleted “o”, typed “s” and pressed **undo twice**. How many letters are left?"), 5,
            [P("Ações na pilha: escrever “polvo”, apagar “o”, escrever “s”.", "Actions on the stack: type “polvo”, delete “o”, type “s”."),
             P("Desfazer tira do topo: primeiro o “s”, depois o “apagar o”.", "Undo takes from the top: first the “s”, then the “delete o”."),
             P("Exemplo resolvido: “polvs” → desfaz o s → “polv” → desfaz o apagar → “polvo”: **5** letras.", "Worked example: “polvs” → undo s → “polv” → undo delete → “polvo”: **5** letters.")],
            P("Desfazer = desempilhar a ação mais recente e fazer o contrário dela.", "Undo = pop the most recent action and do its opposite."),
            erros=[erro(4, "Desfazer duas vezes desfaz também o “apagar o”.", "Undoing twice also undoes the “delete o”."), erro(3, "Só duas ações são desfeitas, a partir da mais recente.", "Only two actions are undone, starting from the most recent.")], quem="lia"),
    ],
    "diario": P("Parênteses: abre empilha, fecha confere o topo e desempilha, termina vazia. Desfazer é uma pilha de ações.", "Brackets: opening pushes, closing checks the top and pops, ends empty. Undo is a stack of actions."),
}

d_stacks = {
    "id": "desafio-torres-de-coral", "mundo": "05", "tipo": "desafio", "minutos": 6, "quem": "mora",
    "titulo": P("Desafio: as torres de coral", "Challenge: the coral towers"),
    "exercicios": [
        banc(P("Os carrinhos A, B, C, D, E chegam ao desvio da torre. Faça saírem como **C, B, D, E, A** usando o desvio como pilha.", "Carts A, B, C, D, E reach the tower's siding. Make them leave as **C, B, D, E, A** using the siding as a stack."),
             {"tipo": "pilha", "modo": "pilha", "chegada": list("ABCDE"), "meta": saida_pilha("ABCDE", "gggttgtgtt")},
             [P("C sai primeiro: A e B esperam empilhados embaixo dele.", "C leaves first: A and B wait stacked under it."),
              P("Depois de C e B, o D entra e já sai; o E também.", "After C and B, D goes in and leaves right away; so does E."),
              P("Exemplo resolvido: empilhar A, B, C; desempilhar C, B; empilhar D, desempilhar D; empilhar E, desempilhar E; desempilhar A.", "Worked example: push A, B, C; pop C, B; push D, pop D; push E, pop E; pop A.")],
             P("Uma pilha só consegue certas ordens de saída: as que nunca precisam tirar algo de baixo.", "A stack can only produce certain output orders: those that never need to take something from underneath.")),
        esc(P("O arquivo recebe pedidos de consulta de várias salas e deve responder na ordem em que chegaram, mas às vezes um pedido urgente fura a fila pela frente. Qual estrutura?", "The archive receives lookup requests from many rooms and must answer in arrival order, but sometimes an urgent request jumps to the front. Which structure?"), [
            op("Pilha", "Stack", False, "Pilha responderia o último pedido primeiro, sempre.", "A stack would always answer the last request first."),
            op("Fila simples", "Plain queue", False, "A fila simples não deixa entrar pela frente.", "A plain queue doesn't let anyone in at the front."),
            op("Deque: normais entram no fim, urgentes na frente", "Deque: normal ones at the back, urgent ones at the front", True, "Duas pontas, cada uma com seu uso.", "Two ends, each with its own use.")],
            [P("A regra geral é a de uma fila.", "The general rule is a queue's."),
             P("O urgente entra por qual ponta?", "Which end does the urgent one enter?"),
             P("Exemplo resolvido: atende da frente; normal entra no fim; urgente entra na frente. Deque.", "Worked example: serve from the front; normal joins the back; urgent joins the front. Deque.")],
            P("Escolha pela regra de entrada e saída, não pelo nome.", "Choose by the in-and-out rule, not by the name.")),
        esc(P("A conferência de `{ [ ( ] ) }` para em qual símbolo?", "Checking `{ [ ( ] ) }` stops at which symbol?"), [
            op("No `]`: o topo é `(`", "At `]`: the top is `(`", True, "Abriu { [ ( ; o `]` encontra `(` no topo.", "Opened { [ ( ; the `]` finds `(` on top."),
            op("No `)`", "At `)`", False, "Antes dele, o `]` já falhou.", "Before it, the `]` already failed."),
            op("Não para: está balanceado", "It doesn't stop: it's balanced", False, "`(` foi aberto depois do `[` e precisa fechar antes.", "`(` opened after `[` and must close first.")],
            [P("Empilhe os três que abrem.", "Push the three that open."),
             P("O primeiro que fecha é `]`. Quem está no topo?", "The first closing one is `]`. Who's on top?"),
             P("Exemplo resolvido: pilha { [ ( ; `]` ≠ par de `(` → erro no `]`.", "Worked example: stack { [ ( ; `]` ≠ pair of `(` → error at `]`.")],
            P("A pilha acusa o primeiro fechamento fora de ordem.", "The stack flags the first out-of-order close.")),
    ],
}

assert balde_sondagem([12, 19, 5, 26], 7) == [5, 26, None, None, None, 12, 19]

# ===================================================================================================
# MUNDO 06 · CONSULTA (Caverna dos ecos)
# ===================================================================================================
CH_06 = [{"nome": "ALGA", "codigo": 34}, {"nome": "CORAL", "codigo": 17}, {"nome": "MORA", "codigo": 22}, {"nome": "LULA", "codigo": 41}, {"nome": "OCTO", "codigo": 29}]
l_hash = {
    "id": "funcao-hash", "mundo": "06", "tipo": "licao", "minutos": 6, "quem": "octo",
    "titulo": P("Do nome ao balde: a função hash", "From name to bucket: the hash function"),
    "seo": {"slug": "tabela-hash", "titulo": P("Tabela hash e função hash: aula grátis e interativa", "Hash table and hash function: free interactive lesson"),
            "descricao": P("Entenda como a tabela hash transforma uma chave num número de balde com a função hash e o resto da divisão, e por que consultar fica O(1) em média, colocando etiquetas nos baldes.",
                           "Understand how a hash table turns a key into a bucket number with a hash function and the remainder, and why lookups become O(1) on average, by placing labels into buckets.")},
    "cartoes": [
        cartao(P("Na Caverna dos ecos, você grita um nome e o eco responde na hora, sem procurar. Como? Cada nome vira um **número**, e o número diz em que **balde** a resposta está.",
                 "In the Echo cave, you shout a name and the echo answers at once, without searching. How? Each name becomes a **number**, and the number says which **bucket** holds the answer."), quem="octo",
               titulo=P("O eco que já sabe", "The echo that already knows")),
        cartao(P("A **função hash** transforma a chave num código. Com m baldes, o balde é `código mod m`, o resto da divisão. Mesma chave, mesmo balde, sempre.",
                 "The **hash function** turns the key into a code. With m buckets, the bucket is `code mod m`, the division remainder. Same key, same bucket, always."),
               titulo=P("Função hash", "Hash function"),
               termo=(P("Função hash", "Hash function"), P("Regra que transforma uma chave num número; com m baldes, usa-se o resto da divisão por m.", "A rule that turns a key into a number; with m buckets, you use the remainder of dividing by m."))),
        cartao(P("Para achar, faz-se a mesma conta e abre-se **um** balde. Não importa se há 10 ou 10 milhões de etiquetas: em média, **O(1)**. Nem a busca binária chega a tanto.",
                 "To find something, do the same calculation and open **one** bucket. It doesn't matter whether there are 10 or 10 million labels: on average, **O(1)**. Not even binary search gets there."), quem="mora",
               titulo=P("Consulta em O(1)", "O(1) lookup")),
    ],
    "exercicios": [
        num(P("A tabela tem 7 baldes. A etiqueta ALGA tem código 34. Em que balde ela vai?", "The table has 7 buckets. Label ALGA has code 34. Which bucket does it go in?"), 6,
            [P("Divida 34 por 7 e pegue o resto.", "Divide 34 by 7 and take the remainder."),
             P("7 × 4 = 28.", "7 × 4 = 28."),
             P("Exemplo resolvido: 34 − 28 = **6**.", "Worked example: 34 − 28 = **6**.")],
            P("mod m sempre dá um balde entre 0 e m − 1.", "mod m always gives a bucket between 0 and m − 1."),
            erros=[erro(4, "4 é o quociente. O balde é o resto.", "4 is the quotient. The bucket is the remainder."), erro(34, "Com 7 baldes, só existem os baldes 0 a 6.", "With 7 buckets, only buckets 0 to 6 exist.")]),
        banc(P("Guarde as etiquetas nos 7 baldes da caverna. Se dois caírem no mesmo balde, formam uma corrente.", "Store the labels in the cave's 7 buckets. If two land in the same bucket, they form a chain."),
             {"tipo": "hash", "baldes": 7, "modo": "encadear", "chaves": CH_06},
             [P("Para cada uma: código mod 7.", "For each one: code mod 7."),
              P("34 → 6; 17 → 3; 22 → 1.", "34 → 6; 17 → 3; 22 → 1."),
              P("Exemplo resolvido: ALGA 6, CORAL 3, MORA 1, LULA 41 mod 7 = 6 (colide com ALGA), OCTO 29 mod 7 = 1 (colide com MORA).", "Worked example: ALGA 6, CORAL 3, MORA 1, LULA 41 mod 7 = 6 (collides with ALGA), OCTO 29 mod 7 = 1 (collides with MORA).")],
             P("Chaves diferentes podem cair no mesmo balde: é uma colisão, e ela é normal.", "Different keys can land in the same bucket: that's a collision, and it's normal."),
             previsao=prev(P("Com 5 etiquetas e 7 baldes, alguma vai colidir?", "With 5 labels and 7 buckets, will any collide?"),
                           [P("Não, sobram baldes", "No, there are spare buckets"), P("Pode colidir: depende dos códigos", "They might: it depends on the codes")], 1,
                           P("Sobrar balde não impede colisão. Só a conta diz.", "Spare buckets don't prevent collisions. Only the calculation tells."))),
        esc(P("Por que a mesma chave precisa cair **sempre** no mesmo balde?", "Why must the same key **always** land in the same bucket?"), [
            op("Para ficar bonito", "To look tidy", False, "É questão de achar de volta, não de estética.", "It's about finding it again, not looks."),
            op("Senão, na hora de consultar, a conta mandaria abrir outro balde e não acharia", "Otherwise, at lookup time, the calculation would send you to another bucket and you wouldn't find it", True, "Guardar e achar usam a mesma conta.", "Storing and finding use the same calculation."),
            op("Para economizar memória: cada chave repetida em outro balde ocuparia mais uma gaveta da tabela", "To save memory: every key repeated in another bucket would take up one more drawer of the whole table", False, "A memória é a mesma; o problema é achar.", "Memory is the same; the problem is finding.")],
            [P("Como se acha uma etiqueta guardada?", "How do you find a stored label?"),
             P("Refazendo a conta.", "By redoing the calculation."),
             P("Exemplo resolvido: guardou ALGA no 6; para achar, 34 mod 7 = 6 de novo. Se desse 2, estaria no balde errado.", "Worked example: stored ALGA in 6; to find it, 34 mod 7 = 6 again. If it gave 2, you'd look in the wrong bucket.")],
            P("Função hash boa: determinística, rápida e que espalha bem.", "A good hash function: deterministic, fast and spreads things well.")),
    ],
    "diario": P("Hash: chave → código → balde = código mod m. Guardar e achar usam a mesma conta: O(1) em média.", "Hash: key → code → bucket = code mod m. Storing and finding use the same calculation: O(1) on average."),
}

CH_SONDA = [{"nome": "ECO", "codigo": 12}, {"nome": "OSTRA", "codigo": 19}, {"nome": "PEDRA", "codigo": 5}, {"nome": "AREIA", "codigo": 26}]
l_colisoes = {
    "id": "colisoes-hash", "mundo": "06", "tipo": "licao", "minutos": 6, "quem": "lia",
    "titulo": P("Colisões: encadear ou sondar", "Collisions: chaining or probing"),
    "seo": {"slug": "colisoes-em-tabela-hash", "titulo": P("Colisões em tabela hash: encadeamento e sondagem linear explicados", "Hash table collisions: chaining and linear probing explained"),
            "descricao": P("Veja as duas formas de resolver colisões numa tabela hash: encadeamento (uma lista por balde) e sondagem linear (o próximo balde livre), praticando numa bancada interativa.",
                           "See the two ways to resolve collisions in a hash table: chaining (a list per bucket) and linear probing (the next free bucket), practising on an interactive bench.")},
    "cartoes": [
        cartao(P("Colisão: duas chaves, um balde. Primeira saída: **encadear**. Cada balde guarda uma pequena lista; quem colide entra na corrente.",
                 "Collision: two keys, one bucket. First way out: **chaining**. Each bucket holds a small list; whoever collides joins the chain."), quem="lia",
               titulo=P("Encadear", "Chaining"),
               termo=(P("Colisão", "Collision"), P("Quando duas chaves diferentes caem no mesmo balde.", "When two different keys land in the same bucket."))),
        cartao(P("Segunda saída: **sondar**. Cada balde guarda uma só chave; se estiver ocupado, tenta o **próximo**, dando a volta no fim, até achar um livre. Para consultar, segue o mesmo caminho.",
                 "Second way out: **probing**. Each bucket holds just one key; if it's taken, try the **next** one, wrapping around at the end, until a free one turns up. To look up, follow the same path."),
               titulo=P("Sondar", "Probing")),
        cartao(P("Muitas colisões estragam a festa: a corrente fica longa (ou a sondagem anda muito) e a consulta deixa de ser O(1). Por isso a função hash precisa **espalhar bem**.",
                 "Too many collisions spoil the party: the chain gets long (or probing walks a lot) and lookup stops being O(1). That's why the hash function must **spread things well**."), quem="mora",
               titulo=P("Quando dá ruim", "When it goes wrong")),
    ],
    "exercicios": [
        banc(P("Agora a tabela tem 7 baldes e usa **sondagem**: balde ocupado, tente o próximo.", "Now the table has 7 buckets and uses **probing**: bucket taken, try the next."),
             {"tipo": "hash", "baldes": 7, "modo": "sondar", "chaves": CH_SONDA},
             [P("ECO: 12 mod 7 = 5.", "ECO: 12 mod 7 = 5."),
              P("OSTRA: 19 mod 7 = 5, ocupado → 6.", "OSTRA: 19 mod 7 = 5, taken → 6."),
              P("Exemplo resolvido: ECO 5, OSTRA 6, PEDRA 5 → 6 → **0**, AREIA 26 mod 7 = 5 → 6 → 0 → **1**.", "Worked example: ECO 5, OSTRA 6, PEDRA 5 → 6 → **0**, AREIA 26 mod 7 = 5 → 6 → 0 → **1**.")],
             P("Sondagem forma aglomerados: quem cai perto de um grupo anda até o fim dele.", "Probing forms clusters: anyone landing near a group walks to its end.")),
        num(P("Na tabela acima, para **consultar** AREIA, quantos baldes você abre?", "In the table above, to **look up** AREIA, how many buckets do you open?"), 4,
            [P("Comece no balde que a conta dá: 26 mod 7.", "Start at the bucket the calculation gives: 26 mod 7."),
             P("Siga a sondagem até achar AREIA.", "Follow the probing until you find AREIA."),
             P("Exemplo resolvido: 5 (ECO), 6 (OSTRA), 0 (PEDRA), 1 (AREIA): **4** baldes.", "Worked example: 5 (ECO), 6 (OSTRA), 0 (PEDRA), 1 (AREIA): **4** buckets.")],
            P("Consultar refaz o caminho da sondagem: aglomerado longo, consulta lenta.", "Lookup retraces the probing path: long cluster, slow lookup."),
            erros=[erro(1, "O balde 5 tem ECO, não AREIA: a consulta continua sondando.", "Bucket 5 holds ECO, not AREIA: the lookup keeps probing.")]),
        esc(P("Lia fez uma função hash que dá sempre o mesmo balde, para qualquer chave. O que acontece?", "Lia wrote a hash function that always gives the same bucket, for any key. What happens?"), [
            op("Nada: colisões são resolvidas e a consulta segue O(1)", "Nothing: collisions get resolved and lookup stays at O(1)", False, "Resolvidas, sim, mas a que preço?", "Resolved, yes, but at what cost?"),
            op("Vira uma lista só: consultar fica O(n)", "It turns into a single list: lookup becomes O(n)", True, "Todas as chaves na mesma corrente: procurar é percorrer tudo.", "Every key in the same chain: finding means walking through everything."),
            op("A tabela para de funcionar", "The table stops working", False, "Ela continua certa, só fica lenta.", "It stays correct, it just gets slow.")],
            [P("Quantas chaves ficam no balde escolhido?", "How many keys end up in that bucket?"),
             P("Achar uma delas exige o quê?", "Finding one of them takes what?"),
             P("Exemplo resolvido: n chaves numa corrente → até n comparações. O(n), igual a busca linear.", "Worked example: n keys in one chain → up to n comparisons. O(n), same as linear search.")],
            P("O O(1) do hash depende de espalhar bem. É uma média, não uma garantia.", "Hashing's O(1) depends on spreading well. It's an average, not a guarantee."), quem="lia"),
    ],
    "diario": P("Colisão: encadear (lista no balde) ou sondar (próximo livre, dando a volta). Hash ruim junta tudo e vira O(n).", "Collision: chain (a list in the bucket) or probe (next free one, wrapping around). A bad hash piles everything up and becomes O(n)."),
}

l_mapas = {
    "id": "conjuntos-e-mapas", "mundo": "06", "tipo": "licao", "minutos": 5, "quem": "mora",
    "titulo": P("Conjuntos e mapas no dia a dia", "Sets and maps in everyday code"),
    "seo": {"slug": "conjunto-e-mapa-dicionario", "titulo": P("Conjunto (set) e mapa (dicionário): quando usar, com exemplos", "Set and map (dictionary): when to use them, with examples"),
            "descricao": P("Aprenda os dois usos mais comuns da tabela hash: conjunto (está ou não está?) e mapa ou dicionário (chave → valor), e como eles trocam laços O(n²) por soluções O(n).",
                           "Learn the two most common uses of a hash table: set (is it there or not?) and map or dictionary (key → value), and how they replace O(n²) loops with O(n) solutions.")},
    "cartoes": [
        cartao(P("Quase ninguém escreve uma tabela hash do zero. Usa-se o que ela oferece pronto: o **conjunto** (guarda chaves e responde “está aqui?”) e o **mapa** (guarda chave → valor).",
                 "Almost nobody writes a hash table from scratch. You use what it offers ready-made: the **set** (stores keys and answers “is it here?”) and the **map** (stores key → value)."), quem="mora",
               titulo=P("Duas ferramentas prontas", "Two ready-made tools"),
               termo=(P("Mapa (dicionário)", "Map (dictionary)"), P("Estrutura que associa cada chave a um valor; consultar por chave é O(1) em média.", "A structure that pairs each key with a value; looking up by key is O(1) on average."))),
        cartao(P("Em Python são `set` e `dict`; em JavaScript, `Set` e `Map`. Nomes diferentes, mesma ideia: consultar por chave sem percorrer.",
                 "In Python they are `set` and `dict`; in JavaScript, `Set` and `Map`. Different names, same idea: look up by key without walking through."),
               titulo=P("Nas linguagens", "In languages")),
        cartao(P("O truque mais útil: trocar “para cada x, procure x na lista” (O(n²)) por “guarde tudo num conjunto e pergunte” (O(n)).",
                 "The most useful trick: replace “for each x, search for x in the list” (O(n²)) with “put everything in a set and ask” (O(n))."), quem="octo",
               titulo=P("O truque", "The trick"),
               codigo=linhas((0, "vistos ← conjunto vazio", "seen ← empty set"), (0, "para cada x na lista:", "for each x in the list:"), (1, "se x está em vistos: achou repetido", "if x is in seen: found a repeat"), (1, "guardar x em vistos", "add x to seen"))),
    ],
    "exercicios": [
        esc(P("Mora quer saber quantas vezes cada espécie aparece no relatório. Qual estrutura?", "Mora wants to know how many times each species appears in the report. Which structure?"), [
            op("Um conjunto", "A set", False, "O conjunto diz se está, mas não guarda a contagem.", "A set says whether it's there, but doesn't store the count."),
            op("Um mapa: espécie → contagem", "A map: species → count", True, "Cada espécie é chave; o valor é quantas vezes apareceu.", "Each species is a key; the value is how many times it appeared."),
            op("Uma pilha", "A stack", False, "A pilha não consulta por nome.", "A stack doesn't look up by name.")],
            [P("Ela precisa guardar só a espécie ou a espécie e mais alguma coisa?", "Does she need to store just the species, or the species and something else?"),
             P("Chave e valor: mapa.", "Key and value: map."),
             P("Exemplo resolvido: {polvo: 3, lula: 1, moreia: 2}. Para cada linha, soma 1 no valor da espécie.", "Worked example: {octopus: 3, squid: 1, moray: 2}. For each line, add 1 to the species' value.")],
            P("Só “está ou não”? Conjunto. Precisa de um valor junto? Mapa.", "Just “there or not”? Set. Need a value attached? Map.")),
        banc(P("Classifique cada tarefa pela ferramenta mais simples que resolve.", "Classify each task by the simplest tool that solves it."),
             {"tipo": "classificar", "categorias": [{"id": "conj", "texto": P("Conjunto", "Set")}, {"id": "mapa", "texto": P("Mapa", "Map")}], "itens": [
                 {"texto": P("Saber se uma etiqueta já foi usada", "Know whether a label was already used"), "certa": "conj", "fb": P("Só precisa de sim ou não.", "It only needs yes or no.")},
                 {"texto": P("Achar o telefone de cada sala pelo nome", "Find each room's phone by name"), "certa": "mapa", "fb": P("Nome → telefone: chave e valor.", "Name → phone: key and value.")},
                 {"texto": P("Tirar os repetidos de uma lista", "Remove duplicates from a list"), "certa": "conj", "fb": P("O conjunto já não guarda repetidos.", "A set already doesn't store duplicates.")},
                 {"texto": P("Contar visitas por sala", "Count visits per room"), "certa": "mapa", "fb": P("Sala → número de visitas.", "Room → number of visits.")}]},
             [P("Precisa guardar algo junto da chave?", "Do you need to store something with the key?"),
              P("Telefone e contagem são valores.", "Phone and count are values."),
              P("Exemplo resolvido: usada? conjunto; telefone? mapa; repetidos? conjunto; visitas? mapa.", "Worked example: used? set; phone? map; duplicates? set; visits? map.")],
             P("A pergunta decide: “está?” ou “quanto/qual vale?”.", "The question decides: “is it there?” or “what's its value?”.")),
        num(P("Para achar repetidos em 10.000 etiquetas, o laço duplo faz cerca de quantos milhões de comparações (n² ÷ 2)?", "To find duplicates among 10,000 labels, the double loop makes about how many million comparisons (n² ÷ 2)?"), 50,
            [P("n² = 10.000 × 10.000.", "n² = 10,000 × 10,000."),
             P("100.000.000 ÷ 2.", "100,000,000 ÷ 2."),
             P("Exemplo resolvido: 50.000.000 = **50** milhões. Com conjunto: cerca de 10.000 consultas.", "Worked example: 50,000,000 = **50** million. With a set: about 10,000 lookups.")],
            P("O conjunto transforma O(n²) em O(n): de 50 milhões para 10 mil.", "The set turns O(n²) into O(n): from 50 million down to 10 thousand."),
            erros=[erro(100, "Isso é n² inteiro. Cada par só precisa ser comparado uma vez: metade.", "That's the full n². Each pair only needs comparing once: half."), erro(10, "10 mil é o que o conjunto faz, não o laço duplo.", "10 thousand is what the set does, not the double loop.")], unidade=P("milhões", "million")),
    ],
    "diario": P("Conjunto: “está?”. Mapa: chave → valor. Ambos O(1) em média; trocam laço duplo O(n²) por O(n).", "Set: “is it there?”. Map: key → value. Both O(1) on average; they swap an O(n²) double loop for O(n)."),
}

l_carga = {
    "id": "fator-de-carga", "mundo": "06", "tipo": "licao", "minutos": 6, "quem": "octo",
    "titulo": P("Fator de carga e quando o hash não serve", "Load factor and when hashing won't do"),
    "seo": {"slug": "fator-de-carga-hash", "titulo": P("Fator de carga e redimensionamento da tabela hash (aula grátis)", "Hash table load factor and resizing (free lesson)"),
            "descricao": P("Entenda o fator de carga (chaves ÷ baldes), por que a tabela hash dobra de tamanho quando ele passa de um limite e em que casos uma lista ordenada ou a busca binária são melhores.",
                           "Understand the load factor (keys ÷ buckets), why a hash table doubles in size when it passes a limit, and in which cases a sorted list or binary search does better.")},
    "cartoes": [
        cartao(P("O **fator de carga** é quantas chaves há por balde em média: `chaves ÷ baldes`. Com 6 chaves em 8 baldes, é 0,75.",
                 "The **load factor** is how many keys there are per bucket on average: `keys ÷ buckets`. With 6 keys in 8 buckets, it's 0.75."), quem="octo",
               titulo=P("Quão cheia está", "How full it is"),
               termo=(P("Fator de carga", "Load factor"), P("Número de chaves dividido pelo número de baldes.", "Number of keys divided by the number of buckets."))),
        cartao(P("Quando o fator passa de um limite (costuma ser 0,75), a tabela **dobra** o número de baldes e regrava tudo. Regravar custa O(n), mas acontece tão raramente que, dividido entre as inserções, ainda dá O(1) por inserção.",
                 "When the factor passes a limit (often 0.75), the table **doubles** its buckets and rewrites everything. Rewriting costs O(n), but it happens so rarely that, spread across insertions, it's still O(1) per insertion."),
               titulo=P("Redimensionar", "Resizing")),
        cartao(P("Hash não guarda ordem. Para “a menor etiqueta”, “todas entre 20 e 40” ou “a próxima depois de 31”, uma lista **ordenada** com busca binária (ou uma árvore, no Mundo 09) é melhor.",
                 "Hashing keeps no order. For “the smallest label”, “all between 20 and 40” or “the next one after 31”, a **sorted** list with binary search (or a tree, in World 09) is better."), quem="mora",
               titulo=P("Onde o hash não serve", "Where hashing won't do")),
    ],
    "exercicios": [
        num(P("Uma tabela tem 16 baldes e 12 chaves. Qual o fator de carga?", "A table has 16 buckets and 12 keys. What's the load factor?"), 0.75,
            [P("Fator = chaves ÷ baldes.", "Factor = keys ÷ buckets."),
             P("12 ÷ 16.", "12 ÷ 16."),
             P("Exemplo resolvido: 12 ÷ 16 = **0,75**.", "Worked example: 12 ÷ 16 = **0.75**.")],
            P("0,75: hora de pensar em dobrar.", "0.75: time to think about doubling."), tol=0.001,
            erros=[erro(1.33, "Inverteu: é chaves ÷ baldes.", "Flipped: it's keys ÷ buckets.")]),
        num(P("Com limite 0,75 e 8 baldes, na inserção de qual chave (1ª, 2ª, …) a tabela dobra? (Dobra quando o fator **passa** de 0,75.)", "With a 0.75 limit and 8 buckets, at which key's insertion (1st, 2nd, …) does the table double? (It doubles when the factor **goes past** 0.75.)"), 7,
            [P("Com 6 chaves: 6 ÷ 8 = 0,75. Ainda não passou.", "With 6 keys: 6 ÷ 8 = 0.75. Not past yet."),
             P("E com 7?", "And with 7?"),
             P("Exemplo resolvido: 7 ÷ 8 = 0,875 > 0,75 → dobra na **7ª**.", "Worked example: 7 ÷ 8 = 0.875 > 0.75 → doubles on the **7th**.")],
            P("Dobrar mantém as correntes curtas e a consulta em O(1).", "Doubling keeps chains short and lookups O(1)."),
            erros=[erro(6, "6 ÷ 8 é exatamente 0,75: ainda não passou.", "6 ÷ 8 is exactly 0.75: not past yet."), erro(8, "Na 8ª já teria passado antes.", "By the 8th it would already have gone past.")]),
        esc(P("O arquivo precisa responder “quais registros têm código entre 300 e 350?”. O que é melhor?", "The archive must answer “which records have codes between 300 and 350?”. What's better?"), [
            op("Tabela hash, que guarda os códigos vizinhos em baldes vizinhos, de 300 a 350", "Hash table, which keeps neighbouring codes in neighbouring buckets, 300 to 350", False, "O hash espalha os códigos: vizinhos ficam em baldes distantes.", "Hashing scatters the codes: neighbours land in distant buckets."),
            op("Vetor ordenado + busca binária para achar o 300 e andar até o 350", "Sorted array + binary search to find 300 and walk to 350", True, "A ordem deixa os vizinhos juntos.", "Order keeps neighbours together."),
            op("Pilha", "Stack", False, "A pilha só dá acesso ao topo.", "A stack only gives access to the top.")],
            [P("A pergunta é sobre uma faixa, não sobre uma chave.", "The question is about a range, not a key."),
             P("Qual estrutura deixa 300, 301, 302… lado a lado?", "Which structure keeps 300, 301, 302… side by side?"),
             P("Exemplo resolvido: binária acha o 300 em log n; depois é só seguir até passar de 350.", "Worked example: binary search finds 300 in log n; then just keep going until you pass 350.")],
            P("Hash: consulta exata. Ordem: faixas, mínimo, máximo, próximo.", "Hash: exact lookups. Order: ranges, minimum, maximum, next.")),
    ],
    "diario": P("Fator de carga = chaves ÷ baldes; passou do limite, dobra (O(1) por inserção na média). Hash não guarda ordem: faixas pedem ordem.", "Load factor = keys ÷ buckets; past the limit, double (O(1) per insertion on average). Hashing keeps no order: ranges need order."),
}

d_lookup = {
    "id": "desafio-caverna-dos-ecos", "mundo": "06", "tipo": "desafio", "minutos": 6, "quem": "mora",
    "titulo": P("Desafio: a caverna dos ecos", "Challenge: the echo cave"),
    "exercicios": [
        banc(P("Monte o índice de etiquetas com 5 baldes e **encadeamento**.", "Build the label index with 5 buckets and **chaining**."),
             {"tipo": "hash", "baldes": 5, "modo": "encadear", "chaves": [{"nome": "BOIA", "codigo": 23}, {"nome": "REDE", "codigo": 15}, {"nome": "ANZOL", "codigo": 8}, {"nome": "VELA", "codigo": 30}, {"nome": "REMO", "codigo": 13}]},
             [P("Para cada etiqueta: código mod 5 (é o último dígito, se for 0 ou 5…).", "For each label: code mod 5."),
              P("23 → 3; 15 → 0; 8 → 3.", "23 → 3; 15 → 0; 8 → 3."),
              P("Exemplo resolvido: BOIA 3, REDE 0, ANZOL 3 (corrente com BOIA), VELA 0 (corrente com REDE), REMO 3.", "Worked example: BOIA 3, REDE 0, ANZOL 3 (chain with BOIA), VELA 0 (chain with REDE), REMO 3.")],
             P("Três no balde 3: com mais etiquetas, valeria dobrar a tabela.", "Three in bucket 3: with more labels, it'd be worth doubling the table.")),
        esc(P("O arquivo recebe três tipos de pergunta: “a etiqueta X existe?” (milhões por dia), “qual a menor etiqueta?” (raro) e “liste em ordem” (uma vez por mês). O que montar?", "The archive gets three kinds of question: “does label X exist?” (millions a day), “what's the smallest label?” (rare) and “list in order” (once a month). What should it build?"), [
            op("Só uma lista, buscando de um em um, porque assim ela já fica pronta para ser ordenada", "Just a list, searching one by one, because that way it's already prepared to be sorted", False, "Milhões de buscas lineares por dia: lento demais.", "Millions of linear searches a day: far too slow."),
            op("Um conjunto hash para as consultas e ordenar uma cópia quando precisar da ordem", "A hash set for the lookups and sort a copy when order is needed", True, "Otimiza a pergunta mais frequente; as raras pagam O(n log n) de vez em quando.", "Optimizes the most frequent question; the rare ones pay O(n log n) now and then."),
            op("Uma pilha", "A stack", False, "Não consulta por chave.", "It doesn't look up by key.")],
            [P("Qual pergunta é feita milhões de vezes?", "Which question is asked millions of times?"),
             P("Ordenar uma vez por mês custa pouco no total.", "Sorting once a month costs little overall."),
             P("Exemplo resolvido: hash para “existe?” (O(1)); para o resto, ordene uma cópia quando pedir.", "Worked example: hash for “exists?” (O(1)); for the rest, sort a copy when asked.")],
            P("Escolha a estrutura pela pergunta mais frequente.", "Choose the structure by the most frequent question.")),
        num(P("Uma tabela com 8 baldes e limite 0,75 recebe 25 chaves, dobrando sempre que o fator passa do limite. Com quantos baldes ela termina?", "A table with 8 buckets and a 0.75 limit receives 25 keys, doubling whenever the factor goes past the limit. How many buckets does it end with?"), 64,
            [P("8 baldes aguentam até 6 chaves.", "8 buckets hold up to 6 keys."),
             P("16 aguentam 12; 32 aguentam 24.", "16 hold 12; 32 hold 24."),
             P("Exemplo resolvido: a 25ª chave passa de 24 = 0,75 × 32 → dobra para **64**.", "Worked example: the 25th key passes 24 = 0.75 × 32 → doubles to **64**.")],
            P("Cada dobra aguenta o dobro de chaves; as dobras ficam cada vez mais raras.", "Each doubling holds twice the keys; doublings get rarer and rarer."),
            erros=[erro(32, "32 × 0,75 = 24. A 25ª passa disso.", "32 × 0.75 = 24. The 25th goes past that.")]),
    ],
}

# ===================================================================================================
# MUNDO 07 · ORDENAÇÃO (Correnteza)
# ===================================================================================================
BAR_SEL = [7, 3, 9, 1, 5]
l_selecao = {
    "id": "selecao-e-insercao", "mundo": "07", "tipo": "licao", "minutos": 7, "quem": "octo",
    "titulo": P("Seleção e inserção: ordenar à mão", "Selection and insertion: sorting by hand"),
    "seo": {"slug": "selection-sort-insertion-sort", "titulo": P("Selection sort e insertion sort: ordenação explicada com exercícios", "Selection sort and insertion sort explained with exercises"),
            "descricao": P("Aprenda os dois jeitos mais naturais de ordenar, seleção (traz o menor para a frente) e inserção (encaixa cada novo no lugar), por que são O(n²) e quando a inserção é ótima.",
                           "Learn the two most natural ways to sort, selection (bring the smallest to the front) and insertion (slot each new one into place), why they're O(n²) and when insertion is great.")},
    "cartoes": [
        cartao(P("A Correnteza bagunçou as boias de profundidade. Para pô-las em ordem, Octo faz o que qualquer um faria: acha a **menor** e leva para a frente; depois a menor do resto, e assim por diante. Isso é **ordenação por seleção**.",
                 "The Current scrambled the depth buoys. To put them in order, Octo does what anyone would: find the **smallest** and bring it to the front; then the smallest of the rest, and so on. That's **selection sort**."), quem="octo",
               titulo=P("Seleção", "Selection")),
        cartao(P("Lia prefere outro jeito: pega uma boia de cada vez e **encaixa** no lugar certo entre as que já estão em ordem, como quem arruma cartas na mão. É a **ordenação por inserção**.",
                 "Lia prefers another way: take one buoy at a time and **slot** it into the right place among those already sorted, like arranging cards in your hand. That's **insertion sort**."), quem="lia",
               titulo=P("Inserção", "Insertion")),
        cartao(P("As duas são **O(n²)** no pior caso: para cada item, olham boa parte dos outros. Mas a inserção tem um trunfo: numa lista **quase ordenada**, cada item anda pouco, e ela fica quase O(n).",
                 "Both are **O(n²)** in the worst case: for each item, they look at a good chunk of the others. But insertion has an ace: on an **almost sorted** list, each item barely moves, and it becomes almost O(n)."), quem="mora",
               titulo=P("O custo", "The cost")),
    ],
    "exercicios": [
        banc(P(f"Ordene as boias trocando duas de cada vez. Meta: no máximo **{trocas_selecao(BAR_SEL)}** trocas, como a seleção faria.", f"Sort the buoys by swapping two at a time. Goal: at most **{trocas_selecao(BAR_SEL)}** swaps, as selection would."),
             {"tipo": "barras", "valores": BAR_SEL, "limite": trocas_selecao(BAR_SEL)},
             [P("Qual é a menor de todas? Leve-a para a posição 0.", "Which is the smallest of all? Take it to position 0."),
              P("Depois, a menor das que sobraram vai para a posição 1.", "Then the smallest of the rest goes to position 1."),
              P("Exemplo resolvido: troca 0↔3 (1,3,9,7,5), 2↔4 (1,3,5,7,9). Pronto em 2 trocas.", "Worked example: swap 0↔3 (1,3,9,7,5), 2↔4 (1,3,5,7,9). Done in 2 swaps.")],
             P("Seleção faz no máximo n − 1 trocas, mas sempre olha tudo para achar o menor: O(n²) comparações.", "Selection makes at most n − 1 swaps, but always scans everything to find the smallest: O(n²) comparisons."),
             previsao=prev(P("Quantas trocas a seleção faz numa lista de 5 já em ordem?", "How many swaps does selection make on a 5-item list already sorted?"),
                           [P("0", "0"), P("4", "4"), P("10", "10")], 0,
                           P("Cada menor já está no lugar: zero trocas. Mas as comparações acontecem do mesmo jeito.", "Each smallest is already in place: zero swaps. But the comparisons happen just the same."))),
        num(P("Quantas comparações a seleção faz com 6 itens? (5 + 4 + 3 + 2 + 1)", "How many comparisons does selection make with 6 items? (5 + 4 + 3 + 2 + 1)"), 15,
            [P("Para achar o menor de 6, compara 5 vezes.", "To find the smallest of 6, it compares 5 times."),
             P("Depois 4, depois 3…", "Then 4, then 3…"),
             P("Exemplo resolvido: 5 + 4 + 3 + 2 + 1 = **15** = 6 × 5 ÷ 2.", "Worked example: 5 + 4 + 3 + 2 + 1 = **15** = 6 × 5 ÷ 2.")],
            P("n(n − 1)/2 comparações: O(n²), esteja a lista como estiver.", "n(n − 1)/2 comparisons: O(n²), whatever the list looks like."),
            erros=[erro(6, "6 é o número de itens.", "6 is the number of items."), erro(36, "Isso é 6². Cada par só é comparado uma vez.", "That's 6². Each pair is compared once.")]),
        num(P(f"A inserção recebe [1, 2, 3, 5, 4, 6], quase em ordem. Quantas comparações ela faz? (Cada item compara com o vizinho da esquerda até achar um menor.)", "Insertion gets [1, 2, 3, 5, 4, 6], almost sorted. How many comparisons does it make? (Each item compares with its left neighbour until it finds a smaller one.)"),
            comparacoes_insercao([1, 2, 3, 5, 4, 6]),
            [P("2, 3 e 5 comparam uma vez cada e ficam.", "2, 3 and 5 compare once each and stay."),
             P("O 4 compara com 5 (troca) e com 3 (para).", "4 compares with 5 (swap) and with 3 (stops)."),
             P(f"Exemplo resolvido: 1 + 1 + 1 + 2 + 1 = **{comparacoes_insercao([1, 2, 3, 5, 4, 6])}**. A seleção faria 15.", f"Worked example: 1 + 1 + 1 + 2 + 1 = **{comparacoes_insercao([1, 2, 3, 5, 4, 6])}**. Selection would make 15.")],
            P("Quase em ordem? Inserção quase O(n). É por isso que ela é usada em listas pequenas e quase ordenadas.", "Almost sorted? Insertion is almost O(n). That's why it's used on small, almost sorted lists."),
            erros=[erro(15, "15 é o que a seleção faria. A inserção para cedo.", "15 is what selection would do. Insertion stops early.")]),
    ],
    "diario": P("Seleção: traz o menor para a frente, sempre n(n−1)/2 comparações. Inserção: encaixa cada um; O(n²) no pior caso, quase O(n) se já está quase em ordem.", "Selection: bring the smallest forward, always n(n−1)/2 comparisons. Insertion: slot each one in; O(n²) worst case, almost O(n) if already nearly sorted."),
}

l_estavel = {
    "id": "estabilidade", "mundo": "07", "tipo": "licao", "minutos": 5, "quem": "lia",
    "titulo": P("Estabilidade: empates que guardam a ordem", "Stability: ties that keep their order"),
    "seo": {"slug": "ordenacao-estavel", "titulo": P("Ordenação estável: o que é e por que importa (aula grátis)", "Stable sorting: what it is and why it matters (free lesson)"),
            "descricao": P("Entenda o que é uma ordenação estável, por que ela preserva a ordem dos empates e como isso permite ordenar por dois critérios, com exemplos de planilhas e listas de registros.",
                           "Understand what a stable sort is, why it keeps ties in their original order and how that lets you sort by two criteria, with examples from spreadsheets and record lists.")},
    "cartoes": [
        cartao(P("Os registros têm **sala** e **hora**. Lia já os pôs em ordem de hora. Agora ordena por sala. Dentro da mesma sala, a ordem de hora sobrevive?",
                 "The records have a **room** and a **time**. Lia already sorted them by time. Now she sorts by room. Within the same room, does the time order survive?"), quem="lia",
               titulo=P("Empates", "Ties")),
        cartao(P("Sobrevive se a ordenação for **estável**: quando dois itens empatam no critério, ela os deixa na ordem em que já estavam.",
                 "It survives if the sort is **stable**: when two items tie on the criterion, it leaves them in the order they were already in."),
               titulo=P("Estável", "Stable"),
               termo=(P("Ordenação estável", "Stable sort"), P("Ordenação que mantém a ordem original dos itens empatados.", "A sort that keeps tied items in their original order."))),
        cartao(P("Inserção e merge sort são estáveis. A seleção, do jeito comum, não: a troca de longe pode pular um empate. Linguagens costumam usar uma ordenação estável por padrão (o `sort` do Python e o do JavaScript moderno são).",
                 "Insertion and merge sort are stable. Selection, done the usual way, isn't: a long-distance swap can jump over a tie. Languages usually use a stable sort by default (Python's `sort` and modern JavaScript's are)."), quem="mora",
               titulo=P("Quem é estável", "Who is stable")),
    ],
    "exercicios": [
        esc(P("Registros em ordem de hora: (B, 9h), (A, 10h), (B, 11h), (A, 12h). Ordenando **por sala** de forma estável, como fica?", "Records in time order: (B, 9am), (A, 10am), (B, 11am), (A, 12pm). Sorting **by room** stably, what do you get?"), [
            op("(A, 10h), (A, 12h), (B, 9h), (B, 11h)", "(A, 10am), (A, 12pm), (B, 9am), (B, 11am)", True, "Salas em ordem e, dentro de cada sala, as horas na ordem de antes.", "Rooms in order and, within each room, the times in their previous order."),
            op("(A, 12h), (A, 10h), (B, 11h), (B, 9h)", "(A, 12pm), (A, 10am), (B, 11am), (B, 9am)", False, "Os empates inverteram: isso não é estável.", "The ties got reversed: that's not stable."),
            op("(B, 9h), (B, 11h), (A, 10h), (A, 12h)", "(B, 9am), (B, 11am), (A, 10am), (A, 12pm)", False, "Isso não está em ordem de sala.", "That's not in room order.")],
            [P("Primeiro, as salas em ordem: A antes de B.", "First, rooms in order: A before B."),
             P("Dentro de A, quem vinha antes na lista original?", "Within A, who came first in the original list?"),
             P("Exemplo resolvido: A: 10h depois 12h; B: 9h depois 11h.", "Worked example: A: 10am then 12pm; B: 9am then 11am.")],
            P("Estável = empates na ordem de antes. Assim, ordenar por hora e depois por sala dá “por sala, e por hora dentro”.", "Stable = ties in their previous order. So sorting by time and then by room gives “by room, then by time within”."), quem="lia"),
        esc(P("Lia quer a lista por **sala** e, dentro da sala, por **hora**, usando uma ordenação estável duas vezes. Qual a ordem das passadas?", "Lia wants the list by **room** and, within the room, by **time**, using a stable sort twice. In what order should she run them?"), [
            op("Primeiro por sala, depois por hora", "First by room, then by time", False, "A segunda passada (hora) bagunçaria as salas.", "The second pass (time) would scramble the rooms."),
            op("Primeiro por hora, depois por sala", "First by time, then by room", True, "O critério principal vai por último; a estabilidade preserva o secundário.", "The main criterion goes last; stability preserves the secondary one."),
            op("Tanto faz", "It doesn't matter", False, "Faz diferença: o que fica visível é o da última passada.", "It matters: what shows is the last pass.")],
            [P("A última passada manda na ordem final.", "The last pass rules the final order."),
             P("Qual critério deve mandar?", "Which criterion should rule?"),
             P("Exemplo resolvido: ordena por hora; depois, estável, por sala. Empates de sala mantêm a hora.", "Worked example: sort by time; then, stably, by room. Room ties keep the time order.")],
            P("Critério secundário primeiro, principal por último (com ordenação estável).", "Secondary criterion first, main one last (with a stable sort).")),
        esc(P("A seleção recebe [5a, 5b, 2] (5a e 5b empatam). A primeira troca leva o 2 para a frente trocando com 5a. Resultado?", "Selection gets [5a, 5b, 2] (5a and 5b tie). The first swap brings 2 to the front by swapping it with 5a. Result?"), [
            op("[2, 5a, 5b]: estável", "[2, 5a, 5b]: stable", False, "Veja onde o 5a foi parar depois da troca.", "Look where 5a ended up after the swap."),
            op("[2, 5b, 5a]: não estável", "[2, 5b, 5a]: not stable", True, "O 5a pulou o 5b na troca de longe.", "5a jumped over 5b in the long-distance swap."),
            op("[5a, 5b, 2]", "[5a, 5b, 2]", False, "A troca já aconteceu.", "The swap already happened.")],
            [P("Trocar as posições 0 e 2.", "Swap positions 0 and 2."),
             P("O 5a vai para a posição 2.", "5a goes to position 2."),
             P("Exemplo resolvido: [2, 5b, 5a]. Os empates inverteram: seleção não é estável.", "Worked example: [2, 5b, 5a]. The ties flipped: selection isn't stable.")],
            P("Trocas de longe podem quebrar a estabilidade.", "Long-distance swaps can break stability.")),
    ],
    "diario": P("Estável: empates mantêm a ordem de antes. Para ordenar por dois critérios, secundário primeiro e principal por último.", "Stable: ties keep their previous order. To sort by two criteria, secondary first and main last."),
}

l_merge = {
    "id": "merge-sort", "mundo": "07", "tipo": "licao", "minutos": 7, "quem": "mora",
    "titulo": P("Merge sort: dividir e intercalar", "Merge sort: split and merge"),
    "seo": {"slug": "merge-sort", "titulo": P("Merge sort explicado: dividir, intercalar e O(n log n)", "Merge sort explained: split, merge and O(n log n)"),
            "descricao": P("Entenda o merge sort: dividir a lista ao meio até sobrar um item, intercalar metades ordenadas e por que isso custa O(n log n), praticando o passo de intercalar numa bancada.",
                           "Understand merge sort: split the list in half until one item is left, merge sorted halves and see why that costs O(n log n), practising the merge step on a bench.")},
    "cartoes": [
        cartao(P("Mora tem um truque: **divida** as boias ao meio, ordene cada metade (do mesmo jeito, dividindo de novo) e depois **intercale** as duas metades ordenadas. Uma lista de 1 item já está ordenada.",
                 "Mora has a trick: **split** the buoys in half, sort each half (the same way, splitting again) and then **merge** the two sorted halves. A one-item list is already sorted."), quem="mora",
               titulo=P("Dividir", "Split")),
        cartao(P("Intercalar é fácil: compare as duas **frentes**, pegue a menor, repita. Cada item é pego uma vez: intercalar n itens custa O(n).",
                 "Merging is easy: compare the two **fronts**, take the smaller, repeat. Each item is taken once: merging n items costs O(n)."),
               titulo=P("Intercalar", "Merge"),
               termo=(P("Intercalar (merge)", "Merge"), P("Juntar duas listas ordenadas numa só, pegando sempre a menor das duas frentes.", "Combining two sorted lists into one, always taking the smaller of the two fronts."))),
        cartao(P("Dividir ao meio dá log₂ n níveis; cada nível intercala n itens. Total: **n × log n**. Para um milhão de itens, cerca de 20 milhões de passos, contra 500 bilhões da seleção.",
                 "Halving gives log₂ n levels; each level merges n items. Total: **n × log n**. For a million items, about 20 million steps, versus 500 billion for selection."), quem="octo",
               titulo=P("O(n log n)", "O(n log n)")),
    ],
    "exercicios": [
        banc(P("Intercale as duas metades já ordenadas.", "Merge the two already sorted halves."),
             {"tipo": "intercalar", "a": [2, 5, 8, 9], "b": [1, 3, 4, 10]},
             [P("Compare só as duas frentes.", "Compare only the two fronts."),
              P("1 < 2: pegue o 1. Depois 2 < 3…", "1 < 2: take 1. Then 2 < 3…"),
              P("Exemplo resolvido: 1, 2, 3, 4, 5, 8, 9, 10.", "Worked example: 1, 2, 3, 4, 5, 8, 9, 10.")],
             P("Intercalar é linear: um passo por item.", "Merging is linear: one step per item."),
             previsao=prev(P("Para intercalar 4 + 4 itens, quantas comparações, no máximo?", "To merge 4 + 4 items, how many comparisons at most?"),
                           [P("7", "7"), P("16", "16"), P("64", "64")], 0,
                           P("Cada comparação põe um item no resultado; o último entra sem comparar: 8 − 1 = 7.", "Each comparison places one item in the result; the last one goes in without comparing: 8 − 1 = 7."))),
        num(P("Quantos níveis de divisão o merge sort faz para 16 itens (até sobrar 1 por pedaço)?", "How many levels of splitting does merge sort do for 16 items (until each piece has 1)?"), 4,
            [P("16 → 8 → …", "16 → 8 → …"),
             P("Quantas vezes dá para dividir 16 por 2 até chegar a 1?", "How many times can you halve 16 until you reach 1?"),
             P("Exemplo resolvido: 16 → 8 → 4 → 2 → 1: **4** níveis = log₂ 16.", "Worked example: 16 → 8 → 4 → 2 → 1: **4** levels = log₂ 16.")],
            P("log₂ n níveis × n por nível = n log n.", "log₂ n levels × n per level = n log n."),
            erros=[erro(8, "8 é o tamanho depois da primeira divisão.", "8 is the size after the first split."), erro(16, "16 é o número de itens, não de níveis.", "16 is the number of items, not levels.")]),
        num(P("Aproximadamente quantos passos o merge sort faz com 1.024 itens (n × log₂ n)?", "Roughly how many steps does merge sort take with 1,024 items (n × log₂ n)?"), 10240,
            [P("log₂ 1.024 = 10.", "log₂ 1,024 = 10."),
             P("Multiplique por n.", "Multiply by n."),
             P("Exemplo resolvido: 1.024 × 10 = **10.240**. A seleção faria cerca de 523 mil comparações.", "Worked example: 1,024 × 10 = **10,240**. Selection would make about 523 thousand comparisons.")],
            P("n log n cresce só um pouco mais rápido que n: é o que torna possível ordenar milhões.", "n log n grows only a little faster than n: that's what makes sorting millions possible."),
            erros=[erro(1048576, "Isso é n², o custo da seleção.", "That's n², selection's cost."), erro(1024, "Faltou o fator log₂ n = 10.", "The log₂ n = 10 factor is missing.")]),
    ],
    "diario": P("Merge sort: divide ao meio até 1, intercala pegando a menor frente. log n níveis × n por nível = O(n log n). Estável; usa memória extra.", "Merge sort: halve down to 1, merge by taking the smaller front. log n levels × n per level = O(n log n). Stable; uses extra memory."),
}

l_quick = {
    "id": "quicksort", "mundo": "07", "tipo": "licao", "minutos": 7, "quem": "octo",
    "titulo": P("Quicksort: pivô, partição e o pior caso", "Quicksort: pivot, partition and the worst case"),
    "seo": {"slug": "quicksort", "titulo": P("Quicksort explicado: pivô, partição e pior caso O(n²)", "Quicksort explained: pivot, partition and the O(n²) worst case"),
            "descricao": P("Aprenda o quicksort: escolher um pivô, separar menores e maiores (partição) e ordenar cada lado, por que costuma ser o mais rápido na prática e quando cai para O(n²).",
                           "Learn quicksort: pick a pivot, split smaller and larger ones (partition) and sort each side, why it's usually the fastest in practice and when it drops to O(n²).")},
    "cartoes": [
        cartao(P("O quicksort escolhe uma boia como **pivô** e separa as outras em dois grupos: **menores** à esquerda, **maiores** à direita. O pivô já fica no lugar final. Depois, faz o mesmo em cada grupo.",
                 "Quicksort picks one buoy as the **pivot** and splits the others into two groups: **smaller** on the left, **larger** on the right. The pivot is already in its final place. Then it does the same to each group."), quem="octo",
               titulo=P("Pivô e partição", "Pivot and partition"),
               termo=(P("Partição", "Partition"), P("Separar os itens em menores e maiores que o pivô, deixando o pivô no lugar final.", "Splitting the items into smaller and larger than the pivot, leaving the pivot in its final place."))),
        cartao(P("Se o pivô cai perto do meio, os grupos têm metade do tamanho e o custo é O(n log n), como o merge sort, mas quase sem memória extra: só a pilha da recursão, O(log n) em média e O(n) no pior caso. Na prática, costuma ser o mais rápido.",
                 "If the pivot lands near the middle, the groups are half the size and the cost is O(n log n), like merge sort, but with almost no extra memory: just the recursion stack, O(log n) on average and O(n) in the worst case. In practice, it's usually the fastest."),
               titulo=P("Quando dá certo", "When it works")),
        cartao(P("O perigo: pegar sempre o **primeiro** como pivô numa lista **já ordenada**. Um grupo fica vazio, o outro com n − 1: são n níveis, **O(n²)**. A saída é escolher o pivô ao acaso ou pela mediana de três.",
                 "The danger: always taking the **first** as pivot on an **already sorted** list. One group is empty, the other has n − 1: that's n levels, **O(n²)**. The fix is picking the pivot at random or by median of three."), quem="mora",
               titulo=P("O pior caso", "The worst case")),
    ],
    "exercicios": [
        esc(P("Pivô 6 em [9, 2, 6, 11, 4, 7]. Como fica a partição?", "Pivot 6 in [9, 2, 6, 11, 4, 7]. What does the partition look like?"), [
            op("[2, 4] 6 [9, 11, 7]", "[2, 4] 6 [9, 11, 7]", True, "Menores que 6 à esquerda, maiores à direita (cada lado ainda fora de ordem, tudo bem).", "Smaller than 6 on the left, larger on the right (each side still unsorted, that's fine)."),
            op("[2, 4, 6, 7, 9, 11]", "[2, 4, 6, 7, 9, 11]", False, "Isso já é a lista toda ordenada; a partição só separa.", "That's the whole list sorted; the partition only splits."),
            op("[9, 11, 7] 6 [2, 4]", "[9, 11, 7] 6 [2, 4]", False, "Os lados estão trocados.", "The sides are swapped.")],
            [P("Quem é menor que 6?", "Who is smaller than 6?"),
             P("2 e 4 vão para a esquerda.", "2 and 4 go left."),
             P("Exemplo resolvido: esquerda [2, 4], pivô 6, direita [9, 11, 7].", "Worked example: left [2, 4], pivot 6, right [9, 11, 7].")],
            P("Depois da partição, o pivô nunca mais se move.", "After partitioning, the pivot never moves again.")),
        banc(P("Classifique cada caso: o quicksort com o **primeiro** item como pivô vai bem ou mal?", "Classify each case: does quicksort with the **first** item as pivot do well or badly?"),
             {"tipo": "classificar", "categorias": [{"id": "bem", "texto": P("Vai bem, O(n log n)", "Does well, O(n log n)")}, {"id": "mal", "texto": P("Vai mal, O(n²)", "Does badly, O(n²)")}], "itens": [
                 {"texto": P("Lista embaralhada ao acaso", "Randomly shuffled list"), "certa": "bem", "fb": P("O primeiro é um valor qualquer: em média divide bem.", "The first is an arbitrary value: on average it splits well.")},
                 {"texto": P("Lista já em ordem crescente", "List already in ascending order"), "certa": "mal", "fb": P("O primeiro é o menor: todo mundo vai para um lado só.", "The first is the smallest: everyone goes to one side.")},
                 {"texto": P("Lista em ordem decrescente", "List in descending order"), "certa": "mal", "fb": P("O primeiro é o maior: mesmo problema, do outro lado.", "The first is the largest: same problem, other side.")}]},
             [P("O que o primeiro item é em cada lista?", "What is the first item in each list?"),
              P("Pivô no extremo = partição desequilibrada.", "Pivot at an extreme = unbalanced partition."),
              P("Exemplo resolvido: embaralhada → bem; ordenada e invertida → mal.", "Worked example: shuffled → well; sorted and reversed → badly.")],
             P("Pivô aleatório tira a dependência da ordem de entrada.", "A random pivot removes the dependence on input order.")),
        num(P("Com o pior caso do quicksort (n níveis) para 1.000 itens, cerca de quantas comparações? (n² ÷ 2)", "With quicksort's worst case (n levels) for 1,000 items, about how many comparisons? (n² ÷ 2)"), 500000,
            [P("n² = 1.000.000.", "n² = 1,000,000."),
             P("Divida por 2.", "Divide by 2."),
             P("Exemplo resolvido: **500.000**. No caso bom, seria cerca de 10.000 (n log n).", "Worked example: **500,000**. In the good case, it'd be about 10,000 (n log n).")],
            P("Mesmo algoritmo, entrada diferente: 50 vezes mais trabalho. Por isso o pivô importa.", "Same algorithm, different input: 50 times more work. That's why the pivot matters."),
            erros=[erro(1000000, "Cada par é comparado no máximo uma vez: metade de n².", "Each pair is compared at most once: half of n²."), erro(10000, "Esse é o caso bom.", "That's the good case.")]),
    ],
    "diario": P("Quicksort: pivô, partição (menores | pivô | maiores), recursão em cada lado. Médio O(n log n), quase sem memória extra (só a pilha da recursão); pior O(n²) com pivô ruim.", "Quicksort: pivot, partition (smaller | pivot | larger), recurse on each side. Average O(n log n), with almost no extra memory (just the recursion stack); worst O(n²) with a bad pivot."),
}

d_sort = {
    "id": "desafio-correnteza", "mundo": "07", "tipo": "desafio", "minutos": 7, "quem": "mora",
    "titulo": P("Desafio: a correnteza", "Challenge: the current"),
    "exercicios": [
        banc(P(f"A correnteza deixou 6 boias fora de ordem. Ordene com no máximo **{trocas_selecao([4, 8, 1, 6, 2, 9])}** trocas.", f"The current left 6 buoys out of order. Sort them with at most **{trocas_selecao([4, 8, 1, 6, 2, 9])}** swaps."),
             {"tipo": "barras", "valores": [4, 8, 1, 6, 2, 9], "limite": trocas_selecao([4, 8, 1, 6, 2, 9])},
             [P("Seleção: leve o menor para a posição 0.", "Selection: move the smallest to position 0."),
              P("1 ↔ 4, depois o 2 vai para a posição 1…", "1 ↔ 4, then 2 goes to position 1…"),
              P("Exemplo resolvido: 0↔2 (1,8,4,6,2,9), 1↔4 (1,2,4,6,8,9). Duas trocas.", "Worked example: 0↔2 (1,8,4,6,2,9), 1↔4 (1,2,4,6,8,9). Two swaps.")],
             P("Poucas trocas não significa poucas comparações: a seleção olhou tudo.", "Few swaps doesn't mean few comparisons: selection looked at everything.")),
        banc(P("Associe cada situação ao algoritmo que Mora recomendaria.", "Match each situation to the algorithm Mora would recommend."),
             {"tipo": "classificar", "categorias": [{"id": "ins", "texto": P("Inserção", "Insertion")}, {"id": "merge", "texto": P("Merge sort", "Merge sort")}, {"id": "quick", "texto": P("Quicksort com pivô aleatório", "Quicksort with random pivot")}], "itens": [
                 {"texto": P("20 registros que chegam quase em ordem", "20 records arriving almost in order"), "certa": "ins", "fb": P("Pequena e quase ordenada: inserção é quase O(n).", "Small and nearly sorted: insertion is almost O(n).")},
                 {"texto": P("Milhões de registros; empates precisam manter a ordem", "Millions of records; ties must keep their order"), "certa": "merge", "fb": P("O(n log n) garantido e estável.", "Guaranteed O(n log n) and stable.")},
                 {"texto": P("Milhões de números, pouca memória sobrando, estabilidade não importa", "Millions of numbers, little spare memory, stability doesn't matter"), "certa": "quick", "fb": P("Rápido na média e ordena no lugar: de memória extra, só a pilha da recursão.", "Fast on average and sorts in place: the only extra memory is the recursion stack.")}]},
             [P("Tamanho, ordem prévia, estabilidade e memória.", "Size, existing order, stability and memory."),
              P("Merge precisa de memória extra para n registros; quick usa só a pilha da recursão, mas não é estável.", "Merge needs extra memory for n records; quick only uses the recursion stack, but isn't stable."),
              P("Exemplo resolvido: quase em ordem → inserção; estável e grande → merge; pouca memória → quick.", "Worked example: nearly sorted → insertion; stable and large → merge; little memory → quick.")],
             P("Não existe “o melhor” algoritmo de ordenação: existe o melhor para os dados e as restrições.", "There's no single “best” sort: there's the best one for the data and the constraints.")),
        esc(P("Por que nenhum algoritmo que só **compara** pares consegue ordenar em menos que n log n no pior caso?", "Why can't any algorithm that only **compares** pairs sort in less than n log n in the worst case?"), [
            op("Porque os computadores são lentos", "Because computers are slow", False, "É um limite matemático, não de máquina.", "It's a mathematical limit, not a hardware one."),
            op("Há n! ordens possíveis e cada comparação só divide as possibilidades em duas: são precisas cerca de log₂(n!) ≈ n log n perguntas", "There are n! possible orders and each comparison only splits the possibilities in two: you need about log₂(n!) ≈ n log n questions", True, "Como na busca binária: cada pergunta de sim ou não corta no máximo metade.", "Like binary search: each yes-or-no question cuts at most half."),
            op("Porque o merge sort é o algoritmo mais rápido que já inventaram, e ele faz exatamente n log n comparações em qualquer lista", "Because merge sort is the fastest algorithm ever invented, and it makes exactly n log n comparisons on any list whatsoever", False, "Ele atinge o limite, mas não é o motivo do limite.", "It hits the limit, but isn't the reason for it.")],
            [P("Quantas ordens diferentes n itens podem ter?", "How many different orders can n items have?"),
             P("Cada comparação é uma pergunta de sim ou não.", "Each comparison is a yes-or-no question."),
             P("Exemplo resolvido: 3 itens têm 6 ordens; 2 perguntas separam só 4 casos, então são precisas 3. Em geral, log₂(n!) ≈ n log n.", "Worked example: 3 items have 6 orders; 2 questions separate only 4 cases, so 3 are needed. In general, log₂(n!) ≈ n log n.")],
            P("Para passar desse limite, é preciso não comparar: a ordenação por contagem usa os valores como índices (quando são inteiros pequenos).", "To beat that limit you must not compare: counting sort uses the values as indices (when they're small integers)."), quem="mora"),
    ],
}

# ===================================================================================================
# MUNDO 08 · RECURSÃO (Concha espiral)
# ===================================================================================================
COD_FAT = linhas((0, "função fat(n):", "function fat(n):"), (1, "se n ≤ 1: devolva 1", "if n ≤ 1: return 1"), (1, "senão: devolva n × fat(n − 1)", "else: return n × fat(n − 1)"), (0, "(quadro sai da pilha)", "(frame leaves the stack)"))
R_FAT = rastro_fatorial(4)


def _parada_devolve(rastro, valor):
    for k, p in enumerate(rastro):
        if p["vars"]["devolve"] == valor:
            return k
    raise ValueError(valor)


l_base = {
    "id": "caso-base", "mundo": "08", "tipo": "licao", "minutos": 6, "quem": "octo",
    "titulo": P("Caso base: onde a recursão para", "Base case: where recursion stops"),
    "seo": {"slug": "recursao-caso-base", "titulo": P("Recursão e caso base: aula grátis com exemplos", "Recursion and base case: free lesson with examples"),
            "descricao": P("Entenda a recursão: uma função que resolve um problema chamando a si mesma num problema menor, por que todo algoritmo recursivo precisa de um caso base e como evitar a recursão infinita.",
                           "Understand recursion: a function that solves a problem by calling itself on a smaller problem, why every recursive algorithm needs a base case and how to avoid infinite recursion.")},
    "cartoes": [
        cartao(P("Dentro da Concha espiral há uma câmara; dentro dela, uma câmara menor, igual; dentro dessa, outra… Para abrir a de fora, é preciso abrir a de dentro. Isso é **recursão**: resolver um problema usando o mesmo problema, menor.",
                 "Inside the Spiral shell there's a chamber; inside it, a smaller, identical chamber; inside that, another… To open the outer one, you have to open the inner one. That's **recursion**: solving a problem using the same problem, smaller."), quem="octo",
               titulo=P("Câmaras dentro de câmaras", "Chambers inside chambers"),
               termo=(P("Recursão", "Recursion"), P("Quando uma função resolve um problema chamando a si mesma num caso menor.", "When a function solves a problem by calling itself on a smaller case."))),
        cartao(P("Toda recursão tem duas partes: o **caso base**, tão pequeno que se resolve direto (a câmara mais de dentro abre sozinha), e o **passo recursivo**, que reduz o problema e chama de novo.",
                 "Every recursion has two parts: the **base case**, so small it's solved directly (the innermost chamber opens by itself), and the **recursive step**, which shrinks the problem and calls again."),
               titulo=P("Duas partes", "Two parts"), codigo=COD_FAT[:3],
               termo=(P("Caso base", "Base case"), P("A situação em que a função responde sem chamar a si mesma; é onde a recursão para.", "The situation where the function answers without calling itself; it's where recursion stops."))),
        cartao(P("Sem caso base, ou com um passo que não aproxima dele, as chamadas nunca param: o programa estoura a pilha (*stack overflow*). É o laço infinito da recursão.",
                 "Without a base case, or with a step that doesn't get closer to it, the calls never stop: the program blows the stack (*stack overflow*). It's recursion's infinite loop."), quem="mora",
               titulo=P("Sem fundo", "Bottomless")),
    ],
    "exercicios": [
        num(P("Quanto vale fat(4)? (fat(n) = n × fat(n − 1), e fat(1) = 1)", "What is fat(4)? (fat(n) = n × fat(n − 1), and fat(1) = 1)"), 24,
            [P("Desça até o caso base: fat(4) → fat(3) → fat(2) → fat(1).", "Go down to the base case: fat(4) → fat(3) → fat(2) → fat(1)."),
             P("fat(2) = 2 × 1 = 2; fat(3) = 3 × 2.", "fat(2) = 2 × 1 = 2; fat(3) = 3 × 2."),
             P("Exemplo resolvido: 1 → 2 → 6 → **24**.", "Worked example: 1 → 2 → 6 → **24**.")],
            P("A recursão desce até o caso base e monta a resposta na volta.", "Recursion goes down to the base case and builds the answer on the way back up."),
            erros=[erro(10, "Somou (4 + 3 + 2 + 1). O fatorial multiplica.", "You added (4 + 3 + 2 + 1). Factorial multiplies."), erro(12, "Faltou multiplicar pelo 2: 4 × 3 × 2 × 1.", "You missed the 2: 4 × 3 × 2 × 1.")],
            codigo=COD_FAT[:3]),
        esc(P("Lia escreveu `conta(n): mostre n; conta(n − 1)`. O que acontece com conta(3)?", "Lia wrote `count(n): show n; count(n − 1)`. What happens with count(3)?"), [
            op("Mostra 3, 2, 1 e para, porque depois do 1 não há mais nada", "Shows 3, 2, 1 and stops, because there's nothing left after 1", False, "Nada manda parar no 1.", "Nothing says stop at 1."),
            op("Mostra 3, 2, 1, 0, −1, … até estourar a pilha", "Shows 3, 2, 1, 0, −1, … until the stack overflows", True, "Não há caso base: as chamadas nunca acabam.", "There's no base case: the calls never end."),
            op("Não mostra nada", "Shows nothing", False, "A primeira linha mostra n.", "The first line shows n.")],
            [P("Procure a linha que responde sem chamar de novo.", "Look for the line that answers without calling again."),
             P("Existe?", "Does it exist?"),
             P("Exemplo resolvido: falta `se n = 0: pare`. Sem isso, a recursão é infinita.", "Worked example: `if n = 0: stop` is missing. Without it, the recursion is infinite.")],
            P("Primeiro escreva o caso base; depois o passo que se aproxima dele.", "Write the base case first; then the step that moves towards it."), quem="lia"),
        esc(P("Qual destes passos recursivos se aproxima do caso base `n = 0`, para n inteiro positivo?", "Which of these recursive steps moves towards the base case `n = 0`, for positive integer n?"), [
            op("f(n) chama f(n + 1)", "f(n) calls f(n + 1)", False, "Vai para longe do zero.", "It moves away from zero."),
            op("f(n) chama f(n div 2)", "f(n) calls f(n div 2)", True, "Metade, metade… chega a 0 em uns log₂ n passos.", "Half, half… reaches 0 in about log₂ n steps."),
            op("f(n) chama f(n)", "f(n) calls f(n)", False, "O problema não diminui: infinito.", "The problem doesn't shrink: infinite.")],
            [P("O argumento precisa ficar menor a cada chamada.", "The argument must get smaller with each call."),
             P("Qual deles diminui?", "Which one shrinks?"),
             P("Exemplo resolvido: 10 → 5 → 2 → 1 → 0. Chegou.", "Worked example: 10 → 5 → 2 → 1 → 0. Got there.")],
            P("Recursão termina se cada chamada é menor e há um caso base no fundo.", "Recursion terminates if each call is smaller and there's a base case at the bottom.")),
    ],
    "diario": P("Recursão: caso base (responde direto) + passo recursivo (problema menor). Sem caso base ou sem diminuir: estouro da pilha.", "Recursion: base case (answers directly) + recursive step (smaller problem). No base case or no shrinking: stack overflow."),
}

l_pilha_chamadas = {
    "id": "pilha-de-chamadas", "mundo": "08", "tipo": "licao", "minutos": 7, "quem": "mora",
    "titulo": P("A pilha de chamadas, quadro a quadro", "The call stack, frame by frame"),
    "seo": {"slug": "pilha-de-chamadas-recursao", "titulo": P("Pilha de chamadas: como a recursão funciona por dentro", "The call stack: how recursion works inside"),
            "descricao": P("Veja como o computador executa uma função recursiva com a pilha de chamadas: cada chamada empilha um quadro, o caso base devolve e os quadros saem na ordem inversa, num rastreador passo a passo.",
                           "See how the computer runs a recursive function with the call stack: each call pushes a frame, the base case returns and frames leave in reverse order, in a step-by-step tracer.")},
    "cartoes": [
        cartao(P("Lembra da pilha do Mundo 05? O computador usa uma para as funções. Cada chamada empilha um **quadro** com suas variáveis. Quando a função termina, o quadro sai e a de baixo continua de onde parou.",
                 "Remember the stack from World 05? The computer uses one for functions. Each call pushes a **frame** with its variables. When the function finishes, the frame leaves and the one below carries on from where it stopped."), quem="mora",
               titulo=P("Quadros", "Frames"),
               termo=(P("Pilha de chamadas", "Call stack"), P("Pilha em que cada chamada de função guarda um quadro com suas variáveis; o topo é a função que está rodando.", "A stack where each function call keeps a frame with its variables; the top is the function currently running."))),
        cartao(P("Na recursão, fat(4) empilha fat(3), que empilha fat(2)… Os quadros esperam empilhados até o caso base responder. Aí saem um por um, cada um terminando sua conta.",
                 "In recursion, fat(4) pushes fat(3), which pushes fat(2)… The frames wait stacked until the base case answers. Then they leave one by one, each finishing its calculation."),
               titulo=P("Descer e voltar", "Down and back up")),
    ],
    "exercicios": [
        banc(P("Rastreie fat(4) olhando a pilha de chamadas. Octo vai pedir para você prever dois valores devolvidos.", "Trace fat(4) by watching the call stack. Octo will ask you to predict two returned values."),
             {"tipo": "rastrear", "codigo": COD_FAT, "variaveis": ["pilha", "devolve"], "passos": R_FAT,
              "paradas": [{"passo": _parada_devolve(R_FAT, 2), "var": "devolve", "valor": 2, "fb": P("fat(1) devolveu 1; fat(2) faz 2 × 1.", "fat(1) returned 1; fat(2) does 2 × 1.")},
                          {"passo": _parada_devolve(R_FAT, 24), "var": "devolve", "valor": 24, "fb": P("fat(3) devolveu 6; fat(4) faz 4 × 6.", "fat(3) returned 6; fat(4) does 4 × 6.")}]},
             [P("Cada chamada põe um quadro no topo.", "Each call puts a frame on top."),
              P("O caso base é fat(1). A partir dele, os valores voltam multiplicando.", "The base case is fat(1). From there, the values come back multiplying."),
              P("Exemplo resolvido: pilha até [fat(4), fat(3), fat(2), fat(1)]; devolve 1, 2, 6, 24.", "Worked example: stack up to [fat(4), fat(3), fat(2), fat(1)]; returns 1, 2, 6, 24.")],
             P("A pilha de chamadas é a memória da recursão: cada quadro lembra onde parou.", "The call stack is recursion's memory: each frame remembers where it stopped.")),
        num(P("Quando fat(4) está no caso base, quantos quadros há na pilha?", "When fat(4) reaches the base case, how many frames are on the stack?"), 4,
            [P("fat(4) chama fat(3), que chama…", "fat(4) calls fat(3), which calls…"),
             P("Conte de fat(4) até fat(1).", "Count from fat(4) to fat(1)."),
             P("Exemplo resolvido: fat(4), fat(3), fat(2), fat(1): **4** quadros.", "Worked example: fat(4), fat(3), fat(2), fat(1): **4** frames.")],
            P("Profundidade da recursão = memória usada. fat(n) usa n quadros: O(n) de memória.", "Recursion depth = memory used. fat(n) uses n frames: O(n) memory."),
            erros=[erro(1, "Os de cima ainda estão esperando: não saíram.", "The ones above are still waiting: they haven't left."), erro(3, "Conte também o fat(1), que está rodando.", "Count fat(1) too, which is running.")]),
        esc(P("Em que ordem os quadros de fat(4) **saem** da pilha?", "In what order do fat(4)'s frames **leave** the stack?"), [
            op("fat(4), fat(3), fat(2), fat(1)", "fat(4), fat(3), fat(2), fat(1)", False, "fat(4) é o último a terminar: precisa da resposta de todos.", "fat(4) is the last to finish: it needs everyone's answer."),
            op("fat(1), fat(2), fat(3), fat(4)", "fat(1), fat(2), fat(3), fat(4)", True, "Último a entrar, primeiro a sair.", "Last in, first out."),
            op("Todos ao mesmo tempo", "All at the same time", False, "Cada um espera o de cima devolver.", "Each waits for the one above to return.")],
            [P("É uma pilha.", "It's a stack."),
             P("Quem entrou por último?", "Who went in last?"),
             P("Exemplo resolvido: fat(1) entrou por último e sai primeiro; fat(4) sai por último.", "Worked example: fat(1) went in last and leaves first; fat(4) leaves last.")],
            P("Chamadas descem em ordem; respostas sobem na ordem inversa.", "Calls go down in order; answers come back up in reverse order.")),
    ],
    "diario": P("Cada chamada empilha um quadro; o caso base devolve; os quadros saem na ordem inversa. Profundidade n = O(n) de memória.", "Each call pushes a frame; the base case returns; frames leave in reverse order. Depth n = O(n) memory."),
}

l_dividir = {
    "id": "dividir-e-conquistar", "mundo": "08", "tipo": "licao", "minutos": 6, "quem": "lia",
    "titulo": P("Dividir e conquistar", "Divide and conquer"),
    "seo": {"slug": "dividir-e-conquistar", "titulo": P("Dividir e conquistar: a estratégia por trás do merge sort e da busca binária", "Divide and conquer: the strategy behind merge sort and binary search"),
            "descricao": P("Aprenda a estratégia dividir e conquistar: quebrar o problema em pedaços menores do mesmo tipo, resolver cada um por recursão e combinar, com exemplos de busca binária, merge sort e máximo.",
                           "Learn the divide-and-conquer strategy: break the problem into smaller pieces of the same kind, solve each recursively and combine, with binary search, merge sort and maximum examples.")},
    "cartoes": [
        cartao(P("Lia notou um padrão: a busca binária e o merge sort fazem a mesma dança. **Dividir** o problema em partes menores do mesmo tipo, **conquistar** cada parte com recursão e **combinar** as respostas.",
                 "Lia noticed a pattern: binary search and merge sort do the same dance. **Divide** the problem into smaller parts of the same kind, **conquer** each part with recursion and **combine** the answers."), quem="lia",
               titulo=P("Três verbos", "Three verbs"),
               termo=(P("Dividir e conquistar", "Divide and conquer"), P("Estratégia que divide o problema em partes menores do mesmo tipo, resolve cada uma por recursão e junta as respostas.", "A strategy that splits the problem into smaller parts of the same kind, solves each recursively and combines the answers."))),
        cartao(P("O maior de uma lista, por exemplo: o maior da metade esquerda, o maior da direita, e o maior dos dois. Caso base: lista de 1 item, que é o próprio maior.",
                 "The largest in a list, for example: the largest of the left half, the largest of the right half, and the larger of those two. Base case: a one-item list, which is its own largest."),
               titulo=P("Exemplo: o maior", "Example: the largest"),
               codigo=linhas((0, "maior(lista):", "largest(list):"), (1, "se tem 1 item: devolva ele", "if it has 1 item: return it"), (1, "a ← maior(metade esquerda)", "a ← largest(left half)"), (1, "b ← maior(metade direita)", "b ← largest(right half)"), (1, "devolva o maior entre a e b", "return the larger of a and b"))),
        cartao(P("O custo depende de quantas partes, de que tamanho e de quanto custa combinar. Metade + combinar O(1) = O(log n) (busca binária). Duas metades + combinar O(n) = O(n log n) (merge sort).",
                 "The cost depends on how many parts, of what size, and how much combining costs. One half + O(1) combine = O(log n) (binary search). Two halves + O(n) combine = O(n log n) (merge sort)."), quem="mora",
               titulo=P("Quanto custa", "What it costs")),
    ],
    "exercicios": [
        banc(P("A árvore mostra as chamadas de maior([3, 8, 5, 1]). Toque as chamadas na ordem em que **terminam**.", "The tree shows the calls of largest([3, 8, 5, 1]). Tap the calls in the order they **finish**."),
             {"tipo": "percurso", "altura": 56, "nos": [{"id": "R", "x": 50, "y": 14}, {"id": "E", "x": 27, "y": 46}, {"id": "D", "x": 73, "y": 46}, {"id": "3", "x": 14, "y": 82}, {"id": "8", "x": 38, "y": 82}, {"id": "5", "x": 62, "y": 82}, {"id": "1", "x": 86, "y": 82}],
              "arestas": [["R", "E"], ["R", "D"], ["E", "3"], ["E", "8"], ["D", "5"], ["D", "1"]], "dirigido": True,
              "ordem": ["3", "8", "E", "5", "1", "D", "R"],
              "fb": {"R": P("A chamada de cima só termina depois das duas metades.", "The top call only finishes after both halves."), "E": P("E (esquerda) precisa que 3 e 8 terminem antes.", "E (left) needs 3 and 8 to finish first."), "D": P("D (direita) só termina depois de 5 e 1, e a esquerda vem antes.", "D (right) only finishes after 5 and 1, and the left comes first.")}},
             [P("Os casos base (folhas) terminam primeiro.", "The base cases (leaves) finish first."),
              P("A esquerda é resolvida inteira antes da direita.", "The left is solved entirely before the right."),
              P("Exemplo resolvido: 3, 8, E (devolve 8), 5, 1, D (devolve 5), R (devolve 8).", "Worked example: 3, 8, E (returns 8), 5, 1, D (returns 5), R (returns 8).")],
             P("Toda chamada só termina depois das chamadas que fez: a resposta sobe pela árvore.", "Every call only finishes after the calls it made: the answer climbs up the tree.")),
        num(P("Quantas chamadas maior() são feitas, ao todo, para uma lista de 8 itens? (8 casos base + as que dividem)", "How many largest() calls are made in total for an 8-item list? (8 base cases + the splitting ones)"), 15,
            [P("Cada divisão gera 2 chamadas.", "Each split makes 2 calls."),
             P("Níveis: 1 + 2 + 4 + 8.", "Levels: 1 + 2 + 4 + 8."),
             P("Exemplo resolvido: 1 + 2 + 4 + 8 = **15** = 2 × 8 − 1.", "Worked example: 1 + 2 + 4 + 8 = **15** = 2 × 8 − 1.")],
            P("Aqui dividir não ajudou no total: O(n), igual ao laço simples. Dividir e conquistar compensa quando combinar é barato e as partes encolhem rápido.", "Here dividing didn't help overall: O(n), same as a plain loop. Divide and conquer pays off when combining is cheap and the parts shrink fast."),
            erros=[erro(8, "Faltaram as chamadas que dividem.", "You're missing the splitting calls."), erro(16, "Conte de novo: 1 + 2 + 4 + 8.", "Count again: 1 + 2 + 4 + 8.")]),
        esc(P("Qual destes **não** é dividir e conquistar?", "Which of these is **not** divide and conquer?"), [
            op("Busca binária", "Binary search", False, "Divide ao meio e conquista uma metade.", "Halves and conquers one half."),
            op("Merge sort", "Merge sort", False, "Divide, ordena as metades, combina.", "Splits, sorts the halves, combines."),
            op("Busca linear", "Linear search", True, "Olha um por um, sem dividir em subproblemas.", "Checks one by one, without splitting into subproblems.")],
            [P("Procure quem quebra o problema em problemas menores do mesmo tipo.", "Look for which one breaks the problem into smaller problems of the same kind."),
             P("A busca linear faz isso?", "Does linear search do that?"),
             P("Exemplo resolvido: linear anda gaveta a gaveta; não divide.", "Worked example: linear goes drawer by drawer; it doesn't split.")],
            P("Dividir e conquistar = subproblemas menores do mesmo tipo + combinar.", "Divide and conquer = smaller subproblems of the same kind + combine.")),
    ],
    "diario": P("Dividir, conquistar (recursão), combinar. Uma metade + O(1): O(log n). Duas metades + O(n): O(n log n).", "Divide, conquer (recursion), combine. One half + O(1): O(log n). Two halves + O(n): O(n log n)."),
}

l_memo = {
    "id": "recursao-ou-laco", "mundo": "08", "tipo": "licao", "minutos": 7, "quem": "octo",
    "titulo": P("Recursão ou laço? E a memoização", "Recursion or loop? And memoization"),
    "seo": {"slug": "memoizacao-recursao", "titulo": P("Recursão x laço e memoização: Fibonacci explicado (aula grátis)", "Recursion vs loop and memoization: Fibonacci explained (free lesson)"),
            "descricao": P("Compare recursão e laço, veja por que o Fibonacci recursivo ingênuo faz trabalho exponencial e como a memoização guarda resultados para cair para O(n).",
                           "Compare recursion and loops, see why naive recursive Fibonacci does exponential work and how memoization stores results to bring it down to O(n).")},
    "cartoes": [
        cartao(P("Todo laço pode virar recursão e vice-versa. A recursão brilha quando o problema já é aninhado (câmaras, árvores, dividir e conquistar). O laço é mais simples e não gasta pilha.",
                 "Every loop can become recursion and vice versa. Recursion shines when the problem is already nested (chambers, trees, divide and conquer). A loop is simpler and doesn't use up the stack."), quem="octo",
               titulo=P("Dois caminhos", "Two paths")),
        cartao(P("Cuidado com chamadas repetidas. fib(n) = fib(n − 1) + fib(n − 2) calcula fib(3) várias vezes, fib(2) ainda mais… O número de chamadas quase dobra a cada n: **exponencial**.",
                 "Watch out for repeated calls. fib(n) = fib(n − 1) + fib(n − 2) computes fib(3) several times, fib(2) even more… The number of calls nearly doubles with each n: **exponential**."),
               titulo=P("O Fibonacci ingênuo", "Naive Fibonacci")),
        cartao(P("**Memoização**: guarde num mapa cada resposta calculada. Antes de calcular, consulte. Cada fib(k) passa a ser calculado uma vez só: de exponencial para **O(n)**. É a porta de entrada da programação dinâmica (Mundo 11).",
                 "**Memoization**: store each computed answer in a map. Before computing, check it. Each fib(k) is now computed only once: from exponential to **O(n)**. It's the doorway to dynamic programming (World 11)."), quem="mora",
               titulo=P("Memoização", "Memoization"),
               termo=(P("Memoização", "Memoization"), P("Guardar o resultado de cada chamada para não recalcular quando ela se repetir.", "Storing each call's result so it isn't recomputed when it comes up again."))),
    ],
    "exercicios": [
        num(P("Sem memoização, quantas vezes fib(1) é calculado dentro de fib(5)? (fib(0) e fib(1) são casos base)", "Without memoization, how many times is fib(1) computed inside fib(5)? (fib(0) and fib(1) are base cases)"), 5,
            [P("fib(5) → fib(4) + fib(3); fib(4) → fib(3) + fib(2)…", "fib(5) → fib(4) + fib(3); fib(4) → fib(3) + fib(2)…"),
             P("fib(2) chama fib(1) uma vez; fib(3) chama fib(2) e fib(1).", "fib(2) calls fib(1) once; fib(3) calls fib(2) and fib(1)."),
             P("Exemplo resolvido: fib(1) em fib(2) = 1, fib(3) = 2, fib(4) = 3, fib(5) = **5**.", "Worked example: fib(1) in fib(2) = 1, fib(3) = 2, fib(4) = 3, fib(5) = **5**.")],
            P("As repetições crescem como os próprios números de Fibonacci: exponencialmente.", "The repeats grow like the Fibonacci numbers themselves: exponentially."),
            erros=[erro(1, "Esse seria o número com memoização.", "That would be the count with memoization."), erro(3, "Esse é o número dentro de fib(4).", "That's the count inside fib(4).")]),
        esc(P("Com memoização, quantas vezes cada fib(k) é **calculado** (não só consultado) para achar fib(30)?", "With memoization, how many times is each fib(k) **computed** (not just looked up) to get fib(30)?"), [
            op("Uma vez", "Once", True, "Depois da primeira, é consulta no mapa.", "After the first time, it's a map lookup."),
            op("Duas vezes", "Twice", False, "A segunda vez já encontra a resposta guardada.", "The second time already finds the stored answer."),
            op("Depende de k", "It depends on k", False, "Todos são calculados uma vez só.", "They're all computed just once.")],
            [P("O que a memoização faz antes de calcular?", "What does memoization do before computing?"),
             P("Se já está no mapa…", "If it's already in the map…"),
             P("Exemplo resolvido: fib(0) … fib(30), cada um uma vez: 31 cálculos. O(n).", "Worked example: fib(0) … fib(30), each once: 31 computations. O(n).")],
            P("Subproblemas que se repetem + guardar resposta = trabalho linear.", "Repeating subproblems + storing answers = linear work.")),
        esc(P("Lia quer somar 1 + 2 + … + 1.000.000. Recursão `soma(n) = n + soma(n − 1)` ou laço?", "Lia wants to add 1 + 2 + … + 1,000,000. Recursion `sum(n) = n + sum(n − 1)` or a loop?"), [
            op("Recursão: é mais elegante e gasta a mesma memória que o laço", "Recursion: it's more elegant and uses the same memory as the loop", False, "Um milhão de quadros na pilha: estouro na maioria das linguagens.", "A million frames on the stack: overflow in most languages."),
            op("Laço: mesma conta, sem um milhão de quadros na pilha", "Loop: same calculation, without a million frames on the stack", True, "O problema não é aninhado; o laço basta.", "The problem isn't nested; a loop is enough."),
            op("Tanto faz", "It doesn't matter", False, "A profundidade da pilha importa.", "Stack depth matters.")],
            [P("Quantos quadros a recursão empilharia?", "How many frames would the recursion stack up?"),
             P("Pilhas costumam aguentar milhares, não milhões.", "Stacks usually hold thousands, not millions."),
             P("Exemplo resolvido: total ← 0; para i de 1 a 1.000.000: total ← total + i. Sem pilha.", "Worked example: total ← 0; for i from 1 to 1,000,000: total ← total + i. No stack.")],
            P("Recursão profunda e linear? Prefira o laço.", "Deep, linear recursion? Prefer the loop."), quem="lia"),
    ],
    "diario": P("Recursão para problemas aninhados; laço para repetição simples. Chamadas repetidas? Memoize: cada subproblema uma vez.", "Recursion for nested problems; loops for simple repetition. Repeated calls? Memoize: each subproblem once."),
}

d_recursion = {
    "id": "desafio-concha-espiral", "mundo": "08", "tipo": "desafio", "minutos": 7, "quem": "mora",
    "titulo": P("Desafio: a concha espiral", "Challenge: the spiral shell"),
    "exercicios": [
        num(P("A câmara(n) abre se abrir duas câmaras(n − 1); câmara(0) abre sozinha. Quantas câmaras(0) são abertas para abrir câmara(4)?", "chamber(n) opens if two chamber(n − 1) open; chamber(0) opens by itself. How many chamber(0) get opened to open chamber(4)?"), 16,
            [P("câmara(1) abre 2 câmaras(0).", "chamber(1) opens 2 chamber(0)."),
             P("câmara(2) abre 2 câmaras(1), cada uma com 2.", "chamber(2) opens 2 chamber(1), each with 2."),
             P("Exemplo resolvido: 2 × 2 × 2 × 2 = **16** = 2⁴.", "Worked example: 2 × 2 × 2 × 2 = **16** = 2⁴.")],
            P("Duas chamadas por nível, n níveis: 2ⁿ. Recursão com várias chamadas cresce rápido.", "Two calls per level, n levels: 2ⁿ. Recursion with several calls grows fast."),
            erros=[erro(8, "Isso é câmara(3).", "That's chamber(3)."), erro(4, "Isso é a profundidade, não o número de casos base.", "That's the depth, not the number of base cases.")]),
        banc(P("Toque as chamadas de maior() na ordem em que **começam** (cada chamada começa antes das que ela faz).", "Tap the largest() calls in the order they **start** (each call starts before the ones it makes)."),
             {"tipo": "percurso", "altura": 56, "nos": [{"id": "R", "x": 50, "y": 14}, {"id": "E", "x": 27, "y": 46}, {"id": "D", "x": 73, "y": 46}, {"id": "a", "x": 14, "y": 82}, {"id": "b", "x": 38, "y": 82}, {"id": "c", "x": 62, "y": 82}, {"id": "d", "x": 86, "y": 82}],
              "arestas": [["R", "E"], ["R", "D"], ["E", "a"], ["E", "b"], ["D", "c"], ["D", "d"]], "dirigido": True,
              "ordem": ["R", "E", "a", "b", "D", "c", "d"],
              "fb": {"D": P("A metade direita só começa depois que a esquerda terminou inteira.", "The right half only starts after the left one has finished entirely."), "a": P("a é chamada por E, que ainda não começou.", "a is called by E, which hasn't started yet.")}},
             [P("A primeira chamada é a de cima.", "The first call is the top one."),
              P("Ela chama a esquerda, que vai até o fundo antes da direita.", "It calls the left, which goes all the way down before the right."),
              P("Exemplo resolvido: R, E, a, b, D, c, d.", "Worked example: R, E, a, b, D, c, d.")],
             P("Essa ordem (eu, depois esquerda, depois direita) volta no Mundo 09: é a pré-ordem de uma árvore.", "This order (me, then left, then right) comes back in World 09: it's a tree's pre-order.")),
        esc(P("Mora precisa calcular caminhos(n), que chama caminhos(n − 1) e caminhos(n − 2), para n = 60. O que fazer?", "Mora needs to compute paths(n), which calls paths(n − 1) and paths(n − 2), for n = 60. What should she do?"), [
            op("Rodar a recursão direto", "Run the recursion as is", False, "Exponencial: mais de um trilhão de chamadas.", "Exponential: over a trillion calls."),
            op("Memoizar (ou fazer um laço de baixo para cima)", "Memoize (or write a bottom-up loop)", True, "Cada caminhos(k) uma vez: 61 cálculos.", "Each paths(k) once: 61 computations."),
            op("Usar um computador mais rápido, que termina em segundos", "Use a faster computer, which will finish it in seconds", False, "Exponencial vence qualquer máquina.", "Exponential beats any machine.")],
            [P("Quantas vezes caminhos(30) seria recalculado?", "How many times would paths(30) be recomputed?"),
             P("Subproblemas repetidos…", "Repeated subproblems…"),
             P("Exemplo resolvido: guarde cada resposta num mapa; caminhos(60) vira 61 cálculos.", "Worked example: store each answer in a map; paths(60) becomes 61 computations.")],
            P("Algoritmo melhor vence máquina melhor.", "A better algorithm beats a better machine."), quem="mora"),
    ],
}

CORES = {"05": "#E8806A", "06": "#6FC3D8", "07": "#5FD1B0", "08": "#E9B65C"}
TEMAS = {
    "05": (P("Pilhas e filas", "Stacks and queues"), P("Nas Torres de coral, os pedidos de passagem se empilham em tubos e os peixes esperam em fila nas comportas. Quem sai primeiro? Depende da estrutura.",
                                                        "In the Coral towers, passage requests stack up in tubes and fish wait in line at the floodgates. Who leaves first? It depends on the structure.")),
    "06": (P("Consulta", "Lookup"), P("Na Caverna dos ecos, um nome gritado volta com a resposta na hora. O segredo é a função hash: transformar a chave no endereço certo, sem procurar.",
                                       "In the Echo cave, a shouted name comes back with the answer at once. The secret is the hash function: turning the key into the right address, without searching.")),
    "07": (P("Ordenação", "Sorting"), P("A Correnteza embaralhou as boias de profundidade. Há muitos jeitos de pôr em ordem, e a diferença entre eles é a diferença entre minutos e anos.",
                                         "The Current scrambled the depth buoys. There are many ways to put them in order, and the difference between them is the difference between minutes and years.")),
    "08": (P("Recursão", "Recursion"), P("Dentro da Concha espiral, cada câmara guarda uma câmara menor igual a ela. Para abrir a de fora, abra a de dentro, até chegar à que abre sozinha.",
                                          "Inside the Spiral shell, each chamber holds a smaller chamber just like it. To open the outer one, open the inner one, down to the one that opens by itself.")),
}
LICOES = {"05": [l_pilha, l_fila, l_deque, l_parenteses], "06": [l_hash, l_colisoes, l_mapas, l_carga],
          "07": [l_selecao, l_estavel, l_merge, l_quick], "08": [l_base, l_pilha_chamadas, l_dividir, l_memo]}
DESAFIOS = {"05": d_stacks, "06": d_lookup, "07": d_sort, "08": d_recursion}
