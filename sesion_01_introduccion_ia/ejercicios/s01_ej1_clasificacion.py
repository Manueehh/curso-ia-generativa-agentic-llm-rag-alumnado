"""Sesión 1 - Ejercicio 1: clasificar casos de uso por paradigma."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

RUTA_CASOS = Path(__file__).resolve().parents[2] / "datos" / "atlantica" / "casos_uso.json"

PARADIGMAS = (
    "reglas_optimizacion",
    "ml_supervisado",
    "ml_no_supervisado",
    "deep_learning_vision",
    "ia_generativa",
    "agente",
)


def cargar_casos(ruta: Path = RUTA_CASOS) -> list[dict]:
    """Devuelve la lista de casos de uso del fichero JSON."""
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def clasificacion_manual() -> dict[str, dict]:
    """Tu clasificación de los 8 casos de ``casos_uso.json``.

    Devuelve un diccionario ``{id_caso: {"paradigma", "tipo_modelo", "justificacion"}}``.
    ``paradigma`` debe ser uno de ``PARADIGMAS``.
    """
    return {
        "C1": {
            "paradigma": "ml_supervisado",
            "tipo_modelo": "regresión / series temporales",
            "justificacion": "Hay tres años de histórico con la cifra real de camiones: es predecir un número a partir de ejemplos etiquetados.",
        },
        "C2": {
            "paradigma": "ia_generativa",
            "tipo_modelo": "LLM con contexto del envío",
            "justificacion": "Hay que redactar texto nuevo adaptado a cada reclamación, y eso es generación de lenguaje.",
        },
        "C3": {
            "paradigma": "deep_learning_vision",
            "tipo_modelo": "detección + OCR de matrículas (CNN)",
            "justificacion": "La entrada son imágenes de cámara; leer matrículas es un problema clásico de visión por computador.",
        },
        "C4": {
            "paradigma": "reglas_optimizacion",
            "tipo_modelo": "optimización de rutas (VRP con ventanas horarias)",
            "justificacion": "Es un problema de optimización combinatoria con restricciones exactas; un solver da la solución óptima y explicable.",
        },
        "C5": {
            "paradigma": "ia_generativa",
            "tipo_modelo": "LLM con RAG",
            "justificacion": "Responde en lenguaje natural apoyándose en la política interna recuperada y citando la fuente.",
        },
        "C6": {
            "paradigma": "ml_no_supervisado",
            "tipo_modelo": "detección de anomalías (Isolation Forest)",
            "justificacion": "Casi no hay fraudes etiquetados; se buscan transacciones que se salen del patrón habitual.",
        },
        "C7": {
            "paradigma": "ml_no_supervisado",
            "tipo_modelo": "clustering (k-means)",
            "justificacion": "No hay grupos predefinidos: se trata de descubrir segmentos de clientes a partir de sus envíos.",
        },
        "C8": {
            "paradigma": "agente",
            "tipo_modelo": "agente LLM con herramientas y aprobación humana",
            "justificacion": "Encadena varios pasos con herramientas (generar, validar, abrir solicitud) y decide qué hacer en cada uno.",
        },
    }


def validar_ficha(ficha: dict[str, dict], casos: list[dict] | None = None) -> list[str]:
    """Devuelve la lista de problemas de la ficha (vacía si es correcta).

    Comprueba que están todos los casos, que el paradigma es válido, que hay tipo
    de modelo y que la justificación tiene al menos 20 caracteres.
    """
    if casos is None:
        casos = cargar_casos()
    problemas: list[str] = []
    for caso in casos:
        id_caso = caso["id"]
        entrada = ficha.get(id_caso)
        if not entrada:
            problemas.append(f"{id_caso}: falta la clasificación")
            continue
        paradigma = entrada.get("paradigma")
        if paradigma not in PARADIGMAS:
            problemas.append(f"{id_caso}: paradigma no válido ({paradigma})")
        if not str(entrada.get("tipo_modelo") or "").strip():
            problemas.append(f"{id_caso}: falta el tipo de modelo")
        if len(str(entrada.get("justificacion") or "").strip()) < 20:
            problemas.append(f"{id_caso}: la justificación es demasiado corta")
    return problemas


def resumen_por_paradigma(ficha: dict[str, dict]) -> dict[str, int]:
    """Cuenta cuántos casos hay de cada paradigma, en el orden de ``PARADIGMAS``."""
    cuenta = Counter(entrada.get("paradigma") for entrada in ficha.values())
    return {paradigma: cuenta.get(paradigma, 0) for paradigma in PARADIGMAS}


def a_markdown(ficha: dict[str, dict], casos: list[dict]) -> str:
    """Devuelve la ficha como tabla Markdown: | Caso | Descripción | Paradigma | Tipo de modelo | Justificación |"""

    def celda(texto: object) -> str:
        return str(texto or "").replace("|", "\\|").replace("\n", " ")

    filas = [
        "| Caso | Descripción | Paradigma | Tipo de modelo | Justificación |",
        "| --- | --- | --- | --- | --- |",
    ]
    for caso in casos:
        entrada = ficha.get(caso["id"], {})
        filas.append(
            f"| {caso['id']} | {celda(caso['caso'])} | {celda(entrada.get('paradigma'))} | "
            f"{celda(entrada.get('tipo_modelo'))} | {celda(entrada.get('justificacion'))} |"
        )
    return "\n".join(filas)


if __name__ == "__main__":
    casos = cargar_casos()
    ficha = clasificacion_manual()
    problemas = validar_ficha(ficha, casos)
    print("\n".join(problemas) if problemas else "Ficha completa y válida.\n")
    print(a_markdown(ficha, casos))
    print("\nResumen:", resumen_por_paradigma(ficha))
