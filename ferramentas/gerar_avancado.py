"""Octópolis, o nível avançado: grava conteudo/avancado/ a partir de ferramentas/octopolis/.

Uso: python3 ferramentas/gerar_avancado.py            regrava
     python3 ferramentas/gerar_avancado.py --conferir  só confere (o CI usa)
"""
import hashlib
import importlib
import json
import os
import pkgutil
import sys

import octopolis

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PASTA = os.path.join(RAIZ, "conteudo", "avancado")

BAIRROS = [
    (("Rua das Conchas", "Shell Street"), ("Técnicas de lista", "List techniques"), ["a01", "a02", "a03", "a04"]),
    (("Terraço dos Construtores", "Builders' Terrace"), ("Estruturas por dentro", "Structures from the inside"), ["a05", "a06", "a07", "a08"]),
    (("Ladeira das Pontes", "Bridges' Slope"), ("Grafos e recorrências", "Graphs and recurrences"), ["a09", "a10", "a11", "a12"]),
    (("Praça do Farol", "Lighthouse Square"), ("Problemas difíceis e o projeto", "Hard problems and the project"), ["a13", "a14", "a15"]),
]


def missoes():
    ms = [importlib.import_module(f"octopolis.{m.name}").M for m in pkgutil.iter_modules(octopolis.__path__) if m.name.startswith("a")]
    return sorted(ms, key=lambda m: m["id"])


def arquivos():
    ms = missoes()
    saida, indice = {}, []
    for m in ms:
        txt = json.dumps(m, ensure_ascii=False, indent=1) + "\n"
        saida[f"{m['id']}.json"] = txt
        indice.append({**{k: m[k] for k in ("id", "mundo", "predio", "minutos", "titulo", "resumo")}, "etapas": [e["id"] for e in m["etapas"]],
                       "v": hashlib.sha256(txt.encode()).hexdigest()[:8]})
    P = lambda t: {"pt": t[0], "en": t[1]}
    prontos = {m["id"] for m in ms}
    bairros = [{"nome": P(a), "assunto": P(b), "missoes": [i for i in c if i in prontos]} for a, b, c in BAIRROS]
    saida["indice.json"] = json.dumps({"bairros": [b for b in bairros if b["missoes"]], "missoes": indice}, ensure_ascii=False, indent=1) + "\n"
    return saida


def main():
    conferir, falhou, novos = "--conferir" in sys.argv, False, arquivos()
    os.makedirs(PASTA, exist_ok=True)
    for nome, txt in novos.items():
        alvo = os.path.join(PASTA, nome)
        if conferir:
            if not os.path.exists(alvo) or open(alvo, encoding="utf-8").read() != txt:
                print(f"conteudo/avancado/{nome} está desatualizado: rode python3 ferramentas/gerar_avancado.py")
                falhou = True
            continue
        with open(alvo, "w", encoding="utf-8") as f:
            f.write(txt)
    for sobra in set(os.listdir(PASTA)) - set(novos):
        print(f"conteudo/avancado/{sobra} sobrando")
        falhou = True
    if falhou:
        sys.exit(1)
    print("Octópolis em dia" if conferir else f"Octópolis: {len(novos) - 1} missões gravadas")


if __name__ == "__main__":
    main()
