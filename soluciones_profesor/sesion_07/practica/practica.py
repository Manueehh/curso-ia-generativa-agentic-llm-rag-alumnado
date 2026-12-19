"""Ingesta, consulta y evaluación reproducibles desde la raíz del curso."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from statistics import quantiles
from time import perf_counter

from ingesta_incremental import PRACTICA_06, RUTA_INDICES

from generacion import K, responder, s07
from nucleo import PUBLICADA, RAIZ, _cargar, cargar_preguntas, como_diccionarios, llm

EQUIPOS = ("e1_devassist", "e2_infrapilot", "e3_pmo_copilot")
MODELO = "gemma3:4b"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("equipo", choices=(*EQUIPOS, "todos"))
    accion = parser.add_mutually_exclusive_group(required=True)
    accion.add_argument("--ingesta", action="store_true")
    accion.add_argument("--evaluar", action="store_true")
    accion.add_argument("--pregunta")
    parser.add_argument("--indice", type=Path, default=RUTA_INDICES)
    args = parser.parse_args()
    if args.equipo == "todos" and args.pregunta is not None:
        parser.error("Para una consulta elige un equipo.")
    for equipo in EQUIPOS if args.equipo == "todos" else (args.equipo,):
        carpeta = Path(__file__).resolve().parent / equipo
        modulo = _cargar(f"{equipo}_ingesta", carpeta / "rag" / "ingesta.py")
        indice, cambios = modulo.ingestar(args.indice)
        print(equipo, cambios, flush=True)
        if args.ingesta:
            continue

        def consultar(pregunta):
            fragmentos = como_diccionarios(indice.buscar(
                pregunta, K, where=modulo.FILTRO, max_por_documento=modulo.MAX_POR_DOCUMENTO,
            ))
            return responder(pregunta, fragmentos, modelo=MODELO), fragmentos

        if args.pregunta is not None:
            respuesta, fragmentos = consultar(args.pregunta)
            print(respuesta.texto)
            if fragmentos:
                print("\nFragmentos recuperados:")
            for i, fragmento in enumerate(fragmentos, 1):
                print(f"[{i}] {fragmento['referencia']}")
            continue

        preguntas = cargar_preguntas(PRACTICA_06 / equipo / "evals" / "preguntas_recuperacion.jsonl")
        preguntas += cargar_preguntas(carpeta / "evals" / "preguntas_sin_fuente.jsonl")
        llm.chat("Responde OK", modelo=MODELO, max_tokens=5)
        filas = []
        evidencia = []
        for pregunta in preguntas:
            inicio = perf_counter()
            respuesta, fragmentos = consultar(pregunta["pregunta"])
            segundos = perf_counter() - inicio
            fila = s07.evaluar_pregunta(pregunta, respuesta)
            filas.append(fila)
            evidencia.append({**pregunta, **fila, "texto": respuesta.texto,
                              "referencias": [f["referencia"] for f in fragmentos],
                              "segundos": round(segundos, 3)})
            print(fila, flush=True)
        salida = {"k": K, "modelo": MODELO, "embeddings": indice.modelo,
                  "llm_falso": llm.es_falso(), "checklist": s07.checklist(s07.agregar(filas)),
                  "latencia_p95_s": round(quantiles([f["segundos"] for f in evidencia], n=20,
                                                   method="inclusive")[-1], 3),
                  "por_pregunta": evidencia}
        # En la copia publicada no se tocan los resultados de referencia: se escribe en salidas/ (Git lo ignora).
        destino = RAIZ / "salidas" / "practica7" / equipo if PUBLICADA else carpeta / "docs"
        destino.mkdir(parents=True, exist_ok=True)
        ruta = destino / ("resultados_falso.json" if llm.es_falso() else "resultados.json")
        ruta.write_text(json.dumps(salida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
