"""Sesión 6 - Ejercicio 1: medidas de similitud. Solución del profesor."""

from __future__ import annotations

import numpy as np


def normalizar(v) -> np.ndarray:
    """Vector dividido por su norma. Un vector de norma 0 se devuelve sin cambios (como array de float)."""
    v = np.asarray(v, dtype=float)
    norma = np.linalg.norm(v)
    return v / norma if norma else v


def coseno(a, b) -> float:
    """Similitud coseno. 0.0 si alguno de los vectores tiene norma 0."""
    return float(normalizar(a) @ normalizar(b))


def distancia_euclidea(a, b) -> float:
    """Distancia euclídea entre dos vectores."""
    return float(np.linalg.norm(np.asarray(a, dtype=float) - np.asarray(b, dtype=float)))


def matriz_similitud(vectores) -> np.ndarray:
    """Matriz n × n de similitudes coseno, calculada con una multiplicación de matrices (sin bucles)."""
    m = np.asarray(vectores, dtype=float)
    normas = np.linalg.norm(m, axis=1, keepdims=True)
    normas[normas == 0] = 1.0
    m = m / normas
    return m @ m.T


def mas_similares(consulta, vectores, k: int = 3) -> list[tuple[int, float]]:
    """Índices de los ``k`` vectores más similares a la consulta con su similitud coseno,
    de mayor a menor. A igual similitud, el índice menor primero."""
    m = np.asarray(vectores, dtype=float)
    normas = np.linalg.norm(m, axis=1)
    normas[normas == 0] = 1.0
    puntuaciones = (m @ normalizar(consulta)) / normas
    orden = sorted(range(len(puntuaciones)), key=lambda i: (-puntuaciones[i], i))[:k]
    return [(i, float(puntuaciones[i])) for i in orden]
