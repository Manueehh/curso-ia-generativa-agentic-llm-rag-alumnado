"""Orquestación común. La interfaz pública solo acepta texto."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from soluciones_profesor.sesion_09.practica.nucleo import detectar_inyeccion


class Estado(TypedDict, total=False):
    pregunta: str
    datos: dict
    propuesta: str
    intentos: int
    error: str
    respuesta: str


def construir(extraer, redactar, revisar):
    def entrada(e: Estado):
        if detectar_inyeccion(e["pregunta"]):
            return {"respuesta": "Solicitud bloqueada por ATL-SEG-002"}
        return {"datos": extraer(e["pregunta"].lower()), "intentos": 0}

    def propuesta(e: Estado):
        return {"propuesta": redactar(e["datos"], e.get("error", "")),
                "intentos": e["intentos"] + 1}

    def control(e: Estado):
        fallo = revisar(e["datos"], e["propuesta"])
        if fallo and e["intentos"] < 2:
            return {"error": fallo}
        return {"error": fallo, "respuesta": "Revisión manual. " + fallo if fallo else e["propuesta"]}

    g = StateGraph(Estado)
    a, b, c = extraer.__name__, redactar.__name__, revisar.__name__
    for nombre, funcion in [(a, entrada), (b, propuesta), (c, control)]:
        g.add_node(nombre, funcion)
    g.add_edge(START, a)
    g.add_conditional_edges(a, lambda e: END if e.get("respuesta") else b, [END, b])
    g.add_edge(b, c)
    g.add_conditional_edges(c, lambda e: END if e.get("respuesta") else b, [END, b])
    grafo = g.compile()

    def ejecutar(pregunta: str):
        pasos = list(grafo.stream({"pregunta": pregunta}, stream_mode="updates"))
        return {"pasos": pasos, "respuesta": next(iter(pasos[-1].values()))["respuesta"]}
    return ejecutar
