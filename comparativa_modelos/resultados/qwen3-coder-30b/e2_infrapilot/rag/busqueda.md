```python
import re
from typing import Callable, List, Dict
from math import log
from collections import defaultdict
from itertools import chain
from functools import lru_cache

def crear_buscador(trozos: List[Dict], embed) -> Callable:
    if not trozos:
        def buscar(pregunta: str, k: int = 4, documentos: List[str] | None = None) -> List[Dict]:
            return []
        return buscar

    # Preprocesamiento de texto para BM25
    def preprocesar(texto: str) -> List[str]:
        return re.findall(r'\b\w+\b', texto.lower().replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ó', 'o').replace('ú', 'u'))

    # Cálculo de frecuencias para BM25
    doc_tokens = []
    doc_lengths = []
    term_doc_freq = defaultdict(set)
    total_docs = len(trozos)
    avg_length = 0

    for trozo in trozos:
        tokens = preprocesar(trozo["texto"])
        doc_tokens.append(tokens)
        doc_lengths.append(len(tokens))
        avg_length += len(tokens)
        for token in set(tokens):
            term_doc_freq[token].add(trozo["id"])

    avg_length /= total_docs

    # BM25
    def bm25_score(query_tokens: List[str], doc_tokens: List[str], doc_length: int) -> float:
        k1, b = 1.5, 0.75
        score = 0
        term_freq = defaultdict(int)
        for token in doc_tokens:
            term_freq[token] += 1
        for term in query_tokens:
            if term not in term_freq:
                continue
            tf = term_freq[term]
            idf = log((total_docs - len(term_doc_freq[term]) + 0.5) / (len(term_doc_freq[term]) + 0.5))
            numerator = tf * (k1 + 1)
            denominator = tf + k1 * (1 - b + b * doc_length / avg_length)
            score += idf * numerator / denominator
        return score

    # Vectorización
    textos = [t["texto"] for t in trozos]
    vectores = embed(textos)
    vector_dict = dict(zip([t["id"] for t in trozos], vectores))

    # Función de búsqueda
    def buscar(pregunta: str, k: int = 4, documentos: List[str] | None = None) -> List[Dict]:
        if not pregunta or not trozos:
            return []

        query_tokens = preprocesar(pregunta)
        if documentos is not None:
            trozos_filtrados = [t for t in trozos if t["id"] in documentos]
        else:
            trozos_filtrados = trozos

        if not trozos_filtrados:
            return []

        # BM25 scores
        bm25_scores = []
        for i, t in enumerate(trozos_filtrados):
            score = bm25_score(query_tokens, doc_tokens[i], doc_lengths[i])
            bm25_scores.append((score, t))

        # Cosine similarity
        query_vector = embed([pregunta])[0]
        cosine_scores = []
        for t in trozos_filtrados:
            if t["id"] in vector_dict:
                vec = vector_dict[t["id"]]
                dot_product = sum(a * b for a, b in zip(query_vector, vec))
                norm_a = sum(a * a for a in query_vector) ** 0.5
                norm_b = sum(b * b for b in vec) ** 0.5
                if norm_a > 0 and norm_b > 0:
                    cosine = dot_product / (norm_a * norm_b)
                else:
                    cosine = 0
                cosine_scores.append((cosine, t))

        # Fusion using Reciprocal Rank Fusion
        fused_scores = defaultdict(float)
        for score, t in bm25_scores:
            fused_scores[t["id"]] += score / (60 + score)
        for score, t in cosine_scores:
            fused_scores[t["id"]] += score / (60 + score)

        # Ordenar por puntuación
        sorted_items = sorted(fused_scores.items(), key=lambda x: x[1], reverse=True)

        # Devolver top k
        result = []
        for i, (doc_id, score) in enumerate(sorted_items):
            if i >= k:
                break
            for t in trozos_filtrados:
                if t["id"] == doc_id:
                    t_copy = t.copy()
                    t_copy["puntuacion"] = score
                    result.append(t_copy)
                    break

        return result

    return buscar
```