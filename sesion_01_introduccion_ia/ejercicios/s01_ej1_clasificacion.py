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
    with ruta.open("r", encoding="utf-8") as fichero:
        datos = json.load(fichero)
    if not isinstance(datos, list):
        raise ValueError("El fichero de casos debe contener una lista")
    return datos


def clasificacion_manual() -> dict[str, dict]:
    """Tu clasificación de los 8 casos de ``casos_uso.json``.

    Devuelve un diccionario ``{id_caso: {"paradigma", "tipo_modelo", "justificacion"}}``.
    ``paradigma`` debe ser uno de ``PARADIGMAS``.
    """
    return {
        "C1": {
            "paradigma": "ml_supervisado",
            "tipo_modelo": "regresión",
            "justificacion": "El histórico de pedidos permite predecir una cantidad futura con datos etiquetados.",
        },
        "C2": {
            "paradigma": "ia_generativa",
            "tipo_modelo": "LLM",
            "justificacion": "Un modelo generativo puede redactar una respuesta personalizada a partir del texto disponible.",
        },
        "C3": {
            "paradigma": "deep_learning_vision",
            "tipo_modelo": "visión por computadora / OCR",
            "justificacion": "Las cámaras aportan imágenes de las matrículas y requieren reconocimiento visual.",
        },
        "C4": {
            "paradigma": "reglas_optimizacion",
            "tipo_modelo": "optimización de rutas",
            "justificacion": "Se debe minimizar la distancia respetando restricciones de ventanas horarias.",
        },
        "C5": {
            "paradigma": "ia_generativa",
            "tipo_modelo": "LLM con RAG",
            "justificacion": "Recuperar la política interna y generar respuestas citadas permite responder con contexto.",
        },
        "C6": {
            "paradigma": "ml_no_supervisado",
            "tipo_modelo": "detección de anomalías",
            "justificacion": "Puede aprender patrones normales de combustible y señalar transacciones excepcionales.",
        },
        "C7": {
            "paradigma": "ml_no_supervisado",
            "tipo_modelo": "clustering",
            "justificacion": "Agrupar clientes por patrones similares no requiere etiquetas previas conocidas.",
        },
        "C8": {
            "paradigma": "agente",
            "tipo_modelo": "agente con herramientas",
            "justificacion": "Debe planificar acciones, generar Terraform, validar políticas y solicitar aprobación.",
        },
    }


def validar_ficha(ficha: dict[str, dict], casos: list[dict] | None = None) -> list[str]:
    """Devuelve la lista de problemas de la ficha (vacía si es correcta).

    Comprueba que están todos los casos, que el paradigma es válido, que hay tipo
    de modelo y que la justificación tiene al menos 20 caracteres.
    """
    casos = cargar_casos() if casos is None else casos
    problemas: list[str] = []

    for caso in casos:
        id_caso = caso["id"]
        ficha_caso = ficha.get(id_caso)
        if ficha_caso is None:
            problemas.append(f"{id_caso}: falta la clasificación")
            continue

        paradigma = ficha_caso.get("paradigma")
        if paradigma not in PARADIGMAS:
            problemas.append(f"{id_caso}: paradigma no válido ({paradigma})")

        tipo_modelo = ficha_caso.get("tipo_modelo")
        if not isinstance(tipo_modelo, str) or not tipo_modelo.strip():
            problemas.append(f"{id_caso}: falta el tipo de modelo")

        justificacion = ficha_caso.get("justificacion")
        if not isinstance(justificacion, str) or len(justificacion.strip()) < 20:
            problemas.append(f"{id_caso}: la justificación es demasiado corta")

    return problemas


def resumen_por_paradigma(ficha: dict[str, dict]) -> dict[str, int]:
    """Cuenta cuántos casos hay de cada paradigma, en el orden de ``PARADIGMAS``."""
    conteo = Counter(
        ficha_caso.get("paradigma")
        for ficha_caso in ficha.values()
        if ficha_caso.get("paradigma") in PARADIGMAS
    )
    return {paradigma: conteo[paradigma] for paradigma in PARADIGMAS}


def a_markdown(ficha: dict[str, dict], casos: list[dict]) -> str:
    """Devuelve la ficha como tabla Markdown: | Caso | Descripción | Paradigma | Tipo de modelo | Justificación |"""
    def escapar(texto: object) -> str:
        return str(texto).replace("|", "\\|").replace("\n", " ")

    filas = [
        "| Caso | Descripción | Paradigma | Tipo de modelo | Justificación |",
        "| --- | --- | --- | --- | --- |",
    ]
    for caso in casos:
        id_caso = caso["id"]
        ficha_caso = ficha.get(id_caso, {})
        filas.append(
            "| "
            + " | ".join(
                (
                    escapar(id_caso),
                    escapar(caso["caso"]),
                    escapar(ficha_caso.get("paradigma", "")),
                    escapar(ficha_caso.get("tipo_modelo", "")),
                    escapar(ficha_caso.get("justificacion", "")),
                )
            )
            + " |"
        )
    return "\n".join(filas)


if __name__ == "__main__":
    casos = cargar_casos()
    ficha = clasificacion_manual()
    problemas = validar_ficha(ficha, casos)
    print("\n".join(problemas) if problemas else "Ficha completa y válida.\n")
    print(a_markdown(ficha, casos))
    print("\nResumen:", resumen_por_paradigma(ficha))
