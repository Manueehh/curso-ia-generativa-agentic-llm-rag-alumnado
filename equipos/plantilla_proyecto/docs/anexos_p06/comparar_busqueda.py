"""Práctica 6: comparativa de estrategias de búsqueda del PMO Copilot (R3).

Uso (desde la raíz del repositorio, con Ollama arrancado):
    python equipos/plantilla_proyecto/docs/anexos_p06/comparar_busqueda.py

Evalúa cada configuración con ``evals/preguntas_recuperacion.jsonl``: hit@1, hit@3 y MRR (sobre los 5
primeros), fallos (fuente fuera del top 3) y latencia media por consulta, medida con ``medir``
(sesión 2). Las preguntas sin fuente no entran en las métricas: se guarda qué recuperan y con qué
similitud. Al final comprueba que el índice Chroma persistente (``rag/busqueda.py``) da lo mismo
que la configuración ganadora en memoria. Resultados en ``resultados_busqueda.json``.
"""

from __future__ import annotations

import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np

EQUIPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(EQUIPO))
import entorno  # noqa: E402,F401
from comun import llm  # noqa: E402
from rag.busqueda import Indice, corpus, fecha_en_pregunta, fusion_rrf, ranking_bm25, trocear  # noqa: E402

SALIDA = Path(__file__).with_name("resultados_busqueda.json")
PREGUNTAS = [json.loads(l) for l in (EQUIPO / "evals" / "preguntas_recuperacion.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]


def medir(funcion, *args, **kwargs):
    """Igual que ``medir`` del ejercicio 2 de la sesión 2: (resultado, segundos)."""
    inicio = time.perf_counter()
    resultado = funcion(*args, **kwargs)
    return resultado, time.perf_counter() - inicio


class Semantico:
    def __init__(self, trozos):
        self.trozos = trozos
        m = np.asarray(llm.embeddings([t.texto for t in trozos]), dtype=float)
        self.matriz = m / np.linalg.norm(m, axis=1, keepdims=True)

    def ranking(self, consulta, n, permitidos=None):
        q = np.asarray(llm.embeddings(consulta)[0], dtype=float)
        sim = self.matriz @ (q / np.linalg.norm(q))
        orden = [i for i in np.argsort(-sim, kind="stable") if permitidos is None or self.trozos[i].id in permitidos]
        return [(self.trozos[i].id, float(sim[i])) for i in orden[:n]]


def configuraciones():
    docs = corpus()
    base = trocear(docs)
    cortos = trocear(docs, max_caracteres=500, acta_completa=False)
    cortos_codigo = trocear(docs, max_caracteres=500, acta_completa=False, codigo_en_titulo=True)
    sem_base, sem_cortos, sem_cc = Semantico(base), Semantico(cortos), Semantico(cortos_codigo)
    por_id = {t.id: t for t in base} | {t.id: t for t in cortos}  # mismos ids en cortos y cortos_codigo

    def bm25(p, n):
        return ranking_bm25(base, p, n)

    def semantica(p, n):
        return [i for i, _ in sem_base.ranking(p, n)]

    def semantica_500(p, n):
        return [i for i, _ in sem_cortos.ranking(p, n)]

    def hibrida(p, n, k_rrf=60, filtrar_fecha=False, todos=base, sem=sem_base):
        trozos = todos
        fecha = fecha_en_pregunta(p) if filtrar_fecha else None
        if fecha and any(t.metadatos["fecha"] == fecha for t in todos):
            trozos = [t for t in todos if t.metadatos["fecha"] == fecha]
        ids = {t.id for t in trozos}
        rankings = [[i for i, _ in sem.ranking(p, 20, ids)], ranking_bm25(trozos, p, 20)]
        return [i for i, _ in fusion_rrf(rankings, k_rrf)[:n]]

    return por_id, sem_base, len(base), len(cortos), {
        "BM25": bm25,
        "Semántica (embeddinggemma)": semantica,
        "Híbrida RRF (k = 60)": hibrida,
        "Semántica con trozos de 500 caracteres": semantica_500,
        "Variante A: híbrida RRF con k = 10": lambda p, n: hibrida(p, n, k_rrf=10),
        "Variante B: híbrida RRF + filtro por la fecha de la pregunta": lambda p, n: hibrida(p, n, filtrar_fecha=True),
        "Variante C: híbrida RRF k = 10 + filtro de fecha + trozos de 500 con código en el título":
            lambda p, n: hibrida(p, n, k_rrf=10, filtrar_fecha=True, todos=cortos_codigo, sem=sem_cc),
    }


def evaluar(buscar, por_id):
    con_fuente = [p for p in PREGUNTAS if p["fuente"]]
    detalle, tiempos = {}, []
    for p in PREGUNTAS:
        ids, segundos = medir(buscar, p["pregunta"], 5)
        tiempos.append(segundos)
        docs = [por_id[i].documento for i in ids]
        posicion = docs.index(p["fuente"]) + 1 if p["fuente"] in docs else None
        detalle[p["id"]] = {"posicion": posicion, "top3": [por_id[i].referencia for i in ids[:3]]}
    def tasa(cond):
        return round(sum(cond(detalle[p["id"]]["posicion"]) for p in con_fuente) / len(con_fuente), 3)
    return {
        "hit@1": tasa(lambda r: r == 1),
        "hit@3": tasa(lambda r: r is not None and r <= 3),
        "mrr": round(statistics.mean(1 / detalle[p["id"]]["posicion"] if detalle[p["id"]]["posicion"] else 0.0 for p in con_fuente), 3),
        "fallos": [p["id"] for p in con_fuente if not (detalle[p["id"]]["posicion"] or 99) <= 3],
        "latencia_ms": round(statistics.mean(tiempos) * 1000, 1),
        "detalle": detalle,
    }


def main():
    por_id, sem_base, n_base, n_cortos, confs = configuraciones()
    resultados = {"trozos": {"base (ADR-001)": n_base, "500 caracteres": n_cortos}, "configuraciones": {}}
    for nombre, buscar in confs.items():
        r = evaluar(buscar, por_id)
        resultados["configuraciones"][nombre] = r
        print(f"{nombre:62} hit@1 {r['hit@1']:.3f}  hit@3 {r['hit@3']:.3f}  MRR {r['mrr']:.3f}  "
              f"{r['latencia_ms']:7.1f} ms  fallos {r['fallos']}", flush=True)
    # Preguntas sin fuente: lo mejor que encuentra la búsqueda semántica y su similitud.
    resultados["sin_fuente"] = {p["id"]: [(por_id[i].referencia, round(s, 3)) for i, s in sem_base.ranking(p["pregunta"], 3)]
                                for p in PREGUNTAS if not p["fuente"]}
    resultados["similitud_top1_con_fuente"] = sorted(round(sem_base.ranking(p["pregunta"], 1)[0][1], 3)
                                                     for p in PREGUNTAS if p["fuente"])
    # El índice persistente de rag/busqueda.py debe reproducir la configuración ganadora.
    ruta = EQUIPO / "indices" / "chroma"
    persistente = Indice(ruta, reindexar=True)
    r = evaluar(lambda p, n: [x["id"] for x in persistente.buscar(p, n, fecha_automatica=True)], persistente.por_id)
    resultados["chroma_persistente"] = r
    print(f"{'Chroma persistente (rag/busqueda.py)':62} hit@1 {r['hit@1']:.3f}  hit@3 {r['hit@3']:.3f}  "
          f"MRR {r['mrr']:.3f}  {r['latencia_ms']:7.1f} ms  fallos {r['fallos']}")
    SALIDA.write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
