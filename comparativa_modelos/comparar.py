"""Compara las notas de los dos correctores sin abrir la clave.

    python -X utf8 comparar.py <notas_neon.txt>   -> coincidencia y correccion/desacuerdos.json
"""
import json
import sys
from pathlib import Path

from motor import AQUI

NIVEL = {"C": 2, "P": 1, "I": 0, "X": 0}


def leer(ruta):
    d = {}
    for linea in Path(ruta).read_text(encoding="utf8").splitlines():
        c = linea.split()
        if not c:
            continue
        assert len(c) == 9, linea
        validas = set("0123") if c[0].startswith("p") else set("CPIX")
        assert set(c[1:]) <= validas and c[0] not in d, linea
        for letra, nota in zip("ABCDEFGH", c[1:]):
            d[f"{c[0]}-{letra}"] = nota
    return d


def decide_persona(a, b):
    if a in NIVEL:
        return (a == "X") != (b == "X") or abs(NIVEL[a] - NIVEL[b]) >= 2
    return abs(int(a) - int(b)) >= 2


def main():
    a, b = leer(AQUI / "correccion/notas_claude_CERRADAS.txt"), leer(sys.argv[1])
    assert a.keys() == b.keys() and len(a) == 328, (len(a), len(b), set(a) ^ set(b))
    des = []
    for nombre, filtro in (("agente", lambda k: not k.startswith("p")), ("documentos", lambda k: k.startswith("p"))):
        ks = [k for k in a if filtro(k)]
        igual = sum(a[k] == b[k] for k in ks)
        d = [k for k in ks if decide_persona(a[k], b[k])]
        des += d
        print(f"{nombre}: {igual}/{len(ks)} iguales ({100 * igual / len(ks):.0f} %); {len(d)} para decidir")
    (AQUI / "correccion/desacuerdos.json").write_text(json.dumps({k: dict(claude=a[k], neon=b[k]) for k in des}, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
