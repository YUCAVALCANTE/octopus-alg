from .base import *

RAIZ = """
função raiz(pai, i):
  enquanto pai[i] ≠ i: i ← pai[i]
  devolva i
"""
UNA = RAIZ + """
função una(pai, tam, a, b):
  ra ← raiz(pai, a); rb ← raiz(pai, b)
  se ra = rb: devolva falso
  se tam[ra] < tam[rb]: ra, rb ← rb, ra
  pai[rb] ← ra
  tam[ra] ← tam[ra] + tam[rb]
  devolva verdadeiro
"""

M = missao(
    "a09", "10", "pontes", 50,
    ("Quem está com quem", "Who is with whom"),
    ("Construir a estrutura de conjuntos disjuntos e responder, quase de graça, se dois pontos já estão ligados.", "Build the disjoint set structure and answer, almost for free, whether two points are already connected."),
    [("Octópolis instala um cabo por vez entre as ilhas. Depois de cada cabo, a central pergunta: as ilhas 3 e 8 já conversam? Quantas redes separadas ainda existem?", "Octopolis lays one cable at a time between the islands. After each cable, the control room asks: can islands 3 and 8 talk yet? How many separate networks are left?"),
     ("Uma busca em largura responde, mas recomeça do zero a cada pergunta. Com 100 mil cabos, são 100 mil buscas.", "A breadth-first search can answer, but it starts from scratch at every question. With 100 thousand cables, that is 100 thousand searches.")],
    [sub("Cada grupo tem um representante", "Every group has a representative"),
     tx("Guarde uma lista `pai`, em que cada ilha aponta para outra do mesmo grupo. Quem aponta para si mesma é a **raiz**, o representante. Duas ilhas estão no mesmo grupo quando chegam à mesma raiz.", "Keep a list `parent` in which each island points to another one in the same group. The one that points to itself is the **root**, the representative. Two islands are in the same group when they reach the same root."),
     exemplo("""
função juntos(pai, a, b):
  enquanto pai[a] ≠ a: a ← pai[a]
  enquanto pai[b] ≠ b: b ← pai[b]
  devolva a = b
""", "juntos([0, 0, 1, 3, 3], 2, 4)", "Aqui 0, 1 e 2 formam um grupo de raiz 0; 3 e 4 formam outro, de raiz 3. A ilha 2 sobe até 0, a ilha 4 sobe até 3: grupos diferentes.", "Here 0, 1 and 2 form a group with root 0; 3 and 4 form another, with root 3. Island 2 climbs to 0, island 4 climbs to 3: different groups.", desenho={"tipo": "floresta", "de": "pai"}),
     sub("Unir é mudar uma casa", "Joining means changing one slot"),
     tx("Para unir dois grupos, faça a raiz de um apontar para a raiz do outro. O cuidado é não criar uma corrente comprida. Se a raiz do grupo **menor** aponta para a do **maior**, quem afunda um nível passa a morar num grupo pelo menos duas vezes maior. Isso só pode acontecer `log₂ n` vezes.", "To join two groups, make the root of one point to the root of the other. The care needed is not to create a long chain. If the root of the **smaller** group points to that of the **larger**, whoever sinks a level now lives in a group at least twice the size. That can only happen `log₂ n` times."),
     nota("O nome em livros e entrevistas é “union-find” ou “conjuntos disjuntos”. Ele só junta. Separar um grupo ou apagar um cabo não faz parte do acordo.", "In books and interviews the name is “union-find” or “disjoint sets”. It only joins. Splitting a group or removing a cable is not part of the deal.")],
    [programa(
        ("Suba até a raiz", "Climb to the root"),
        ("`raiz(pai, i)` devolve o representante do grupo da ilha `i`: a ilha que aponta para si mesma no fim do caminho. Não mude a lista `pai`.", "`root(parent, i)` returns the representative of island `i`'s group: the island that points to itself at the end of the path. Don't change the list `parent`."),
        """
função raiz(pai, i):
  devolva pai[i]
""", RAIZ, "raiz",
        [caso("dois níveis", "two levels", "[0, 0, 1, 3, 3], 2"), caso("já é raiz", "already a root", "[0, 0, 1, 3, 3], 3"), caso("corrente comprida", "a long chain", "[1, 2, 3, 4, 4], 0"), caso("ilha sozinha", "a lone island", "[0], 0")],
        [("Um passo leva ao pai. Quantos passos são precisos? Não se sabe antes de começar.", "One step takes you to the parent. How many steps are needed? You can't know before starting."), ("Sem saber quantas voltas, use `enquanto`. A raiz é quem aponta para si mesma.", "Without knowing how many passes, use `while`. The root is the one that points to itself."), ("`enquanto pai[i] ≠ i:` suba um nível com `i ← pai[i]`.", "`while parent[i] ≠ i:` climb one level with `i ← parent[i]`.")],
        ("O laço termina porque cada passo sobe um nível e não há ciclos: só a raiz aponta para si mesma. O custo é a profundidade da ilha, e a próxima etapa cuida para que ela seja pequena.", "The loop ends because each step climbs one level and there are no cycles: only the root points to itself. The cost is the island's depth, and the next stage makes sure it stays small."),
        erradas=[errada("""
função raiz(pai, i):
  devolva pai[i]
""", "Você subiu um nível só. O pai também pode ter pai.", "You climbed a single level. The parent may have a parent too."),
                 errada("""
função raiz(pai, i):
  enquanto pai[i] ≠ 0: i ← pai[i]
  devolva i
""", "A raiz não é sempre a ilha 0. É a ilha que aponta para **si mesma**: `pai[i] = i`.", "The root is not always island 0. It is the island that points to **itself**: `parent[i] = i`.")],
        outras=["""
função raiz(pai, i):
  se pai[i] = i: devolva i
  devolva raiz(pai, pai[i])
"""],
        sorteio={"g": "floresta", "n": [1, 9], "vezes": 40}, intacta=True, exemplo="raiz([0, 0, 1, 3, 3], 2)", desenho={"tipo": "floresta", "de": "pai", "marca": "i"}),

     programa(
        ("Una sem criar correntes", "Join without making chains"),
        ("`una(pai, tam, a, b)` junta os grupos de `a` e de `b`. `tam[r]` guarda o tamanho do grupo de raiz `r`. Devolva verdadeiro se juntou e falso se já estavam juntos. As provas fazem milhares de uniões, conferem os grupos e medem a **profundidade**: ela não pode passar de `log₂ n`.", "`join(parent, sizes, a, b)` joins the groups of `a` and `b`. `sizes[r]` holds the size of the group with root `r`. Return true if you joined them and false if they were already together. The tests make thousands of joins, check the groups and measure the **depth**: it must not exceed `log₂ n`."),
        RAIZ + """
função una(pai, tam, a, b):
  ra ← raiz(pai, a); rb ← raiz(pai, b)
  pai[ra] ← rb
  devolva verdadeiro
""", UNA, "una",
        [caso("três ilhas em fila", "three islands in a row", "3, [[0, 1], [1, 2]]"), caso("cabo repetido", "a repeated cable", "2, [[0, 1], [1, 0]]"), caso("dois grupos de dois", "two groups of two", "4, [[0, 1], [2, 3], [1, 3]]"), caso("nenhum cabo", "no cables", "3, []")],
        [("Se as duas raízes são iguais, não há o que unir: devolva falso.", "If both roots are the same, there is nothing to join: return false."),
         ("Compare `tam[ra]` com `tam[rb]`. Quem deve apontar para quem?", "Compare `sizes[ra]` with `sizes[rb]`. Which should point to which?"),
         ("Deixe em `ra` a raiz do grupo maior, trocando se preciso: `ra, rb ← rb, ra`. Depois `pai[rb] ← ra` e some os tamanhos em `tam[ra]`.", "Keep the root of the larger group in `ra`, swapping if needed: `ra, rb ← rb, ra`. Then `parent[rb] ← ra` and add the sizes into `sizes[ra]`.")],
        ("Uma comparação garante a altura logarítmica para sempre, com cabos em qualquer ordem. O valor devolvido não é enfeite: na próxima missão, “já estavam juntos” quer dizer “este cabo fecharia um ciclo”.", "One comparison guarantees logarithmic height for good, with cables in any order. The returned value is not decoration: in the next mission, “already together” means “this cable would close a cycle”."),
        erradas=[errada(RAIZ + """
função una(pai, tam, a, b):
  ra ← raiz(pai, a); rb ← raiz(pai, b)
  se ra = rb: devolva falso
  pai[ra] ← rb
  tam[rb] ← tam[ra] + tam[rb]
  devolva verdadeiro
""", "Os grupos estão certos, mas a raiz de `a` sempre aponta para a de `b`. Com cabos em sequência isso vira uma corrente. Compare os tamanhos antes.", "The groups are right, but the root of `a` always points to that of `b`. With cables in sequence that becomes a chain. Compare the sizes first."),
                 errada(RAIZ + """
função una(pai, tam, a, b):
  ra ← raiz(pai, a); rb ← raiz(pai, b)
  se ra = rb: devolva falso
  se tam[ra] < tam[rb]: ra, rb ← rb, ra
  pai[rb] ← ra
  devolva verdadeiro
""", "Faltou atualizar `tam[ra]`. Sem isso, todos os grupos parecem ter tamanho 1 e a comparação não serve para nada.", "`sizes[ra]` was not updated. Without that, every group looks like it has size 1 and the comparison is useless."),
                 errada(RAIZ + """
função una(pai, tam, a, b):
  ra ← raiz(pai, a); rb ← raiz(pai, b)
  se tam[ra] < tam[rb]: ra, rb ← rb, ra
  pai[rb] ← ra
  tam[ra] ← tam[ra] + tam[rb]
  devolva verdadeiro
""", "Quando as duas ilhas já estão juntas, `ra` e `rb` são a mesma: não some o tamanho de novo e devolva falso.", "When both islands are already together, `ra` and `rb` are the same: don't add the size again, and return false."),
                 errada(RAIZ + """
função una(pai, tam, a, b):
  ra ← raiz(pai, a); rb ← raiz(pai, b)
  se ra = rb: devolva falso
  pai[b] ← ra
  tam[ra] ← tam[ra] + tam[rb]
  devolva verdadeiro
""", "Você mudou o pai de `b`, e quem estava acima de `b` ficou para trás. Quem muda é a **raiz**: `pai[rb]`.", "You changed the parent of `b`, and whoever was above `b` was left behind. The one to change is the **root**: `parent[rb]`.")],
        motor="""
função prova_una(n, cabos):
  pai ← []; tam ← lista(n, 1); juntou ← []
  para i de 0 até n - 1: acrescente(pai, i)
  para cada a, b em cabos: acrescente(juntou, una(pai, tam, a, b))
  grupo ← []; fundo ← 0
  para i de 0 até n - 1:
    r ← i; p ← 0
    enquanto pai[r] ≠ r e p ≤ n:
      r ← pai[r]; p ← p + 1
    acrescente(grupo, r); fundo ← máximo(fundo, p)
  devolva [juntou, grupo, fundo]
""", prova="prova_una", confere="grupos_fundo", sorteio={"g": "cabos", "n": [1, 9], "vezes": 50}, grande={"g": "cabos_fila", "ns": [128, 512, 2048], "lim": ["n", 90], "onde": P("para `n` cabos ligados em fila", "for `n` cables laid in a row")}, exemplo="una([0, 0, 2, 2, 2], [2, 1, 3, 1, 1], 1, 4)", desenho={"tipo": "floresta", "de": "pai"}),

     programa(
        ("O atalho", "The shortcut"),
        ("Uma corrente antiga chegou de outra central: `pai = [0, 0, 1, 2, 3...]`. A primeira subida é longa e não há como evitar. As seguintes podem ser curtas, se a primeira **deixar o caminho arrumado**. Escreva `raiz_curta(pai, i)`: devolve a raiz e faz as ilhas do caminho apontarem mais perto dela. Muitas perguntas seguidas precisam custar O(n) no total.", "An old chain came from another control room: `parent = [0, 0, 1, 2, 3...]`. The first climb is long and there is no avoiding it. The next ones can be short, if the first **leaves the path tidy**. Write `short_root(parent, i)`: it returns the root and makes the islands on the path point closer to it. Many questions in a row must cost O(n) in total."),
        """
função raiz_curta(pai, i):
  enquanto pai[i] ≠ i: i ← pai[i]
  devolva i
""", """
função raiz_curta(pai, i):
  r ← i
  enquanto pai[r] ≠ r: r ← pai[r]
  enquanto pai[i] ≠ i:
    acima ← pai[i]
    pai[i] ← r
    i ← acima
  devolva r
""", "raiz_curta",
        [caso("corrente", "a chain", "[0, 0, 1, 2, 3], [4, 4, 2]"), caso("duas raízes", "two roots", "[0, 0, 2, 2, 3], [4, 1, 4]"), caso("pergunta à raiz", "asking the root", "[0, 0], [0, 0]")],
        [("Faça primeiro a subida normal, guardando a raiz em `r`. Falta uma segunda passada pelo mesmo caminho.", "Do the normal climb first, keeping the root in `r`. What is missing is a second pass over the same path."),
         ("Na segunda passada, cada ilha passa a apontar para `r`. Cuidado: ao mudar `pai[i]`, você perde o próximo do caminho.", "On the second pass, each island starts pointing to `r`. Careful: when you change `parent[i]`, you lose the next one on the path."),
         ("Guarde antes: `acima ← pai[i]`, depois `pai[i] ← r`, e então `i ← acima`.", "Save it first: `above ← parent[i]`, then `parent[i] ← r`, and then `i ← above`.")],
        ("A subida cara paga pelas próximas. Isso se chama custo **amortizado**: uma pergunta sozinha ainda pode ser cara, e a soma de todas é barata. Com a união por tamanho e este atalho **juntos**, a média por operação é O(α(n)). Essa função, a inversa de Ackermann, cresce tão devagar que não passa de 4 em nenhuma entrada que caiba num computador.", "The expensive climb pays for the next ones. This is called **amortised** cost: a single question can still be expensive, and the total is cheap. With union by size and this shortcut **together**, the average per operation is O(α(n)). That function, the inverse Ackermann, grows so slowly that it never exceeds 4 for any input that fits in a computer."),
        erradas=[errada("""
função raiz_curta(pai, i):
  enquanto pai[i] ≠ i: i ← pai[i]
  devolva i
""", "A raiz está certa, mas o caminho continua comprido: a próxima pergunta anda tudo de novo. Faça as ilhas do caminho apontarem para a raiz.", "The root is right, but the path is still long: the next question walks it all again. Make the islands on the path point to the root.", lenta=True),
                 errada("""
função raiz_curta(pai, i):
  pai[i] ← pai[pai[i]]
  devolva pai[i]
""", "O atalho está certo, mas você subiu só dois níveis e parou. A raiz é quem aponta para si mesma: falta o laço.", "The shortcut is right, but you climbed just two levels and stopped. The root is the one that points to itself: the loop is missing."),
                 errada("""
função raiz_curta(pai, i):
  r ← i
  enquanto pai[r] ≠ r: r ← pai[r]
  enquanto pai[i] ≠ i:
    pai[i] ← i
    i ← r
  devolva r
""", "A ilha passou a apontar para si mesma e saiu do grupo. Ela deve apontar para a raiz `r`.", "The island started pointing to itself and left the group. It must point to the root `r`.")],
        outras=["""
função raiz_curta(pai, i):
  enquanto pai[i] ≠ i:
    pai[i] ← pai[pai[i]]
    i ← pai[i]
  devolva i
"""],
        motor="""
função prova_atalho(pai, perguntas):
  achou ← []
  para cada i em perguntas: acrescente(achou, raiz_curta(pai, i))
  grupo ← []
  para i de 0 até tamanho(pai) - 1:
    r ← i; p ← 0
    enquanto pai[r] ≠ r e p ≤ tamanho(pai):
      r ← pai[r]; p ← p + 1
    acrescente(grupo, r)
  devolva [achou, grupo]
""", prova="prova_atalho", sorteio={"g": "atalho", "n": [1, 9], "vezes": 50}, grande={"g": "atalho_grande", "ns": [100, 300, 800], "lim": ["n", 90], "onde": P("para `n` perguntas seguidas", "for `n` questions in a row")}, exemplo="raiz_curta([0, 0, 1, 2, 3], 4)", desenho={"tipo": "floresta", "de": "pai", "marca": "i"}),

     programa(
        ("Quantas redes?", "How many networks?"),
        ("`redes(n, cabos)` recebe as ilhas de 0 a `n - 1` e a lista de cabos `[a, b]`, e devolve quantas redes separadas existem. Uma ilha sem cabo é uma rede de uma ilha só. O arquivo começa vazio: decida você o que ele precisa ter.", "`networks(n, cables)` takes the islands from 0 to `n - 1` and the list of cables `[a, b]`, and returns how many separate networks there are. An island with no cable is a network of one. The file starts empty: you decide what it needs."),
        """
função redes(n, cabos):
  devolva n
""", UNA + """
função redes(n, cabos):
  pai ← []; tam ← lista(n, 1)
  para i de 0 até n - 1: acrescente(pai, i)
  para cada a, b em cabos:
    se una(pai, tam, a, b): n ← n - 1
  devolva n
""", "redes",
        [caso("duas redes", "two networks", "5, [[0, 1], [1, 2], [3, 4]]"), caso("cabo que não muda nada", "a cable that changes nothing", "3, [[0, 1], [1, 2], [2, 0]]"), caso("sem cabos", "no cables", "4, []"), caso("cabo da ilha para ela mesma", "a cable from an island to itself", "2, [[1, 1]]")],
        [("Sem nenhum cabo, são `n` redes. O que cada cabo pode fazer com esse número?", "With no cables there are `n` networks. What can each cable do to that number?"),
         ("Um cabo que junta dois grupos tira 1 da conta. Um cabo dentro do mesmo grupo não muda nada.", "A cable that joins two groups takes 1 off the count. A cable inside a single group changes nothing."),
         ("Traga `raiz` e `una` das etapas anteriores. Monte `pai` com `0, 1, 2...` e `tam` com `lista(n, 1)`, e diminua a conta quando `una` devolver verdadeiro.", "Bring `root` and `join` from the previous stages. Build `parent` as `0, 1, 2...` and `sizes` with `list(n, 1)`, and lower the count when `join` returns true.")],
        ("Você não contou grupos no fim: manteve a conta certa a cada cabo. É isso que permite responder no meio da obra. Uma busca em largura também resolve esta etapa; a próxima mostra onde ela não chega.", "You didn't count groups at the end: you kept the count right at every cable. That is what lets you answer while the works are still going on. A breadth-first search solves this stage too; the next one shows where it falls short."),
        erradas=[errada("""
função redes(n, cabos):
  devolva n - tamanho(cabos)
""", "Nem todo cabo junta duas redes. O que fecha um ciclo liga ilhas que já estavam juntas.", "Not every cable joins two networks. One that closes a cycle links islands that were already together."),
                 errada("""
função redes(n, cabos):
  tem ← conjunto()
  para cada a, b em cabos:
    acrescente(tem, a); acrescente(tem, b)
  devolva n - tamanho(tem) + 1
""", "Ter cabo não quer dizer estar na mesma rede: pode haver dois grupos com cabos, separados um do outro.", "Having a cable doesn't mean being in the same network: there may be two cabled groups, apart from each other."),
                 errada("""
função redes(n, cabos):
  grupo ← []
  para i de 0 até n - 1: acrescente(grupo, i)
  para cada a, b em cabos:
    velho ← grupo[b]; novo ← grupo[a]
    para i de 0 até n - 1:
      se grupo[i] = velho: grupo[i] ← novo
  devolva tamanho(conjunto(grupo))
""", "Certo, mas repintar todas as ilhas a cada cabo custa `n × cabos`. Mude só a raiz.", "Right, but repainting every island at each cable costs `n × cables`. Change only the root.", lenta=True)],
        outras=["""
função redes(n, cabos):
  viz ← []
  repita n vezes: acrescente(viz, lista())
  para cada a, b em cabos:
    acrescente(viz[a], b); acrescente(viz[b], a)
  vistos ← lista(n, falso); conta ← 0
  para s de 0 até n - 1:
    se não vistos[s]:
      conta ← conta + 1; vistos[s] ← verdadeiro; f ← fila([s])
      enquanto tamanho(f) > 0:
        x ← retire_frente(f)
        para cada y em viz[x]:
          se não vistos[y]:
            vistos[y] ← verdadeiro; acrescente(f, y)
  devolva conta
"""],
        sorteio={"g": "cabos", "n": [1, 9], "vezes": 60}, grande={"g": "cabos_muitos", "ns": [128, 512, 2048], "lim": ["nlog", 30], "nome": P("O(n + m log n)", "O(n + m log n)"), "onde": P("`m` é o número de cabos", "`m` is the number of cables")}, exemplo="redes(5, [[0, 1], [1, 2], [3, 4]])", desenho={"tipo": "floresta", "de": "pai"}),

     programa(
        ("O cabo que fechou a rede", "The cable that completed the network"),
        ("Os cabos vão sendo ligados na ordem da lista. `quando_conecta(n, cabos)` devolve **quantos cabos** foram ligados até o momento em que todas as ilhas passaram a formar uma rede só. Com uma ilha, a resposta é 0. Se nunca acontece, devolva -1.", "Cables are switched on in the order of the list. `when_connected(n, cables)` returns **how many cables** had been switched on by the moment all the islands formed a single network. With one island, the answer is 0. If it never happens, return -1."),
        """
função quando_conecta(n, cabos):
  devolva -1
""", UNA + """
função quando_conecta(n, cabos):
  pai ← []; tam ← lista(n, 1); redes ← n; ligados ← 0
  para i de 0 até n - 1: acrescente(pai, i)
  para cada a, b em cabos:
    se redes = 1: pare
    ligados ← ligados + 1
    se una(pai, tam, a, b): redes ← redes - 1
  se redes = 1: devolva ligados
  devolva -1
""", "quando_conecta",
        [caso("o último fecha", "the last one completes it", "4, [[0, 1], [2, 3], [1, 0], [1, 2]]"), caso("sobram cabos", "cables to spare", "3, [[0, 1], [1, 2], [0, 2], [2, 1]]"), caso("nunca fecha", "never complete", "4, [[0, 1], [2, 3]]"), caso("uma ilha", "one island", "1, []")],
        [("Você já tem uma conta de redes que fica certa a cada cabo. Qual é o valor dela no momento procurado?", "You already have a network count that is right after every cable. What is its value at the moment you are after?"),
         ("Pare assim que a conta chegar a 1. Conte também os cabos inúteis que vieram antes: eles foram ligados.", "Stop as soon as the count reaches 1. Also count the useless cables that came before: they were switched on."),
         ("Confira se a conta é 1 **antes** de ligar o próximo cabo. Assim o caso de uma ilha só devolve 0 sem tratamento especial.", "Check whether the count is 1 **before** switching on the next cable. That way a single island returns 0 with no special case.")],
        ("Refazer uma busca em largura a cada cabo seria `cabos × (n + cabos)`. Aqui cada cabo custa quase nada, porque a estrutura guarda o que já se sabe. Outra solução boa é a busca binária na resposta: conectar é monótono, como na Missão 1.", "Redoing a breadth-first search at each cable would be `cables × (n + cables)`. Here each cable costs almost nothing, because the structure keeps what is already known. Another good solution is binary search on the answer: being connected is monotonic, as in Mission 1."),
        erradas=[errada("""
função quando_conecta(n, cabos):
  se tamanho(cabos) < n - 1: devolva -1
  devolva n - 1
""", "`n - 1` cabos só bastam quando nenhum é desperdiçado. Os que ligam ilhas já juntas também foram ligados e entram na conta.", "`n - 1` cables are only enough when none is wasted. Those linking islands already together were switched on too, and they count."),
                 errada(UNA + """
função quando_conecta(n, cabos):
  pai ← []; tam ← lista(n, 1); redes ← n; ligados ← 0
  para i de 0 até n - 1: acrescente(pai, i)
  para cada a, b em cabos:
    ligados ← ligados + 1
    se una(pai, tam, a, b): redes ← redes - 1
  se redes = 1: devolva ligados
  devolva -1
""", "Você devolve o total de cabos, mesmo quando a rede já tinha fechado antes. Pare no momento em que resta uma rede.", "You return the total number of cables, even when the network was complete earlier. Stop at the moment a single network remains."),
                 errada("""
função conectado(n, cabos, q):
  viz ← []
  repita n vezes: acrescente(viz, lista())
  para k de 0 até q - 1:
    a ← cabos[k][0]; b ← cabos[k][1]
    acrescente(viz[a], b); acrescente(viz[b], a)
  vistos ← lista(n, falso); vistos[0] ← verdadeiro; conta ← 1; f ← fila([0])
  enquanto tamanho(f) > 0:
    x ← retire_frente(f)
    para cada y em viz[x]:
      se não vistos[y]:
        vistos[y] ← verdadeiro; conta ← conta + 1; acrescente(f, y)
  devolva conta = n

função quando_conecta(n, cabos):
  para q de 0 até tamanho(cabos):
    se conectado(n, cabos, q): devolva q
  devolva -1
""", "Certo, mas você refaz a busca inteira depois de cada cabo. Guarde os grupos e atualize só o que o cabo novo muda.", "Right, but you redo the whole search after every cable. Keep the groups and update only what the new cable changes.", lenta=True)],
        sorteio={"g": "cabos", "n": [1, 7], "vezes": 80}, grande={"g": "cabos_ordem", "ns": [64, 256, 1024], "lim": ["nlog", 90], "nome": P("O(n + m log n)", "O(n + m log n)"), "onde": P("`m` é o número de cabos", "`m` is the number of cables")}, exemplo="quando_conecta(4, [[0, 1], [2, 3], [1, 0], [1, 2]])", sozinho=True, desenho={"tipo": "floresta", "de": "pai"})],
    ("O union-find responde se há caminho, e não **qual** é o caminho. Também não sabe desfazer uma união. Para mostrar a rota, volte à busca em largura; para cabos que são removidos, uma saída é processar a história de trás para a frente.", "Union-find answers whether a path exists, not **which** path it is. Nor can it undo a join. To show the route, go back to breadth-first search; for cables that get removed, one way out is to process the history backwards."),
    ("Aparece em redes (quem alcança quem), em juntar cadastros duplicados da mesma pessoa, em segmentar imagens por regiões e no Kruskal, que é a próxima missão. São umas 15 linhas que vale a pena saber de cor.", "It shows up in networks (who reaches whom), in merging duplicate records of the same person, in splitting images into regions and in Kruskal's algorithm, which is the next mission. It is about 15 lines worth knowing by heart."),
    {"juntos": "together", "una": "join", "tam": "sizes", "cabos": "cables", "juntou": "joined", "grupo": "group", "fundo": "depth", "prova_una": "test_join", "raiz_curta": "short_root", "acima": "above", "prova_atalho": "test_shortcut", "perguntas": "questions", "redes": "networks", "tem": "wired", "velho": "old", "quando_conecta": "when_connected", "ligados": "switched_on", "conectado": "connected"},
    quem="lia", pontes=[("Lição do Mundo 10: busca em largura", "World 10 lesson: breadth-first search", "#/licao/bfs-em-camadas")],
)
