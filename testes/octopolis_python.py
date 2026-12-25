"""Octópolis: o "mesmo em Python" que o jogo mostra roda de verdade e responde igual ao pseudocódigo.

Uso: python3 testes/octopolis_python.py   (precisa do node para gerar os casos)
"""
import json
import math
import pathlib
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent


def abre(v):
    if isinstance(v, list):
        return [abre(x) for x in v]
    if isinstance(v, dict):
        if "inf" in v:
            return math.inf
        if "conj" in v:
            return {chave(x) for x in v["conj"]}
        return {chave(k): abre(x) for k, x in v["dic"]}
    return v


def chave(v):
    return tuple(chave(x) for x in v) if isinstance(v, list) else abre(v)


def igual(a, b):
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(map(igual, a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(igual(a[k], b[k]) for k in a)
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b or math.isclose(a, b, rel_tol=1e-9)
    return a == b


def main():
    saida = subprocess.run(["node", str(AQUI / "octopolis_casos.mjs")], capture_output=True, text=True)
    if saida.returncode:
        sys.exit(saida.stderr)
    falhas, contas = [], 0
    for lote in json.loads(saida.stdout):
        mundo = {}
        if lote.get("trecho") and lote["trecho"] not in lote["py"]:
            falhas.append(f"{lote['onde']}: a tradução não tem `{lote['trecho']}`\n{lote['py']}")
        try:
            exec(compile(lote["py"], lote["onde"], "exec"), mundo)
            for caso in lote["casos"]:
                args = abre(caso["args"])
                veio = mundo[lote["nome"]](*args)
                contas += 1
                if not igual(veio, abre(caso["certo"])) or not igual(args, abre(caso["depois"])):
                    falhas.append(f"{lote['onde']}: {lote['nome']}({abre(caso['args'])}) deu {veio}, e o pseudocódigo deu {abre(caso['certo'])}")
                    break
        except Exception as erro:  # qualquer erro na tradução é falha do teste
            falhas.append(f"{lote['onde']}: {type(erro).__name__}: {erro}\n{lote['py']}")
    if falhas:
        sys.exit("\n".join("✗ " + f for f in falhas) + f"\n\n{len(falhas)} falhas")
    print(f"Octópolis em Python: {contas} respostas iguais às do pseudocódigo")


main()
