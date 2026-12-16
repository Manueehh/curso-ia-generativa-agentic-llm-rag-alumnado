"""Fachada compatible con el agente; delega en la búsqueda híbrida de la sesión 6."""

from __future__ import annotations

import entorno  # noqa: F401  (configura sys.path)
from rag.busqueda import MODO_LEXICO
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


AVISO_LEXICO = ("AVISO: el servidor de embeddings no responde; resultados solo por palabras clave (BM25), "
                "pueden ser menos precisos. Si no responden a la pregunta, di que no consta.\n\n")


def contexto(consulta: str, k: int = 3) -> str:
    """Bloques numerados ``[n] documento › sección`` para el prompt (con aviso si la búsqueda fue degradada)."""
    resultados = buscar(consulta, k)
    bloques = "\n\n".join(
        f"[{numero}] {resultado['referencia']}\n{resultado['texto']}"
        for numero, resultado in enumerate(resultados, start=1)
    )
    degradada = any(r.get("modo") == MODO_LEXICO for r in resultados)
    return AVISO_LEXICO + bloques if degradada else bloques
