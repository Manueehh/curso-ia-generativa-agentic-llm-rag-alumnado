"""Sesión 6 - Ejercicio 2: búsqueda léxica (BM25), semántica e híbrida (RRF).

    python sesion_06_embeddings_busqueda/ejercicios/s06_ej2_busqueda.py
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import llm  # noqa: E402
from comun.documentos import Trozo, cargar_trozos  # noqa: E402

PALABRAS_VACIAS = set("""a al algo como con de del el en es esta este la las lo los mas me mi muy no o para pero por
que se si sin sobre su sus te tu un una uno y ya cual cuales cuando cuanto cuantos cuantas donde hay puedo tengo""".split())


def tokenizar(texto: str) -> list[str]:
    """Minúsculas, sin tildes (pero conservando la ñ), separando por cualquier carácter que no sea
    letra, dígito, punto o guion; se quitan puntos y guiones de los extremos de cada término y se
    descartan los términos de menos de 2 caracteres y las ``PALABRAS_VACIAS``.

    Ejemplo: ``"¿Qué tipos de instancia, t3.medium o m6i.large?"`` →
    ``["tipos", "instancia", "t3.medium", "m6i.large"]``
    """
    marca_enie = "\ue000"
    normalizado = unicodedata.normalize("NFKD", texto.lower().replace("ñ", marca_enie))
    normalizado = "".join(caracter for caracter in normalizado if not unicodedata.combining(caracter))
    normalizado = normalizado.replace(marca_enie, "ñ")

    terminos = []
    actual = ""
    for caracter in normalizado:
        if caracter.isalnum() or caracter in ".-":
            actual += caracter
        elif actual:
            termino = actual.strip(".-")
            if len(termino) >= 2 and termino not in PALABRAS_VACIAS:
                terminos.append(termino)
            actual = ""
    if actual:
        termino = actual.strip(".-")
        if len(termino) >= 2 and termino not in PALABRAS_VACIAS:
            terminos.append(termino)
    return terminos


class BuscadorBM25:
    def __init__(self, trozos: list[Trozo]) -> None:
        """Crea el índice ``BM25Okapi`` con los textos tokenizados de los trozos."""
        self.trozos = trozos
        self.bm25 = BM25Okapi([tokenizar(t.texto) for t in trozos]) if trozos else None

    def buscar(self, consulta: str, k: int = 5) -> list[tuple[Trozo, float]]:
        """Los ``k`` trozos con mayor puntuación BM25 (``get_scores``), de mayor a menor."""
        if not self.trozos or k <= 0:
            return []
        tokens = tokenizar(consulta)
        if not tokens or self.bm25.avgdl == 0:
            puntuaciones = np.zeros(len(self.trozos))
        else:
            puntuaciones = self.bm25.get_scores(tokens)
        indices = sorted(range(len(self.trozos)), key=lambda i: -puntuaciones[i])[:k]
        return [(self.trozos[i], float(puntuaciones[i])) for i in indices]


class BuscadorSemantico:
    def __init__(self, trozos: list[Trozo]) -> None:
        """Calcula y normaliza los embeddings de todos los trozos (una llamada a ``llm.embeddings``)."""
        self.trozos = trozos
        if trozos:
            vectores = np.asarray(llm.embeddings([t.texto for t in trozos]), dtype=float)
            normas = np.linalg.norm(vectores, axis=1, keepdims=True)
            self.vectores = np.divide(vectores, normas, out=np.zeros_like(vectores), where=normas != 0)
        else:
            self.vectores = np.empty((0, 0), dtype=float)

    def buscar(self, consulta: str, k: int = 5) -> list[tuple[Trozo, float]]:
        """Los ``k`` trozos con mayor similitud coseno, de mayor a menor."""
        if not self.trozos or k <= 0:
            return []
        vector_consulta = np.asarray(llm.embeddings([consulta]), dtype=float)[0]
        norma = np.linalg.norm(vector_consulta)
        if norma != 0:
            vector_consulta = vector_consulta / norma
        puntuaciones = self.vectores @ vector_consulta
        indices = np.argsort(-puntuaciones, kind="stable")[:k]
        return [(self.trozos[int(i)], float(puntuaciones[i])) for i in indices]


def fusion_rrf(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Reciprocal Rank Fusion de varias listas de ids ordenadas (posición 1 = la primera).

    Devuelve ``(id, puntuación)`` de mayor a menor puntuación; a igualdad, por orden de primera
    aparición (recorriendo los rankings en orden).
    """
    puntuaciones: dict[str, float] = {}
    orden: list[str] = []
    for ranking in rankings:
        vistos = set()
        for posicion, identificador in enumerate(ranking, start=1):
            if identificador in vistos:
                continue
            vistos.add(identificador)
            if identificador not in puntuaciones:
                puntuaciones[identificador] = 0.0
                orden.append(identificador)
            puntuaciones[identificador] += 1 / (k + posicion)
    return sorted(((identificador, puntuaciones[identificador]) for identificador in orden),
                  key=lambda elemento: -elemento[1])


class BuscadorHibrido:
    def __init__(self, lexico: BuscadorBM25, semantico: BuscadorSemantico, candidatos: int = 20) -> None:
        self.lexico, self.semantico, self.candidatos = lexico, semantico, candidatos
        self.por_id = {t.id: t for t in lexico.trozos}

    def buscar(self, consulta: str, k: int = 5) -> list[tuple[Trozo, float]]:
        """Fusiona con RRF los ``candidatos`` primeros de cada buscador y devuelve los ``k`` mejores."""
        if k <= 0 or self.candidatos <= 0:
            return []
        resultados = fusion_rrf([
            [trozo.id for trozo, _ in buscador.buscar(consulta, self.candidatos)]
            for buscador in (self.lexico, self.semantico)
        ])
        return [(self.por_id[identificador], puntuacion)
                for identificador, puntuacion in resultados[:k]
                if identificador in self.por_id]


if __name__ == "__main__":
    trozos = cargar_trozos()
    bm25, semantico = BuscadorBM25(trozos), BuscadorSemantico(trozos)
    hibrido = BuscadorHibrido(bm25, semantico)
    for consulta in ["¿Cuándo se reúne el CAB?", "ATL-INF-006 etiquetas", "¿Con cuánto tiempo pido los días libres?"]:
        print(f"\n### {consulta}")
        for nombre, buscador in (("BM25", bm25), ("Semántico", semantico), ("Híbrido", hibrido)):
            print(f"{nombre:10}", [t.referencia[:55] for t, _ in buscador.buscar(consulta, 2)])
