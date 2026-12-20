"""Prueba de carga de PMO Copilot con 1, 4 y 8 usuarios simultáneos (sesión 13, práctica 13).

    python -m evals.carga                         # asistente completo (interfaz) contra el motor del .env
    python -m evals.carga --usuarios 1 4 8 --peticiones 1
    python -m evals.carga --motor                 # solo el motor de inferencia (petición de chat directa)
    python -m evals.carga --motor --etiqueta vllm # mismo, guardando salidas/carga_motor_vllm.json

Servidor vLLM del curso (turno del equipo 3: lunes 21/12 a las 11:51, 8 minutos, una sola persona por Tailscale):

    LLM_BASE_URL=http://ia-network.tail863ab0.ts.net:8000/v1 CHAT_MODEL=Qwen/Qwen3-8B-AWQ \
        python -m evals.carga --motor --usuarios 1 4 8 --etiqueta vllm

Modo **asistente** (el que importa para el usuario): cada usuario es un hilo que hace sus peticiones seguidas por la
misma ruta que la interfaz (``evals.evaluar.asistente_completo``), con preguntas reales del conjunto dorado que
pasan por el modelo: RAG, herramientas del backlog y flujo LangGraph. Mide la latencia de punta a punta.

Modo **motor**: peticiones de chat concurrentes al servidor (como el ejercicio 3 de la sesión 13) para separar lo
que cuesta el motor de lo que añade el agente (varias llamadas al modelo, herramientas y búsqueda).

Escribe ``salidas/carga.json`` (o ``salidas/carga_motor.json``), con ``_<etiqueta>`` si se indica.
Qwen3 razona antes de contestar: con ``max_tokens`` bajo puede devolver la respuesta vacía, por eso el modo motor
pide ``MAX_TOKENS_MOTOR`` (600, lo que indica el docente para vLLM) y cuenta como error una respuesta vacía.
"""

from __future__ import annotations

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

import entorno
from evals.evaluar import percentil

PREGUNTAS = [
    "¿Cuántos puntos se completaron en el sprint 22?",                       # agente ReAct + metricas_sprint
    "¿Qué riesgos hay que escalar a dirección?",                             # flujo LangGraph (extractor)
    "¿Cuándo se considera hecha una historia de usuario?",                   # agente ReAct + RAG
    "Extrae las acciones del acta del 24 de noviembre con responsable y fecha.",  # flujo LangGraph
]
PROMPT_MOTOR = "Resume en unas 80 palabras qué es un informe de estado semanal de un proyecto."
MAX_TOKENS_MOTOR = 600  # ≥ 600 para Qwen3 en vLLM (correo del docente, 19/12)


def resumen(resultados: list[dict], duracion: float) -> dict:
    correctas = [r for r in resultados if r["ok"]]
    latencias = [r["segundos"] for r in correctas]
    return {
        "peticiones": len(resultados),
        "errores": len(resultados) - len(correctas),
        "latencia_p50": percentil(latencias, 50),
        "latencia_p95": percentil(latencias, 95),
        "latencia_max": round(max(latencias), 2) if latencias else 0.0,
        "duracion_s": round(duracion, 1),
        "peticiones_por_minuto": round(60 * len(correctas) / duracion, 2) if duracion else 0.0,
    }


def prueba(usuarios: int, peticiones: int, llamada: Callable[[int], dict]) -> dict:
    """``usuarios`` hilos simultáneos; cada uno hace ``peticiones`` llamadas seguidas (``llamada(n)``)."""
    def usuario(indice: int) -> list[dict]:
        salida = []
        for j in range(peticiones):
            inicio = time.perf_counter()
            try:
                extra = llamada(indice * peticiones + j)
                ok = True
            except Exception as error:  # noqa: BLE001 - en una prueba de carga el error se cuenta
                extra, ok = {"error": f"{type(error).__name__}: {error}"[:200]}, False
            salida.append({"ok": ok, "segundos": round(time.perf_counter() - inicio, 2), **extra})
        return salida

    inicio = time.perf_counter()
    with ThreadPoolExecutor(max_workers=usuarios) as grupo:
        por_usuario = list(grupo.map(usuario, range(usuarios)))
    duracion = time.perf_counter() - inicio
    resultados = [r for lista in por_usuario for r in lista]
    return {"usuarios": usuarios, **resumen(resultados, duracion), "detalle": resultados}


def llamada_asistente(n: int) -> dict:
    from evals.evaluar import asistente_completo

    pregunta = PREGUNTAS[n % len(PREGUNTAS)]
    salida = asistente_completo(pregunta)
    return {"pregunta": pregunta, "ruta": salida["ruta"], "caracteres": len(salida["texto"])}


def llamada_motor(n: int) -> dict:  # noqa: ARG001 - misma firma que llamada_asistente
    from comun import llm

    respuesta = llm.chat_completo(PROMPT_MOTOR, max_tokens=MAX_TOKENS_MOTOR, temperatura=0)
    uso = getattr(respuesta, "usage", None)
    contenido = (respuesta.choices[0].message.content or "").strip() if getattr(respuesta, "choices", None) else ""
    if not contenido:
        raise ValueError("respuesta vacía (el modelo agotó los tokens razonando)")
    return {"tokens": getattr(uso, "completion_tokens", 0) or 0}


def tabla(filas: list[dict]) -> str:
    lineas = ["| Usuarios | Peticiones | Errores | p50 (s) | p95 (s) | Máx. (s) | Duración (s) | Peticiones/min |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    lineas += [f"| {f['usuarios']} | {f['peticiones']} | {f['errores']} | {f['latencia_p50']} | {f['latencia_p95']} | "
               f"{f['latencia_max']} | {f['duracion_s']} | {f['peticiones_por_minuto']} |" for f in filas]
    return "\n".join(lineas)


def main() -> None:
    from comun import llm

    parser = argparse.ArgumentParser()
    parser.add_argument("--usuarios", type=int, nargs="+", default=[1, 4, 8])
    parser.add_argument("--peticiones", type=int, default=1, help="peticiones seguidas por usuario")
    parser.add_argument("--motor", action="store_true", help="solo el motor de inferencia")
    parser.add_argument("--etiqueta", default="", help="sufijo del fichero de salida (p. ej. vllm)")
    args = parser.parse_args()
    llamada = llamada_motor if args.motor else llamada_asistente
    llamada(0)  # calentamiento: carga el modelo y el índice antes de medir
    filas = []
    for usuarios in args.usuarios:
        fila = prueba(usuarios, args.peticiones, llamada)
        filas.append(fila)
        print(tabla([fila]).splitlines()[-1], flush=True)
    print(f"\n{'Motor' if args.motor else 'Asistente completo'} · {llm.MODELO_CHAT} en {llm.URL_BASE}\n\n{tabla(filas)}")
    entorno.CARPETA_SALIDAS.mkdir(exist_ok=True)
    sufijo = f"_{args.etiqueta}" if args.etiqueta else ""
    ruta = entorno.CARPETA_SALIDAS / (f"carga_motor{sufijo}.json" if args.motor else f"carga{sufijo}.json")
    ruta.write_text(json.dumps({"fecha": time.strftime("%Y-%m-%d %H:%M"), "modo": "motor" if args.motor else "asistente",
                                "modelo": llm.MODELO_CHAT, "url": llm.URL_BASE, "peticiones_por_usuario": args.peticiones,
                                "filas": filas}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado en {ruta}")


if __name__ == "__main__":
    main()
