"""Sesión 10 - Ejercicio 3: flujo multiagente con LangGraph (investigador, redactor y revisor).

    investigador ──► redactor ──► revisor ──┬─► FIN (aprobado o máximo de revisiones)
                        ▲                   │
                        └───── correcciones ┘

    python sesion_10_multiagente_frameworks/ejercicios/s10_ej3_multiagente.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable, TypedDict

from langgraph.graph import END, START, StateGraph

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import llm  # noqa: E402

MAX_REVISIONES = 2


class Estado(TypedDict, total=False):
    pregunta: str
    notas: str
    borrador: str
    revision: str
    aprobado: bool
    iteraciones: int


def nodo_investigador(estado: Estado, buscar: Callable[[str], str]) -> dict:
    """Busca con ``buscar(pregunta)`` y pide al LLM unas notas con los datos relevantes y su fuente.
    Devuelve ``{"notas": ..., "iteraciones": 0}``."""
    fragmentos = buscar(estado["pregunta"])
    notas = llm.chat(
        f"Pregunta: {estado['pregunta']}\n\nFragmentos de la documentación:\n{fragmentos}",
        sistema=("Eres el investigador. Extrae de los fragmentos, en viñetas, solo los datos que responden a la "
                 "pregunta, cada uno con su documento de origen entre corchetes. Si no hay datos, dilo."),
        temperatura=0,
    )
    return {"notas": notas, "iteraciones": 0}


def nodo_redactor(estado: Estado) -> dict:
    """Redacta la respuesta a partir de las notas. Si hay una revisión anterior no aprobada, la incluye
    en el prompt como «Correcciones del revisor: …». Devuelve ``{"borrador": ...}``."""
    prompt = f"Pregunta: {estado['pregunta']}\n\nNotas del investigador:\n{estado.get('notas', '')}"
    if estado.get("revision") and not estado.get("aprobado"):
        prompt += f"\n\nBorrador anterior:\n{estado.get('borrador', '')}\n\nCorrecciones del revisor: {estado['revision']}"
    borrador = llm.chat(
        prompt,
        sistema=("Eres el redactor. Responde a la pregunta en español, de forma clara y breve, usando SOLO las "
                 "notas y citando el documento de cada dato. Si hay correcciones, aplícalas todas."),
        temperatura=0,
    )
    return {"borrador": borrador}


def nodo_revisor(estado: Estado) -> dict:
    """Compara el borrador con las notas. El LLM debe responder «APROBADO» o una lista de correcciones.
    Devuelve ``{"revision": texto, "aprobado": texto empieza por APROBADO (sin distinguir mayúsculas),
    "iteraciones": iteraciones + 1}``."""
    revision = llm.chat(
        f"Notas:\n{estado.get('notas', '')}\n\nBorrador:\n{estado.get('borrador', '')}",
        sistema=("Eres el revisor. Comprueba que cada dato del borrador está en las notas y que cita su documento. "
                 "Si todo es correcto responde solo «APROBADO»; si no, una lista breve de correcciones."),
        temperatura=0,
    )
    return {"revision": revision, "aprobado": revision.strip().upper().startswith("APROBADO"),
            "iteraciones": estado.get("iteraciones", 0) + 1}


def siguiente(estado: Estado) -> str:
    """Arista condicional tras el revisor: ``END`` si está aprobado o si ``iteraciones >= MAX_REVISIONES``;
    si no, ``"redactor"``."""
    if estado.get("aprobado") or estado.get("iteraciones", 0) >= MAX_REVISIONES:
        return END
    return "redactor"


def construir_grafo(buscar: Callable[[str], str]):
    """Grafo: START → investigador → redactor → revisor → (siguiente). Devuelve el grafo compilado."""
    grafo = StateGraph(Estado)
    grafo.add_node("investigador", lambda estado: nodo_investigador(estado, buscar))
    grafo.add_node("redactor", nodo_redactor)
    grafo.add_node("revisor", nodo_revisor)
    grafo.add_edge(START, "investigador")
    grafo.add_edge("investigador", "redactor")
    grafo.add_edge("redactor", "revisor")
    grafo.add_conditional_edges("revisor", siguiente, {"redactor": "redactor", END: END})
    return grafo.compile()


def ejecutar(pregunta: str, buscar: Callable[[str], str]) -> Estado:
    return construir_grafo(buscar).invoke({"pregunta": pregunta})


if __name__ == "__main__":
    from comun.herramientas import buscar_documentacion

    final = ejecutar("¿Qué tiene que incluir una solicitud de cambio normal y cuándo se presenta?", buscar_documentacion)
    print("NOTAS:\n", final["notas"], "\n\nRESPUESTA:\n", final["borrador"])
    print(f"\nRevisiones: {final['iteraciones']} · aprobado: {final['aprobado']}")
