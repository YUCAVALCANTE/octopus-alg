#!/usr/bin/env python3
"""Octopus.alg · conteúdo do jogo: os 12 mundos, as lições e os desafios dos mundos 01 a 04.

Fonte única do conteúdo jogável. Gera conteudo/mundos.json e conteudo/licoes/<id>.json:
    python3 ferramentas/gerar_conteudo.py            # grava os arquivos
    python3 ferramentas/gerar_conteudo.py --conferir # só confere se estão em dia (CI)

Uma lição tem cartões (uma ideia por tela, botão "Entendi") e exercícios (uma pergunta por tela, "Verificar").
Tipos de exercício lidos por js/jogo/licao.js:
    escolha   { pergunta, opcoes: [{texto, ok, fb}] }
    numero    { pergunta, valor, tol, unidade, erros: [{valor, fb}] }
    bancada   { pergunta, previsao?, bancada: {tipo, ...} }  (tipos em js/jogo/bancadas.js; vale quando a meta é cumprida)
Todo exercício tem pistas em degraus (a última é um exemplo resolvido) e uma explicação depois do acerto.
O desafio de cada mundo é a transferência: um caso novo, sem cartões.
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DEST = RAIZ / "conteudo"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from conteudo import ATOS  # noqa: E402  (os 12 mundos e as 48 aulas da ementa)


def P(pt, en):
    return {"pt": pt, "en": en}


def op(pt, en, ok=False, fb_pt="", fb_en=""):
    o = {"texto": P(pt, en), "ok": ok}
    if fb_pt:
        o["fb"] = P(fb_pt, fb_en)
    return o


def cartao(texto, titulo=None, quem=None, termo=None, codigo=None, bancada=None):
    c = {"texto": texto}
    if titulo:
        c["titulo"] = titulo
    if quem:
        c["quem"] = quem
    if termo:
        c["termo"] = {"termo": termo[0], "def": termo[1]}
    if codigo:
        c["codigo"] = codigo
    if bancada:
        c["bancada"] = bancada
    return c


def esc(pergunta, opcoes, pistas, explica, quem=None, codigo=None):
    e = {"tipo": "escolha", "pergunta": pergunta, "opcoes": opcoes, "pistas": pistas, "explicacao": explica}
    if quem:
        e["quem"] = quem
    if codigo:
        e["codigo"] = codigo
    return e


def num(pergunta, valor, pistas, explica, erros=(), tol=0, unidade=None, quem=None, codigo=None):
    e = {"tipo": "numero", "pergunta": pergunta, "valor": valor, "tol": tol, "erros": list(erros), "pistas": pistas, "explicacao": explica}
    if unidade:
        e["unidade"] = unidade
    if quem:
        e["quem"] = quem
    if codigo:
        e["codigo"] = codigo
    return e


def banc(pergunta, bancada, pistas, explica, previsao=None, quem=None):
    e = {"tipo": "bancada", "pergunta": pergunta, "bancada": bancada, "pistas": pistas, "explicacao": explica}
    if previsao:
        e["previsao"] = previsao
    if quem:
        e["quem"] = quem
    return e


def prev(pergunta, opcoes, certa, explica):
    return {"pergunta": pergunta, "opcoes": opcoes, "certa": certa, "explica": explica}


def erro(valor, pt, en):
    return {"valor": valor, "fb": P(pt, en)}


def linhas(*ls):
    """Pseudocódigo: cada linha é (recuo, pt, en)."""
    return [{"recuo": r, "texto": P(pt, en)} for r, pt, en in ls]


def passo(linha, vars_, pt, en):
    return {"linha": linha, "vars": dict(vars_), "nota": P(pt, en)}


# ---------- rastros gerados executando o algoritmo de verdade (nunca escritos à mão) ----------
def rastro_soma(ate):
    ps, v = [], {"total": None, "i": None}
    v["total"] = 0
    ps.append(passo(0, v, "total começa em 0.", "total starts at 0."))
    for i in range(1, ate + 1):
        v["i"] = i
        ps.append(passo(1, v, f"Volta com i = {i}.", f"Pass with i = {i}."))
        v["total"] += i
        ps.append(passo(2, v, f"total recebe total + i = {v['total']}.", f"total gets total + i = {v['total']}."))
    ps.append(passo(3, v, f"Mostra {v['total']}.", f"Shows {v['total']}."))
    return ps


def rastro_maior(lista):
    ps, v = [], {"maior": None, "x": None}
    v["maior"] = lista[0]
    ps.append(passo(0, v, f"maior começa com o primeiro registro, {lista[0]}.", f"maior starts with the first record, {lista[0]}."))
    for x in lista[1:]:
        v["x"] = x
        ps.append(passo(1, v, f"Próximo registro: x = {x}.", f"Next record: x = {x}."))
        if x > v["maior"]:
            ps.append(passo(2, v, f"{x} > {v['maior']}? Sim.", f"{x} > {v['maior']}? Yes."))
            v["maior"] = x
            ps.append(passo(3, v, f"maior agora é {x}.", f"maior is now {x}."))
        else:
            ps.append(passo(2, v, f"{x} > {v['maior']}? Não: maior continua {v['maior']}.", f"{x} > {v['maior']}? No: maior stays {v['maior']}."))
    ps.append(passo(4, v, f"Mostra {v['maior']}.", f"Shows {v['maior']}."))
    return ps


def rastro_pares(lista):
    ps, v = [], {"pares": None, "x": None}
    v["pares"] = 0
    ps.append(passo(0, v, "pares começa em 0.", "pares starts at 0."))
    for x in lista:
        v["x"] = x
        ps.append(passo(1, v, f"x = {x}.", f"x = {x}."))
        if x % 2 == 0:
            ps.append(passo(2, v, f"{x} é par.", f"{x} is even."))
            v["pares"] += 1
            ps.append(passo(3, v, f"pares sobe para {v['pares']}.", f"pares goes up to {v['pares']}."))
        else:
            ps.append(passo(2, v, f"{x} é ímpar: nada muda.", f"{x} is odd: nothing changes."))
    ps.append(passo(4, v, f"Mostra {v['pares']}.", f"Shows {v['pares']}."))
    return ps


def rastro_metades(n0):
    ps, v = [], {"n": n0, "vezes": None}
    v["vezes"] = 0
    ps.append(passo(0, v, "vezes começa em 0.", "vezes starts at 0."))
    while True:
        ps.append(passo(1, v, f"n = {v['n']} é maior que 1? {'Sim' if v['n'] > 1 else 'Não: o laço acaba'}.", f"Is n = {v['n']} greater than 1? {'Yes' if v['n'] > 1 else 'No: the loop ends'}."))
        if v["n"] <= 1:
            break
        v["n"] //= 2
        ps.append(passo(2, v, f"n cai pela metade: {v['n']}.", f"n is halved: {v['n']}."))
        v["vezes"] += 1
        ps.append(passo(3, v, f"vezes = {v['vezes']}.", f"vezes = {v['vezes']}."))
    ps.append(passo(4, v, f"Mostra {v['vezes']}.", f"Shows {v['vezes']}."))
    return ps


def rastro_binaria(lista, alvo):
    ps, v = [], {"ini": 0, "fim": len(lista) - 1, "meio": None, "lista[meio]": None}
    ps.append(passo(0, v, f"Procurar {alvo} entre as posições 0 e {len(lista) - 1}.", f"Look for {alvo} between positions 0 and {len(lista) - 1}."))
    while v["ini"] <= v["fim"]:
        ps.append(passo(1, v, f"ini = {v['ini']} ≤ fim = {v['fim']}: ainda há onde procurar.", f"ini = {v['ini']} ≤ fim = {v['fim']}: still somewhere to look."))
        v["meio"] = (v["ini"] + v["fim"]) // 2
        v["lista[meio]"] = lista[v["meio"]]
        ps.append(passo(2, v, f"meio = ({v['ini']} + {v['fim']}) div 2 = {v['meio']}; lá está {lista[v['meio']]}.", f"meio = ({v['ini']} + {v['fim']}) div 2 = {v['meio']}; it holds {lista[v['meio']]}."))
        if lista[v["meio"]] == alvo:
            ps.append(passo(3, v, f"Achou {alvo} na posição {v['meio']}.", f"Found {alvo} at position {v['meio']}."))
            return ps
        if lista[v["meio"]] < alvo:
            v["ini"] = v["meio"] + 1
            ps.append(passo(4, v, f"{lista[v['meio'] - 0]} < {alvo}: descarta a esquerda; ini = {v['ini']}.", f"{lista[v['meio']]} < {alvo}: discard the left; ini = {v['ini']}."))
        else:
            v["fim"] = v["meio"] - 1
            ps.append(passo(5, v, f"{lista[v['meio']]} > {alvo}: descarta a direita; fim = {v['fim']}.", f"{lista[v['meio']]} > {alvo}: discard the right; fim = {v['fim']}."))
    ps.append(passo(6, v, "Não achou.", "Not found."))
    return ps


def indice_passo(passos, var, valor):
    """Índice do primeiro passo em que var passa a valer valor (para pôr uma parada ali)."""
    ant = None
    for k, p in enumerate(passos):
        if p["vars"].get(var) == valor and ant != valor:
            return k
        ant = p["vars"].get(var)
    raise ValueError((var, valor))


Q = {"octo": "octo", "lia": "lia", "mora": "mora"}
ENTENDI = None

# ===================================================================================================
# MUNDO 01 · STEPS
# ===================================================================================================
COMPORTA = [  # na ordem certa
    {"texto": P("Ler o código na placa da comporta", "Read the code on the floodgate's plate"), "fb": P("Sem o código, não dá para girar a roda até o número certo. Ler vem antes de usar.", "Without the code you can't turn the wheel to the right number. Reading comes before using.")},
    {"texto": P("Girar a roda até o número do código", "Turn the wheel to the code's number"), "fb": P("A roda precisa estar no número certo antes de puxar a alavanca.", "The wheel must be on the right number before you pull the lever.")},
    {"texto": P("Puxar a alavanca", "Pull the lever"), "fb": P("A alavanca só abre se o código já estiver na roda.", "The lever only opens it if the code is already on the wheel.")},
    {"texto": P("Esperar a luz ficar verde", "Wait for the light to turn green"), "fb": P("Nadar antes da luz verde é perigoso: a comporta ainda está se abrindo.", "Swimming before the green light is dangerous: the gate is still opening.")},
    {"texto": P("Nadar pela comporta", "Swim through the floodgate"), "fb": P("Esse é o último passo: só depois que tudo estiver aberto.", "That is the last step: only once everything is open.")},
]

l_algoritmo = {
    "id": "o-que-e-um-algoritmo", "mundo": "01", "tipo": "licao", "minutos": 5, "quem": "octo",
    "titulo": P("O que é um algoritmo", "What an algorithm is"),
    "seo": {"slug": "o-que-e-algoritmo", "titulo": P("O que é um algoritmo: aula grátis com exemplos e exercícios", "What is an algorithm: free lesson with examples and exercises"),
            "descricao": P("Entenda o que é um algoritmo (entrada, passos precisos e saída), por que a ordem importa e por que todo algoritmo precisa terminar, praticando com cartões e uma comporta para abrir.",
                           "Understand what an algorithm is (input, precise steps and output), why order matters and why every algorithm must finish, practising with cards and a floodgate to open.")},
    "cartoes": [
        cartao(P("Bem-vindo ao arquivo submerso! As rotas entre as salas se perderam, e cada comporta só abre se alguém seguir as instruções certinho. Instruções certinhas, na computação, têm nome: **algoritmo**.",
                 "Welcome to the sunken archive! The routes between the rooms are lost, and each floodgate only opens if someone follows the instructions exactly. Exact instructions, in computing, have a name: **algorithm**."), quem="octo"),
        cartao(P("Um algoritmo é uma **sequência finita de passos precisos** que transforma uma **entrada** numa **saída**. Uma receita de bolo é quase um algoritmo: ingredientes (entrada), modo de preparo (passos) e o bolo (saída).",
                 "An algorithm is a **finite sequence of precise steps** that turns an **input** into an **output**. A cake recipe is almost an algorithm: ingredients (input), method (steps) and the cake (output)."),
               titulo=P("Entrada, passos, saída", "Input, steps, output"),
               termo=(P("Algoritmo", "Algorithm"), P("Sequência finita de passos precisos que leva de uma entrada a uma saída.", "A finite sequence of precise steps that goes from an input to an output."))),
        cartao(P("“Mexa um pouco” não serve para um computador: quanto é “um pouco”? Cada passo precisa ser **preciso**, sem ambiguidade, para que qualquer um que siga chegue ao mesmo resultado.",
                 "“Stir a little” won't do for a computer: how much is “a little”? Every step must be **precise**, with no ambiguity, so anyone who follows it reaches the same result."),
               titulo=P("Sem “mais ou menos”", "No “more or less”")),
        cartao(P("E todo algoritmo **termina**. Uma instrução como “repita: girar a roda” nunca para; falta dizer **até quando**.",
                 "And every algorithm **finishes**. An instruction like “repeat: turn the wheel” never stops; it is missing **until when**."), quem="mora",
               titulo=P("Ele precisa acabar", "It has to end")),
    ],
    "exercicios": [
        esc(P("Qual destas instruções é um algoritmo?", "Which of these instructions is an algorithm?"), [
            op("Organize o arquivo do jeito que achar melhor.", "Organize the archive however you think best.", False, "Não diz os passos: cada pessoa faria de um jeito.", "It doesn't say the steps: each person would do it differently."),
            op("Pegue a primeira ficha; se o código for menor que 100, guarde na gaveta A, senão na B; repita até acabarem as fichas.", "Take the first card; if the code is below 100, file it in drawer A, otherwise in B; repeat until the cards run out.", True, "Passos precisos, uma decisão clara e um fim: acaba quando não há mais fichas.", "Precise steps, a clear decision and an end: it stops when there are no more cards."),
            op("Deixe o arquivo bonito.", "Make the archive look nice.", False, "“Bonito” é opinião, não um passo preciso.", "“Nice” is an opinion, not a precise step.")],
            [P("Procure passos que qualquer pessoa seguiria do mesmo jeito.", "Look for steps that anyone would follow the same way."),
             P("Um algoritmo também precisa dizer quando parar.", "An algorithm also needs to say when to stop."),
             P("Exemplo resolvido: “se o código for menor que 100…” é uma decisão precisa e “até acabarem as fichas” é o fim. Essa é a alternativa.", "Worked example: “if the code is below 100…” is a precise decision and “until the cards run out” is the end. That's the answer.")],
            P("Algoritmo = passos precisos + fim garantido.", "Algorithm = precise steps + a guaranteed end.")),
        esc(P("Lia quer pôr as fichas em ordem crescente de código. Qual é a **entrada** e qual é a **saída** desse algoritmo?", "Lia wants to put the cards in ascending code order. What is the **input** and what is the **output** of this algorithm?"), [
            op("Entrada: as fichas bagunçadas. Saída: as mesmas fichas em ordem.", "Input: the jumbled cards. Output: the same cards in order.", True, "Isso: entra o que o algoritmo recebe, sai o que ele entrega.", "Right: in goes what the algorithm receives, out comes what it delivers."),
            op("Entrada: a ordem crescente. Saída: as fichas.", "Input: ascending order. Output: the cards.", False, "A ordem crescente é o objetivo, não o que o algoritmo recebe.", "Ascending order is the goal, not what the algorithm receives."),
            op("Não tem entrada: Lia já sabe a ordem.", "There's no input: Lia already knows the order.", False, "Sem fichas para receber, não haveria nada para ordenar.", "Without cards to receive, there would be nothing to sort.")],
            [P("O que Lia tem nas mãos antes de começar?", "What does Lia hold before she starts?"),
             P("O que ela quer ter quando terminar?", "What does she want to have when she finishes?"),
             P("Exemplo resolvido: antes, fichas fora de ordem (entrada); depois, as mesmas fichas em ordem (saída).", "Worked example: before, cards out of order (input); after, the same cards in order (output).")],
            P("Para entender qualquer algoritmo, pergunte primeiro: o que entra e o que sai?", "To understand any algorithm, first ask: what goes in and what comes out?"), quem="lia"),
        banc(P("A comporta 1 está fechada. Ponha as instruções na ordem certa para Octo passar.", "Floodgate 1 is closed. Put the instructions in the right order so Octo can get through."),
             {"tipo": "ordenar", "cartoes": COMPORTA, "embaralho": [2, 4, 0, 3, 1]},
             [P("Comece pelo que precisa ser descoberto antes de qualquer coisa.", "Start with what must be found out before anything else."),
              P("A alavanca só funciona com a roda no número certo.", "The lever only works with the wheel on the right number."),
              P("Exemplo resolvido: ler o código → girar a roda → puxar a alavanca → esperar a luz verde → nadar.", "Worked example: read the code → turn the wheel → pull the lever → wait for the green light → swim.")],
             P("Mesmos passos em outra ordem dão outro resultado (ou nenhum). A ordem faz parte do algoritmo.", "The same steps in another order give a different result (or none). Order is part of the algorithm."),
             previsao=prev(P("Se Octo puxar a alavanca antes de girar a roda, o que acontece?", "If Octo pulls the lever before turning the wheel, what happens?"),
                           [P("A comporta abre do mesmo jeito", "The gate opens anyway"), P("Nada: a roda ainda não está no código", "Nothing: the wheel isn't on the code yet"), P("A roda gira sozinha", "The wheel turns by itself")], 1,
                           P("Os passos dependem uns dos outros: a alavanca usa o que a roda preparou.", "The steps depend on each other: the lever uses what the wheel prepared."))),
        esc(P("Lia escreveu para a comporta 2: “Repita: girar a roda um clique.” O que está faltando?", "Lia wrote for floodgate 2: “Repeat: turn the wheel one click.” What is missing?"), [
            op("Nada, está perfeito.", "Nothing, it's perfect.", False, "Do jeito que está, Octo giraria a roda para sempre.", "As it stands, Octo would turn the wheel forever."),
            op("Dizer quando parar, por exemplo “até a roda mostrar o código”.", "Saying when to stop, for example “until the wheel shows the code”.", True, "Isso: sem condição de parada, não é algoritmo, porque não termina.", "Right: without a stop condition it isn't an algorithm, because it never ends."),
            op("Girar dois cliques por vez.", "Turning two clicks at a time.", False, "Mais rápido, mas continua sem fim.", "Faster, but still endless.")],
            [P("O que acontece depois do centésimo clique?", "What happens after the hundredth click?"),
             P("Toda repetição precisa de um “até quando”.", "Every repetition needs an “until when”."),
             P("Exemplo resolvido: “repita até a roda mostrar o código: girar um clique”. Agora há um fim.", "Worked example: “repeat until the wheel shows the code: turn one click”. Now there is an end.")],
            P("Repetição sem condição de parada é laço infinito: o programa trava.", "A repetition without a stop condition is an infinite loop: the program hangs."), quem="lia"),
    ],
    "diario": P("Algoritmo: entrada → passos precisos, em ordem → saída, e sempre termina.", "Algorithm: input → precise steps, in order → output, and it always finishes."),
}

l_estruturas = {
    "id": "sequencia-condicao-repeticao", "mundo": "01", "tipo": "licao", "minutos": 6, "quem": "octo",
    "titulo": P("Sequência, condição e repetição", "Sequence, condition and repetition"),
    "seo": {"slug": "sequencia-condicao-repeticao", "titulo": P("Sequência, condição e repetição: lógica de algoritmos grátis", "Sequence, condition and repetition: free algorithm logic lesson"),
            "descricao": P("Aprenda as três estruturas de todo algoritmo (sequência, condição com se/senão e repetição com laços) e a ler pseudocódigo, com exercícios interativos e sem precisar programar.",
                           "Learn the three building blocks of every algorithm (sequence, if/else conditions and loops) and how to read pseudocode, with interactive exercises and no coding required.")},
    "cartoes": [
        cartao(P("Todo algoritmo, do mais simples ao do GPS, é montado com só três peças: **sequência** (um passo depois do outro), **condição** (escolher um caminho) e **repetição** (fazer de novo).",
                 "Every algorithm, from the simplest to your GPS, is built from just three pieces: **sequence** (one step after another), **condition** (choosing a path) and **repetition** (doing it again)."), quem="octo",
               titulo=P("Três peças", "Three pieces")),
        cartao(P("A condição pergunta algo que é verdadeiro ou falso e escolhe um caminho. As linhas com recuo pertencem ao “se” ou ao “senão”.",
                 "A condition asks something that is true or false and picks a path. The indented lines belong to the “if” or the “else”."),
               titulo=P("Condição: se… senão", "Condition: if… else"),
               codigo=linhas((0, "se a luz está verde:", "if the light is green:"), (1, "nadar", "swim"), (0, "senão:", "else:"), (1, "esperar", "wait")),
               termo=(P("Condição", "Condition"), P("Pergunta de sim ou não que decide qual caminho o algoritmo segue.", "A yes-or-no question that decides which path the algorithm takes."))),
        cartao(P("A repetição (o **laço**) roda o mesmo bloco várias vezes: um número fixo de vezes ou enquanto uma condição for verdadeira.",
                 "Repetition (the **loop**) runs the same block several times: a fixed number of times or while a condition is true."),
               titulo=P("Repetição: o laço", "Repetition: the loop"),
               codigo=linhas((0, "repita 3 vezes:", "repeat 3 times:"), (1, "girar a roda 2 cliques", "turn the wheel 2 clicks")),
               termo=(P("Laço", "Loop"), P("Bloco de passos que se repete um número de vezes ou enquanto uma condição valer.", "A block of steps that repeats a number of times or while a condition holds."))),
        cartao(P("Esse jeito de escrever, meio português, meio programa, se chama **pseudocódigo**. Ele mostra a ideia sem se prender a uma linguagem. Python, JavaScript ou Rust são só jeitos diferentes de escrever a mesma ideia.",
                 "This way of writing, half English, half program, is called **pseudocode**. It shows the idea without tying it to one language. Python, JavaScript or Rust are just different ways of writing the same idea."), quem="mora",
               titulo=P("Pseudocódigo", "Pseudocode"),
               termo=(P("Pseudocódigo", "Pseudocode"), P("Descrição de um algoritmo em linguagem quase natural, sem as regras de uma linguagem de programação.", "A description of an algorithm in near-natural language, without a programming language's rules."))),
    ],
    "exercicios": [
        num(P("Quantos cliques a roda dá no total?", "How many clicks does the wheel turn in total?"), 6,
            [P("O bloco de dentro roda uma vez por repetição.", "The inner block runs once per repetition."),
             P("São 3 repetições de 2 cliques.", "That's 3 repetitions of 2 clicks."),
             P("Exemplo resolvido: 2 + 2 + 2 = 3 × 2 = **6** cliques.", "Worked example: 2 + 2 + 2 = 3 × 2 = **6** clicks.")],
            P("Laço que repete k vezes um bloco de c passos faz k × c passos.", "A loop repeating a block of c steps k times does k × c steps."),
            erros=[erro(2, "2 é só uma volta. O laço repete 3 vezes.", "2 is just one pass. The loop repeats 3 times."), erro(5, "Somou 3 + 2. Cada uma das 3 voltas tem 2 cliques: multiplique.", "You added 3 + 2. Each of the 3 passes has 2 clicks: multiply.")],
            codigo=linhas((0, "repita 3 vezes:", "repeat 3 times:"), (1, "girar a roda 2 cliques", "turn the wheel 2 clicks"))),
        esc(P("A luz está **vermelha**. O que Octo faz?", "The light is **red**. What does Octo do?"), [
            op("Nada", "Swim", False, "Nadar é o caminho do “se”, que só vale com luz verde.", "Swimming is the “if” path, which only applies with a green light."),
            op("Espera", "Wait", True, "A condição “luz está verde” é falsa, então vale o bloco do “senão”.", "The condition “light is green” is false, so the “else” block runs."),
            op("Nada e depois espera", "Swim and then wait", False, "Só um dos dois blocos roda, nunca os dois.", "Only one of the two blocks runs, never both.")],
            [P("A pergunta da condição é verdadeira ou falsa agora?", "Is the condition's question true or false now?"),
             P("Falso leva para o “senão”.", "False leads to the “else”."),
             P("Exemplo resolvido: “a luz está verde?” Não. Então pula o “nadar” e executa o “esperar”.", "Worked example: “is the light green?” No. So skip “swim” and run “wait”.")],
            P("Numa condição, roda um caminho ou o outro, nunca os dois.", "In a condition, one path or the other runs, never both."),
            codigo=linhas((0, "se a luz está verde:", "if the light is green:"), (1, "nadar", "swim"), (0, "senão:", "else:"), (1, "esperar", "wait"))),
        banc(P("Monte o algoritmo de Mora para conferir uma gaveta. Os recuos mostram o que fica dentro do laço e da condição.", "Build Mora's algorithm for checking a drawer. The indents show what goes inside the loop and the condition."),
             {"tipo": "ordenar", "embaralho": [3, 0, 4, 2, 1], "cartoes": [
                 {"texto": P("para cada ficha da gaveta:", "for each card in the drawer:"), "fb": P("O laço vem primeiro: tudo que está recuado roda uma vez para cada ficha.", "The loop comes first: everything indented runs once per card.")},
                 {"texto": P("ler o código da ficha", "read the card's code"), "recuo": 1, "fb": P("Antes de comparar o código, é preciso lê-lo.", "Before comparing the code, you have to read it.")},
                 {"texto": P("se o código não bate com a etiqueta:", "if the code doesn't match the label:"), "recuo": 1, "fb": P("A pergunta vem depois de ler o código.", "The question comes after reading the code.")},
                 {"texto": P("separar a ficha", "set the card aside"), "recuo": 2, "fb": P("Separar só acontece quando a condição é verdadeira: fica dentro do “se”.", "Setting aside only happens when the condition is true: it goes inside the “if”.")},
                 {"texto": P("avisar quantas fichas foram separadas", "report how many cards were set aside"), "fb": P("Avisar é depois do laço inteiro, uma vez só (não tem recuo).", "Reporting comes after the whole loop, just once (no indent).")}]},
             [P("O que roda uma vez só fica sem recuo.", "What runs only once has no indent."),
              P("Ler vem antes de perguntar; separar só dentro do “se”.", "Reading comes before asking; setting aside only inside the “if”."),
              P("Exemplo resolvido: para cada ficha → ler o código → se não bate → separar → (fora do laço) avisar.", "Worked example: for each card → read the code → if it doesn't match → set aside → (outside the loop) report.")],
             P("Sequência, laço e condição juntos já resolvem muita coisa. O recuo diz quem está dentro de quem.", "Sequence, loop and condition together already solve a lot. The indent tells you what is inside what."), quem="mora"),
        esc(P("Qual peça você usaria para “conferir as 50 gavetas do corredor”?", "Which piece would you use to “check the 50 drawers in the corridor”?"), [
            op("Só sequência, escrevendo 50 linhas", "Just sequence, writing 50 lines", False, "Funciona, mas é enorme e frágil: e se forem 5.000 gavetas?", "It works, but it's huge and fragile: what if there were 5,000 drawers?"),
            op("Repetição: um laço que roda uma vez para cada gaveta", "Repetition: a loop that runs once per drawer", True, "O laço escreve o passo uma vez e repete quantas vezes precisar.", "The loop writes the step once and repeats it as many times as needed."),
            op("Condição", "Condition", False, "A condição escolhe caminhos; para fazer de novo, é o laço.", "A condition picks paths; to do it again, it's the loop.")],
            [P("A mesma ação, muitas vezes…", "The same action, many times…"),
             P("Que peça serve para “fazer de novo”?", "Which piece is for “doing it again”?"),
             P("Exemplo resolvido: “para cada gaveta do corredor: conferir” é um laço de 50 voltas.", "Worked example: “for each drawer in the corridor: check” is a 50-pass loop.")],
            P("Repetiu a mesma ação? É hora de um laço.", "Repeating the same action? Time for a loop.")),
    ],
    "diario": P("Três peças: sequência (em ordem), condição (se/senão, só um caminho) e repetição (laço com fim). O recuo mostra o que fica dentro.", "Three pieces: sequence (in order), condition (if/else, one path only) and repetition (a loop with an end). Indentation shows what is inside."),
}

COD_SOMA = linhas((0, "total ← 0", "total ← 0"), (0, "para i de 1 até 4:", "for i from 1 to 4:"), (1, "total ← total + i", "total ← total + i"), (0, "mostre total", "show total"))
R_SOMA = rastro_soma(4)
l_rastrear = {
    "id": "rastrear-estados", "mundo": "01", "tipo": "licao", "minutos": 7, "quem": "octo",
    "titulo": P("Rastrear estados com uma tabela", "Tracing states with a table"),
    "seo": {"slug": "teste-de-mesa", "titulo": P("Teste de mesa: como rastrear variáveis num algoritmo (aula grátis)", "Desk checking: how to trace variables in an algorithm (free lesson)"),
            "descricao": P("Aprenda a fazer teste de mesa: acompanhar o valor de cada variável linha a linha, prever o resultado de um laço e achar erros como a troca de variáveis, com um rastreador interativo.",
                           "Learn desk checking: follow each variable's value line by line, predict a loop's result and spot bugs like the variable swap, with an interactive tracer.")},
    "cartoes": [
        cartao(P("Uma **variável** é uma gaveta com etiqueta: guarda um valor que pode mudar. A seta **←** quer dizer “guarde”: `total ← 0` coloca 0 na gaveta total.",
                 "A **variable** is a labelled drawer: it holds a value that can change. The arrow **←** means “store”: `total ← 0` puts 0 in the drawer total."), quem="octo",
               titulo=P("Gavetas com etiqueta", "Labelled drawers"),
               termo=(P("Variável", "Variable"), P("Nome que guarda um valor; o valor pode mudar enquanto o algoritmo roda.", "A name that holds a value; the value can change while the algorithm runs."))),
        cartao(P("`total ← total + i` parece estranho, mas lê-se da direita para a esquerda: pegue o valor atual de total, some i e guarde o resultado de volta em total.",
                 "`total ← total + i` looks odd, but read it right to left: take total's current value, add i and store the result back in total."),
               titulo=P("Lendo da direita para a esquerda", "Reading right to left")),
        cartao(P("Para saber o que um algoritmo faz sem computador, faça um **teste de mesa**: uma tabela com uma coluna por variável e uma linha por passo. É o jeito mais confiável de prever (e de achar erros).",
                 "To know what an algorithm does without a computer, do a **desk check**: a table with one column per variable and one row per step. It is the most reliable way to predict (and to find bugs)."), quem="mora",
               titulo=P("Teste de mesa", "Desk check"),
               termo=(P("Teste de mesa", "Desk check"), P("Executar um algoritmo à mão, anotando o valor das variáveis a cada passo.", "Running an algorithm by hand, writing down the variables' values at each step."))),
    ],
    "exercicios": [
        banc(P("Rastreie o algoritmo passo a passo. Em alguns pontos, Octo vai pedir para você prever o valor antes de ver.", "Trace the algorithm step by step. At some points, Octo will ask you to predict the value before seeing it."),
             {"tipo": "rastrear", "codigo": COD_SOMA, "variaveis": ["total", "i"], "passos": R_SOMA,
              "paradas": [{"passo": indice_passo(R_SOMA, "total", 3), "var": "total", "valor": 3, "fb": P("Na volta com i = 2, total era 1. Some: 1 + 2.", "On the pass with i = 2, total was 1. Add: 1 + 2.")},
                          {"passo": indice_passo(R_SOMA, "total", 10), "var": "total", "valor": 10, "fb": P("total era 6 e i agora é 4: 6 + 4.", "total was 6 and i is now 4: 6 + 4.")}]},
             [P("Olhe a tabela: qual é o valor de total antes da linha 3?", "Look at the table: what is total before line 3?"),
              P("Cada volta soma o i daquela volta.", "Each pass adds that pass's i."),
              P("Exemplo resolvido: 0 → 1 → 3 → 6 → 10. O algoritmo mostra 10 = 1 + 2 + 3 + 4.", "Worked example: 0 → 1 → 3 → 6 → 10. The algorithm shows 10 = 1 + 2 + 3 + 4.")],
             P("Rastrear é prever o futuro do algoritmo, uma linha de cada vez.", "Tracing is predicting the algorithm's future, one line at a time.")),
        num(P("Se o laço fosse **de 1 até 6**, o que o algoritmo mostraria?", "If the loop went **from 1 to 6**, what would the algorithm show?"), 21,
            [P("Continue de onde parou: depois do 4, total era 10.", "Carry on from where it stopped: after 4, total was 10."),
             P("Faltam as voltas com i = 5 e i = 6.", "The passes with i = 5 and i = 6 are left."),
             P("Exemplo resolvido: 10 + 5 = 15; 15 + 6 = **21**.", "Worked example: 10 + 5 = 15; 15 + 6 = **21**.")],
            P("1 + 2 + … + n tem um atalho: n × (n + 1) ÷ 2. Para n = 6: 6 × 7 ÷ 2 = 21.", "1 + 2 + … + n has a shortcut: n × (n + 1) ÷ 2. For n = 6: 6 × 7 ÷ 2 = 21."),
            erros=[erro(15, "15 é até 5. Falta a volta com i = 6.", "15 is up to 5. The pass with i = 6 is missing."), erro(6, "6 é o último i, não o total acumulado.", "6 is the last i, not the accumulated total.")],
            codigo=linhas((0, "total ← 0", "total ← 0"), (0, "para i de 1 até 6:", "for i from 1 to 6:"), (1, "total ← total + i", "total ← total + i"), (0, "mostre total", "show total"))),
        esc(P("Lia quer **trocar** os valores de a e b. Depois destas linhas, quanto valem a e b?", "Lia wants to **swap** a and b. After these lines, what are a and b?"), [
            op("a = 8 e b = 3", "a = 8 and b = 3", False, "Era o que Lia queria, mas rastreie: quando b ← a roda, a já vale 8.", "That's what Lia wanted, but trace it: when b ← a runs, a is already 8."),
            op("a = 8 e b = 8", "a = 8 and b = 8", True, "O 3 se perdeu na linha 3. Para trocar, guarde uma cópia antes: aux ← a; a ← b; b ← aux.", "The 3 was lost on line 3. To swap, keep a copy first: aux ← a; a ← b; b ← aux."),
            op("a = 3 e b = 3", "a = 3 and b = 3", False, "Na linha 3, a recebe o valor de b, que é 8.", "On line 3, a gets b's value, which is 8.")],
            [P("Anote a e b depois de cada linha.", "Write down a and b after each line."),
             P("Depois da linha 3, quanto vale a?", "After line 3, what is a?"),
             P("Exemplo resolvido: a=3,b=8 → (a ← b) a=8,b=8 → (b ← a) a=8,b=8. O 3 sumiu.", "Worked example: a=3,b=8 → (a ← b) a=8,b=8 → (b ← a) a=8,b=8. The 3 is gone.")],
            P("Guardar um valor apaga o anterior. O teste de mesa pega esse tipo de erro antes do computador.", "Storing a value erases the previous one. A desk check catches this kind of bug before the computer does."), quem="lia",
            codigo=linhas((0, "a ← 3", "a ← 3"), (0, "b ← 8", "b ← 8"), (0, "a ← b", "a ← b"), (0, "b ← a", "b ← a"))),
    ],
    "diario": P("Teste de mesa: uma coluna por variável, uma linha por passo. ← guarda e apaga o valor antigo; leia da direita para a esquerda.", "Desk check: one column per variable, one row per step. ← stores and erases the old value; read right to left."),
}

COD_MAIOR = linhas((0, "maior ← primeiro registro", "maior ← first record"), (0, "para cada x nos outros registros:", "for each x in the other records:"), (1, "se x > maior:", "if x > maior:"), (2, "maior ← x", "maior ← x"), (0, "mostre maior", "show maior"))
R_MAIOR = rastro_maior([4, 9, 2, 7])
l_invariante = {
    "id": "invariantes", "mundo": "01", "tipo": "licao", "minutos": 6, "quem": "mora",
    "titulo": P("Invariantes: o que continua verdadeiro", "Invariants: what stays true"),
    "seo": {"slug": "invariante-de-laco", "titulo": P("Invariante de laço: como saber que um algoritmo funciona (aula grátis)", "Loop invariant: how to know an algorithm works (free lesson)"),
            "descricao": P("Entenda o que é invariante de laço, como ele explica por que um algoritmo está certo e como garantir que um laço termina, rastreando o algoritmo do maior valor.",
                           "Understand what a loop invariant is, how it explains why an algorithm is correct and how to make sure a loop ends, tracing the largest-value algorithm.")},
    "cartoes": [
        cartao(P("Rastrear mostra o que acontece com **uma** entrada. Mas como ter certeza de que funciona para **todas**? Mora tem um truque: procurar uma frase que continua verdadeira a cada volta do laço.",
                 "Tracing shows what happens with **one** input. But how can you be sure it works for **all** of them? Mora has a trick: look for a sentence that stays true on every pass of the loop."), quem="mora",
               titulo=P("Uma entrada não basta", "One input is not enough")),
        cartao(P("Essa frase é o **invariante**. No algoritmo do maior: “maior guarda o maior valor visto **até agora**”. Vale no começo (só vimos um), continua valendo a cada volta e, quando o laço acaba, “até agora” vira “de todos”.",
                 "That sentence is the **invariant**. In the largest-value algorithm: “maior holds the largest value seen **so far**”. It holds at the start (we have seen only one), keeps holding on each pass and, when the loop ends, “so far” becomes “of all”."),
               titulo=P("O invariante", "The invariant"), codigo=COD_MAIOR,
               termo=(P("Invariante", "Invariant"), P("Afirmação que é verdadeira antes de cada volta do laço; no fim, ela garante o resultado.", "A statement that is true before every pass of the loop; at the end, it guarantees the result."))),
        cartao(P("E para terminar, algo precisa **avançar** a cada volta até o limite: aqui, cada volta consome um registro, e os registros acabam.",
                 "And to finish, something must **advance** on every pass towards a limit: here, each pass uses up one record, and the records run out."), quem="octo",
               titulo=P("Avançar até acabar", "Advance until it ends")),
    ],
    "exercicios": [
        banc(P("Rastreie o algoritmo do maior com os registros 4, 9, 2 e 7.", "Trace the largest-value algorithm with the records 4, 9, 2 and 7."),
             {"tipo": "rastrear", "codigo": COD_MAIOR, "variaveis": ["maior", "x"], "passos": R_MAIOR,
              "paradas": [{"passo": indice_passo(R_MAIOR, "maior", 9), "var": "maior", "valor": 9, "fb": P("9 é maior que 4, então maior passa a ser 9.", "9 is larger than 4, so maior becomes 9.")}]},
             [P("Compare x com maior em cada volta.", "Compare x with maior on each pass."),
              P("Só troca quando x é maior.", "It only changes when x is larger."),
              P("Exemplo resolvido: 4 → (9 > 4) 9 → (2 > 9? não) 9 → (7 > 9? não) 9.", "Worked example: 4 → (9 > 4) 9 → (2 > 9? no) 9 → (7 > 9? no) 9.")],
             P("Em cada linha da tabela, maior era mesmo o maior visto até ali: esse é o invariante em ação.", "On every row of the table, maior really was the largest seen so far: that is the invariant at work.")),
        esc(P("Qual frase é verdadeira **antes de cada volta** do laço desse algoritmo?", "Which sentence is true **before every pass** of this algorithm's loop?"), [
            op("maior é o maior de todos os registros", "maior is the largest of all records", False, "No começo, maior é 4, e 9 ainda nem foi visto. Só vira verdade no fim.", "At the start, maior is 4, and 9 hasn't even been seen. It only becomes true at the end."),
            op("maior é o maior entre os registros já vistos", "maior is the largest among the records seen so far", True, "Isso: vale no começo, continua valendo e, no fim, “já vistos” são todos.", "Right: it holds at the start, keeps holding and, at the end, “seen so far” means all of them."),
            op("maior é sempre igual a x", "maior always equals x", False, "Quando x = 2, maior continua 9.", "When x = 2, maior stays 9.")],
            [P("Teste cada frase na primeira linha da tabela.", "Test each sentence on the first row of the table."),
             P("Uma das frases só vale no final.", "One of the sentences only holds at the end."),
             P("Exemplo resolvido: antes da volta com x = 2, maior = 9 e já vimos 4 e 9. “Maior dos já vistos” vale; “maior de todos” ainda não dá para saber.", "Worked example: before the pass with x = 2, maior = 9 and we have seen 4 and 9. “Largest seen so far” holds; “largest of all” can't be known yet.")],
            P("Invariante bom: vale no começo, sobrevive a cada volta e, no fim, vira exatamente o que queremos.", "A good invariant: true at the start, survives every pass and, at the end, becomes exactly what we want."), quem="mora"),
        esc(P("Lia escreveu: `enquanto n > 0: mostre n`. O que vai acontecer com n = 3?", "Lia wrote: `while n > 0: show n`. What will happen with n = 3?"), [
            op("Mostra 3, 2, 1 e para", "Shows 3, 2, 1 and stops", False, "Nada diminui n: ele continua 3 para sempre.", "Nothing decreases n: it stays 3 forever."),
            op("Mostra 3 para sempre: falta n ← n − 1 dentro do laço", "Shows 3 forever: n ← n − 1 is missing inside the loop", True, "Sem avançar em direção ao fim, o laço não termina.", "Without advancing towards the end, the loop never finishes."),
            op("Não mostra nada", "Shows nothing", False, "3 > 0 é verdadeiro, então entra no laço.", "3 > 0 is true, so it enters the loop.")],
            [P("O que muda n dentro do laço?", "What changes n inside the loop?"),
             P("Se nada muda, a condição muda?", "If nothing changes, does the condition change?"),
             P("Exemplo resolvido: n continua 3, “3 > 0” é sempre verdadeiro: laço infinito. Com n ← n − 1, mostra 3, 2, 1 e para.", "Worked example: n stays 3, “3 > 0” is always true: infinite loop. With n ← n − 1, it shows 3, 2, 1 and stops.")],
            P("Para provar que termina: aponte o que avança a cada volta e o limite onde ele para.", "To prove it ends: point to what advances on each pass and the limit where it stops."), quem="lia"),
    ],
    "diario": P("Invariante: frase verdadeira antes de cada volta; no fim, ela é o resultado. Terminação: algo avança a cada volta até um limite.", "Invariant: a sentence true before every pass; at the end, it is the result. Termination: something advances each pass towards a limit."),
}

COD_PARES = linhas((0, "pares ← 0", "pares ← 0"), (0, "para cada x em [3, 8, 6, 1, 4]:", "for each x in [3, 8, 6, 1, 4]:"), (1, "se x é par:", "if x is even:"), (2, "pares ← pares + 1", "pares ← pares + 1"), (0, "mostre pares", "show pares"))
R_PARES = rastro_pares([3, 8, 6, 1, 4])
COD_METADES = linhas((0, "vezes ← 0", "vezes ← 0"), (0, "enquanto n > 1:", "while n > 1:"), (1, "n ← n div 2", "n ← n div 2"), (1, "vezes ← vezes + 1", "vezes ← vezes + 1"), (0, "mostre vezes", "show vezes"))
d_steps = {
    "id": "desafio-comporta-mestra", "mundo": "01", "tipo": "desafio", "minutos": 6, "quem": "mora",
    "titulo": P("Desafio: a comporta mestra", "Challenge: the master floodgate"),
    "exercicios": [
        banc(P("A comporta mestra só abre com o número de fichas pares. Rastreie e preveja.", "The master floodgate only opens with the number of even cards. Trace it and predict."),
             {"tipo": "rastrear", "codigo": COD_PARES, "variaveis": ["pares", "x"], "passos": R_PARES,
              "paradas": [{"passo": indice_passo(R_PARES, "pares", 2), "var": "pares", "valor": 2, "fb": P("8 e 6 são pares: duas contagens até aqui.", "8 and 6 are even: two counts so far.")},
                          {"passo": indice_passo(R_PARES, "pares", 3), "var": "pares", "valor": 3, "fb": P("4 também é par: some mais um.", "4 is even too: add one more.")}]},
             [P("Par é o que dá resto 0 na divisão por 2.", "Even means remainder 0 when divided by 2."),
              P("3 e 1 são ímpares: não contam.", "3 and 1 are odd: they don't count."),
              P("Exemplo resolvido: 8, 6 e 4 são pares → pares = 3.", "Worked example: 8, 6 and 4 are even → pares = 3.")],
             P("Contador dentro de uma condição: soma só quando a pergunta é verdadeira.", "A counter inside a condition: it only adds when the question is true.")),
        num(P("Com **n = 16**, o que este algoritmo mostra?", "With **n = 16**, what does this algorithm show?"), 4,
            [P("“div” é a divisão inteira: 7 div 2 = 3.", "“div” is integer division: 7 div 2 = 3."),
             P("Faça a tabela: 16, 8, 4, …", "Make the table: 16, 8, 4, …"),
             P("Exemplo resolvido: 16 → 8 → 4 → 2 → 1: quatro divisões. Mostra **4**.", "Worked example: 16 → 8 → 4 → 2 → 1: four halvings. It shows **4**.")],
            P("Contar quantas vezes dá para dividir por 2 até chegar em 1 é o logaritmo na base 2. Ele volta no mundo 02 e é o segredo da busca binária.", "Counting how many times you can halve until you reach 1 is the base-2 logarithm. It comes back in world 02 and is the secret of binary search."),
            erros=[erro(5, "Contou também o 16. Conte as divisões (as setas), não os números.", "You also counted the 16. Count the halvings (the arrows), not the numbers."), erro(8, "8 é o n depois da primeira volta, não o número de voltas.", "8 is n after the first pass, not the number of passes.")],
            codigo=COD_METADES),
        banc(P("Monte o algoritmo que acende as luzes do corredor só nas salas com gente.", "Build the algorithm that turns on the corridor lights only in rooms with someone inside."),
             {"tipo": "ordenar", "embaralho": [2, 4, 0, 1, 3], "cartoes": [
                 {"texto": P("para cada sala do corredor:", "for each room in the corridor:"), "fb": P("Tudo o que se repete por sala fica dentro deste laço.", "Everything repeated per room goes inside this loop.")},
                 {"texto": P("olhar o sensor da sala", "check the room's sensor"), "recuo": 1, "fb": P("Primeiro olhar o sensor, depois decidir.", "First check the sensor, then decide.")},
                 {"texto": P("se o sensor detecta alguém:", "if the sensor detects someone:"), "recuo": 1, "fb": P("A decisão usa o que o sensor mostrou.", "The decision uses what the sensor showed.")},
                 {"texto": P("acender a luz", "turn on the light"), "recuo": 2, "fb": P("Só acende dentro do “se”.", "It only lights up inside the “if”.")},
                 {"texto": P("registrar a ronda no diário", "log the round in the journal"), "fb": P("Registrar a ronda é uma vez, depois do laço.", "Logging the round happens once, after the loop.")}]},
             [P("Laço por fora, condição por dentro.", "Loop outside, condition inside."),
              P("O que acontece uma vez só não tem recuo.", "What happens only once has no indent."),
              P("Exemplo resolvido: para cada sala → olhar o sensor → se detecta → acender → (fora) registrar.", "Worked example: for each room → check the sensor → if it detects → turn on → (outside) log.")],
             P("Você montou e rastreou algoritmos com sequência, condição e repetição. A comporta mestra se abre!", "You built and traced algorithms with sequence, condition and repetition. The master floodgate opens!")),
    ],
}

# ===================================================================================================
# MUNDO 02 · COST
# ===================================================================================================
COD_DUAS = [{"nome": P("Rotina da Lia: conferir etiquetas", "Lia's routine: check labels"), "cor": "turq",
             "texto": P("para cada registro r:\n    conferir a etiqueta de r", "for each record r:\n    check r's label")},
            {"nome": P("Rotina do Octo: comparar pares", "Octo's routine: compare pairs"), "cor": "rosa",
             "texto": P("para cada registro a:\n    para cada registro b:\n        comparar a com b", "for each record a:\n    for each record b:\n        compare a with b")}]
ROT_DUAS = [{"nome": P("Conferir etiquetas", "Check labels"), "formula": "n", "cor": "turq"}, {"nome": P("Comparar pares", "Compare pairs"), "formula": "n2", "cor": "rosa"}]

l_contar = {
    "id": "contar-passos", "mundo": "02", "tipo": "licao", "minutos": 6, "quem": "octo",
    "titulo": P("Contar passos, não segundos", "Count steps, not seconds"),
    "seo": {"slug": "contar-operacoes-de-um-algoritmo", "titulo": P("Como medir a eficiência de um algoritmo contando operações (aula grátis)", "How to measure an algorithm's efficiency by counting operations (free lesson)"),
            "descricao": P("Entenda por que algoritmos são comparados pelo número de operações e não pelos segundos, o que é o tamanho da entrada n e como um laço dentro de outro multiplica o trabalho.",
                           "Understand why algorithms are compared by number of operations and not seconds, what the input size n is and how a loop inside another multiplies the work.")},
    "cartoes": [
        cartao(P("O arquivo cresce todo dia. Uma rotina que hoje termina num piscar pode virar uma espera de horas quando houver mil vezes mais registros. Como saber antes?",
                 "The archive grows every day. A routine that finishes in a blink today may become hours of waiting when there are a thousand times more records. How can we know in advance?"), quem="octo",
               titulo=P("O arquivo cresce", "The archive grows")),
        cartao(P("Cronometrar não serve: o mesmo algoritmo leva 2 segundos num tablet velho e 0,1 num computador novo. Em vez de segundos, contamos **operações básicas** (comparar, guardar, somar), que não dependem da máquina.",
                 "Timing won't do: the same algorithm takes 2 seconds on an old tablet and 0.1 on a new computer. Instead of seconds, we count **basic operations** (compare, store, add), which don't depend on the machine."),
               titulo=P("Segundos medem a máquina", "Seconds measure the machine"),
               termo=(P("Operação básica", "Basic operation"), P("Passo simples de custo fixo (comparar, guardar, somar) usado para medir o trabalho de um algoritmo.", "A simple fixed-cost step (compare, store, add) used to measure an algorithm's work."))),
        cartao(P("Chamamos de **n** o tamanho da entrada: quantos registros, gavetas ou salas. A pergunta que importa é: **quando n cresce, o que acontece com o número de operações?**",
                 "We call **n** the size of the input: how many records, drawers or rooms. The question that matters is: **when n grows, what happens to the number of operations?**"), quem="mora",
               titulo=P("O tamanho n", "The size n"),
               termo=(P("Tamanho da entrada (n)", "Input size (n)"), P("Quantos itens o algoritmo recebe; o custo é escrito em função de n.", "How many items the algorithm receives; the cost is written as a function of n."))),
    ],
    "exercicios": [
        esc(P("Lia rodou uma rotina no tablet antigo: 2 segundos. Mora rodou outra no computador novo: 1 segundo. Qual rotina é mais eficiente?", "Lia ran one routine on the old tablet: 2 seconds. Mora ran another on the new computer: 1 second. Which routine is more efficient?"), [
            op("A da Mora, porque levou menos tempo", "Mora's, because it took less time", False, "As máquinas são diferentes: o computador novo pode ser 20 vezes mais rápido.", "The machines are different: the new computer may be 20 times faster."),
            op("Não dá para saber assim: é preciso contar as operações de cada uma", "You can't tell that way: you need to count each one's operations", True, "Comparar segundos em máquinas diferentes compara as máquinas, não as rotinas.", "Comparing seconds on different machines compares the machines, not the routines."),
            op("A da Lia, porque o tablet é mais lento", "Lia's, because the tablet is slower", False, "A lentidão do tablet não diz nada sobre a rotina.", "The tablet's slowness says nothing about the routine.")],
            [P("O que mudou além da rotina?", "What changed besides the routine?"),
             P("Uma máquina pode ser muito mais rápida que a outra.", "One machine may be much faster than the other."),
             P("Exemplo resolvido: se o computador é 10× mais rápido, a rotina da Mora faria 10 segundos no tablet. Só a contagem de operações compara de forma justa.", "Worked example: if the computer is 10× faster, Mora's routine would take 10 seconds on the tablet. Only counting operations compares fairly.")],
            P("Para comparar algoritmos, conte operações; segundos dependem da máquina.", "To compare algorithms, count operations; seconds depend on the machine."), quem="lia"),
        banc(P("Rode as duas rotinas e conte as operações para 4, 8 e 16 registros.", "Run both routines and count the operations for 4, 8 and 16 records."),
             {"tipo": "contar", "codigo": COD_DUAS, "rotinas": ROT_DUAS, "ns": [4, 8, 16]},
             [P("Comece por n = 4 e anote os dois contadores.", "Start with n = 4 and note both counters."),
              P("Depois compare o que acontece quando n dobra.", "Then compare what happens when n doubles."),
              P("Exemplo resolvido: n = 4 → 4 e 16; n = 8 → 8 e 64; n = 16 → 16 e 256.", "Worked example: n = 4 → 4 and 16; n = 8 → 8 and 64; n = 16 → 16 and 256.")],
             P("Com um laço, o trabalho acompanha n. Com um laço dentro de outro, é n × n: dobrar n quadruplica o trabalho.", "With one loop, the work follows n. With a loop inside another, it's n × n: doubling n quadruples the work."),
             previsao=prev(P("Quando n dobra de 8 para 16, a rotina de **comparar pares** faz…", "When n doubles from 8 to 16, the **compare pairs** routine does…"),
                           [P("o dobro de operações", "twice the operations"), P("o quádruplo de operações", "four times the operations"), P("a mesma quantidade", "the same amount")], 1,
                           P("Cada registro a mais compara com todos: são n × n. Dobrar n multiplica por 2 × 2 = 4.", "Each extra record compares with all: that's n × n. Doubling n multiplies by 2 × 2 = 4."))),
        num(P("Quantas comparações a rotina de comparar pares faz com **n = 10**?", "How many comparisons does the compare-pairs routine do with **n = 10**?"), 100,
            [P("O laço de fora roda 10 vezes.", "The outer loop runs 10 times."),
             P("Em cada uma, o de dentro roda 10 vezes.", "In each one, the inner loop runs 10 times."),
             P("Exemplo resolvido: 10 × 10 = **100**.", "Worked example: 10 × 10 = **100**.")],
            P("Laço dentro de laço: multiplique as voltas.", "Loop inside a loop: multiply the passes."),
            erros=[erro(20, "Somou 10 + 10. O laço de dentro roda inteiro a cada volta do de fora: multiplique.", "You added 10 + 10. The inner loop runs fully on every pass of the outer one: multiply."), erro(10, "10 é só o laço de fora.", "10 is just the outer loop.")],
            codigo=linhas((0, "para cada registro a:", "for each record a:"), (1, "para cada registro b:", "for each record b:"), (2, "comparar a com b", "compare a with b")), quem="octo"),
    ],
    "diario": P("Custo = número de operações em função de n, não segundos. Um laço: ~n. Laço dentro de laço: ~n × n.", "Cost = number of operations as a function of n, not seconds. One loop: ~n. Loop inside a loop: ~n × n."),
}

ROT_TRES = [{"nome": P("A · verificar um a um (50 por registro)", "A · check one by one (50 per record)"), "formula": "n", "k": 50, "cor": "turq"},
            {"nome": P("B · comparar todos os pares", "B · compare all pairs"), "formula": "n2", "cor": "rosa"},
            {"nome": P("C · dividir ao meio (20 por divisão)", "C · halve repeatedly (20 per halving)"), "formula": "log", "k": 20, "cor": "ambar"}]
l_crescimento = {
    "id": "como-o-trabalho-cresce", "mundo": "02", "tipo": "licao", "minutos": 7, "quem": "octo",
    "titulo": P("Como o trabalho cresce: n, n² e log n", "How work grows: n, n² and log n"),
    "seo": {"slug": "crescimento-linear-quadratico-logaritmico", "titulo": P("Crescimento linear, quadrático e logarítmico em algoritmos (aula grátis)", "Linear, quadratic and logarithmic growth in algorithms (free lesson)"),
            "descricao": P("Veja na prática como o número de operações cresce em algoritmos lineares (n), quadráticos (n²) e logarítmicos (log n), e por que para entradas grandes a forma do crescimento vale mais que a constante.",
                           "See in practice how the number of operations grows in linear (n), quadratic (n²) and logarithmic (log n) algorithms, and why for large inputs the shape of growth matters more than the constant.")},
    "cartoes": [
        cartao(P("Três formas aparecem o tempo todo. **Linear (n)**: dobrou n, dobra o trabalho. **Quadrática (n²)**: dobrou n, o trabalho vezes 4. **Logarítmica (log n)**: dobrou n, só **uma** operação a mais.",
                 "Three shapes show up all the time. **Linear (n)**: double n, double the work. **Quadratic (n²)**: double n, work times 4. **Logarithmic (log n)**: double n, just **one** more operation."), quem="octo",
               titulo=P("Três formas de crescer", "Three ways to grow")),
        cartao(P("log₂ n é quantas vezes dá para dividir n por 2 até sobrar 1, como no desafio da comporta mestra: log₂ 16 = 4, log₂ 1.024 = 10, log₂ 1.000.000 ≈ 20. Cresce devagar demais!",
                 "log₂ n is how many times you can halve n until 1 is left, like in the master floodgate challenge: log₂ 16 = 4, log₂ 1,024 = 10, log₂ 1,000,000 ≈ 20. It grows incredibly slowly!"),
               titulo=P("O que é log n", "What log n is"),
               termo=(P("Logaritmo (log₂ n)", "Logarithm (log₂ n)"), P("Quantas vezes dá para dividir n por 2 até chegar a 1.", "How many times you can halve n until you reach 1."))),
        cartao(P("Para n pequeno, quase tudo é rápido e as constantes confundem: uma rotina que faz 50 operações por registro perde para n² quando n = 10. Mas a forma sempre vence no fim. É isso que você vai ver agora.",
                 "For small n, almost everything is fast and constants confuse: a routine doing 50 operations per record loses to n² when n = 10. But the shape always wins in the end. That's what you'll see now."), quem="mora",
               titulo=P("No começo, engana", "At first, it fools you")),
    ],
    "exercicios": [
        banc(P("Arraste o tamanho do acervo e veja qual rotina faz menos operações. Olhe pelo menos n = 10, n = 1.000 e n = 100.000.", "Drag the archive size and see which routine does fewer operations. Look at least at n = 10, n = 1,000 and n = 100,000."),
             {"tipo": "crescimento", "rotinas": ROT_TRES, "marcos": [10, 1000, 100000], "inicio": 10},
             [P("Comece em n = 10: quem vence? Agora vá para 1.000.", "Start at n = 10: who wins? Now go to 1,000."),
              P("Repare quando B (n²) passa A (50 · n).", "Notice when B (n²) overtakes A (50 · n)."),
              P("Exemplo resolvido: n = 10 → A 500, B 100, C ≈ 66. n = 1.000 → A 50.000, B 1.000.000, C ≈ 200. B vira a pior.", "Worked example: n = 10 → A 500, B 100, C ≈ 66. n = 1,000 → A 50,000, B 1,000,000, C ≈ 200. B becomes the worst.")],
             P("Para n grande, quem manda é a forma: log n < n < n², não importa a constante na frente.", "For large n, the shape rules: log n < n < n², no matter the constant in front."),
             previsao=prev(P("Para n = 10, B faz 100 operações e A faz 500. E para **n = 1.000**, quem faz menos?", "For n = 10, B does 100 operations and A does 500. And for **n = 1,000**, who does fewer?"),
                           [P("B continua melhor que A", "B is still better than A"), P("A passa a ser melhor que B", "A becomes better than B"), P("Ficam iguais", "They end up equal")], 1,
                           P("n² cresce muito mais rápido: em n = 1.000, B faz 1.000.000 e A, 50.000.", "n² grows much faster: at n = 1,000, B does 1,000,000 and A, 50,000."))),
        num(P("Quanto é **log₂ 1.024**?", "What is **log₂ 1,024**?"), 10,
            [P("Quantas vezes dá para dividir 1.024 por 2 até chegar a 1?", "How many times can you halve 1,024 until you reach 1?"),
             P("1.024 → 512 → 256 → …", "1,024 → 512 → 256 → …"),
             P("Exemplo resolvido: 1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1: **10** divisões (2¹⁰ = 1.024).", "Worked example: 1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1: **10** halvings (2¹⁰ = 1,024).")],
            P("log₂ desfaz a potência de 2: se 2¹⁰ = 1.024, então log₂ 1.024 = 10.", "log₂ undoes the power of 2: if 2¹⁰ = 1,024, then log₂ 1,024 = 10."),
            erros=[erro(512, "512 é a primeira metade. Conte quantas divisões até 1.", "512 is the first half. Count how many halvings to reach 1."), erro(11, "Contou os números; conte as divisões (as setas).", "You counted the numbers; count the halvings (the arrows).")]),
        esc(P("Mora precisa escolher a rotina para um arquivo que vai chegar a **10 milhões** de registros. Qual ela deve evitar?", "Mora must choose the routine for an archive that will reach **10 million** records. Which should she avoid?"), [
            op("A, linear com 50 operações por registro", "A, linear with 50 operations per record", False, "500 milhões de operações: pesado, mas cresce junto com o arquivo.", "500 million operations: heavy, but it grows along with the archive."),
            op("B, quadrática", "B, quadratic", True, "10 milhões ao quadrado são 100 trilhões de operações: impraticável.", "10 million squared is 100 trillion operations: impractical."),
            op("C, logarítmica", "C, logarithmic", False, "Cerca de 23 divisões × 20 ≈ 465 operações: a melhor de longe.", "About 23 halvings × 20 ≈ 465 operations: by far the best.")],
            [P("Pense na forma, não no número da frente.", "Think about the shape, not the number in front."),
             P("Quanto é 10.000.000 × 10.000.000?", "What is 10,000,000 × 10,000,000?"),
             P("Exemplo resolvido: A ≈ 5 × 10⁸; B = 10¹⁴; C ≈ 465. B é a que não termina a tempo.", "Worked example: A ≈ 5 × 10⁸; B = 10¹⁴; C ≈ 465. B is the one that won't finish in time.")],
            P("Para entradas grandes, fuja do quadrático quando houver alternativa.", "For large inputs, avoid quadratic when there is an alternative."), quem="mora"),
    ],
    "diario": P("Dobrou n: linear dobra, quadrático ×4, logarítmico +1. Para n grande, log n < n < n², seja qual for a constante.", "Double n: linear doubles, quadratic ×4, logarithmic +1. For large n, log n < n < n², whatever the constant."),
}

l_casos = {
    "id": "melhor-e-pior-caso", "mundo": "02", "tipo": "licao", "minutos": 5, "quem": "mora",
    "titulo": P("Melhor caso, pior caso e caso médio", "Best case, worst case and average case"),
    "seo": {"slug": "melhor-caso-pior-caso-caso-medio", "titulo": P("Melhor caso, pior caso e caso médio de algoritmos (aula grátis)", "Best, worst and average case of algorithms (free lesson)"),
            "descricao": P("Aprenda a diferença entre melhor caso, pior caso e caso médio de um algoritmo, com a busca linear em gavetas, e por que as garantias quase sempre falam do pior caso.",
                           "Learn the difference between an algorithm's best, worst and average case, using linear search in drawers, and why guarantees almost always talk about the worst case.")},
    "cartoes": [
        cartao(P("O mesmo algoritmo pode dar muito ou pouco trabalho, dependendo da entrada. Procurar uma ficha abrindo gaveta por gaveta: se ela estiver na primeira, 1 abertura. Se estiver na última (ou não existir), n aberturas.",
                 "The same algorithm can take a lot or a little work, depending on the input. Looking for a card by opening drawer after drawer: if it is in the first, 1 opening. If it's in the last (or doesn't exist), n openings."), quem="mora",
               titulo=P("Depende da entrada", "It depends on the input")),
        cartao(P("**Melhor caso**: a entrada mais favorável. **Pior caso**: a mais desfavorável. **Caso médio**: o esperado, em média, para entradas comuns. Na busca gaveta por gaveta: 1, n e cerca de n ÷ 2.",
                 "**Best case**: the most favourable input. **Worst case**: the least favourable. **Average case**: what to expect, on average, for typical inputs. In drawer-by-drawer search: 1, n and about n ÷ 2."),
               titulo=P("Três casos", "Three cases"),
               termo=(P("Pior caso", "Worst case"), P("O maior trabalho que o algoritmo pode dar para entradas de tamanho n.", "The most work the algorithm can take for inputs of size n."))),
        cartao(P("Quando alguém promete “responde em até X”, está falando do **pior caso**: é a garantia que vale até no dia de azar. Por isso, quando não se diz nada, a análise é do pior caso.",
                 "When someone promises “answers within X”, they mean the **worst case**: it's the guarantee that holds even on an unlucky day. That's why, when nothing is said, the analysis is of the worst case."), quem="octo",
               titulo=P("Garantia é pior caso", "A guarantee is the worst case")),
    ],
    "exercicios": [
        num(P("Octo procura uma ficha abrindo as **40** gavetas uma por uma. No **pior caso**, quantas ele abre?", "Octo looks for a card opening the **40** drawers one by one. In the **worst case**, how many does he open?"), 40,
            [P("Qual é a posição mais azarada para a ficha?", "What is the unluckiest position for the card?"),
             P("E se a ficha nem estiver lá?", "And what if the card isn't there at all?"),
             P("Exemplo resolvido: na última gaveta (ou ausente), ele abre todas: **40**.", "Worked example: in the last drawer (or absent), he opens all of them: **40**.")],
            P("Busca gaveta por gaveta: pior caso = n.", "Drawer-by-drawer search: worst case = n."),
            erros=[erro(1, "1 é o melhor caso, quando a ficha está na primeira.", "1 is the best case, when the card is in the first drawer."), erro(20, "20 é perto do caso médio. O pior é abrir todas.", "20 is close to the average case. The worst is opening all of them.")]),
        esc(P("Qual entrada dá o **melhor caso** para essa busca?", "Which input gives the **best case** for this search?"), [
            op("A ficha está na primeira gaveta", "The card is in the first drawer", True, "Uma abertura e pronto.", "One opening and done."),
            op("A ficha está na gaveta do meio", "The card is in the middle drawer", False, "Isso dá cerca de n ÷ 2 aberturas: perto do caso médio.", "That gives about n ÷ 2 openings: close to the average case."),
            op("A ficha não está no arquivo", "The card isn't in the archive", False, "Esse é um pior caso: precisa abrir todas para ter certeza.", "That's a worst case: you must open them all to be sure.")],
            [P("Qual posição faz Octo parar mais cedo?", "Which position makes Octo stop earliest?"),
             P("A busca começa pela gaveta 0.", "The search starts at drawer 0."),
             P("Exemplo resolvido: na gaveta 0, a primeira abertura já acha. Melhor caso = 1.", "Worked example: in drawer 0, the first opening finds it. Best case = 1.")],
            P("Melhor caso é sorte; ninguém planeja contando com ele.", "The best case is luck; nobody plans counting on it.")),
        esc(P("Lia diz: “minha busca é ótima, achei a ficha na primeira tentativa!”. O que Mora responde?", "Lia says: “my search is great, I found the card on the first try!”. What does Mora answer?"), [
            op("“Parabéns, então ela é sempre rápida.”", "“Congratulations, so it's always fast.”", False, "Uma tentativa de sorte não diz nada sobre os outros casos.", "One lucky try says nothing about the other cases."),
            op("“Isso foi o melhor caso. E se a ficha estivesse na última gaveta?”", "“That was the best case. What if the card were in the last drawer?”", True, "Avaliar pelo melhor caso esconde o problema; a garantia vem do pior.", "Judging by the best case hides the problem; the guarantee comes from the worst."),
            op("“Teste de novo até dar errado.”", "“Test again until it fails.”", False, "Testar ajuda, mas o raciocínio sobre o pior caso responde de uma vez.", "Testing helps, but reasoning about the worst case answers it at once.")],
            [P("Um teste só mostra um caso.", "One test only shows one case."),
             P("Qual caso importa para uma garantia?", "Which case matters for a guarantee?"),
             P("Exemplo resolvido: com a ficha na última de 40 gavetas, a mesma busca abre 40. A análise deve olhar esse caso.", "Worked example: with the card in the last of 40 drawers, the same search opens 40. The analysis should look at that case.")],
            P("Desconfie de “testei e foi rápido”: pergunte pelo pior caso.", "Be wary of “I tested it and it was fast”: ask about the worst case."), quem="mora"),
    ],
    "diario": P("Melhor caso = sorte; pior caso = garantia; caso médio = o esperado. Sem aviso, analise o pior caso.", "Best case = luck; worst case = guarantee; average case = what to expect. Unless told otherwise, analyse the worst case."),
}

CAT_O = [{"id": "o1", "texto": P("O(1) · constante", "O(1) · constant")}, {"id": "olog", "texto": P("O(log n) · logarítmico", "O(log n) · logarithmic")},
         {"id": "on", "texto": P("O(n) · linear", "O(n) · linear")}, {"id": "on2", "texto": P("O(n²) · quadrático", "O(n²) · quadratic")}]
l_bigo = {
    "id": "big-o", "mundo": "02", "tipo": "licao", "minutos": 7, "quem": "octo",
    "titulo": P("Big O: a forma do crescimento", "Big O: the shape of growth"),
    "seo": {"slug": "notacao-big-o", "titulo": P("Notação Big O explicada do zero: O(1), O(log n), O(n) e O(n²) (aula grátis)", "Big O notation explained from zero: O(1), O(log n), O(n) and O(n²) (free lesson)"),
            "descricao": P("Entenda a notação Big O sem fórmulas difíceis: por que ignorar constantes e termos menores, como reconhecer O(1), O(log n), O(n) e O(n²) e o que é complexidade de espaço.",
                           "Understand Big O notation without hard formulas: why constants and smaller terms are dropped, how to recognise O(1), O(log n), O(n) and O(n²) and what space complexity is.")},
    "cartoes": [
        cartao(P("A **notação Big O** dá nome à forma do crescimento. Ela ignora constantes e termos menores, porque para n grande eles não mudam a forma: 3n² + 100n + 5 é **O(n²)**.",
                 "**Big O notation** names the shape of growth. It drops constants and smaller terms, because for large n they don't change the shape: 3n² + 100n + 5 is **O(n²)**."), quem="octo",
               titulo=P("Um nome para a forma", "A name for the shape"),
               termo=(P("Big O", "Big O"), P("Notação que descreve como o custo cresce com n, ignorando constantes e termos menores.", "Notation describing how cost grows with n, ignoring constants and smaller terms."))),
        cartao(P("**O(1)**: não depende de n (pegar a gaveta 500 pelo índice). **O(log n)**: divide o problema ao meio a cada passo. **O(n)**: olha cada item uma vez. **O(n²)**: para cada item, olha todos os outros.",
                 "**O(1)**: doesn't depend on n (grab drawer 500 by its index). **O(log n)**: halves the problem at every step. **O(n)**: looks at each item once. **O(n²)**: for each item, looks at all the others."),
               titulo=P("As quatro mais comuns", "The four most common")),
        cartao(P("Big O também mede **memória**. Uma rotina que só guarda um contador usa O(1) de espaço; uma que copia a lista inteira usa O(n). Às vezes se troca memória por tempo, e é bom saber o preço.",
                 "Big O also measures **memory**. A routine that only keeps a counter uses O(1) space; one that copies the whole list uses O(n). Sometimes memory is traded for time, and it's good to know the price."), quem="mora",
               titulo=P("Tempo e espaço", "Time and space")),
    ],
    "exercicios": [
        banc(P("Classifique cada rotina do arquivo pela forma do crescimento.", "Classify each archive routine by the shape of its growth."),
             {"tipo": "classificar", "categorias": CAT_O, "itens": [
                 {"texto": P("Pegar o registro da gaveta **500** sabendo o índice", "Get the record in drawer **500** knowing its index"), "certa": "o1", "fb": P("Acesso direto pelo índice não depende de quantas gavetas existem.", "Direct access by index doesn't depend on how many drawers there are.")},
                 {"texto": P("Achar o registro **mais antigo** olhando todos", "Find the **oldest** record by looking at all of them"), "certa": "on", "fb": P("Uma passada por todos: n operações.", "One pass over all of them: n operations.")},
                 {"texto": P("Adivinhar um número de 1 a n com dicas “maior/menor”", "Guess a number from 1 to n with “higher/lower” hints"), "certa": "olog", "fb": P("Cada dica corta as possibilidades pela metade.", "Each hint cuts the possibilities in half.")},
                 {"texto": P("Montar a tabela de distâncias entre **todas** as salas", "Build the distance table between **all** rooms"), "certa": "on2", "fb": P("Para cada sala, todas as outras: n × n.", "For each room, all the others: n × n.")},
                 {"texto": P("Conferir se há algum registro **repetido** comparando cada par", "Check for any **duplicate** record by comparing every pair"), "certa": "on2", "fb": P("Comparar cada par é laço dentro de laço.", "Comparing every pair is a loop inside a loop.")}]},
             [P("Pergunte: quantas vezes cada item é olhado?", "Ask: how many times is each item looked at?"),
              P("Dividir ao meio a cada passo é logarítmico.", "Halving at every step is logarithmic."),
              P("Exemplo resolvido: índice → O(1); mais antigo → O(n); adivinhar → O(log n); distâncias e repetidos → O(n²).", "Worked example: index → O(1); oldest → O(n); guessing → O(log n); distances and duplicates → O(n²).")],
             P("Reconhecer a forma pelo desenho do algoritmo é o superpoder deste mundo.", "Recognising the shape from the algorithm's design is this world's superpower.")),
        esc(P("Uma rotina faz **3n² + 100n + 5** operações. Qual é o Big O?", "A routine does **3n² + 100n + 5** operations. What is its Big O?"), [
            op("O(3n² + 100n + 5)", "O(3n² + 100n + 5)", False, "Big O guarda só a forma: some com as constantes e os termos menores.", "Big O keeps only the shape: drop the constants and smaller terms."),
            op("O(n²)", "O(n²)", True, "Para n grande, o n² domina; o 3 e o 100n não mudam a forma.", "For large n, n² dominates; the 3 and the 100n don't change the shape."),
            op("O(n)", "O(n)", False, "O termo 100n parece grande, mas n² passa dele a partir de n = 34.", "The 100n term looks big, but n² overtakes it from n = 34.")],
            [P("Qual termo cresce mais rápido?", "Which term grows fastest?"),
             P("Constantes multiplicando não contam.", "Multiplying constants don't count."),
             P("Exemplo resolvido: com n = 1.000, 3n² = 3.000.000 e 100n = 100.000. O n² manda: O(n²).", "Worked example: with n = 1,000, 3n² = 3,000,000 and 100n = 100,000. n² rules: O(n²).")],
            P("Big O: fique com o termo que cresce mais rápido e tire a constante.", "Big O: keep the fastest-growing term and drop the constant.")),
        esc(P("Lia: “1.000·n é pior que n², olha o tamanho desse 1.000!”. Para n = 1 milhão, quem tem razão?", "Lia: “1,000·n is worse than n², look at the size of that 1,000!”. For n = 1 million, who is right?"), [
            op("Lia: 1.000·n é maior", "Lia: 1,000·n is bigger", False, "1.000 × 1 milhão = 1 bilhão; 1 milhão² = 1 trilhão.", "1,000 × 1 million = 1 billion; 1 million² = 1 trillion."),
            op("n² é mil vezes maior: a forma vence a constante", "n² is a thousand times bigger: the shape beats the constant", True, "Para n acima de 1.000, n² passa de 1.000·n e nunca mais volta.", "For n above 1,000, n² overtakes 1,000·n and never looks back."),
            op("São iguais", "They're equal", False, "Só são iguais exatamente em n = 1.000.", "They are only equal exactly at n = 1,000.")],
            [P("Calcule os dois para n = 1.000.000.", "Work out both for n = 1,000,000."),
             P("1.000.000² = 1.000.000 × 1.000.000.", "1,000,000² = 1,000,000 × 1,000,000."),
             P("Exemplo resolvido: 1.000·n = 10⁹; n² = 10¹². O(n) vence O(n²) para n grande.", "Worked example: 1,000·n = 10⁹; n² = 10¹². O(n) beats O(n²) for large n.")],
            P("Constantes importam para n pequeno; para n grande, a forma decide.", "Constants matter for small n; for large n, the shape decides."), quem="lia"),
        esc(P("Para achar o maior registro, a rotina guarda **só uma variável** (maior). Quanto de memória extra ela usa?", "To find the largest record, the routine keeps **just one variable** (maior). How much extra memory does it use?"), [
            op("O(1): uma variável, não importa quantos registros", "O(1): one variable, no matter how many records", True, "A memória extra não cresce com n.", "The extra memory doesn't grow with n."),
            op("O(n): uma variável por registro", "O(n): one variable per record", False, "Ela não guarda cópia dos registros, só o maior até agora.", "It keeps no copy of the records, just the largest so far."),
            op("O(n²)", "O(n²)", False, "Nada aqui cresce ao quadrado.", "Nothing here grows quadratically.")],
            [P("Quantas variáveis existem com 10 registros? E com 10 mil?", "How many variables exist with 10 records? And with 10 thousand?"),
             P("Os registros já existiam; conte só o que a rotina cria.", "The records already existed; count only what the routine creates."),
             P("Exemplo resolvido: com 10 ou 10.000 registros, só existe maior (e x). Espaço extra O(1).", "Worked example: with 10 or 10,000 records, there's only maior (and x). Extra space O(1).")],
            P("Espaço extra conta o que o algoritmo cria além da entrada.", "Extra space counts what the algorithm creates beyond the input."), quem="mora"),
    ],
    "diario": P("Big O = forma do crescimento, sem constantes nem termos menores. O(1) < O(log n) < O(n) < O(n²). Vale para tempo e para memória.", "Big O = shape of growth, without constants or smaller terms. O(1) < O(log n) < O(n) < O(n²). It applies to time and memory."),
}

d_cost = {
    "id": "desafio-rotina-rapida", "mundo": "02", "tipo": "desafio", "minutos": 6, "quem": "mora",
    "titulo": P("Desafio: a rotina que parecia rápida", "Challenge: the routine that looked fast"),
    "exercicios": [
        banc(P("Duas rotinas procuram registros repetidos. Rode as duas para 8, 16 e 32 registros.", "Two routines look for duplicate records. Run both for 8, 16 and 32 records."),
             {"tipo": "contar", "ns": [8, 16, 32], "codigo": [
                 {"nome": P("Rotina 1: comparar cada par", "Routine 1: compare every pair"), "cor": "rosa", "texto": P("para cada a:\n    para cada b depois de a:\n        se a = b: achou", "for each a:\n    for each b after a:\n        if a = b: found")},
                 {"nome": P("Rotina 2: marcar num índice", "Routine 2: mark in an index"), "cor": "turq", "texto": P("para cada a:\n    se a já está marcado: achou\n    marcar a", "for each a:\n    if a is already marked: found\n    mark a")}],
              "rotinas": [{"nome": P("Rotina 1", "Routine 1"), "formula": "npares", "cor": "rosa"}, {"nome": P("Rotina 2", "Routine 2"), "formula": "n", "cor": "turq"}]},
             [P("Compare o crescimento quando n dobra.", "Compare the growth when n doubles."),
              P("A rotina 1 compara cada par uma vez só: n × (n − 1) ÷ 2.", "Routine 1 compares each pair only once: n × (n − 1) ÷ 2."),
              P("Exemplo resolvido: n = 32 → rotina 1: 496; rotina 2: 32.", "Worked example: n = 32 → routine 1: 496; routine 2: 32.")],
             P("Mesmo comparando cada par uma vez só (metade do n²), continua O(n²). A rotina 2 troca memória (o índice) por tempo: O(n).", "Even comparing each pair just once (half of n²), it's still O(n²). Routine 2 trades memory (the index) for time: O(n).")),
        esc(P("Qual é o Big O da **rotina 1**, que faz n × (n − 1) ÷ 2 comparações?", "What is the Big O of **routine 1**, which does n × (n − 1) ÷ 2 comparisons?"), [
            op("O(n)", "O(n)", False, "Dobrar n quase quadruplica as comparações: não é linear.", "Doubling n almost quadruples the comparisons: it isn't linear."),
            op("O(n²)", "O(n²)", True, "n × (n − 1) ÷ 2 = n²/2 − n/2: a forma é n².", "n × (n − 1) ÷ 2 = n²/2 − n/2: the shape is n²."),
            op("O(log n)", "O(log n)", False, "Nada é dividido ao meio aqui.", "Nothing is halved here.")],
            [P("Abra a conta: n × (n − 1) ÷ 2.", "Expand it: n × (n − 1) ÷ 2."),
             P("Tire constantes e termos menores.", "Drop constants and smaller terms."),
             P("Exemplo resolvido: n²/2 − n/2 → fica n² → O(n²).", "Worked example: n²/2 − n/2 → keep n² → O(n²).")],
            P("Metade de n² ainda é n²: a constante ½ não muda a forma.", "Half of n² is still n²: the constant ½ doesn't change the shape.")),
        num(P("A rotina 2 usa um índice com uma marca por registro. Com **5.000** registros, quantas marcas no máximo?", "Routine 2 uses an index with one mark per record. With **5,000** records, at most how many marks?"), 5000,
            [P("Cada registro novo ganha uma marca.", "Each new record gets one mark."),
             P("No pior caso não há repetidos e todos são marcados.", "In the worst case there are no duplicates and all are marked."),
             P("Exemplo resolvido: **5.000** marcas: espaço extra O(n).", "Worked example: **5,000** marks: extra space O(n).")],
            P("Ganhar tempo (O(n²) → O(n)) custou memória (O(1) → O(n)). Saber o preço é parte da escolha.", "Gaining time (O(n²) → O(n)) cost memory (O(1) → O(n)). Knowing the price is part of the choice."),
            erros=[erro(1, "1 seria se guardasse um valor só; aqui é uma marca por registro.", "1 would be keeping a single value; here it's one mark per record.")]),
    ],
}

# ===================================================================================================
# MUNDO 03 · ARRAYS
# ===================================================================================================
l_indices = {
    "id": "indices-comecam-em-zero", "mundo": "03", "tipo": "licao", "minutos": 5, "quem": "octo",
    "titulo": P("Índices começam em zero", "Indices start at zero"),
    "seo": {"slug": "vetor-array-indice", "titulo": P("Vetor (array) e índice: por que começa em zero e por que o acesso é O(1)", "Array and index: why it starts at zero and why access is O(1)"),
            "descricao": P("Entenda o que é um vetor (array), por que os índices começam em zero, como o acesso direto custa O(1) e o que é acessar fora dos limites, com exercícios interativos.",
                           "Understand what an array is, why indices start at zero, how direct access costs O(1) and what going out of bounds means, with interactive exercises.")},
    "cartoes": [
        cartao(P("Um **vetor** (ou array) é uma prateleira de gavetas iguais, lado a lado. Cada gaveta tem um número, o **índice**, e na maioria das linguagens ele começa em **0**.",
                 "An **array** is a shelf of identical drawers, side by side. Each drawer has a number, the **index**, and in most languages it starts at **0**."), quem="octo",
               titulo=P("A prateleira", "The shelf"),
               termo=(P("Vetor (array)", "Array"), P("Sequência de posições do mesmo tamanho, uma ao lado da outra, acessadas por índice.", "A sequence of same-sized slots, side by side, accessed by index."))),
        cartao(P("Por que zero? O índice diz **quantas gavetas pular** a partir da primeira. A primeira está a 0 gavetas de distância. Num vetor de n gavetas, o último índice é **n − 1**.",
                 "Why zero? The index says **how many drawers to skip** from the first. The first is 0 drawers away. In an array of n drawers, the last index is **n − 1**."),
               titulo=P("Por que começar do zero", "Why start at zero"),
               termo=(P("Índice", "Index"), P("Número da posição no vetor; diz quantas posições pular desde o começo.", "The slot's number in the array; how many slots to skip from the start."))),
        cartao(P("Como as gavetas têm o mesmo tamanho, achar a gaveta 500 é uma conta: começo + 500 × tamanho. Nada de abrir as 499 antes. Isso é **acesso direto**, O(1).",
                 "Because the drawers are the same size, finding drawer 500 is arithmetic: start + 500 × size. No opening the 499 before it. That's **direct access**, O(1)."), quem="mora",
               titulo=P("Acesso direto", "Direct access")),
    ],
    "exercicios": [
        esc(P("Na prateleira **[K, M, P, S, T]**, o que está no **índice 2**?", "On the shelf **[K, M, P, S, T]**, what is at **index 2**?"), [
            op("M", "M", False, "M está no índice 1. Lembre: o primeiro é o índice 0.", "M is at index 1. Remember: the first is index 0."),
            op("P", "P", True, "K é o 0, M é o 1, P é o 2.", "K is 0, M is 1, P is 2."),
            op("S", "S", False, "S está no índice 3.", "S is at index 3.")],
            [P("Qual é o índice do K?", "What is K's index?"),
             P("Conte a partir do zero: 0, 1, 2.", "Count from zero: 0, 1, 2."),
             P("Exemplo resolvido: K→0, M→1, **P→2**.", "Worked example: K→0, M→1, **P→2**.")],
            P("Índice = quantas gavetas pular. Índice 2 = a terceira gaveta.", "Index = how many drawers to skip. Index 2 = the third drawer.")),
        num(P("Uma prateleira tem **8** gavetas. Qual é o índice da **última**?", "A shelf has **8** drawers. What is the index of the **last** one?"), 7,
            [P("O primeiro índice é 0.", "The first index is 0."),
             P("De 0 até ? são 8 números.", "From 0 to ? there are 8 numbers."),
             P("Exemplo resolvido: 0, 1, 2, 3, 4, 5, 6, 7 → oito gavetas; a última é **7** (n − 1).", "Worked example: 0, 1, 2, 3, 4, 5, 6, 7 → eight drawers; the last is **7** (n − 1).")],
            P("Último índice = n − 1. Pedir o índice n é sair da prateleira.", "Last index = n − 1. Asking for index n means falling off the shelf."),
            erros=[erro(8, "8 seria a nona gaveta, que não existe: começando do 0, a última é 7.", "8 would be the ninth drawer, which doesn't exist: starting at 0, the last is 7.")]),
        esc(P("Quantas operações para ler a gaveta **900** de uma prateleira com 1.000 gavetas?", "How many operations to read drawer **900** on a 1,000-drawer shelf?"), [
            op("900, uma para cada gaveta antes", "900, one for each drawer before it", False, "Não é preciso abrir as anteriores: a posição é calculada.", "There's no need to open the previous ones: the position is calculated."),
            op("Uma só: a posição é calculada (O(1))", "Just one: the position is calculated (O(1))", True, "começo + 900 × tamanho dá o endereço na hora.", "start + 900 × size gives the address right away."),
            op("1.000", "1,000", False, "Nem de longe: o tamanho da prateleira não importa para o acesso.", "Not at all: the shelf's size doesn't matter for access.")],
            [P("As gavetas têm o mesmo tamanho.", "The drawers are the same size."),
             P("Dá para calcular onde a gaveta 900 começa?", "Can you calculate where drawer 900 starts?"),
             P("Exemplo resolvido: se cada gaveta tem 4 cm e a prateleira começa em 0, a 900 está em 3.600 cm. Uma conta, um acesso.", "Worked example: if each drawer is 4 cm and the shelf starts at 0, drawer 900 is at 3,600 cm. One calculation, one access.")],
            P("Vetor: acesso por índice é O(1). Essa é a grande vantagem dele.", "Array: access by index is O(1). That is its big advantage.")),
        esc(P("Lia pediu a gaveta de **índice 5** numa prateleira de **5** gavetas. O que acontece?", "Lia asked for the drawer at **index 5** on a **5**-drawer shelf. What happens?"), [
            op("Recebe a última gaveta", "She gets the last drawer", False, "A última é a de índice 4.", "The last one is index 4."),
            op("Erro: índice fora dos limites", "Error: index out of bounds", True, "Os índices válidos vão de 0 a 4. Esse é um dos erros mais comuns da programação.", "Valid indices go from 0 to 4. This is one of the most common bugs in programming."),
            op("Recebe a primeira gaveta de novo", "She gets the first drawer again", False, "A prateleira não dá a volta.", "The shelf doesn't wrap around.")],
            [P("Quais são os índices válidos de 5 gavetas?", "Which indices are valid for 5 drawers?"),
             P("Último índice = n − 1.", "Last index = n − 1."),
             P("Exemplo resolvido: 5 gavetas → 0 a 4. O índice 5 não existe: erro de limite.", "Worked example: 5 drawers → 0 to 4. Index 5 doesn't exist: bounds error.")],
            P("Erro “de um a mais” (off-by-one): confira sempre se o índice vai até n − 1.", "The off-by-one error: always check the index goes up to n − 1."), quem="lia"),
    ],
    "diario": P("Vetor: gavetas iguais lado a lado, índices de 0 a n − 1. Acesso por índice é O(1). Índice n é fora dos limites.", "Array: identical drawers side by side, indices 0 to n − 1. Access by index is O(1). Index n is out of bounds."),
}

l_inserir = {
    "id": "inserir-e-remover", "mundo": "03", "tipo": "licao", "minutos": 7, "quem": "octo",
    "titulo": P("Inserir e remover no meio custa deslocar", "Inserting and removing in the middle means shifting"),
    "seo": {"slug": "inserir-remover-elemento-vetor", "titulo": P("Inserir e remover em vetor (array): por que custa O(n)", "Inserting and removing in an array: why it costs O(n)"),
            "descricao": P("Pratique inserir e remover elementos no meio de um vetor, deslocando gaveta por gaveta, e entenda por que essas operações custam O(n) enquanto mexer no fim é barato.",
                           "Practise inserting and removing elements in the middle of an array, shifting drawer by drawer, and understand why these operations cost O(n) while working at the end is cheap.")},
    "cartoes": [
        cartao(P("A prateleira guarda os registros **em ordem e sem buracos**. Para pôr um registro novo no meio, é preciso abrir uma vaga: empurrar cada registro da direita uma gaveta para frente.",
                 "The shelf keeps the records **in order and with no gaps**. To put a new record in the middle, you must open a slot: push each record on the right one drawer forward."), quem="octo",
               titulo=P("Sem buracos", "No gaps")),
        cartao(P("A ordem dos empurrões importa: comece pela **última**. Se empurrar a do meio primeiro, ela cai em cima da vizinha e apaga o registro dela.",
                 "The order of the pushes matters: start with the **last** one. If you push the middle one first, it lands on its neighbour and wipes out that record."),
               titulo=P("De trás para frente", "From back to front"),
               termo=(P("Deslocamento", "Shift"), P("Mover um elemento uma posição para abrir ou fechar espaço no vetor.", "Moving an element one slot to open or close space in the array."))),
        cartao(P("No pior caso (inserir no índice 0), **todos** se deslocam: O(n). No fim da prateleira, nenhum se desloca: O(1). Remover é o mesmo, ao contrário: fecha-se o buraco puxando os da direita.",
                 "In the worst case (inserting at index 0), **all** of them shift: O(n). At the end of the shelf, none shift: O(1). Removing is the same in reverse: close the gap by pulling the ones on the right."), quem="mora",
               titulo=P("Quanto custa", "What it costs")),
    ],
    "exercicios": [
        banc(P("Guarde o registro **N** no índice 2, mantendo a ordem alfabética. Use → para deslocar.", "Store record **N** at index 2, keeping alphabetical order. Use → to shift."),
             {"tipo": "vetor", "valores": ["K", "M", "P", "S", "T"], "capacidade": 6, "tarefa": {"op": "inserir", "pos": 2, "valor": "N"}},
             [P("Qual gaveta está vazia? Só dá para mover para ela.", "Which drawer is empty? You can only move into it."),
              P("Comece pelo T, depois S, depois P.", "Start with T, then S, then P."),
              P("Exemplo resolvido: T→5, S→4, P→3; a gaveta 2 fica livre e o N entra. Três deslocamentos.", "Worked example: T→5, S→4, P→3; drawer 2 is free and N goes in. Three shifts.")],
             P("Para inserir no índice i de n registros, deslocam-se n − i registros.", "To insert at index i among n records, n − i records shift."),
             previsao=prev(P("Quantos registros vão precisar se deslocar?", "How many records will need to shift?"),
                           [P("1", "1"), P("3", "3"), P("5", "5")], 1,
                           P("P, S e T estão do índice 2 em diante: os três andam uma gaveta.", "P, S and T are at index 2 onwards: all three move one drawer."))),
        banc(P("Agora tire o registro do **índice 1** sem deixar buraco. Use ← para fechar.", "Now take out the record at **index 1** without leaving a gap. Use ← to close it."),
             {"tipo": "vetor", "valores": ["B", "D", "F", "H", "J"], "capacidade": 5, "tarefa": {"op": "remover", "pos": 1}},
             [P("Primeiro tire o registro; depois feche o buraco.", "First take the record out; then close the gap."),
              P("Feche da esquerda para a direita: o F primeiro.", "Close it from left to right: F first."),
              P("Exemplo resolvido: tirar D; F→1, H→2, J→3. Três deslocamentos.", "Worked example: take D out; F→1, H→2, J→3. Three shifts.")],
             P("Remover do meio também é O(n): todos os da direita andam uma gaveta.", "Removing from the middle is also O(n): all the ones on the right move one drawer.")),
        num(P("Numa prateleira com **1.000** registros, quantos deslocamentos para inserir um registro no **índice 0**?", "On a shelf with **1,000** records, how many shifts to insert a record at **index 0**?"), 1000,
            [P("Quem está do índice 0 em diante?", "Who is at index 0 onwards?"),
             P("Todos precisam andar uma gaveta.", "All of them must move one drawer."),
             P("Exemplo resolvido: os **1.000** registros se deslocam. Inserir no começo é o pior caso: O(n).", "Worked example: all **1,000** records shift. Inserting at the start is the worst case: O(n).")],
            P("Inserir no começo de um vetor desloca todos: O(n).", "Inserting at the start of an array shifts all of them: O(n)."),
            erros=[erro(999, "Quase: o registro do índice 0 também precisa sair do lugar para o novo entrar.", "Close: the record at index 0 must also move for the new one to fit."), erro(1, "1 seria inserir no fim. No começo, todos andam.", "1 would be inserting at the end. At the start, everyone moves.")]),
        esc(P("Onde é mais barato inserir num vetor?", "Where is it cheapest to insert into an array?"), [
            op("No começo", "At the start", False, "No começo, todos se deslocam.", "At the start, everyone shifts."),
            op("No meio", "In the middle", False, "Metade se desloca.", "Half of them shift."),
            op("No fim, se houver espaço", "At the end, if there is room", True, "Ninguém precisa se mover: O(1).", "Nobody has to move: O(1).")],
            [P("Quantos registros ficam à direita da posição?", "How many records are to the right of the position?"),
             P("No fim, quantos ficam à direita?", "At the end, how many are to the right?"),
             P("Exemplo resolvido: no fim, zero à direita, zero deslocamentos.", "Worked example: at the end, zero to the right, zero shifts.")],
            P("Vetores adoram o fim: inserir e remover lá é O(1).", "Arrays love the end: inserting and removing there is O(1)."), quem="mora"),
    ],
    "diario": P("Inserir/remover no meio do vetor: desloca os da direita (O(n)); inserir: comece pelo último. No fim: O(1).", "Insert/remove in the middle of an array: shift the ones on the right (O(n)); inserting: start from the last. At the end: O(1)."),
}

l_dinamico = {
    "id": "vetor-dinamico", "mundo": "03", "tipo": "licao", "minutos": 5, "quem": "mora",
    "titulo": P("Vetor dinâmico: quando a prateleira enche", "Dynamic arrays: when the shelf fills up"),
    "seo": {"slug": "vetor-dinamico", "titulo": P("Vetor dinâmico: como listas crescem e o custo amortizado (aula grátis)", "Dynamic arrays: how lists grow and amortized cost (free lesson)"),
            "descricao": P("Entenda como uma lista dinâmica (como a list do Python ou o ArrayList) cresce dobrando a capacidade, quanto custa copiar e por que inserir no fim continua O(1) em média.",
                           "Understand how a dynamic list (like Python's list or ArrayList) grows by doubling its capacity, what copying costs and why appending stays O(1) on average.")},
    "cartoes": [
        cartao(P("Uma prateleira tem um número fixo de gavetas: a **capacidade**. E quando ela enche? Não dá para colar uma gaveta no fim, porque a parede do lado pode estar ocupada.",
                 "A shelf has a fixed number of drawers: its **capacity**. And when it fills up? You can't glue a drawer on the end, because the wall next to it may be taken."), quem="mora",
               titulo=P("A prateleira encheu", "The shelf is full"),
               termo=(P("Capacidade", "Capacity"), P("Quantas posições o vetor tem reservadas, usadas ou não.", "How many slots the array has reserved, used or not."))),
        cartao(P("O **vetor dinâmico** resolve assim: arruma uma prateleira nova com o **dobro** de gavetas, copia tudo para lá e só então guarda o novo registro. Copiar custa, mas acontece raramente.",
                 "The **dynamic array** solves it like this: get a new shelf with **double** the drawers, copy everything over and only then store the new record. Copying costs, but it rarely happens."),
               titulo=P("Dobrar e copiar", "Double and copy")),
        cartao(P("Com o dobro, depois de copiar 8 registros você ganha 8 vagas livres. Somando tudo, cada inserção no fim custa, **em média**, uma quantidade constante: é o custo **amortizado** O(1).",
                 "With doubling, after copying 8 records you gain 8 free slots. Adding it all up, each append costs, **on average**, a constant amount: the **amortized** O(1) cost."), quem="octo",
               titulo=P("Custo amortizado", "Amortized cost"),
               termo=(P("Custo amortizado", "Amortized cost"), P("Custo médio por operação numa longa sequência, contando as raras operações caras.", "Average cost per operation over a long sequence, counting the rare expensive ones."))),
    ],
    "exercicios": [
        num(P("A prateleira tem capacidade **4** e está cheia. Para guardar o 5º registro, quantos registros são **copiados** para a prateleira nova?", "The shelf has capacity **4** and is full. To store the 5th record, how many records are **copied** to the new shelf?"), 4,
            [P("Quem já estava na prateleira cheia?", "Who was already on the full shelf?"),
             P("O novo não é copiado: ele é guardado depois.", "The new one isn't copied: it is stored afterwards."),
             P("Exemplo resolvido: os **4** antigos vão para a prateleira de 8; depois o 5º entra.", "Worked example: the **4** old ones go to the 8-drawer shelf; then the 5th goes in.")],
            P("Ao encher, copia-se tudo o que existe: O(n) naquela inserção, rara.", "When full, everything is copied: O(n) on that one, rare insertion."),
            erros=[erro(5, "O 5º não é copiado, ele é guardado na prateleira nova.", "The 5th isn't copied, it's stored on the new shelf."), erro(8, "8 é a capacidade nova, não quantos foram copiados.", "8 is the new capacity, not how many were copied.")]),
        num(P("A capacidade começa em 1 e dobra sempre que enche: 1, 2, 4, 8… Depois de guardar **9** registros, qual é a capacidade?", "Capacity starts at 1 and doubles whenever it fills: 1, 2, 4, 8… After storing **9** records, what is the capacity?"), 16,
            [P("Com 8 registros, a prateleira de 8 está cheia.", "With 8 records, the 8-drawer shelf is full."),
             P("O 9º obriga a dobrar mais uma vez.", "The 9th forces one more doubling."),
             P("Exemplo resolvido: 1 → 2 → 4 → 8 → **16** (no 9º registro).", "Worked example: 1 → 2 → 4 → 8 → **16** (at the 9th record).")],
            P("Dobrando, a capacidade é sempre a menor potência de 2 que cabe os registros.", "By doubling, capacity is always the smallest power of 2 that fits the records."),
            erros=[erro(9, "A prateleira não cresce de um em um: ela dobra.", "The shelf doesn't grow one by one: it doubles."), erro(8, "8 enche com 8 registros; o 9º precisa de mais espaço.", "8 fills up with 8 records; the 9th needs more room.")]),
        esc(P("Lia sugeriu: “quando encher, cria uma prateleira com **uma** gaveta a mais”. Qual é o problema?", "Lia suggested: “when it fills, make a shelf with **one** more drawer”. What's the problem?"), [
            op("Nenhum, gasta menos memória", "None, it uses less memory", False, "Economiza memória, mas copia tudo a cada inserção.", "It saves memory, but copies everything on every insertion."),
            op("Copiaria tudo a cada inserção: n inserções custariam perto de n²", "It would copy everything on every insertion: n insertions would cost close to n²", True, "1 + 2 + 3 + … + n cópias: quadrático. Dobrar dilui a cópia.", "1 + 2 + 3 + … + n copies: quadratic. Doubling spreads the copying out."),
            op("A prateleira ficaria grande demais", "The shelf would get too big", False, "É o contrário: cresce devagar demais.", "It's the opposite: it grows too slowly.")],
            [P("Quantas vezes copiaria tudo em 1.000 inserções?", "How many times would it copy everything in 1,000 insertions?"),
             P("Lembre a soma 1 + 2 + … + n do mundo 01.", "Remember the sum 1 + 2 + … + n from world 01."),
             P("Exemplo resolvido: +1 copia 1, 2, 3, …, 999 registros: ≈ 500.000 cópias. Dobrando: ≈ 1.000 cópias no total.", "Worked example: +1 copies 1, 2, 3, …, 999 records: ≈ 500,000 copies. Doubling: ≈ 1,000 copies in total.")],
            P("Crescer em proporção (dobrar) mantém o custo médio constante; crescer de um em um vira O(n²).", "Growing proportionally (doubling) keeps the average cost constant; growing one by one becomes O(n²)."), quem="lia"),
    ],
    "diario": P("Vetor dinâmico: ao encher, prateleira nova com o dobro e copia tudo. Cópia rara → inserir no fim é O(1) amortizado.", "Dynamic array: when full, a new shelf with double the size and copy everything. Rare copying → appending is O(1) amortized."),
}

AC_INS = [{"id": "x-c", "de": "X", "para": "C", "texto": P("Apontar **X** → **C**", "Point **X** → **C**"), "ok": P("X já sabe quem vem depois dele. Ninguém se perdeu.", "X already knows who comes after it. Nobody got lost.")},
          {"id": "b-x", "de": "B", "para": "X", "texto": P("Apontar **B** → **X**", "Point **B** → **X**"),
           "fb": P("B passou a apontar para X, mas X ainda não aponta para ninguém: C e D ficaram inalcançáveis! Primeiro faça X apontar para C.", "B now points to X, but X doesn't point anywhere yet: C and D became unreachable! First make X point to C.")},
          {"id": "a-x", "de": "A", "para": "X", "texto": P("Apontar **A** → **X**", "Point **A** → **X**"), "fb": P("Isso põe X depois de A e perde B, C e D. A tarefa é pôr X depois de B.", "That puts X after A and loses B, C and D. The task is to put X after B.")}]
l_lista = {
    "id": "listas-encadeadas", "mundo": "03", "tipo": "licao", "minutos": 7, "quem": "octo",
    "titulo": P("Listas encadeadas: correntes de ponteiros", "Linked lists: chains of pointers"),
    "seo": {"slug": "lista-encadeada", "titulo": P("Lista encadeada explicada: ponteiros, inserção e vetor vs lista (aula grátis)", "Linked list explained: pointers, insertion and array vs list (free lesson)"),
            "descricao": P("Aprenda o que é uma lista encadeada, como inserir e remover trocando ponteiros na ordem certa e quando ela é melhor ou pior que um vetor, com uma bancada interativa.",
                           "Learn what a linked list is, how to insert and remove by changing pointers in the right order and when it beats or loses to an array, with an interactive bench.")},
    "cartoes": [
        cartao(P("E se os registros não precisassem ficar lado a lado? Na **lista encadeada**, cada registro (um **nó**) pode estar em qualquer canto do arquivo e guarda um bilhete: “o próximo está ali”. Esse bilhete é o **ponteiro**.",
                 "What if the records didn't have to sit side by side? In a **linked list**, each record (a **node**) can be anywhere in the archive and holds a note: “the next one is over there”. That note is the **pointer**."), quem="octo",
               titulo=P("Uma corrente", "A chain"),
               termo=(P("Ponteiro", "Pointer"), P("Referência que diz onde está outro dado; na lista, aponta para o próximo nó.", "A reference saying where other data is; in a list, it points to the next node."))),
        cartao(P("Inserir no meio é só trocar **dois ponteiros**, sem deslocar ninguém: O(1), se você já está no nó certo. Mas a ordem importa: primeiro o novo nó aponta para o resto, depois o anterior aponta para o novo.",
                 "Inserting in the middle is just changing **two pointers**, without shifting anyone: O(1), if you're already at the right node. But the order matters: first the new node points to the rest, then the previous one points to the new one."),
               titulo=P("Inserir sem empurrar", "Inserting without pushing")),
        cartao(P("O preço: não existe acesso direto. Para chegar ao 500º nó, é preciso seguir 499 ponteiros: O(n). Vetor e lista são trocas: cada um é bom no que o outro é ruim.",
                 "The price: there's no direct access. To reach the 500th node, you have to follow 499 pointers: O(n). Arrays and lists are trade-offs: each is good at what the other is bad at."), quem="mora",
               titulo=P("O preço da corrente", "The price of the chain"),
               termo=(P("Lista encadeada", "Linked list"), P("Sequência de nós ligados por ponteiros; insere fácil, mas o acesso é sequencial.", "A sequence of nodes linked by pointers; easy to insert into, but access is sequential."))),
    ],
    "exercicios": [
        banc(P("Insira o nó **X** depois do **B** na lista A → B → C → D.", "Insert node **X** after **B** in the list A → B → C → D."),
             {"tipo": "lista", "nos": ["A", "B", "C", "D"], "novo": "X", "acoes": AC_INS, "certa": ["x-c", "b-x"]},
             [P("Se B deixar de apontar para C, alguém ainda sabe onde está o C?", "If B stops pointing to C, does anyone still know where C is?"),
              P("Faça o novo nó segurar o resto da corrente antes.", "Make the new node hold the rest of the chain first."),
              P("Exemplo resolvido: X → C (X segura o resto), depois B → X. Lista: A → B → X → C → D.", "Worked example: X → C (X holds the rest), then B → X. List: A → B → X → C → D.")],
             P("Inserir na lista: novo aponta para o sucessor, depois o anterior aponta para o novo. Dois ponteiros, nenhum deslocamento.", "Inserting into a list: the new node points to the successor, then the previous one points to the new node. Two pointers, no shifts."),
             previsao=prev(P("Qual ponteiro deve mudar **primeiro**?", "Which pointer should change **first**?"),
                           [P("B passa a apontar para X", "B points to X"), P("X passa a apontar para C", "X points to C"), P("Tanto faz", "It doesn't matter")], 1,
                           P("Se B mudar antes, ninguém mais aponta para C: o resto da lista se perde.", "If B changes first, nobody points to C anymore: the rest of the list is lost."))),
        esc(P("Para ler o **5º nó** de uma lista encadeada, a partir do início, quantos ponteiros você segue?", "To read the **5th node** of a linked list, starting from the head, how many pointers do you follow?"), [
            op("Nenhum: é só pedir o 5º", "None: just ask for the 5th", False, "Isso vale para vetor. Na lista, os nós podem estar em qualquer lugar.", "That applies to arrays. In a list, nodes can be anywhere."),
            op("4", "4", True, "Do 1º para o 2º, 3º, 4º e 5º: quatro saltos. Acesso O(n).", "From the 1st to the 2nd, 3rd, 4th and 5th: four hops. O(n) access."),
            op("5", "5", False, "O início já te deixa no 1º nó.", "The head already puts you at the 1st node.")],
            [P("Onde você está ao começar?", "Where are you when you start?"),
             P("Cada ponteiro leva ao nó seguinte.", "Each pointer takes you to the next node."),
             P("Exemplo resolvido: 1º → 2º → 3º → 4º → 5º: **4** ponteiros.", "Worked example: 1st → 2nd → 3rd → 4th → 5th: **4** pointers.")],
            P("Lista encadeada não tem acesso direto: chegar ao k-ésimo custa k − 1 saltos.", "A linked list has no direct access: reaching the k-th costs k − 1 hops.")),
        banc(P("Vetor ou lista encadeada? Escolha a estrutura melhor para cada uso.", "Array or linked list? Choose the better structure for each use."),
             {"tipo": "classificar", "categorias": [{"id": "v", "texto": P("Vetor", "Array")}, {"id": "l", "texto": P("Lista encadeada", "Linked list")}], "itens": [
                 {"texto": P("Ler muitas vezes o registro de uma posição qualquer (a 300ª, a 812ª…)", "Read the record at an arbitrary position many times (the 300th, the 812th…)"), "certa": "v", "fb": P("Acesso por índice é O(1) no vetor e O(n) na lista.", "Access by index is O(1) in an array and O(n) in a list.")},
                 {"texto": P("Inserir registros **no começo** o tempo todo", "Insert records **at the start** all the time"), "certa": "l", "fb": P("No vetor, cada inserção no começo desloca todos; na lista, é trocar um ponteiro.", "In an array, each insertion at the start shifts everyone; in a list, it's one pointer change.")},
                 {"texto": P("Fazer busca binária", "Run a binary search"), "certa": "v", "fb": P("A busca binária pula para o meio: precisa de acesso direto.", "Binary search jumps to the middle: it needs direct access.")},
                 {"texto": P("Tirar um nó do meio quando você já está no nó anterior", "Remove a node from the middle when you're already at the previous node"), "certa": "l", "fb": P("É trocar um ponteiro, sem deslocar ninguém.", "It's one pointer change, no shifting.")}]},
             [P("Precisa pular direto para uma posição? Vetor.", "Need to jump straight to a position? Array."),
              P("Muitas inserções e remoções no começo ou no meio? Lista.", "Lots of insertions and removals at the start or middle? List."),
              P("Exemplo resolvido: posição qualquer → vetor; inserir no começo → lista; busca binária → vetor; remover do meio (já no nó) → lista.", "Worked example: arbitrary position → array; insert at start → list; binary search → array; remove from middle (already at node) → list.")],
             P("Não existe estrutura melhor em tudo; existe a melhor para o padrão de uso.", "There's no structure that's best at everything; there's the best for the usage pattern.")),
    ],
    "diario": P("Lista encadeada: nós ligados por ponteiros. Inserir/remover (já no lugar) O(1), acesso por posição O(n). Inserir: primeiro o novo aponta para o resto.", "Linked list: nodes linked by pointers. Insert/remove (already in place) O(1), access by position O(n). Inserting: first the new node points to the rest."),
}

AC_REM = [{"id": "b-d", "de": "B", "para": "D", "texto": P("Apontar **B** → **D**", "Point **B** → **D**"), "ok": P("B pula o C e aponta direto para o D.", "B skips C and points straight to D.")},
          {"id": "c-a", "de": "C", "para": "A", "texto": P("Apontar **C** → **A**", "Point **C** → **A**"), "fb": P("Isso cria um ciclo e não tira o C da lista. Quem precisa mudar é quem aponta para o C.", "That creates a cycle and doesn't take C out of the list. The one that must change is whoever points to C.")},
          {"id": "a-c", "de": "A", "para": "C", "texto": P("Apontar **A** → **C**", "Point **A** → **C**"), "fb": P("Assim o B some, não o C.", "That makes B disappear, not C.")}]
d_arrays = {
    "id": "desafio-prateleira-e-corrente", "mundo": "03", "tipo": "desafio", "minutos": 6, "quem": "mora",
    "titulo": P("Desafio: prateleira e corrente", "Challenge: shelf and chain"),
    "exercicios": [
        banc(P("Um registro atrasado, **C**, precisa entrar no índice 1 da prateleira em ordem.", "A late record, **C**, has to go into index 1 of the ordered shelf."),
             {"tipo": "vetor", "valores": ["A", "E", "G", "L"], "capacidade": 5, "tarefa": {"op": "inserir", "pos": 1, "valor": "C"}},
             [P("Comece pela última gaveta ocupada.", "Start with the last occupied drawer."),
              P("Desloque L, G e E.", "Shift L, G and E."),
              P("Exemplo resolvido: L→4, G→3, E→2, C entra no 1.", "Worked example: L→4, G→3, E→2, C goes into 1.")],
             P("Três deslocamentos: n − i = 4 − 1.", "Three shifts: n − i = 4 − 1.")),
        banc(P("Agora tire o nó **C** da lista A → B → C → D.", "Now take node **C** out of the list A → B → C → D."),
             {"tipo": "lista", "nos": ["A", "B", "C", "D"], "acoes": AC_REM, "certa": ["b-d"]},
             [P("Quem aponta para o C?", "Who points to C?"),
              P("Faça esse nó pular o C.", "Make that node skip C."),
              P("Exemplo resolvido: B → D. Ninguém aponta mais para C: ele saiu da lista.", "Worked example: B → D. Nobody points to C anymore: it's out of the list.")],
             P("Remover da lista: o anterior aponta para o seguinte. Um ponteiro só.", "Removing from a list: the previous node points to the next one. Just one pointer.")),
        esc(P("O índice de etiquetas recebe **milhares de leituras por posição** e quase nunca muda. Qual estrutura?", "The tag index gets **thousands of reads by position** and almost never changes. Which structure?"), [
            op("Lista encadeada", "Linked list", False, "Cada leitura custaria seguir ponteiros: O(n) por leitura.", "Each read would mean following pointers: O(n) per read."),
            op("Vetor", "Array", True, "Leituras por índice O(1); as raras mudanças pagam O(n).", "Reads by index O(1); the rare changes pay O(n)."),
            op("Tanto faz", "Either", False, "Com milhares de leituras, a diferença é enorme.", "With thousands of reads, the difference is huge.")],
            [P("Qual operação acontece mais?", "Which operation happens most?"),
             P("Qual estrutura faz essa operação em O(1)?", "Which structure does that operation in O(1)?"),
             P("Exemplo resolvido: muita leitura por posição → vetor.", "Worked example: lots of reads by position → array.")],
            P("Escolha pela operação mais frequente.", "Choose by the most frequent operation.")),
    ],
}

# ===================================================================================================
# MUNDO 04 · SEARCH
# ===================================================================================================
l_linear = {
    "id": "busca-linear", "mundo": "04", "tipo": "licao", "minutos": 5, "quem": "octo",
    "titulo": P("Busca linear: uma gaveta de cada vez", "Linear search: one drawer at a time"),
    "seo": {"slug": "busca-linear", "titulo": P("Busca linear (sequencial): como funciona e quanto custa (aula grátis)", "Linear (sequential) search: how it works and what it costs (free lesson)"),
            "descricao": P("Pratique a busca linear abrindo gavetas uma a uma, entenda quando ela para, por que custa O(n) no pior caso e por que ela funciona até em listas fora de ordem.",
                           "Practise linear search by opening drawers one by one, understand when it stops, why it costs O(n) in the worst case and why it works even on unsorted lists.")},
    "cartoes": [
        cartao(P("Chegou a hora de achar registros! O jeito mais simples: abrir as gavetas **uma de cada vez**, da primeira em diante, até achar. Isso é a **busca linear** (ou sequencial).",
                 "Time to find records! The simplest way: open the drawers **one at a time**, from the first onwards, until you find it. That's **linear search** (or sequential search)."), quem="octo",
               titulo=P("Gaveta por gaveta", "Drawer by drawer"),
               termo=(P("Busca linear", "Linear search"), P("Olhar os itens um a um até achar o procurado ou acabar a lista.", "Looking at items one by one until the target is found or the list runs out."))),
        cartao(P("Ela para em dois casos: **achou**, ou **acabaram as gavetas** (e aí sabemos que não está lá). Pior caso: n aberturas, O(n).",
                 "It stops in two cases: **found it**, or **the drawers ran out** (and then we know it isn't there). Worst case: n openings, O(n)."),
               titulo=P("Quando parar", "When to stop"),
               codigo=linhas((0, "para i de 0 até n − 1:", "for i from 0 to n − 1:"), (1, "se gaveta[i] = alvo:", "if drawer[i] = target:"), (2, "devolva i", "return i"), (0, "devolva “não está”", "return “not here”"))),
        cartao(P("A grande vantagem: funciona **com qualquer ordem**. As gavetas podem estar bagunçadas que a busca linear acha mesmo assim.",
                 "The big advantage: it works **in any order**. The drawers can be jumbled and linear search still finds it."), quem="mora",
               titulo=P("Não exige ordem", "No order required")),
    ],
    "exercicios": [
        banc(P("As gavetas estão fora de ordem. Ache o código **58**.", "The drawers are out of order. Find code **58**."),
             {"tipo": "busca", "modo": "linear", "valores": [31, 7, 92, 15, 64, 58, 23, 80, 46, 12], "alvo": 58},
             [P("Sem ordem, nenhuma gaveta dá pista sobre as outras.", "Without order, no drawer gives a clue about the others."),
              P("Abra da esquerda para a direita.", "Open from left to right."),
              P("Exemplo resolvido: 31, 7, 92, 15, 64, **58**: achou na gaveta 5, com 6 aberturas.", "Worked example: 31, 7, 92, 15, 64, **58**: found in drawer 5, with 6 openings.")],
             P("Sem ordem, a busca linear é o melhor que dá para fazer: cada gaveta só fala de si mesma.", "Without order, linear search is the best you can do: each drawer only tells you about itself."),
             previsao=prev(P("Com 10 gavetas fora de ordem, no **pior caso** quantas você abre?", "With 10 unsorted drawers, in the **worst case** how many do you open?"),
                           [P("1", "1"), P("5", "5"), P("10", "10")], 2,
                           P("Se o código estiver na última (ou não existir), abre as 10.", "If the code is in the last one (or doesn't exist), you open all 10."))),
        num(P("Um acervo tem **2.500** gavetas. No pior caso, quantas a busca linear abre para concluir que um código **não está lá**?", "An archive has **2,500** drawers. In the worst case, how many does linear search open to conclude a code **isn't there**?"), 2500,
            [P("Dá para parar antes de abrir todas?", "Can you stop before opening them all?"),
             P("Só abrindo a última você tem certeza.", "Only by opening the last one can you be sure."),
             P("Exemplo resolvido: para dizer “não está”, abre as **2.500**.", "Worked example: to say “not here”, it opens all **2,500**.")],
            P("Provar ausência com busca linear exige olhar tudo: O(n).", "Proving absence with linear search requires looking at everything: O(n)."),
            erros=[erro(1250, "Isso é a média quando o código existe. Para provar que não está, é preciso abrir todas.", "That's the average when the code exists. To prove it isn't there, you must open all.")]),
        esc(P("Lia parou a busca na gaveta 6 porque “estava cansada”, sem achar o código. Ela pode dizer que o código não está no acervo?", "Lia stopped the search at drawer 6 because she “was tired”, without finding the code. Can she say the code isn't in the archive?"), [
            op("Sim, já olhou bastante", "Yes, she has looked enough", False, "O código pode estar na gaveta 7 ou em qualquer uma depois.", "The code could be in drawer 7 or any after it."),
            op("Não: só dá para concluir isso depois de olhar todas", "No: she can only conclude that after looking at all of them", True, "As duas paradas válidas são “achou” e “acabaram as gavetas”.", "The two valid stops are “found it” and “ran out of drawers”."),
            op("Sim, se a gaveta 6 era a do meio", "Yes, if drawer 6 was the middle one", False, "Sem ordem, o meio não diz nada sobre o resto.", "Without order, the middle says nothing about the rest.")],
            [P("O que pode estar nas gavetas que ela não abriu?", "What could be in the drawers she didn't open?"),
             P("Quais são as duas condições de parada?", "What are the two stop conditions?"),
             P("Exemplo resolvido: as gavetas 7 em diante não foram vistas; o código pode estar lá.", "Worked example: drawers 7 onwards weren't seen; the code may be there.")],
            P("Busca correta para só quando acha ou quando não sobra nada para olhar.", "A correct search only stops when it finds the target or when there's nothing left to look at."), quem="lia"),
    ],
    "diario": P("Busca linear: olha um por um; para ao achar ou ao acabar. Funciona sem ordem. Pior caso O(n).", "Linear search: look one by one; stop when found or when it runs out. Works without order. Worst case O(n)."),
}

l_precondicao = {
    "id": "a-pre-condicao", "mundo": "04", "tipo": "licao", "minutos": 6, "quem": "mora",
    "titulo": P("A pré-condição: a lista precisa estar ordenada", "The precondition: the list must be sorted"),
    "seo": {"slug": "busca-binaria-precisa-de-lista-ordenada", "titulo": P("Por que a busca binária precisa de lista ordenada (pré-condição)", "Why binary search needs a sorted list (precondition)"),
            "descricao": P("Veja a busca binária falhar numa lista fora de ordem e entenda o que é uma pré-condição, por que ela importa e quando vale a pena ordenar antes de buscar.",
                           "Watch binary search fail on an unsorted list and understand what a precondition is, why it matters and when it pays to sort before searching.")},
    "cartoes": [
        cartao(P("Com as gavetas **em ordem**, cada gaveta aberta fala das outras: se ela tem 40 e você procura 58, o 58 só pode estar à direita. Metade das gavetas some de uma vez.",
                 "With the drawers **in order**, each opened drawer tells you about the others: if it holds 40 and you're looking for 58, 58 can only be to the right. Half the drawers vanish at once."), quem="octo",
               titulo=P("A ordem fala", "Order speaks")),
        cartao(P("Mas isso só vale **se** as gavetas estiverem em ordem. Uma condição que precisa ser verdadeira antes de um algoritmo rodar se chama **pré-condição**. Sem ela, o algoritmo pode dar a resposta errada **sem avisar**.",
                 "But that only holds **if** the drawers are in order. A condition that must be true before an algorithm runs is called a **precondition**. Without it, the algorithm may give the wrong answer **without warning**."), quem="mora",
               titulo=P("Pré-condição", "Precondition"),
               termo=(P("Pré-condição", "Precondition"), P("O que precisa ser verdade antes de rodar um algoritmo para que ele funcione.", "What must be true before running an algorithm for it to work."))),
    ],
    "exercicios": [
        banc(P("Estas gavetas **não estão em ordem**. Use só “abrir a do meio” e veja o que acontece ao procurar o **72**.", "These drawers are **not in order**. Use only “open the middle one” and see what happens when looking for **72**."),
             {"tipo": "busca", "modo": "binaria", "soMeio": True, "valores": [50, 72, 13, 88, 41, 9, 60, 27, 95, 34, 66], "alvo": 72},
             [P("Aperte “abrir a do meio” até o processo terminar.", "Press “open the middle one” until the process ends."),
              P("Repare: o 72 está à esquerda, mas foi descartado.", "Notice: 72 is on the left, but it was discarded."),
              P("Exemplo resolvido: meio = 9 (< 72) → descarta a esquerda, onde o 72 estava. A busca termina sem achar.", "Worked example: middle = 9 (< 72) → discards the left, where 72 was. The search ends without finding it.")],
             P("A busca binária confiou numa ordem que não existia e jogou fora a metade certa. Pré-condição quebrada = resposta errada, sem aviso.", "Binary search trusted an order that didn't exist and threw away the right half. Broken precondition = wrong answer, no warning."),
             previsao=prev(P("Usando a estratégia de abrir o meio e descartar metades nessas gavetas fora de ordem, Octo…", "Using the open-the-middle, discard-half strategy on these unsorted drawers, Octo…"),
                           [P("acha o 72 do mesmo jeito", "finds 72 anyway"), P("pode descartar justo a metade com o 72 e não achar", "may discard exactly the half with 72 and not find it"), P("fica num laço infinito", "gets stuck in an infinite loop")], 1,
                           P("Descartar metades só é seguro com ordem; sem ela, a metade descartada pode conter o alvo.", "Discarding halves is only safe with order; without it, the discarded half may contain the target."))),
        esc(P("Qual é a pré-condição da busca binária?", "What is binary search's precondition?"), [
            op("A lista ter um número ímpar de itens", "The list having an odd number of items", False, "Funciona com qualquer quantidade; o meio é arredondado.", "It works with any count; the middle is rounded."),
            op("A lista estar ordenada", "The list being sorted", True, "É a ordem que permite descartar metade a cada passo.", "Order is what lets you discard half at every step."),
            op("O alvo estar na lista", "The target being in the list", False, "Ela também serve para concluir que algo não está, desde que haja ordem.", "It also serves to conclude something isn't there, as long as there's order.")],
            [P("O que deu errado na bancada?", "What went wrong on the bench?"),
             P("O que faz uma gaveta “falar” das outras?", "What makes one drawer “speak” about the others?"),
             P("Exemplo resolvido: em ordem, menor que o alvo → alvo à direita. Sem ordem, não dá para concluir nada. Pré-condição: lista ordenada.", "Worked example: in order, smaller than target → target to the right. Without order, nothing can be concluded. Precondition: sorted list.")],
            P("Antes de usar um algoritmo, confira a pré-condição dele.", "Before using an algorithm, check its precondition.")),
        esc(P("O acervo de 1.000 gavetas está bagunçado. Mora vai fazer **uma única** busca. O que compensa?", "The 1,000-drawer archive is jumbled. Mora will do **a single** search. What pays off?"), [
            op("Ordenar tudo (≈ 10.000 operações) e depois fazer busca binária", "Sort everything (≈ 10,000 operations) and then binary search", False, "Ordenar custa bem mais que as 1.000 aberturas de uma busca linear.", "Sorting costs much more than the 1,000 openings of one linear search."),
            op("Busca linear direto (até 1.000 aberturas)", "Linear search straight away (up to 1,000 openings)", True, "Para uma busca só, ordenar não se paga.", "For a single search, sorting doesn't pay for itself."),
            op("Busca binária sem ordenar", "Binary search without sorting", False, "Pré-condição quebrada: pode errar.", "Broken precondition: it may be wrong.")],
            [P("Compare o custo total de cada opção.", "Compare the total cost of each option."),
             P("Ordenar só vale se você for buscar muitas vezes.", "Sorting only pays if you'll search many times."),
             P("Exemplo resolvido: 1 busca → linear ≤ 1.000; ordenar + binária ≈ 10.010. Já com 500 buscas: linear ≈ 500.000; ordenar uma vez + 500 binárias ≈ 15.000.", "Worked example: 1 search → linear ≤ 1,000; sort + binary ≈ 10,010. With 500 searches: linear ≈ 500,000; sort once + 500 binary ≈ 15,000.")],
            P("Ordenar é investimento: compensa quando há muitas buscas depois.", "Sorting is an investment: it pays off when there are many searches afterwards."), quem="mora"),
    ],
    "diario": P("Pré-condição da busca binária: lista ordenada. Sem ela, erra sem avisar. Ordenar antes compensa quando há muitas buscas.", "Binary search's precondition: a sorted list. Without it, it fails silently. Sorting first pays off when there are many searches."),
}

LISTA_BIN = [3, 8, 12, 17, 21, 26, 30, 34, 39, 44, 48, 53, 57, 62, 68]
COD_BIN = linhas((0, "ini ← 0; fim ← n − 1", "ini ← 0; fim ← n − 1"), (0, "enquanto ini ≤ fim:", "while ini ≤ fim:"), (1, "meio ← (ini + fim) div 2", "meio ← (ini + fim) div 2"),
                 (1, "se lista[meio] = alvo: devolva meio", "if lista[meio] = target: return meio"), (1, "se lista[meio] < alvo: ini ← meio + 1", "if lista[meio] < target: ini ← meio + 1"),
                 (1, "senão: fim ← meio − 1", "else: fim ← meio − 1"), (0, "devolva “não está”", "return “not here”"))
R_BIN = rastro_binaria(LISTA_BIN, 48)
l_binaria = {
    "id": "busca-binaria", "mundo": "04", "tipo": "licao", "minutos": 7, "quem": "octo",
    "titulo": P("Busca binária: descartar metade a cada passo", "Binary search: discard half at every step"),
    "seo": {"slug": "busca-binaria", "titulo": P("Busca binária explicada passo a passo: aula grátis e interativa", "Binary search explained step by step: free interactive lesson"),
            "descricao": P("Aprenda a busca binária abrindo gavetas em ordem, rastreie as variáveis início, fim e meio e entenda por que ela acha qualquer item entre 15 em no máximo 4 passos.",
                           "Learn binary search by opening ordered drawers, trace the start, end and middle variables and understand why it finds any item among 15 in at most 4 steps.")},
    "cartoes": [
        cartao(P("A **busca binária** abre sempre a gaveta do **meio** do trecho que ainda pode ter o alvo. Se o valor for menor que o alvo, descarta a metade da esquerda; se for maior, a da direita. Repete até achar ou não sobrar nada.",
                 "**Binary search** always opens the **middle** drawer of the stretch that may still hold the target. If the value is smaller than the target, discard the left half; if larger, the right half. Repeat until found or nothing is left."), quem="octo",
               titulo=P("Sempre o meio", "Always the middle"),
               termo=(P("Busca binária", "Binary search"), P("Em lista ordenada, olhar o meio e descartar a metade que não pode ter o alvo, repetindo.", "In a sorted list, look at the middle and discard the half that can't hold the target, repeatedly."))),
        cartao(P("Duas variáveis marcam o trecho vivo: **ini** e **fim**. O meio é (ini + fim) div 2. Cada passo move ini ou fim para além do meio, e o trecho encolhe pela metade.",
                 "Two variables mark the live stretch: **ini** and **fim** (start and end). The middle is (ini + fim) div 2. Each step moves ini or fim past the middle, and the stretch halves."),
               titulo=P("ini, fim e meio", "ini, fim and meio"), codigo=COD_BIN),
        cartao(P("15 gavetas → 7 → 3 → 1: no máximo **4** aberturas. É o log₂ do mundo 02 trabalhando: busca binária é **O(log n)**.",
                 "15 drawers → 7 → 3 → 1: at most **4** openings. That's the log₂ from world 02 at work: binary search is **O(log n)**."), quem="mora",
               titulo=P("Quantos passos", "How many steps")),
    ],
    "exercicios": [
        banc(P("As 15 gavetas estão em ordem. Ache o **48** abrindo no máximo **4**.", "The 15 drawers are in order. Find **48** opening at most **4**."),
             {"tipo": "busca", "modo": "binaria", "valores": LISTA_BIN, "alvo": 48, "limite": 4},
             [P("Comece pela gaveta do meio (índice 7).", "Start with the middle drawer (index 7)."),
              P("34 < 48: o 48 está à direita. Qual é o meio de 8 a 14?", "34 < 48: 48 is to the right. What's the middle of 8 to 14?"),
              P("Exemplo resolvido: gaveta 7 (34) → gaveta 11 (53) → gaveta 9 (44) → gaveta 10 (**48**). Quatro aberturas.", "Worked example: drawer 7 (34) → drawer 11 (53) → drawer 9 (44) → drawer 10 (**48**). Four openings.")],
             P("Cada abertura cortou o trecho pela metade: 15 → 7 → 3 → 1.", "Each opening cut the stretch in half: 15 → 7 → 3 → 1."),
             previsao=prev(P("Com 15 gavetas em ordem, no máximo quantas aberturas a busca binária precisa?", "With 15 sorted drawers, at most how many openings does binary search need?"),
                           [P("4", "4"), P("8", "8"), P("15", "15")], 0,
                           P("15 → 7 → 3 → 1: quatro cortes pela metade.", "15 → 7 → 3 → 1: four halvings."))),
        banc(P("Rastreie a busca binária do **48** e preveja as variáveis.", "Trace the binary search for **48** and predict the variables."),
             {"tipo": "rastrear", "codigo": COD_BIN, "variaveis": ["ini", "fim", "meio", "lista[meio]"], "passos": R_BIN,
              "paradas": [{"passo": indice_passo(R_BIN, "meio", 11), "var": "meio", "valor": 11, "fb": P("Depois de ini ← 8, o trecho é 8 a 14: (8 + 14) div 2 = 11.", "After ini ← 8, the stretch is 8 to 14: (8 + 14) div 2 = 11.")},
                          {"passo": indice_passo(R_BIN, "fim", 10), "var": "fim", "valor": 10, "fb": P("53 > 48: fim ← meio − 1 = 11 − 1.", "53 > 48: fim ← meio − 1 = 11 − 1.")}]},
             [P("meio = (ini + fim) div 2, arredondando para baixo.", "meio = (ini + fim) div 2, rounding down."),
              P("Se lista[meio] < alvo, ini passa para meio + 1.", "If lista[meio] < target, ini becomes meio + 1."),
              P("Exemplo resolvido: (0,14) meio 7 → ini 8; (8,14) meio 11 → fim 10; (8,10) meio 9 → ini 10; (10,10) meio 10: achou.", "Worked example: (0,14) meio 7 → ini 8; (8,14) meio 11 → fim 10; (8,10) meio 9 → ini 10; (10,10) meio 10: found.")],
             P("O invariante da busca binária: se o alvo está na lista, ele está entre ini e fim.", "Binary search's invariant: if the target is in the list, it is between ini and fim.")),
        num(P("Com **31** gavetas em ordem, no máximo quantas aberturas a busca binária precisa?", "With **31** sorted drawers, at most how many openings does binary search need?"), 5,
            [P("Corte pela metade (descartando a gaveta aberta): 31 → 15 → …", "Halve it (discarding the opened drawer): 31 → 15 → …"),
             P("Continue até sobrar 1.", "Keep going until 1 is left."),
             P("Exemplo resolvido: 31 → 15 → 7 → 3 → 1: **5** aberturas (2⁵ = 32).", "Worked example: 31 → 15 → 7 → 3 → 1: **5** openings (2⁵ = 32).")],
            P("Dobrar as gavetas acrescenta só uma abertura. Isso é O(log n).", "Doubling the drawers adds just one opening. That's O(log n)."),
            erros=[erro(4, "4 dá para até 15 gavetas. Com 31, é uma a mais.", "4 works for up to 15 drawers. With 31, it's one more."), erro(16, "16 é a metade, não o número de passos.", "16 is half, not the number of steps.")]),
    ],
    "diario": P("Busca binária: abre o meio, descarta a metade que não pode ter o alvo, repete. Invariante: o alvo, se existe, está entre ini e fim. O(log n).", "Binary search: open the middle, discard the half that can't hold the target, repeat. Invariant: the target, if present, is between ini and fim. O(log n)."),
}

l_milhao = {
    "id": "um-milhao-em-20-passos", "mundo": "04", "tipo": "licao", "minutos": 5, "quem": "mora",
    "titulo": P("Um milhão de registros em 20 passos", "A million records in 20 steps"),
    "seo": {"slug": "complexidade-da-busca-binaria", "titulo": P("Complexidade da busca binária: O(log n) na prática (aula grátis)", "Binary search complexity: O(log n) in practice (free lesson)"),
            "descricao": P("Entenda na prática por que a busca binária acha um item entre um milhão em cerca de 20 passos, compare com a busca linear e aprenda a escolher entre as duas.",
                           "Understand in practice why binary search finds an item among a million in about 20 steps, compare it with linear search and learn to choose between them.")},
    "cartoes": [
        cartao(P("Busca linear num milhão de registros: até 1.000.000 de aberturas. Busca binária: cerca de **20**. Não é um pouco melhor; é outra ordem de grandeza.",
                 "Linear search over a million records: up to 1,000,000 openings. Binary search: about **20**. It's not a bit better; it's another order of magnitude."), quem="mora",
               titulo=P("Outra ordem de grandeza", "Another order of magnitude")),
        cartao(P("É por isso que dicionários, listas telefônicas e índices de bancos de dados guardam tudo **em ordem**: pagam o custo de ordenar uma vez e ganham buscas rapidíssimas para sempre.",
                 "That's why dictionaries, phone books and database indexes keep everything **in order**: they pay the cost of sorting once and gain lightning-fast searches forever."), quem="octo",
               titulo=P("Por que tudo é ordenado", "Why everything is sorted")),
    ],
    "exercicios": [
        num(P("Um acervo ordenado tem **1.000.000** de registros. No máximo quantas aberturas a busca binária precisa?", "A sorted archive has **1,000,000** records. At most how many openings does binary search need?"), 20,
            [P("Quantas vezes dá para dividir 1.000.000 por 2 até chegar a 1?", "How many times can you halve 1,000,000 until you reach 1?"),
             P("2¹⁰ = 1.024, perto de mil. E 2²⁰?", "2¹⁰ = 1,024, close to a thousand. And 2²⁰?"),
             P("Exemplo resolvido: 2²⁰ = 1.048.576 ≥ 1.000.000, então no máximo **20** aberturas.", "Worked example: 2²⁰ = 1,048,576 ≥ 1,000,000, so at most **20** openings.")],
            P("log₂ de um milhão ≈ 20. Um bilhão? ≈ 30. Essa é a mágica do O(log n).", "log₂ of a million ≈ 20. A billion? ≈ 30. That's the magic of O(log n)."),
            erros=[erro(500000, "Isso é a média da busca linear. A binária corta pela metade a cada passo.", "That's linear search's average. Binary search halves at every step."), erro(1000, "1.000 seria a raiz quadrada; a binária é ainda melhor: log₂.", "1,000 would be the square root; binary search is even better: log₂.")]),
        banc(P("Linear ou binária? Escolha a busca para cada situação.", "Linear or binary? Choose the search for each situation."),
             {"tipo": "classificar", "categorias": [{"id": "lin", "texto": P("Busca linear", "Linear search")}, {"id": "bin", "texto": P("Busca binária", "Binary search")}], "itens": [
                 {"texto": P("Lista de chegada de pedidos, fora de ordem, consultada **uma vez**", "Arrival list of requests, unsorted, queried **once**"), "certa": "lin", "fb": P("Sem ordem e com uma consulta só, ordenar não compensa.", "Without order and with one query only, sorting doesn't pay.")},
                 {"texto": P("Dicionário em ordem alfabética", "Dictionary in alphabetical order"), "certa": "bin", "fb": P("Já está ordenado: a binária é muito mais rápida.", "It's already sorted: binary is much faster.")},
                 {"texto": P("Índice de códigos ordenado, consultado **10 mil vezes por dia**", "Sorted code index, queried **10 thousand times a day**"), "certa": "bin", "fb": P("Ordem + muitas consultas: binária.", "Order + many queries: binary.")},
                 {"texto": P("Lista encadeada ordenada", "Sorted linked list"), "certa": "lin", "fb": P("Sem acesso direto ao meio, a binária perde a vantagem: chegar ao meio já custa O(n).", "Without direct access to the middle, binary loses its edge: reaching the middle already costs O(n).")}]},
             [P("Pergunte: está ordenado? Dá para pular direto para o meio?", "Ask: is it sorted? Can you jump straight to the middle?"),
              P("Lista encadeada não tem acesso direto.", "A linked list has no direct access."),
              P("Exemplo resolvido: pedidos fora de ordem → linear; dicionário → binária; índice com muitas consultas → binária; lista encadeada → linear.", "Worked example: unsorted requests → linear; dictionary → binary; index with many queries → binary; linked list → linear.")],
             P("Busca binária precisa de duas coisas: ordem e acesso direto (vetor).", "Binary search needs two things: order and direct access (an array).")),
        esc(P("O acervo dobrou de 1 milhão para **2 milhões** de registros ordenados. O que acontece com o pior caso da busca binária?", "The archive doubled from 1 million to **2 million** sorted records. What happens to binary search's worst case?"), [
            op("Dobra: de 20 para 40", "It doubles: from 20 to 40", False, "Isso seria linear. Na binária, dobrar n acrescenta um passo.", "That would be linear. In binary search, doubling n adds one step."),
            op("Uma abertura a mais: de 20 para 21", "One more opening: from 20 to 21", True, "A primeira abertura corta 2 milhões em 1 milhão, e daí em diante é igual.", "The first opening cuts 2 million down to 1 million, and from there it's the same."),
            op("Não muda", "It doesn't change", False, "Muda, mas só um pouquinho.", "It changes, but just a tiny bit.")],
            [P("Lembre do mundo 02: logarítmico, dobrou n…", "Remember world 02: logarithmic, double n…"),
             P("Depois da primeira abertura, quantos sobram?", "After the first opening, how many are left?"),
             P("Exemplo resolvido: 2.000.000 → 1.000.000 (1 passo) → mais 20 = **21**.", "Worked example: 2,000,000 → 1,000,000 (1 step) → 20 more = **21**.")],
            P("O(log n) quase não sente o crescimento: dobrar custa um passo.", "O(log n) barely feels growth: doubling costs one step."), quem="octo"),
    ],
    "diario": P("Binária num milhão ≈ 20 passos; dobrar n soma 1 passo. Precisa de ordem e de acesso direto (vetor). Muitas buscas? Ordene uma vez.", "Binary over a million ≈ 20 steps; doubling n adds 1 step. Needs order and direct access (an array). Many searches? Sort once."),
}

LISTA_31 = [2, 5, 9, 11, 14, 18, 21, 25, 28, 31, 35, 38, 42, 45, 49, 52, 56, 59, 63, 66, 70, 73, 77, 80, 84, 87, 91, 94, 97, 99, 103]
d_search = {
    "id": "desafio-chave-do-acervo", "mundo": "04", "tipo": "desafio", "minutos": 6, "quem": "mora",
    "titulo": P("Desafio: a chave do acervo", "Challenge: the archive key"),
    "exercicios": [
        banc(P("O acervo central tem 31 gavetas em ordem. Ache o **84** com no máximo **5** aberturas.", "The central archive has 31 drawers in order. Find **84** with at most **5** openings."),
             {"tipo": "busca", "modo": "binaria", "valores": LISTA_31, "alvo": 84, "limite": 5},
             [P("O meio de 0 a 30 é 15.", "The middle of 0 to 30 is 15."),
              P("52 < 84: vá para a direita. Meio de 16 a 30?", "52 < 84: go right. Middle of 16 to 30?"),
              P("Exemplo resolvido: gaveta 15 (52) → 23 (80) → 27 (94) → 25 (87) → 24 (**84**).", "Worked example: drawer 15 (52) → 23 (80) → 27 (94) → 25 (87) → 24 (**84**).")],
             P("31 gavetas, 5 aberturas: log₂ 32 = 5.", "31 drawers, 5 openings: log₂ 32 = 5.")),
        esc(P("Lia achou um atalho: “vou fazer busca binária direto na pilha de fichas que acabou de chegar”. O que Mora diz?", "Lia found a shortcut: “I'll binary search straight in the pile of cards that just arrived”. What does Mora say?"), [
            op("“Ótimo, é mais rápido.”", "“Great, it's faster.”", False, "A pilha recém-chegada não está em ordem.", "The freshly arrived pile isn't in order."),
            op("“A pilha está em ordem? Se não, a resposta pode sair errada sem aviso.”", "“Is the pile in order? If not, the answer may come out wrong without warning.”", True, "Pré-condição primeiro.", "Precondition first."),
            op("“Só se forem 31 fichas.”", "“Only if there are 31 cards.”", False, "O número não importa; a ordem sim.", "The count doesn't matter; the order does.")],
            [P("O que a busca binária exige?", "What does binary search require?"),
             P("Fichas recém-chegadas costumam estar em ordem?", "Are freshly arrived cards usually in order?"),
             P("Exemplo resolvido: sem ordem, use linear (ou ordene antes, se forem muitas buscas).", "Worked example: without order, use linear (or sort first, if there will be many searches).")],
            P("Algoritmo certo + pré-condição falsa = resposta errada.", "Right algorithm + false precondition = wrong answer."), quem="mora"),
        num(P("Um índice ordenado tem **4.000** registros. No máximo quantas aberturas a busca binária precisa?", "A sorted index has **4,000** records. At most how many openings does binary search need?"), 12,
            [P("Ache a menor potência de 2 maior ou igual a 4.000.", "Find the smallest power of 2 greater than or equal to 4,000."),
             P("2¹¹ = 2.048; 2¹² = 4.096.", "2¹¹ = 2,048; 2¹² = 4,096."),
             P("Exemplo resolvido: 2¹² = 4.096 ≥ 4.000 → no máximo **12** aberturas.", "Worked example: 2¹² = 4,096 ≥ 4,000 → at most **12** openings.")],
            P("Pior caso da binária: o menor k com 2ᵏ maior que n (arredondando log₂ n para cima).", "Binary search's worst case: the smallest k with 2ᵏ greater than n (log₂ n rounded up)."),
            erros=[erro(11, "2¹¹ = 2.048 não cobre 4.000. Precisa de mais um.", "2¹¹ = 2,048 doesn't cover 4,000. You need one more."), erro(2000, "Isso é a metade, não o número de passos.", "That's half, not the number of steps.")]),
    ],
}


# ===================================================================================================
# MUNDOS: os 12 da ementa; 01 a 04 jogáveis, 05 a 12 aparecem travados com as aulas previstas
# ===================================================================================================
CORES = {"01": "#F08FB0", "02": "#F4B860", "03": "#3FB8AF", "04": "#9C7CF4"}
TEMAS = {
    "01": (P("Passos", "Steps"), P("O arquivo acordou com as comportas trancadas. Para passar, cada instrução precisa ser exata, na ordem certa e com fim. Antes de qualquer código, você aprende a ler, montar e rastrear algoritmos.",
                                   "The archive woke up with its floodgates locked. To get through, every instruction must be exact, in the right order and with an end. Before any code, you learn to read, build and trace algorithms.")),
    "02": (P("Custo", "Cost"), P("O acervo cresce todo dia. Uma rotina rápida hoje pode travar amanhã. Aqui você aprende a contar o trabalho de um algoritmo e a prever como ele cresce.",
                                 "The collection grows every day. A routine that's fast today may grind to a halt tomorrow. Here you learn to count an algorithm's work and predict how it grows.")),
    "03": (P("Vetores", "Arrays"), P("As prateleiras guardam os registros lado a lado. Pegar é instantâneo; enfiar um no meio dá trabalho. E quando as prateleiras não bastam, os registros viram correntes.",
                                     "The shelves keep records side by side. Grabbing one is instant; squeezing one into the middle takes work. And when shelves aren't enough, records become chains.")),
    "04": (P("Busca", "Search"), P("A chave mestra está perdida num acervo de milhares de gavetas. Abrir uma por uma levaria dias. Com ordem e a estratégia certa, bastam poucas tentativas.",
                                   "The master key is lost in an archive of thousands of drawers. Opening them one by one would take days. With order and the right strategy, a few tries are enough.")),
}
LICOES = {
    "01": [l_algoritmo, l_estruturas, l_rastrear, l_invariante], "02": [l_contar, l_crescimento, l_casos, l_bigo],
    "03": [l_indices, l_inserir, l_dinamico, l_lista], "04": [l_linear, l_precondicao, l_binaria, l_milhao],
}
DESAFIOS = {"01": d_steps, "02": d_cost, "03": d_arrays, "04": d_search}


def mundos():
    out = []
    for ato in ATOS:
        for no, nome, comp, missao, aulas in ato["mundos"]:
            m = {"numero": no, "nome": nome, "competencia": P(*comp), "missao": P(*missao)}
            if no in LICOES:
                titulo, abertura = TEMAS[no]
                m.update({"jogavel": True, "titulo": titulo, "abertura": abertura, "cor": CORES[no],
                          "licoes": [x["id"] for x in LICOES[no]], "desafio": DESAFIOS[no]["id"]})
            else:
                m.update({"jogavel": False, "aulas": [P(*a) for a in aulas]})
            out.append(m)
    return out


TODAS = [x for no in LICOES for x in LICOES[no] + [DESAFIOS[no]]]


def conferir_conteudo():
    """Checagens que o CI faz: ids únicos, toda opção certa existe, pistas em 3 degraus, paradas válidas."""
    ids = set()
    for u in TODAS:
        assert u["id"] not in ids, u["id"]
        ids.add(u["id"])
        assert u["exercicios"], u["id"]
        for k, ex in enumerate(u["exercicios"]):
            ex["id"] = f"{u['id']}.{k + 1}"
            assert len(ex["pistas"]) == 3, ex["id"]
            if ex["tipo"] == "escolha":
                assert sum(o["ok"] for o in ex["opcoes"]) == 1, ex["id"]
                assert all(o.get("fb") for o in ex["opcoes"]), ex["id"]
            if ex["tipo"] == "bancada" and ex["bancada"]["tipo"] == "rastrear":
                for p in ex["bancada"].get("paradas", []):
                    b = ex["bancada"]
                    assert b["passos"][p["passo"]]["vars"][p["var"]] == p["valor"], (ex["id"], p)
            if ex.get("previsao"):
                assert 0 <= ex["previsao"]["certa"] < len(ex["previsao"]["opcoes"])
    return ids


def arquivos():
    conferir_conteudo()
    out = {DEST / "mundos.json": {"versao": 1, "mundos": mundos()}}
    for u in TODAS:
        out[DEST / "licoes" / f"{u['id']}.json"] = u
    return {p: json.dumps(d, ensure_ascii=False, indent=1) + "\n" for p, d in out.items()}


def main():
    conferir = "--conferir" in sys.argv
    ruins = []
    arqs = arquivos()
    for p, txt in arqs.items():
        if conferir:
            if not p.exists() or p.read_text(encoding="utf-8") != txt:
                ruins.append(str(p.relative_to(RAIZ)))
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(txt, encoding="utf-8")
    # arquivos de lição que sobraram de versões antigas
    pasta = DEST / "licoes"
    if pasta.exists():
        for p in pasta.glob("*.json"):
            if p not in arqs:
                ruins.append(f"{p.relative_to(RAIZ)} (sobrando)")
                if not conferir:
                    p.unlink()
    esquema = (RAIZ / "supabase" / "esquema.sql").read_text(encoding="utf-8")
    if f"'licoes', 'concluida', {len(TODAS)})" not in esquema:
        ruins.append(f"supabase/esquema.sql (o mínimo do certificado deve ser {len(TODAS)}, o número de lições + desafios)")
    if conferir:
        if ruins:
            print("Conteúdo desatualizado (rode python3 ferramentas/gerar_conteudo.py):", *ruins, sep="\n  ")
            sys.exit(1)
        print("conteúdo do jogo em dia")
    else:
        print(f"{len(TODAS)} lições e desafios gravados em conteudo/")


if __name__ == "__main__":
    main()
