"""Sesión 6 - Ejercicio 1: medidas de similitud."""

from __future__ import annotations

import numpy as np


def normalizar(v) -> np.ndarray:
    """Vector dividido por su norma. Un vector de norma 0 se devuelve sin cambios (como array de float)."""
    v = np.asarray(v, dtype=float)
    norma = np.linalg.norm(v)
    return v / norma if norma else v


def coseno(a, b) -> float:
    """Similitud coseno. 0.0 si alguno de los vectores tiene norma 0."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    normas = np.linalg.norm(a) * np.linalg.norm(b)
    return float(a @ b / normas) if normas else 0.0


def distancia_euclidea(a, b) -> float:
    """Distancia euclídea entre dos vectores."""
    return float(np.linalg.norm(np.asarray(a, dtype=float) - np.asarray(b, dtype=float)))


def matriz_similitud(vectores) -> np.ndarray:
    """Matriz n × n de similitudes coseno, calculada con una multiplicación de matrices (sin bucles)."""
    m = np.asarray(vectores, dtype=float)
    normas = np.linalg.norm(m, axis=1, keepdims=True)
    normas[normas == 0] = 1.0
    unitarios = m / normas
    return unitarios @ unitarios.T


def mas_similares(consulta, vectores, k: int = 3) -> list[tuple[int, float]]:
    """Índices de los ``k`` vectores más similares a la consulta con su similitud coseno,
    de mayor a menor. A igual similitud, el índice menor primero."""
    m = np.asarray(vectores, dtype=float)
    normas = np.linalg.norm(m, axis=1)
    normas[normas == 0] = 1.0
    q = normalizar(consulta)
    similitudes = (m / normas[:, None]) @ q
    orden = sorted(range(len(similitudes)), key=lambda i: (-similitudes[i], i))
    return [(i, float(similitudes[i])) for i in orden[:k]]
