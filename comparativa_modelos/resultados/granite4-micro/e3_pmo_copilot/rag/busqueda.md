```python
import math
from typing import Callable, List

def bm25_scores(query: str, documents: List[str], k1: float = 1.5, b: float = 0.75) -> List[float]:
    query = query.lower().replace("á", "").replace("é", "").replace("í", "").replace("ó", "").replace("ú", "")
    scores = []
    for doc in documents:
        doc = doc.lower().replace("á", "").replace("é", "").replace("í", "").replace("ó", "").replace("ú", "")
        N = len(doc)
        IDF = math.log(len(documents) / (1 + sum(1 for d in documents if query in d)))
        score = IDF * (k1 + 1) / (k1 * (1 + math.log(N / (1 + math.log(N / (len(doc) + 1))))) + k1 * math.log((len(doc) + 1) / (len(doc) + 1 - b * math.log(N / (len(doc) + 1)))))
        scores.append(score)
    return scores

def cosine_similarity(query: str, documents: List[str]) -> List[float]:
    query = query.lower().replace("á", "").replace("é", "").replace("í", "").replace("ó", "").replace("ú", "")
    scores = []
    for doc in documents:
        doc = doc.lower().replace("á", "").replace("é", "").replace("í", "").replace("ó", "").replace("ú", "")
        dot_product = sum(q * d for q, d in zip(query.split(), doc.split()))
        magnitude_query = math.sqrt(sum(q ** 2 for q in query.split()))
        magnitude_doc = math.sqrt(sum(d ** 2 for d in doc.split()))
        if magnitude_query == 0 or magnitude_doc == 0:
            score = 0
        else:
            score = dot_product / (magnitude_query * magnitude_doc)
        scores.append(score)
    return scores

def reciprocal_rank_fusion(scores1: List[float], scores2: List[float], constant: float = 60) -> List[float]:
    combined_scores = [constant * (1 / (s1 + s2)) for s1, s2 in zip(scores1, scores2)]
    return combined_scores

def crear_buscador(trozos: List[dict], embed) -> Callable:
    embeddings = {doc["id"]: embed(doc["texto"]) for doc in trozos}

    def buscar(pregunta: str, k: int = 4, documentos: List[str] | None = None) -> List[dict]:
        if not pregunta or not trozos:
            return []

        pregunta = pregunta.lower().replace("á", "").replace("é", "").replace("í", "").replace("ó", "").replace("ú", "")
        if documentos:
            documentos = [doc["id"] for doc in trozos if doc["id"] in documentos]

        scores_bm25 = bm25_scores(pregunta, documentos)
        scores_cosine = cosine_similarity(pregunta, documentos)

        if documentos:
            scores_combined = reciprocal_rank_fusion(scores_bm25, scores_cosine)
            ranked = sorted(zip(documentos, scores_combined), key=lambda x: x[1], reverse=True)[:k]
            return [{"id": doc, "puntuacion": score} for doc, score in ranked]
        else:
            return []

    return buscar
```