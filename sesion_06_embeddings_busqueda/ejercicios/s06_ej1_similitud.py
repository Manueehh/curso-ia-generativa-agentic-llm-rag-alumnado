"""Sesión 6 - Ejercicio 1: medidas de similitud."""

from __future__ import annotations

import numpy as np


def normalizar(v) -> np.ndarray:
    """Vector dividido por su norma. Un vector de norma 0 se devuelve sin cambios (como array de float)."""
    vector = np.asarray(v, dtype=float)
    norma = np.linalg.norm(vector)
    return vector if norma == 0 else vector / norma


def coseno(a, b) -> float:
    """Similitud coseno. 0.0 si alguno de los vectores tiene norma 0."""
    vector_a, vector_b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    denominador = np.linalg.norm(vector_a) * np.linalg.norm(vector_b)
    if denominador == 0:
        return 0.0
    return float(np.dot(vector_a, vector_b) / denominador)


def distancia_euclidea(a, b) -> float:
    """Distancia euclídea entre dos vectores."""
    return float(np.linalg.norm(np.asarray(a, dtype=float) - np.asarray(b, dtype=float)))


def matriz_similitud(vectores) -> np.ndarray:
    """Matriz n × n de similitudes coseno, calculada con una multiplicación de matrices (sin bucles)."""
    matriz = np.asarray(vectores, dtype=float)
    if matriz.size == 0:
        return np.empty((0, 0), dtype=float)
    normas = np.linalg.norm(matriz, axis=1, keepdims=True)
    normalizados = np.divide(matriz, normas, out=np.zeros_like(matriz), where=normas != 0)
    return normalizados @ normalizados.T


def mas_similares(consulta, vectores, k: int = 3) -> list[tuple[int, float]]:
    """Índices de los ``k`` vectores más similares a la consulta con su similitud coseno,
    de mayor a menor. A igual similitud, el índice menor primero."""
    matriz = np.asarray(vectores, dtype=float)
    if matriz.size == 0 or k <= 0:
        return []
    consulta_normalizada = normalizar(consulta)
    normas = np.linalg.norm(matriz, axis=1, keepdims=True)
    normalizados = np.divide(matriz, normas, out=np.zeros_like(matriz), where=normas != 0)
    puntuaciones = normalizados @ consulta_normalizada
    indices = np.argsort(-puntuaciones, kind="stable")[:k]
    return [(int(i), float(puntuaciones[i])) for i in indices]
