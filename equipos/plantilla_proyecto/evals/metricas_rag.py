"""Métricas de extremo a extremo del RAG y checklist de calidad (práctica 7).

Copiadas de nuestro ejercicio 2 de la sesión 7 (``s07_ej2_evaluar_rag.py``) para que el proyecto no
dependa de los ficheros de ejercicios de cada persona: en una copia del curso sin resolver, esos
ficheros lanzan ``NotImplementedError``. Es el mismo criterio que BM25 y RRF en ``rag/busqueda.py``.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Callable

NO_CONSTA = "no consta"

UMBRALES = {"recuperacion_hit": 0.85, "abstencion_correcta": 1.0, "cita_correcta": 0.80, "cobertura_respuesta": 0.50}


@dataclass
class Resultado:
    """Lo que devuelve el sistema RAG que se evalúa."""

    texto: str
    documentos: list[str]  # documento de cada fragmento recuperado, en orden ([1], [2], ...)


def _normal(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def se_abstiene(texto: str) -> bool:
    """True si la respuesta contiene «no consta» (sin distinguir mayúsculas ni tildes)."""
    return NO_CONSTA in _normal(texto)


def documentos_citados(texto: str, documentos: list[str]) -> set[str]:
    """Documentos de los fragmentos citados con [n] (n desde 1). Se ignoran números fuera de rango."""
    citados = set()
    for numero in re.findall(r"\[(\d+)\]", texto):
        n = int(numero)
        if 1 <= n <= len(documentos):
            citados.add(documentos[n - 1])
    return citados


def cobertura(respuesta: str, esperado: str) -> float:
    """Proporción de términos de más de 3 caracteres del texto esperado (normalizados, sin
    puntuación en los extremos) que aparecen en la respuesta normalizada. 1.0 si no hay términos."""
    terminos = {_normal(p).strip(".,;:!?¡¿()[]«»\"'") for p in esperado.split()}
    terminos = {t for t in terminos if len(t) > 3}
    if not terminos:
        return 1.0
    normal = _normal(respuesta)
    return round(sum(1 for t in terminos if t in normal) / len(terminos), 3)


def evaluar_pregunta(pregunta: dict, resultado: Resultado) -> dict:
    """Métricas de una pregunta.

    Con fuente: ``recuperacion_hit`` (la fuente está entre los documentos recuperados),
    ``cita_correcta`` (la fuente está entre los citados), ``cobertura_respuesta``.
    Sin fuente (``fuente`` null): ``abstencion_correcta`` (se abstiene).
    Siempre incluye ``"id"``.
    """
    if pregunta.get("fuente"):
        fuente = pregunta["fuente"]
        return {"id": pregunta["id"],
                "recuperacion_hit": fuente in resultado.documentos,
                "cita_correcta": fuente in documentos_citados(resultado.texto, resultado.documentos),
                "cobertura_respuesta": cobertura(resultado.texto, pregunta.get("respuesta", ""))}
    return {"id": pregunta["id"], "abstencion_correcta": se_abstiene(resultado.texto)}


def agregar(por_pregunta: list[dict]) -> dict[str, float]:
    """Media (3 decimales) de cada métrica sobre las preguntas en las que aparece. True cuenta 1."""
    valores: dict[str, list[float]] = {}
    for fila in por_pregunta:
        for clave, valor in fila.items():
            if clave != "id":
                valores.setdefault(clave, []).append(float(valor))
    return {clave: round(sum(v) / len(v), 3) for clave, v in valores.items()}


def checklist(metricas: dict[str, float], umbrales: dict[str, float] = UMBRALES) -> list[dict]:
    """Una fila por umbral: ``{"criterio", "valor", "umbral", "cumple"}``. Si falta la métrica, valor None y no cumple."""
    filas = []
    for criterio, umbral in umbrales.items():
        valor = metricas.get(criterio)
        filas.append({"criterio": criterio, "valor": valor, "umbral": umbral,
                      "cumple": valor is not None and valor >= umbral})
    return filas


def evaluar(responder: Callable[[str], Resultado], preguntas: list[dict]) -> tuple[list[dict], dict[str, float]]:
    """Ejecuta el sistema con todas las preguntas y devuelve ``(por_pregunta, agregado)``."""
    por_pregunta = [evaluar_pregunta(p, responder(p["pregunta"])) for p in preguntas]
    return por_pregunta, agregar(por_pregunta)
