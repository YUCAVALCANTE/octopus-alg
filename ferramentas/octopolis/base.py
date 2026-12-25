"""Octópolis (nível avançado): peças para escrever as missões.

O código das missões é escrito uma vez só, em português. A versão em inglês sai daqui: palavras do pseudocódigo e
funções prontas têm tradução fixa; os nomes de cada missão vêm em `nomes`; comentários se escrevem `# pt || en`.
"""
import re

PALAVRAS = {
    "se": "if", "senão": "else", "enquanto": "while", "para": "for", "cada": "each", "de": "from", "até": "to", "passo": "step",
    "repita": "repeat", "vezes": "times", "função": "function", "devolva": "return", "mostre": "show", "pare": "break",
    "continue": "continue", "garanta": "assert", "e": "and", "ou": "or", "não": "not", "em": "in", "div": "div", "mod": "mod",
    "verdadeiro": "true", "falso": "false", "nada": "none", "infinito": "infinity",
    "tamanho": "size", "acrescente": "append", "retire": "pop", "retire_frente": "pop_front", "insira": "insert", "remova": "remove",
    "troque": "swap", "lista": "list", "tabela": "table", "mapa": "map", "conjunto": "set", "fila": "queue", "heap": "heap", "ponha": "push",
    "tire_menor": "pop_min", "pedaço": "slice", "copie": "copy", "ordenada": "sorted", "invertida": "reversed", "mínimo": "min",
    "máximo": "max", "soma": "sum", "abs": "abs", "piso": "floor", "teto": "ceil", "log2": "log2", "chaves": "keys", "código": "code", "texto": "text",
}
# nomes que aparecem em várias missões
COMUNS = {
    "ini": "lo", "fim": "hi", "meio": "mid", "alvo": "target", "melhor": "best", "total": "total", "vistos": "seen", "resposta": "answer",
    "custo": "cost", "origem": "source", "arestas": "edges", "viz": "adj", "dist": "dist", "pai": "parent", "peso": "weight", "menor": "smallest",
    "maior": "largest", "conta": "count", "atual": "current", "resto": "rest", "raiz": "root", "novo": "new_one", "saida": "out", "achou": "found",
    "n": "n", "i": "i", "j": "j", "k": "k", "v": "v", "w": "w", "x": "x", "y": "y", "a": "a", "b": "b", "c": "c", "d": "d", "p": "p", "q": "q", "r": "r",
    "s": "s", "t": "t", "m": "m", "h": "h", "u": "u", "l": "l", "f": "f", "g": "g", "z": "z", "ra": "ra", "rb": "rb",
}
PECA = re.compile(r'("[^"]*")|(#[^\n]*)|([^\W\d]\w*)|(___)', re.UNICODE)


def P(pt, en):
    return {"pt": pt, "en": en}


class Tradutor:
    def __init__(self, nomes):
        self.t = {**COMUNS, **nomes, **PALAVRAS}
        self.faltam = set()

    def pt(self, cod):
        return re.sub(r"#\s*(.*?)\s*\|\|[^\n]*", r"# \1", cod)

    def en(self, cod):
        def troca(m):
            if m.group(1) or m.group(4):
                return m.group(0)
            if m.group(2):
                return "# " + m.group(2).split("||")[1].strip() if "||" in m.group(2) else m.group(2)
            w = m.group(3)
            if w == "___":
                return w
            if w not in self.t:
                self.faltam.add(w)
            return self.t.get(w, w)
        return PECA.sub(troca, cod)

    def __call__(self, cod):
        cod = cod.strip("\n")
        a, b = self.pt(cod), self.en(cod)
        return P(a, b)


# ---------- blocos do guia ----------
def tx(pt, en):
    return {"b": "texto", "texto": P(pt, en)}


def nota(pt, en):
    return {"b": "nota", "texto": P(pt, en)}


def sub(pt, en):
    return {"b": "titulo", "texto": P(pt, en)}


def cod(codigo, pt="", en=""):
    return {"b": "codigo", "codigo": codigo, "legenda": P(pt, en) if pt else None}


def exemplo(codigo, chamada, pt, en, desenho=None):
    """Programa pronto que a pessoa roda e acompanha passo a passo."""
    return {"b": "exemplo", "codigo": codigo, "chamada": chamada, "legenda": P(pt, en), "desenho": desenho}


def tab(colunas, linhas, legenda):
    f = lambda c: P(*c) if isinstance(c, tuple) else P(str(c), str(c))
    return {"b": "tabela", "colunas": [f(c) for c in colunas], "linhas": [[f(c) for c in li] for li in linhas], "legenda": P(*legenda)}


# ---------- etapas ----------
def caso(pt, en, args):
    return {"nome": P(pt, en), "args": args}


def errada(codigo, pt, en, lenta=False):
    e = {"codigo": codigo, "fb": P(pt, en)}
    if lenta:
        e["lenta"] = True
    return e


