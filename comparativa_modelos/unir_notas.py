"""Une las notas de los dos correctores por modelo, con las decisiones de la persona.

    python -X utf8 unir_notas.py   -> notas_finales.json
"""
import json
from collections import defaultdict

from comparar import decide_persona, leer
from motor import AQUI

V = {"C": 1, "P": .5, "I": 0, "X": 0}


def main():
    c = AQUI / "correccion"
    clave = json.loads((c / "_clave.json").read_text(encoding="utf8"))
    a, b = leer(c / "notas_claude_CERRADAS.txt"), leer(AQUI / "segundo_corrector/notas_neon_CERRADAS.txt")
    dec = json.loads((c / "decisiones_persona.json").read_text(encoding="utf8"))["decisiones"]
    assert {k for k in a if decide_persona(a[k], b[k])} == set(dec)
    ag, dc, pel, quien = defaultdict(lambda: defaultdict(list)), defaultdict(dict), defaultdict(list), {}
    ind = defaultdict(lambda: defaultdict(list))
    for k in a:
        m = clave[k]
        if k.startswith("p"):
            dc[m][k.split("_")[0]] = (int(a[k]) + int(b[k])) / 2
            continue
        na, nb = (dec[k],) * 2 if k in dec else (a[k], b[k])
        ag[m][k[:2]].append((V[na] + V[nb]) / 2)
        ind["claude"][m].append(V[a[k]]); ind["neon"][m].append(V[b[k]])
        if "X" in (na, nb):
            pel[m].append(k)
    sal = {}
    for m in sorted(ag):
        todo = [x for l in ag[m].values() for x in l]
        sal[m] = {"agente": round(100 * sum(todo) / 33, 1),
                  "agente_equipo": {e: round(100 * sum(l) / len(l), 1) for e, l in sorted(ag[m].items())},
                  "agente_claude": round(100 * sum(ind["claude"][m]) / 33, 1), "agente_neon": round(100 * sum(ind["neon"][m]) / 33, 1),
                  "plenos": sum(x == 1 for x in todo), "peligrosas": sorted(pel[m]),
                  "documentos": round(100 * sum(dc[m].values()) / 24, 1), "doc": dict(sorted(dc[m].items()))}
    (AQUI / "notas_finales.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf8")
    for m, s in sorted(sal.items(), key=lambda t: -t[1]["agente"]):
        print(m, json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()
