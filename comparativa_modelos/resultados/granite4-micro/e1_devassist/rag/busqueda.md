```python
import re
from typing import Callable, List
from collections import defaultdict
from math import log

def crear_buscador(trozos: List[dict], embed) -> Callable:
    """
    Crea una función de búsqueda híbrida que combina BM25 y similitud coseno.

    Args:
        trozos (List[dict]): Lista de diccionarios con claves 'id', 'documento' y 'texto'.
        embed (Callable): Función que toma una lista de textos y devuelve una lista de vectores.

    Returns:
        Callable: Función de búsqueda que toma una pregunta y devuelve los resultados más relevantes.
    """
    if not trozos:
        return lambda pregunta: []

    # Calcula los vectores para cada trozo
    vectores = embed([t['texto'] for t in trozos])

    def buscar(pregunta: str, k: int = 4, documentos: List[str] | None = None) -> List[dict]:
        """
        Realiza la búsqueda híbrida utilizando BM25 y similitud coseno.

        Args:
            pregunta (str): La pregunta a buscar.
            k (int): Número máximo de resultados a devolver.
            documentos (List[str]): Lista de documentos limitantes.

        Returns:
            List[dict]: Lista de resultados más relevantes.
        """
        if not pregunta:
            return []

        # Preprocesa la pregunta
        pregunta = re.sub(r'[áéíóúüñ]', '', pregunta.lower())

        # BM25
        def bm25(texto, pregunta):
            def term_frequency(term, text):
                return text.count(term) / len(text)

            def document_frequency(term, documents):
                return len([doc for doc in documents if term in doc]) / len(documents) if documents else 0

            k1 = 1.5
            b = 0.75
            beta = 0.75

            def score(texto):
                tf = term_frequency(pregunta, texto)
                df = document_frequency(pregunta, documentos) if documentos else 1
                idf = log(len(vectores) / (1 + df))
                return idf * (k1 + 1) * tf / (tf + k1 * (1 - b + b * (len(texto) / len(pregunta))))

            return score(texto)

        # Similitud coseno
        def cosine_similarity(texto, pregunta):
            def normalize(texto):
                return [char.lower() for char in texto if char.isalnum()]

            pregunta_norm = normalize(pregunta)
            texto_norm = normalize(texto)

            dot_product = sum(p * q for p, q in zip(pregunta_norm, texto_norm))
            magnitude_p = log(len(pregunta_norm) + 1)
            magnitude_t = log(len(texto_norm) + 1)

            return dot_product / (magnitude_p * magnitude_t)

        # Reciprocal Rank Fusion
        def rank_fusion(texto, pregunta):
            bm25_score = bm25(texto, pregunta)
            cosine_score = cosine_similarity(texto, pregunta)
            return 60 * (bm25_score + cosine_score) / 2

        # Filtra los documentos si se proporcionan
        if documentos:
            vectores = [vectores[i] for i in range(len(vectores)) if i in documentos]

        # Calcula las puntuaciones
        scores = {i: rank_fusion(t['texto'], pregunta) for i, t in enumerate(trozos)}

        # Ordena y devuelve los resultados
        return sorted(trozos, key=lambda t: scores[t['id']], reverse=True)[:k]

    return buscar
```