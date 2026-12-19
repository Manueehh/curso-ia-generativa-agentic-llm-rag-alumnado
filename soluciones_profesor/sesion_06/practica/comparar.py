"""Práctica 6 · Reto 1: comparativa de estrategias de búsqueda de un equipo.

    python soluciones_profesor/sesion_06/practica/comparar.py e1_devassist
    python soluciones_profesor/sesion_06/practica/comparar.py todos

Mide las cinco configuraciones (las cuatro comunes y la variante del equipo), las mejoras nacidas del
análisis de fallos y las del punto 10 del informe (sesión 7); imprime la tabla y el detalle de cada
fallo, y guarda todo en ``<equipo>/docs/resultados_comparativa.json`` (en la copia publicada al
alumnado, en ``salidas/practica6/<equipo>/``, para no tocar los resultados de referencia).
"""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA))

import nucleo  # noqa: E402
from nucleo import (BuscadorBM25, BuscadorHibrido, BuscadorSemantico, Deduplicado, ReordenadorLLM,  # noqa: E402
                    ReordenadorSelectivo)

MODELO_REORDENAR_MAYOR = "gemma3:4b"

EQUIPOS = ["e1_devassist", "e2_infrapilot", "e3_pmo_copilot"]


def configuraciones(equipo: str) -> dict:
    """Devuelve ``{nombre: buscador}``. Los índices se construyen una vez; se mide solo la consulta."""
    cargar = importlib.import_module(f"{equipo}.rag.corpus").cargar_corpus
    trozos, trozos_500 = cargar(), cargar(max_caracteres=500)
    bm25, semantica = BuscadorBM25(trozos), BuscadorSemantico(trozos)
    hibrida = BuscadorHibrido(bm25, semantica)
    salida = {
        "BM25": bm25,
        "Semántica (`embeddinggemma`)": semantica,
        "Híbrida RRF (k=60, 20 candidatos)": hibrida,
        f"Semántica con trozos de 500 caracteres ({len(trozos_500)} trozos frente a {len(trozos)})": BuscadorSemantico(trozos_500),
    }
    if equipo == "e1_devassist":
        bge = BuscadorSemantico(trozos, modelo="bge-m3")
        salida["Variante: semántica con `bge-m3`"] = bge
        salida["Variante: híbrida RRF con `bge-m3`"] = BuscadorHibrido(bm25, bge)
    elif equipo == "e2_infrapilot":
        salida["Variante: híbrida RRF k=10, 10 candidatos"] = BuscadorHibrido(bm25, semantica, candidatos=10, k_rrf=10)
        salida["Variante: híbrida RRF k=60, 5 candidatos"] = BuscadorHibrido(bm25, semantica, candidatos=5, k_rrf=60)
    else:
        salida["Variante: híbrida + reordenación con el LLM (8 candidatos)"] = ReordenadorLLM(hibrida, candidatos=8)
        salida["Variante: semántica + reordenación con el LLM (8 candidatos)"] = ReordenadorLLM(semantica, candidatos=8)
    # Mejora común, nacida del análisis de fallos: el código del documento (o la fecha del acta) en el prefijo.
    con_codigo, con_codigo_500 = cargar(prefijo_con_codigo=True), cargar(max_caracteres=500, prefijo_con_codigo=True)
    bm25_c, semantica_c = BuscadorBM25(con_codigo), BuscadorSemantico(con_codigo)
    salida["Mejora: semántica con código en el prefijo"] = semantica_c
    salida["Mejora: semántica 500 caracteres con código en el prefijo"] = BuscadorSemantico(con_codigo_500)
    hibrida_c = BuscadorHibrido(bm25_c, semantica_c)
    salida["Mejora: híbrida RRF con código en el prefijo"] = hibrida_c
    # Punto 10 del informe (sesión 7). 10.2: un trozo por documento sobre la configuración ganadora.
    ganadora = {"e1_devassist": semantica_c, "e2_infrapilot": salida["Mejora: semántica 500 caracteres con código en el prefijo"],
                "e3_pmo_copilot": hibrida_c}[equipo]
    salida["Sesión 7: ganadora deduplicada (1 trozo por documento)"] = Deduplicado(ganadora, 1)
    if equipo == "e3_pmo_copilot":
        # 10.1: las actas sin encabezados, troceadas por párrafos (400 caracteres).
        parrafos = cargar(prefijo_con_codigo=True, max_sin_encabezados=400)
        hibrida_p = BuscadorHibrido(BuscadorBM25(parrafos), BuscadorSemantico(parrafos))
        salida[f"Sesión 7: híbrida con prefijo y actas por párrafos ({len(parrafos)} trozos)"] = hibrida_p
        salida["Sesión 7: la anterior deduplicada (1 trozo por documento)"] = Deduplicado(hibrida_p, 1)
        # 10.4: reordenación con un modelo mayor, o solo para las preguntas ambiguas.
        salida[f"Sesión 7: la anterior + reordenación con `{MODELO_REORDENAR_MAYOR}`"] = ReordenadorLLM(
            hibrida_p, candidatos=8, modelo=MODELO_REORDENAR_MAYOR)
        salida["Sesión 7: reordenación selectiva (solo ambiguas) con `granite4:micro`"] = ReordenadorSelectivo(
            hibrida_p, ReordenadorLLM(hibrida_p, candidatos=8))
        salida[f"Sesión 7: reordenación selectiva (solo ambiguas) con `{MODELO_REORDENAR_MAYOR}`"] = ReordenadorSelectivo(
            hibrida_p, ReordenadorLLM(hibrida_p, candidatos=8, modelo=MODELO_REORDENAR_MAYOR))
    return salida


