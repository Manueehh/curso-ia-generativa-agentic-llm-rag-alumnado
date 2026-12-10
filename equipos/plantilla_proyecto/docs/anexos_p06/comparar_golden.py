"""Práctica 6: la configuración ganadora frente a la de la práctica 5 (ADR-001), con las preguntas del
conjunto dorado que tienen ``debe_citar`` (las mismas que midió docs/anexos_p05/poc_rag_r3.py).

Uso (desde la raíz del repositorio): python equipos/plantilla_proyecto/docs/anexos_p06/comparar_golden.py
"""

import json
import sys
from pathlib import Path

EQUIPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(EQUIPO))
import entorno  # noqa: E402,F401
from rag.busqueda import Indice, corpus, trocear, trozos_ganadores  # noqa: E402

PREGUNTAS = [p for p in map(json.loads, (EQUIPO / "evals" / "golden_set.jsonl").read_text(encoding="utf-8").splitlines())
             if p.get("debe_citar")]
RUTA = Path(__file__).with_name("_chroma_tmp")  # temporal: se borra al terminar


def main():
    import shutil
    salida = {}
    confs = {"Práctica 5 (ADR-001: acta completa, RRF k = 60)": (trocear(corpus()), 60),
             "Práctica 6 (variante C)": (trozos_ganadores(), 10)}
    try:
        for nombre, (trozos, k_rrf) in confs.items():
            ind = Indice(RUTA / str(k_rrf), reindexar=True, trozos=trozos, k_rrf=k_rrf)
            pos = {}
            for p in PREGUNTAS:
                docs = [r["fuente"] for r in ind.buscar(p["entrada"], 5, fecha_automatica=True)]
                pos[p["id"]] = docs.index(p["debe_citar"]) + 1 if p["debe_citar"] in docs else None
            n = len(PREGUNTAS)
            salida[nombre] = {"hit@1": round(sum(v == 1 for v in pos.values()) / n, 3),
                              "hit@3": round(sum(v is not None and v <= 3 for v in pos.values()) / n, 3),
                              "fallos@3": [i for i, v in pos.items() if not (v or 99) <= 3], "posiciones": pos}
            print(nombre, {k: v for k, v in salida[nombre].items() if k != "posiciones"})
    finally:
        shutil.rmtree(RUTA, ignore_errors=True)
    Path(__file__).with_name("resultados_golden.json").write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
