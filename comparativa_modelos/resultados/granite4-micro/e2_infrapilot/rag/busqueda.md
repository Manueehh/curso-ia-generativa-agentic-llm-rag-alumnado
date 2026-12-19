```python
import math
from typing import Callable, List

def crear_buscador(trozos: List[dict], embed) -> Callable:
    """
    Crea una función de búsqueda híbrida que combina BM25 y similitud coseno con Reciprocal Rank Fusion.

    Args:
        trozos (list[dict]): Lista de diccionarios con las claves "id", "documento" y "texto".
        embed (Callable): Función que toma una lista de textos y devuelve una lista de vectores.

    Returns:
        Callable: Función de búsqueda que toma una pregunta y devuelve los resultados más relevantes.
    """
    if not trozos:
        return lambda pregunta: []

    vectores_trozos = embed([trozo["texto"] for trozo in trozos])

    def buscar(pregunta: str, k: int = 4, documentos: List[str] | None = None) -> List[dict]:
        """
        Realiza la búsqueda híbrida utilizando BM25 y similitud coseno con Reciprocal Rank Fusion.

        Args:
            pregunta (str): La pregunta a buscar.
            k (int): Número máximo de resultados a devolver.
            documentos (list[str]): Lista de documentos limitantes.

        Returns:
            List[dict]: Lista de resultados más relevantes con sus claves originales y puntuación.
        """
        if not pregunta:
            return []

        # BM25
        def bm25(texto, pregunta, k1=1.5, b=0.75):
            def tokenize(texto):
                return [token.lower() for token in texto.split() if token.isalnum()]

            pregunta_tokens = tokenize(pregunta)
            puntuaciones = []

            for i, trozo in enumerate(trozos):
                trozo_tokens = tokenize(trozo["texto"])
                if not pregunta_tokens or not trozo_tokens:
                    continue

                n = len(trozo_tokens)
                idf = math.log(len(trozos) / (1 + sum(trozo_tokens.count(token) for token in pregunta_tokens)))
                score = 0

                for token in pregunta_tokens:
                    nq = len([t for t in trozo_tokens if t == token])
                    score += idf * (nq * (k1 + 1)) / (k1 * (1 - b + b * nq) + n)

                puntuaciones.append(score)

            return sorted(zip(trozos, puntuaciones), key=lambda x: x[1], reverse=True)[:k]

        # Similitud coseno
        def similitud_coseno(texto, pregunta):
            def tokenize(texto):
                return [token.lower() for token in texto.split() if token.isalnum()]

            pregunta_tokens = tokenize(pregunta)
            if not pregunta_tokens:
                return []

            puntuaciones = []
            for i, trozo in enumerate(trozos):
                trozo_tokens = tokenize(trozo["texto"])
                if not trozo_tokens:
                    continue

                dot_product = sum(v1 * v2 for v1, v2 in zip(vectores_trozos[i], pregunta))
                norm_trozo = math.sqrt(sum(v ** 2 for v in vectores_trozos[i]))
                norm_pregunta = math.sqrt(sum(v ** 2 for v in pregunta))

                if norm_trozo == 0 or norm_pregunta == 0:
                    continue

                score = dot_product / (norm_trozo * norm_pregunta)
                puntuaciones.append(score)

            if documentos:
                return [trozo for i, trozo in enumerate(trozos) if trozo["documento"] in documentos and puntuaciones[i] >= max(puntuaciones)]
            else:
                return sorted(zip(trozos, puntuaciones), key=lambda x: x[1], reverse=True)[:k]

        # Reciprocal Rank Fusion
        def rr_fusion(pregunta, k):
            bm25_results = bm25(pregunta, k)
            cos_results = similitud_coseno(pregunta, k)

            if not bm25_results and not cos_results:
                return []

            if not bm25_results:
                return cos_results

            if not cos_results:
                return bm25_results

            merged = sorted(bm25_results + cos_results, key=lambda x: x[1], reverse=True)
            return [trozo for i, trozo in enumerate(merged) if i < k]

        return rr_fusion(pregunta, k)

    return buscar
```