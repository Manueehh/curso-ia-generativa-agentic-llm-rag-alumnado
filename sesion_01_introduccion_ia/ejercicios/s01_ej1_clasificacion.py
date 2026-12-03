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

MIN_JUSTIFICACION = 20


def cargar_casos(ruta: Path = RUTA_CASOS) -> list[dict]:
    """Devuelve la lista de casos de uso del fichero JSON."""
    ruta = Path(ruta)
    if not ruta.is_file():
        raise FileNotFoundError(f"No se encuentra el fichero de casos: {ruta}")

    with ruta.open(encoding="utf-8") as f:
        datos = json.load(f)

    # Admite tanto una lista directa como {"casos": [...]}
    if isinstance(datos, dict):
        datos = datos.get("casos", datos.get("casos_uso"))
    if not isinstance(datos, list):
        raise ValueError(f"Formato inesperado en {ruta}: se esperaba una lista de casos")

    return datos


def _id_caso(caso: dict) -> str:
    return str(caso.get("id") or caso.get("id_caso") or "")


def _descripcion(caso: dict) -> str:
    return str(caso.get("caso") or caso.get("descripcion") or caso.get("nombre") or "")


def clasificacion_manual() -> dict[str, dict]:
    """Tu clasificación de los 8 casos de ``casos_uso.json``.

    Devuelve un diccionario ``{id_caso: {"paradigma", "tipo_modelo", "justificacion"}}``.
    ``paradigma`` debe ser uno de ``PARADIGMAS``.
    """
    return {
        "C1": {
            "paradigma": "ml_supervisado",
            "tipo_modelo": "Regresión (gradient boosting)",
            "justificacion": "Hay histórico con la variable objetivo conocida, así que se aprende a predecirla a partir de ejemplos etiquetados.",
        },
        "C2": {
            "paradigma": "ia_generativa",
            "tipo_modelo": "LLM",
            "justificacion": "La salida es texto nuevo redactado a partir de información existente, que es justo lo que hace un modelo generativo.",
        },
        "C3": {
            "paradigma": "deep_learning_vision",
            "tipo_modelo": "Red convolucional (CNN) de detección/clasificación",
            "justificacion": "La entrada son imágenes y hay que reconocer patrones visuales, donde las redes profundas de visión son el estándar.",
        },
        "C4": {
            "paradigma": "reglas_optimizacion",
            "tipo_modelo": "Programación lineal / entera (solver)",
            "justificacion": "Es un problema de decisión con restricciones explícitas y un objetivo claro; no hace falta aprender de datos.",
        },
        "C5": {
            "paradigma": "ia_generativa",
            "tipo_modelo": "LLM con RAG",
            "justificacion": "Hay que responder en lenguaje natural apoyándose en documentación interna, lo que encaja con un LLM y recuperación.",
        },
        "C6": {
            "paradigma": "ml_no_supervisado",
            "tipo_modelo": "Detección de anomalías (Isolation Forest)",
            "justificacion": "No hay etiquetas de los casos raros, así que se modela lo normal y se marcan las desviaciones.",
        },
        "C7": {
            "paradigma": "ml_no_supervisado",
            "tipo_modelo": "Clustering (k-means)",
            "justificacion": "Se busca agrupar elementos por similitud sin grupos definidos de antemano, es decir, sin etiquetas.",
        },
        "C8": {
            "paradigma": "agente",
            "tipo_modelo": "LLM con herramientas (tool calling)",
            "justificacion": "Debe encadenar varios pasos y actuar sobre sistemas externos, no solo generar una respuesta.",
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
    esperados = [_id_caso(c) for c in casos]

    for id_caso in esperados:
        if id_caso not in ficha:
            problemas.append(f"{id_caso}: falta la clasificación")

    sobran = [i for i in ficha if i not in esperados]
    if sobran:
        problemas.append(f"Casos desconocidos en la ficha: {', '.join(sobran)}")

    for id_caso in esperados:
        entrada = ficha.get(id_caso)
        if entrada is None:
            continue
        if not isinstance(entrada, dict):
            problemas.append(f"{id_caso}: la entrada debe ser un diccionario")
            continue

        paradigma = entrada.get("paradigma")
        if paradigma not in PARADIGMAS:
            problemas.append(
                f"{id_caso}: paradigma no válido ({paradigma!r}); usa uno de {', '.join(PARADIGMAS)}"
            )

        tipo = str(entrada.get("tipo_modelo") or "").strip()
        if not tipo:
            problemas.append(f"{id_caso}: falta el tipo de modelo")

        just = str(entrada.get("justificacion") or "").strip()
        if len(just) < MIN_JUSTIFICACION:
            problemas.append(
                f"{id_caso}: justificación demasiado corta ({len(just)} < {MIN_JUSTIFICACION} caracteres)"
            )

    return problemas


def resumen_por_paradigma(ficha: dict[str, dict]) -> dict[str, int]:
    """Cuenta cuántos casos hay de cada paradigma, en el orden de ``PARADIGMAS``."""
    conteo = Counter(
        entrada.get("paradigma") for entrada in ficha.values() if isinstance(entrada, dict)
    )
    return {p: conteo.get(p, 0) for p in PARADIGMAS}


def _celda(texto: object) -> str:
    """Escapa un valor para que no rompa la tabla Markdown."""
    return str(texto or "").replace("|", "\\|").replace("\n", " ").strip()


def a_markdown(ficha: dict[str, dict], casos: list[dict]) -> str:
    """Devuelve la ficha como tabla Markdown: | Caso | Descripción | Paradigma | Tipo de modelo | Justificación |"""
    lineas = [
        "| Caso | Descripción | Paradigma | Tipo de modelo | Justificación |",
        "| --- | --- | --- | --- | --- |",
    ]
    for caso in casos:
        id_caso = _id_caso(caso)
        entrada = ficha.get(id_caso, {})
        celdas = (
            id_caso,
            _descripcion(caso),
            entrada.get("paradigma"),
            entrada.get("tipo_modelo"),
            entrada.get("justificacion"),
        )
        lineas.append("| " + " | ".join(_celda(v) for v in celdas) + " |")
    return "\n".join(lineas)


if __name__ == "__main__":
    casos = cargar_casos()
    ficha = clasificacion_manual()
    problemas = validar_ficha(ficha, casos)
    print("\n".join(problemas) if problemas else "Ficha completa y válida.\n")
    print(a_markdown(ficha, casos))
    print("\nResumen:", resumen_por_paradigma(ficha))