def comparar(equipo: str) -> dict:
    preguntas = nucleo.cargar_preguntas(CARPETA / equipo / "evals" / "preguntas_recuperacion.jsonl")
    # Calentamiento: la primera llamada a cada modelo de Ollama incluye cargarlo en memoria.
    for modelo in (None, "bge-m3") if equipo == "e1_devassist" else (None,):
        nucleo.llm.embeddings("calentar", modelo=modelo)
    if equipo == "e3_pmo_copilot":
        for modelo in (None, MODELO_REORDENAR_MAYOR):
            nucleo.llm.chat("Responde OK", modelo=modelo, max_tokens=5)
    resultados = {}
    for nombre, buscador in configuraciones(equipo).items():
        resultados[nombre] = nucleo.evaluar(buscador.buscar, preguntas)
        if isinstance(buscador, ReordenadorSelectivo):
            resultados[nombre]["consultas_reordenadas"] = buscador.reordenadas
    destino = nucleo.carpeta_resultados(equipo) / "resultados_comparativa.json"
    destino.write_text(json.dumps({"modelo_chat": nucleo.llm.MODELO_CHAT, "resultados": resultados},
                                  ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print(f"\n## {equipo}\n\n{nucleo.tabla(resultados)}\n")
    for nombre, r in resultados.items():
        for f in r["filas"]:
            if f["fuente"] and not f["hit1"]:
                print(f"  {nombre[:45]:45} {f['id']} esperado {f['fuente'][:30]:30} top3 {[d[:30] for d in f['top3']]}")
    print("\n  Puntuación del primer resultado (semántica): con fuente vs. sin fuente")
    filas = resultados["Semántica (`embeddinggemma`)"]["filas"]
    con = sorted(f["puntuacion_top1"] for f in filas if f["fuente"])
    sin = {f["id"]: f["puntuacion_top1"] for f in filas if not f["fuente"]}
    print(f"  con fuente: mín {con[0]} · mediana {con[len(con) // 2]} · sin fuente: {sin}")
    return resultados


if __name__ == "__main__":
    objetivo = sys.argv[1] if len(sys.argv) > 1 else "todos"
    for equipo in EQUIPOS if objetivo == "todos" else [objetivo]:
        comparar(equipo)
