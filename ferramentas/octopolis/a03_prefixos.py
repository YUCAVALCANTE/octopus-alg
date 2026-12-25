from .base import *

M = missao(
    "a03", "03", "escadaria", 45,
    ("Soma de prefixos", "Prefix sums"),
    ("Gastar uma passada de preparo para responder milhares de perguntas de soma com uma subtração cada.", "Spend one pass of preparation to answer thousands of sum questions with one subtraction each."),
    [("A usina das fontes termais mede a energia gerada a cada minuto. O painel mostra a soma de qualquer período que a pessoa escolher: das 7h às 9h, só a madrugada, o mês inteiro. São 5 mil consultas por hora sobre 40 mil medições.", "The hot-spring power plant measures the energy produced every minute. The dashboard shows the sum of any period a person picks: 7 to 9 in the morning, just the small hours, the whole month. That is 5 thousand queries an hour over 40 thousand readings."),
     ("Somar de novo a cada consulta relê as mesmas medições o dia inteiro. E se a soma já estivesse pronta, esperando só uma conta de menos?", "Adding everything up again for each query rereads the same readings all day long. What if the sum were already there, waiting for a single subtraction?")],
    [sub("A escada das somas", "The staircase of sums"),
     tx("Monte uma lista `p` em que `p[i]` é a soma dos `i` **primeiros** itens. Então `p[0] = 0`, porque a soma de nenhum item é zero, e `p` tem uma casa a mais que `v`.", "Build a list `p` where `p[i]` is the sum of the **first** `i` items. So `p[0] = 0`, because the sum of no items is zero, and `p` has one more slot than `v`."),
     tab(["i", "0", "1", "2", "3", "4", "5"], [["v[i]", "3", "1", "4", "1", "5", "–"], ["p[i]", "0", "3", "4", "8", "9", "14"]], ("Cada degrau soma mais um item", "Each step adds one more item")),
     tx("A soma de `v[1]` até `v[3]` é tudo o que está antes da casa 4 menos tudo o que está antes da casa 1: `p[4] - p[1] = 9 - 3 = 6`. Confira: 1 + 4 + 1 = 6. Em geral, a soma de `a` até `b`, com as duas pontas, é `p[b + 1] - p[a]`.", "The sum from `v[1]` to `v[3]` is everything before slot 4 minus everything before slot 1: `p[4] - p[1] = 9 - 3 = 6`. Check: 1 + 4 + 1 = 6. In general, the sum from `a` to `b`, both included, is `p[b + 1] - p[a]`."),
     sub("Quando o preparo se paga", "When the preparation pays off"),
     tx("Somar do zero custa o tamanho do trecho. O preparo custa `n`, uma vez só. Com trechos de `n/2` em média, a partir da terceira consulta o preparo já saiu mais barato.", "Adding from scratch costs the length of the stretch. The preparation costs `n`, once. With stretches of `n/2` on average, from the third query on the preparation is already cheaper."),
     exemplo("""
função media_ate(v):
  # a mesma ideia, guardando só o último degrau || the same idea, keeping only the last step
  saida ← []; total ← 0
  para i de 0 até tamanho(v) - 1:
    total ← total + v[i]
    acrescente(saida, total / (i + 1))
  devolva saida
""", "media_ate([4, 8, 6, 2])", "A soma que cresce junto com o laço evita recomeçar a conta a cada item.", "A sum that grows along with the loop avoids starting over at every item.")],
    [programa(
        ("Monte a escada", "Build the staircase"),
        ("`prefixos(v)` devolve a lista `p` com `tamanho(v) + 1` casas, em que `p[i]` é a soma dos `i` primeiros itens de `v`. Faça em uma passada.", "`prefixes(v)` returns the list `p` with `size(v) + 1` slots, where `p[i]` is the sum of the first `i` items of `v`. Do it in one pass."),
        """
função prefixos(v):
  p ← [0]
  devolva p
""", """
função prefixos(v):
  p ← [0]
  para i de 0 até tamanho(v) - 1:
    acrescente(p, p[i] + v[i])
  devolva p
""", "prefixos",
        [caso("o exemplo da tabela", "the example in the table", "[3, 1, 4, 1, 5]"), caso("lista vazia", "empty list", "[]"), caso("com negativos", "with negatives", "[5, -5, 2]"), caso("um item", "one item", "[7]")],
        [("O degrau novo aproveita o anterior. O que falta somar a `p[i]` para chegar em `p[i + 1]`?", "The new step reuses the previous one. What do you add to `p[i]` to get `p[i + 1]`?"),
         ("`p[i + 1] = p[i] + v[i]`.", "`p[i + 1] = p[i] + v[i]`."),
         ("Para `i` de 0 até `tamanho(v) - 1`, acrescente `p[i] + v[i]` ao fim de `p`.", "For `i` from 0 to `size(v) - 1`, append `p[i] + v[i]` to `p`.")],
        ("Cada degrau custa uma soma, porque o trabalho dos anteriores está guardado. É a mesma troca da memoização: um pouco de memória no lugar de contas repetidas.", "Each step costs one addition, because the work of the previous ones is stored. It is the same trade as memoization: a little memory in place of repeated sums."),
        erradas=[errada("""
função prefixos(v):
  p ← []; total ← 0
  para cada x em v:
    total ← total + x
    acrescente(p, total)
  devolva p
""", "Falta o degrau zero. Sem `p[0] = 0`, a soma que começa no primeiro item vira um caso especial.", "Step zero is missing. Without `p[0] = 0`, a sum starting at the first item becomes a special case."),
                 errada("""
função prefixos(v):
  p ← []
  para i de 0 até tamanho(v):
    acrescente(p, soma(pedaço(v, 0, i - 1)))
  devolva p
""", "Os valores estão certos, mas cada degrau soma tudo desde o começo. O degrau anterior já tem essa conta.", "The values are right, but each step adds everything from the start. The previous step already has that sum.", lenta=True)],
        sorteio={"g": "inteiros", "n": [0, 10], "vezes": 40}, grande={"g": "inteiros", "ns": [128, 512, 2048], "lim": ["n", 30]}, exemplo="prefixos([3, 1, 4, 1, 5])", desenho={"de": "p"}, intacta=True),

     programa(
        ("Cinco mil consultas", "Five thousand queries"),
        ("`somas(v, consultas)` recebe as medições e uma lista de pares `[a, b]`. Devolve, na mesma ordem, a soma de `v[a]` até `v[b]`, **com as duas pontas**. O trabalho todo precisa caber em uma passada pelas medições mais uma conta por consulta.", "`sums(v, queries)` receives the readings and a list of pairs `[a, b]`. It returns, in the same order, the sum from `v[a]` to `v[b]`, **both ends included**. All the work must fit in one pass over the readings plus one calculation per query."),
        """
função somas(v, consultas):
  saida ← []
  para cada a, b em consultas:
    acrescente(saida, soma(pedaço(v, a, b)))
  devolva saida
""", """
função somas(v, consultas):
  p ← [0]
  para cada x em v: acrescente(p, p[tamanho(p) - 1] + x)
  saida ← []
  para cada a, b em consultas:
    acrescente(saida, p[b + 1] - p[a])
  devolva saida
""", "somas",
        [caso("três períodos", "three periods", "[3, 1, 4, 1, 5], [[1, 3], [0, 4], [2, 2]]"), caso("começa no primeiro", "starts at the first", "[10, 20, 30], [[0, 0], [0, 1]]"), caso("sem consultas", "no queries", "[1, 2, 3], []"), caso("com negativos", "with negatives", "[5, -5, 2], [[0, 1], [1, 2]]")],
        [("Prepare os prefixos **antes** do laço das consultas, uma vez só.", "Prepare the prefixes **before** the query loop, just once."),
         ("A soma de `a` até `b` é `p[b + 1] - p[a]`.", "The sum from `a` to `b` is `p[b + 1] - p[a]`."),
         ("Se preparar os prefixos dentro do laço, cada consulta paga `n` de novo, e nada melhora.", "If you build the prefixes inside the loop, each query pays `n` again and nothing improves.")],
        ("O custo passou de `n × q` para `n + q`. Com 40 mil medições e 5 mil consultas, são cerca de 45 mil passos no lugar de até 200 milhões.", "The cost went from `n × q` to `n + q`. With 40 thousand readings and 5 thousand queries, that is about 45 thousand steps instead of up to 200 million."),
        erradas=[errada("""
função somas(v, consultas):
  p ← [0]
  para cada x em v: acrescente(p, p[tamanho(p) - 1] + x)
  saida ← []
  para cada a, b em consultas:
    acrescente(saida, p[b] - p[a])
  devolva saida
""", "O item `v[b]` ficou de fora de toda soma. `p[b]` para antes dele: o fim do período é `p[b + 1]`.", "Item `v[b]` was left out of every sum. `p[b]` stops before it: the end of the period is `p[b + 1]`."),
                 errada("""
função somas(v, consultas):
  saida ← []
  para cada a, b em consultas:
    acrescente(saida, soma(pedaço(v, a, b)))
  devolva saida
""", "Cada consulta ainda relê o trecho inteiro. Prepare os prefixos uma vez, antes do laço.", "Each query still rereads the whole stretch. Build the prefixes once, before the loop.", lenta=True)],
        sorteio={"g": "consultas", "n": [1, 9], "vezes": 40}, grande={"g": "consultas", "ns": [128, 512, 2048], "lim": ["n", 50], "nome": P("O(n + q)", "O(n + q)"), "onde": P("`q` é o número de consultas", "`q` is the number of queries")}, exemplo="somas([3, 1, 4, 1, 5], [[1, 3], [0, 4], [2, 2]])", desenho={"de": "p"}),

     programa(
        ("O caminho de volta: reservas", "The way back: bookings"),
        ("Agora o problema ao contrário. O observatório tem `n` dias e recebe reservas `[a, b, x]`: do dia `a` ao dia `b`, os dois incluídos, mais `x` visitantes. `visitas(n, reservas)` devolve quantos visitantes há em cada dia. Há milhares de reservas longas, então somar dia por dia não serve.", "Now the problem in reverse. The observatory has `n` days and takes bookings `[a, b, x]`: from day `a` to day `b`, both included, `x` more visitors. `visits(n, bookings)` returns how many visitors there are each day. There are thousands of long bookings, so adding day by day won't do."),
        """
função visitas(n, reservas):
  dias ← lista(n, 0)
  para cada a, b, x em reservas:
    para i de a até b: dias[i] ← dias[i] + x
  devolva dias
""", """
função visitas(n, reservas):
  muda ← lista(n + 1, 0)
  para cada a, b, x em reservas:
    muda[a] ← muda[a] + x
    muda[b + 1] ← muda[b + 1] - x
  dias ← []; total ← 0
  para i de 0 até n - 1:
    total ← total + muda[i]
    acrescente(dias, total)
  devolva dias
""", "visitas",
        [caso("duas que se cruzam", "two that overlap", "5, [[0, 2, 10], [1, 4, 3]]"), caso("até o último dia", "up to the last day", "3, [[2, 2, 7]]"), caso("nenhuma reserva", "no bookings", "4, []"), caso("a mesma faixa duas vezes", "the same range twice", "3, [[0, 2, 1], [0, 2, 1]]")],
        [("De um dia para o outro, o número só **muda** quando uma reserva começa ou acaba. Anote só as mudanças.", "From one day to the next, the number only **changes** when a booking starts or ends. Write down only the changes."),
         ("Crie `muda` com uma casa a mais. A reserva `[a, b, x]` soma `x` em `muda[a]` e tira `x` em `muda[b + 1]`.", "Create `change` with one extra slot. The booking `[a, b, x]` adds `x` at `change[a]` and subtracts `x` at `change[b + 1]`."),
         ("Depois, a soma dos prefixos de `muda` reconstrói os dias, em uma passada.", "Then the prefix sums of `change` rebuild the days, in one pass.")],
        ("Prefixo e diferença são operações inversas, como somar e subtrair. Cada reserva custa duas contas, seja de um dia ou de um ano. A casa extra existe para a reserva que vai até o último dia.", "Prefix and difference are inverse operations, like adding and subtracting. Each booking costs two calculations, whether it lasts a day or a year. The extra slot is there for the booking that runs to the last day."),
        erradas=[errada("""
função visitas(n, reservas):
  muda ← lista(n + 1, 0)
  para cada a, b, x em reservas:
    muda[a] ← muda[a] + x
    muda[b] ← muda[b] - x
  dias ← []; total ← 0
  para i de 0 até n - 1:
    total ← total + muda[i]
    acrescente(dias, total)
  devolva dias
""", "O dia `b` ainda está dentro da reserva. A saída acontece no dia seguinte: `b + 1`.", "Day `b` is still inside the booking. The guests leave on the next day: `b + 1`."),
                 errada("""
função visitas(n, reservas):
  dias ← lista(n, 0)
  para cada a, b, x em reservas:
    para i de a até b: dias[i] ← dias[i] + x
  devolva dias
""", "Certo, mas uma reserva de um ano custa um ano de somas. Anote só onde o número muda.", "Right, but a year-long booking costs a year of additions. Write down only where the number changes.", lenta=True)],
        sorteio={"g": "reservas", "n": [1, 9], "vezes": 50}, grande={"g": "reservas", "ns": [128, 512, 2048], "lim": ["n", 50], "nome": P("O(n + q)", "O(n + q)"), "onde": P("`q` é o número de reservas", "`q` is the number of bookings")}, exemplo="visitas(6, [[0, 2, 10], [1, 4, 3]])", desenho={"de": "muda"}),

     decisao(
        ("O sensor que se corrige", "The sensor that corrects itself"),
        ("Um lote novo de sensores **corrige medições antigas** o tempo todo: a cada consulta de soma, chega também uma correção em um minuto qualquer. São 40 mil medições. O que fazer com a lista de prefixos?", "A new batch of sensors **corrects old readings** all the time: for every sum query there is also a correction to some past minute. There are 40 thousand readings. What do you do with the prefix list?"),
        [op("Manter os prefixos e, a cada correção, refazer a partir do minuto corrigido, já que a consulta continua custando uma subtração", "Keep the prefixes and, on each correction, rebuild from the corrected minute on, since a query still costs a single subtraction", "A consulta fica barata, mas uma correção no começo do mês refaz 40 mil degraus. Com uma correção por consulta, o custo médio volta a ser O(n).", "Queries stay cheap, but a correction early in the month rebuilds 40 thousand steps. With one correction per query, the average cost is back to O(n)."),
         op("Trocar por uma árvore de somas, em que cada nó guarda a soma da sua metade: consulta e correção custam O(log n)", "Switch to a sum tree, where each node holds the sum of its half: query and correction both cost O(log n)", "Cada correção mexe só nos nós do caminho até a raiz, uns 16 para 40 mil medições, e a consulta junta poucos nós.", "Each correction only touches the nodes on the path to the root, about 16 for 40 thousand readings, and a query combines a few nodes.", True),
         op("Largar os prefixos e somar o período a cada consulta, porque a correção passa a custar uma gravação só e o código fica menor", "Drop the prefixes and add the period up on each query, because a correction then costs a single write and the code gets shorter", "A correção fica ótima, e a consulta volta a ler até 40 mil medições. Com as duas em igual quantidade, você só mudou o problema de lugar.", "Corrections become great, and queries go back to reading up to 40 thousand readings. With both equally frequent, you only moved the problem elsewhere.")],
        [("Faça a conta do **pior** dos dois lados: quanto custa uma consulta e quanto custa uma correção em cada opção?", "Work out the **worse** of the two sides: what does a query cost and what does a correction cost in each option?"),
         ("Uma opção é ótima na consulta, outra é ótima na correção. Aqui as duas acontecem na mesma quantidade.", "One option is great for queries, another is great for corrections. Here both happen equally often."),
         ("Procure a opção em que nenhuma das duas operações custa O(n).", "Look for the option where neither operation costs O(n).")],
        ("Prefixos são perfeitos para dados **parados**. Quando os dados mudam no mesmo ritmo das perguntas, a árvore de somas (ou a árvore de Fenwick, uma versão compacta dela) equilibra os dois lados em O(log n).", "Prefixes are perfect for data that **stands still**. When data changes as fast as it is queried, a sum tree (or the Fenwick tree, a compact version of it) balances both sides at O(log n).")),

     programa(
        ("Trechos com saldo exato", "Stretches with an exact balance"),
        ("A usina também **gasta** energia, então há medições negativas. Escreva `trechos_com_soma(v, alvo)`: **quantos** trechos seguidos (com pelo menos um item) somam exatamente `alvo`. A janela da missão anterior não serve aqui, e testar todos os trechos é quadrático.", "The plant also **uses** energy, so some readings are negative. Write `runs_with_sum(v, target)`: **how many** consecutive stretches (with at least one item) add up to exactly `target`. The window from the previous mission does not work here, and trying every stretch is quadratic."),
        """
função trechos_com_soma(v, alvo):
  devolva 0
""", """
função trechos_com_soma(v, alvo):
  vezes_visto ← mapa(); vezes_visto[0] ← 1
  total ← 0; conta ← 0
  para cada x em v:
    total ← total + x
    se total - alvo em vezes_visto: conta ← conta + vezes_visto[total - alvo]
    se total em vezes_visto: vezes_visto[total] ← vezes_visto[total] + 1
    senão: vezes_visto[total] ← 1
  devolva conta
""", "trechos_com_soma",
        [caso("com negativos", "with negatives", "[3, 4, -7, 1, 3, 3, 1, -4], 7"), caso("começa no primeiro item", "starts at the first item", "[5, 1], 5"), caso("alvo zero", "target zero", "[0, 0, 0], 0"), caso("nenhum", "none", "[1, 2, 3], 100"), caso("lista vazia", "empty list", "[], 0")],
        [("Um trecho de `a` até `b` soma `alvo` quando `p[b + 1] - p[a] = alvo`. Fixe o fim: que valor `p[a]` precisa ter?", "A stretch from `a` to `b` adds up to `target` when `p[b + 1] - p[a] = target`. Fix the end: what value must `p[a]` have?"),
         ("Percorra somando. A cada item, a pergunta é: **quantos** prefixos anteriores valem `total - alvo`? Um mapa de “quantas vezes já vi esta soma” responde na hora.", "Walk along, adding. At each item the question is: **how many** earlier prefixes equal `total - target`? A map of “how many times have I seen this sum” answers at once."),
         ("Comece o mapa com a soma 0 vista uma vez: é o prefixo vazio, usado pelos trechos que começam no primeiro item. E consulte **antes** de anotar o total atual.", "Start the map with sum 0 seen once: it is the empty prefix, used by stretches that start at the first item. And look up **before** recording the current total.")],
        ("Você juntou duas ferramentas: o prefixo transforma “soma de um trecho” em diferença de dois números, e o mapa acha o par na hora. É o problema do par da balsa outra vez, agora entre prefixos.", "You combined two tools: the prefix turns “sum of a stretch” into the difference of two numbers, and the map finds the pair at once. It is the ferry pair problem again, this time among prefixes."),
        erradas=[errada("""
função trechos_com_soma(v, alvo):
  vezes_visto ← mapa()
  total ← 0; conta ← 0
  para cada x em v:
    total ← total + x
    se total - alvo em vezes_visto: conta ← conta + vezes_visto[total - alvo]
    se total em vezes_visto: vezes_visto[total] ← vezes_visto[total] + 1
    senão: vezes_visto[total] ← 1
  devolva conta
""", "Os trechos que começam no **primeiro** item não foram contados: falta o prefixo vazio, de soma 0, no mapa inicial.", "Stretches that start at the **first** item were not counted: the empty prefix, with sum 0, is missing from the initial map."),
                 errada("""
função trechos_com_soma(v, alvo):
  vistos ← conjunto([0])
  total ← 0; conta ← 0
  para cada x em v:
    total ← total + x
    se total - alvo em vistos: conta ← conta + 1
    acrescente(vistos, total)
  devolva conta
""", "Um conjunto diz **se** a soma já apareceu, não quantas vezes. Com zeros e negativos, a mesma soma se repete, e cada vez é um trecho diferente.", "A set tells you **whether** the sum has appeared, not how many times. With zeros and negatives the same sum comes back, and each time is a different stretch."),
                 errada("""
função trechos_com_soma(v, alvo):
  vezes_visto ← mapa(); vezes_visto[0] ← 1
  total ← 0; conta ← 0
  para cada x em v:
    total ← total + x
    se total em vezes_visto: vezes_visto[total] ← vezes_visto[total] + 1
    senão: vezes_visto[total] ← 1
    se total - alvo em vezes_visto: conta ← conta + vezes_visto[total - alvo]
  devolva conta
""", "Você anotou o total atual antes de consultar. Com alvo 0, ele conta a si mesmo: um trecho sem nenhum item.", "You recorded the current total before looking up. With target 0 it counts itself: a stretch with no items at all."),
                 errada("""
função trechos_com_soma(v, alvo):
  conta ← 0
  para i de 0 até tamanho(v) - 1:
    total ← 0
    para j de i até tamanho(v) - 1:
      total ← total + v[j]
      se total = alvo: conta ← conta + 1
  devolva conta
""", "Certo, mas testa todos os trechos. Pergunte a um mapa quantos prefixos anteriores servem.", "Right, but it tries every stretch. Ask a map how many earlier prefixes will do.", lenta=True)],
        sorteio={"g": "saldos", "n": [0, 10], "vezes": 60}, grande={"g": "saldos", "ns": [128, 512, 2048], "lim": ["n", 45]}, exemplo="trechos_com_soma([3, 4, -7, 1, 3, 3], 7)", sozinho=True)],
    ("Prefixo funciona para operações que se desfazem: soma se desfaz com subtração. Para o **máximo** de um trecho não há como “descontar” o começo, e a ferramenta é outra (árvore de segmentos ou tabela esparsa). E, se os dados mudam, os prefixos vencem.", "Prefixes work for operations that can be undone: a sum is undone by subtracting. For the **maximum** of a stretch there is no way to “discount” the start, and the tool is another one (segment tree or sparse table). And when the data changes, the prefixes go stale."),
    ("Painéis de métricas guardam somas acumuladas por essa razão. Em imagens, a versão de duas dimensões se chama imagem integral e foi a base dos primeiros detectores de rosto em tempo real. Em SQL, é o `SUM(...) OVER (ORDER BY ...)`.", "Metrics dashboards store running totals for this reason. In images, the two-dimensional version is called an integral image and was the basis of the first real-time face detectors. In SQL, it is `SUM(...) OVER (ORDER BY ...)`."),
    {"media_ate": "mean_so_far", "prefixos": "prefixes", "somas": "sums", "consultas": "queries", "visitas": "visits", "reservas": "bookings", "dias": "days", "muda": "change", "trechos_com_soma": "runs_with_sum", "vezes_visto": "times_seen"},
    quem="mora", pontes=[("Lição do Mundo 08: guardar para não refazer", "World 08 lesson: store instead of redoing", "#/licao/recursao-ou-laco"), ("Mole.sql: funções de janela", "Mole.sql: window functions", "/mole-sql/")],
)
