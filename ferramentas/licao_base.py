"""Octopus.alg · peças para escrever lições: textos bilíngues, opções, cartões, exercícios e rastros.

Usado por gerar_conteudo.py (mundos 01 a 04) e pelos módulos dos mundos 05 a 12.
"""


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
