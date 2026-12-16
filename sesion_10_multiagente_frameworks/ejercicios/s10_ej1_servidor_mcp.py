"""Sesión 10 - Ejercicio 1: tu propio servidor MCP con la documentación de Atlántica.

Cualquier cliente MCP (tu agente, un IDE, un asistente de escritorio) podrá usar
estas herramientas sin saber nada de cómo están programadas.

Se arranca lo lanza el cliente (transporte stdio). Para probarlo a mano:
    python sesion_10_multiagente_frameworks/ejercicios/s10_ej2_cliente_mcp.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from mcp.server import MCPServer

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun.documentos import CARPETA_DOCUMENTOS, leer_front_matter  # noqa: E402

servidor = MCPServer("atlantica-documentacion", instructions="Documentación interna de Atlántica Logística (ficticia).")


def listar_documentos() -> list[dict]:
    """Lista los documentos internos de Atlántica con su nombre de fichero, título y código."""
    documentos = []
    for ruta in sorted(Path(CARPETA_DOCUMENTOS).glob("*.md")):
        metadatos, _ = leer_front_matter(ruta.read_text(encoding="utf-8"))
        documentos.append({"nombre": ruta.name, "titulo": metadatos.get("titulo", ruta.stem),
                           "codigo": metadatos.get("codigo", "")})
    return documentos


def leer_documento(nombre: str) -> str:
    """Devuelve el texto completo de un documento por su nombre de fichero (por ejemplo, 06_politica_infraestructura_cloud.md).

    Solo permite leer ficheros de la carpeta de documentos: un nombre con rutas («../», «/») lanza ``PermissionError``;
    un documento inexistente, ``FileNotFoundError``.
    """
    # Seguridad: solo un nombre de fichero, nada de rutas (evita leer ../.env, /etc/passwd...)
    if "/" in nombre or "\\" in nombre or ".." in nombre or Path(nombre).name != nombre:
        raise PermissionError(f"Solo se pueden leer documentos de la carpeta de documentación: {nombre!r}")
    carpeta = Path(CARPETA_DOCUMENTOS).resolve()
    ruta = (carpeta / nombre).resolve()
    if ruta.parent != carpeta:  # segunda comprobación por si acaso
        raise PermissionError(f"Ruta no permitida: {nombre!r}")
    if not ruta.is_file():
        raise FileNotFoundError(f"No existe el documento {nombre!r}. Usa listar_documentos para ver los disponibles.")
    return ruta.read_text(encoding="utf-8")


def buscar_documentacion(consulta: str, k: int = 3) -> str:
    """Busca en la documentación interna de Atlántica y devuelve los k fragmentos más relevantes, numerados y con su origen."""
    from comun.herramientas import buscar_documentacion as buscar_referencia

    k = max(1, min(8, int(k)))  # entre 1 y 8 fragmentos
    return buscar_referencia(consulta, k)


def indice() -> str:
    """Índice de documentos en Markdown (una línea por documento: «- código · título (nombre)»)."""
    return "\n".join(f"- {d['codigo']} · {d['titulo']} ({d['nombre']})" for d in listar_documentos())


# Registro en el servidor: las funciones siguen siendo funciones normales (los tests las llaman directamente).
servidor.tool()(listar_documentos)
servidor.tool()(leer_documento)
servidor.tool()(buscar_documentacion)
servidor.resource("atlantica://indice", mime_type="text/markdown")(indice)


if __name__ == "__main__":
    servidor.run()  # transporte stdio