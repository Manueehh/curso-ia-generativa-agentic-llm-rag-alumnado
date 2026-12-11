"""Fachada compatible con el agente; delega en la búsqueda híbrida de la sesión 6."""

from __future__ import annotations

import entorno  # noqa: F401  (configura sys.path)
from rag.busqueda import buscar as buscar_hibrido


def buscar(consulta: str, k: int = 3) -> list[dict]:
    """Resultados como diccionarios (para la interfaz y la evaluación)."""
    return [
        {
            **resultado,
            "referencia": f"{resultado['fuente']} › {resultado['seccion']}",
        }
        for resultado in buscar_hibrido(consulta, k=k)
    ]


def contexto(consulta: str, k: int = 3) -> str:
    """Bloques numerados ``[n] documento › sección`` para el prompt."""
    resultados = buscar(consulta, k)
    return "\n\n".join(
        f"[{numero}] {resultado['referencia']}\n{resultado['texto']}"
        for numero, resultado in enumerate(resultados, start=1)
    )