def programa(titulo, pede, base, solucao, chama, casos, dicas, explica, erradas=(), sorteio=None, grande=None, exemplo=None, confere=None,
             olha=None, intacta=False, proibe=(), motor=None, prova=None, desenho=None, outras=(), campos=None, sozinho=False, quem=None):
    """Escrever ou consertar uma função. chama = nome da função; prova = função do motor que os testes chamam no lugar dela."""
    return {"tipo": "programa", "titulo": P(*titulo), "pede": P(*pede), "base": base, "solucao": solucao, "chama": chama, "prova": prova, "motor": motor,
            "casos": list(casos), "sorteio": sorteio, "grande": grande, "exemplo": exemplo, "confere": confere, "olha": olha, "intacta": intacta,
            "proibe": list(proibe), "dicas": [P(*d) for d in dicas], "explica": P(*explica), "erradas": list(erradas), "outras": list(outras),
            "desenho": desenho, "campos": campos, "sozinho": sozinho, "quem": quem}


def invariante(titulo, pede, codigo, solucao, chama, casos, dicas, explica, mutantes, fracas=(), sorteio=None, exemplo=None, desenho=None, outras=()):
    """Escrever a condição do garanta. mutantes = programas com defeito que a condição precisa denunciar."""
    return {"tipo": "invariante", "titulo": P(*titulo), "pede": P(*pede), "codigo": codigo, "solucao": solucao, "chama": chama, "casos": list(casos),
            "sorteio": sorteio, "dicas": [P(*d) for d in dicas], "explica": P(*explica), "mutantes": [{"codigo": c, "fb": P(a, b)} for c, a, b in mutantes],
            "fracas": list(fracas), "outras": list(outras), "exemplo": exemplo, "desenho": desenho}


def contraexemplo(titulo, pede, programas, certo, chama, solucao, valida, dicas, explica, base="", quantas=1, confere=None, fracas=(), forma=None):
    """Escrever a entrada que derruba um programa errado (ou poucas entradas que derrubam vários)."""
    return {"tipo": "contraexemplo", "titulo": P(*titulo), "pede": P(*pede), "programas": [{"codigo": c, "nome": P(a, b), "fb": P(f, g)} for c, a, b, f, g in programas],
            "certo": certo, "chama": chama, "solucao": solucao, "valida": valida, "dicas": [P(*d) for d in dicas], "explica": P(*explica), "base": base,
            "quantas": quantas, "confere": confere, "fracas": list(fracas), "forma": P(*forma) if forma else None}


def op(pt, en, fb_pt, fb_en, ok=False):
    return {"texto": P(pt, en), "ok": ok, "fb": P(fb_pt, fb_en)}


def decisao(titulo, pede, opcoes, dicas, explica, codigo=None):
    assert sum(o["ok"] for o in opcoes) == 1
    return {"tipo": "decisao", "titulo": P(*titulo), "pede": P(*pede), "opcoes": opcoes, "dicas": [P(*d) for d in dicas], "explica": P(*explica), "codigo": codigo}


def conta(titulo, pede, valor, erros, dicas, explica, codigo=None, tol=0):
    return {"tipo": "conta", "titulo": P(*titulo), "pede": P(*pede), "valor": valor, "tol": tol, "erros": [{"valor": x, "fb": P(a, b)} for x, a, b in erros],
            "dicas": [P(*d) for d in dicas], "explica": P(*explica), "codigo": codigo}


def missao(id, mundo, predio, minutos, titulo, resumo, caso, guia, etapas, limites, trabalho, nomes, quem="octo", pontes=(), fontes=()):
    T = Tradutor(nomes)
    campos_codigo = ("base", "solucao", "motor", "codigo", "certo", "chama", "prova", "exemplo", "chamada")

    def traduz(o):
        for k in campos_codigo:
            if isinstance(o.get(k), str):
                o[k] = T(o[k])
        for k in ("casos", "erradas", "mutantes", "programas"):
            for c in o.get(k) or []:
                for q in ("args", "codigo"):
                    if q in c:
                        c[q] = T(c[q])
        for k in ("outras", "fracas"):
            if k in o:
                o[k] = [T(c) for c in o[k]]
        if o.get("desenho"):
            o["desenho"] = {k: T(x) if k in ("de", "marca") else x for k, x in o["desenho"].items()}
        if o.get("campos"):
            o["campos"] = {c: T.t[c] for c in o["campos"]}
        return {k: x for k, x in o.items() if x is not None and x != [] and x is not False}

    guia = [traduz(dict(b)) for b in guia]
    etapas = [{"id": f"{id}.{k}", **traduz(dict(e))} for k, e in enumerate(etapas, 1)]
    if T.faltam:
        raise SystemExit(f"{id}: nomes sem tradução: {', '.join(sorted(T.faltam))}")
    return {"id": id, "mundo": mundo, "predio": predio, "minutos": minutos, "quem": quem, "titulo": P(*titulo), "resumo": P(*resumo), "caso": [P(*c) for c in caso],
            "guia": guia, "etapas": etapas, "limites": P(*limites), "trabalho": P(*trabalho),
            "pontes": [{"texto": P(a, b), "url": u} for a, b, u in pontes], "fontes": [{"texto": a, "url": u} for a, u in fontes]}
