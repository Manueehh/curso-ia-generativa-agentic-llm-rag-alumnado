```python
import re
from typing import Callable, List, Dict
from collections import defaultdict
from math import log
import unicodedata

def crear_buscador(trozos: List[Dict], embed) -> Callable:
    if not trozos:
        def buscar(pregunta: str, k: int = 4, documentos: List[str] | None = None) -> List[Dict]:
            return []
        return buscar

    # Preprocesamiento de texto para BM25
    def preprocesar(texto: str) -> List[str]:
        # Normalizar y quitar tildes
        texto = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode('ascii')
        # Minúsculas y tokens
        return re.findall(r'\b\w+\b', texto.lower())

    # BM25
    def bm25_score(query_tokens: List[str], doc_tokens: List[str], avg_len: float) -> float:
        k1, b = 1.5, 0.75
        term_freq = defaultdict(int)
        for t in doc_tokens:
            term_freq[t] += 1
        score = 0
        for term in query_tokens:
            tf = term_freq[term]
            idf = log((len(doc_tokens) - tf + 0.5) / (tf + 0.5))
            score += idf * (tf * (k1 + 1)) / (tf + k1)
        return score / (score + 1) if score > 0 else 0

    # Preparar datos para BM25
    doc_tokens = {t['id']: preprocesar(t['texto']) for t in trozos}
    avg_len = sum(len(tokens) for tokens in doc_tokens.values()) / len(doc_tokens)

    # Vectores
    textos = [t['texto'] for t in trozos]
    vectores = embed(textos)

    # Indexar vectores por ID
    vector_by_id = {t['id']: v for t, v in zip(trozos, vectores)}

    # Función de búsqueda
    def buscar(pregunta: str, k: int = 4, documentos: List[str] | None = None) -> List[Dict]:
        if not pregunta or not trozos:
            return []

        # Filtrar por documentos si se especifican
        if documentos is not None:
            trozos_filtrados = [t for t in trozos if t['id'] in documentos]
        else:
            trozos_filtrados = trozos

        if not trozos_filtrados:
            return []

        # BM25
        query_tokens = preprocesar(pregunta)
        bm25_scores = {}
        for t in trozos_filtrados:
            score = bm25_score(query_tokens, doc_tokens[t['id']], avg_len)
            bm25_scores[t['id']] = score

        # Cosine similarity
        query_vector = embed([pregunta])[0]
        cosine_scores = {}
        for t in trozos_filtrados:
            vec = vector_by_id[t['id']]
            dot = sum(a * b for a, b in zip(query_vector, vec))
            norm_q = sum(a*a for a in query_vector)**0.5
            norm_d = sum(a*a for a in vec)**0.5
            if norm_q == 0 or norm_d == 0:
                cosine_scores[t['id']] = 0
            else:
                cosine_scores[t['id']] = dot / (norm_q * norm_d)

        # Fusion: Reciprocal Rank Fusion
        fused_scores = {}
        for t in trozos_filtrados:
            bm25 = bm25_scores[t['id']]
            cosine = cosine_scores[t['id']]
            # Escalar a rangos similares
            bm25_norm = bm25 / (1 + bm25) if bm25 > 0 else 0
            cosine_norm = cosine / (1 + cosine) if cosine > 0 else 0
            # Fusion
            fused = 1 / (60 + 1 / (bm25_norm + 1e-8)) + 1 / (60 + 1 / (cosine_norm + 1e-8))
            fused_scores[t['id']] = fused

        # Ordenar y devolver
        sorted_ids = sorted(fused_scores.keys(), key=lambda x: fused_scores[x], reverse=True)
        top_ids = sorted_ids[:k]
        result = []
        for tid in top_ids:
            t = next(t for t in trozos_filtrados if t['id'] == tid)
            item = t.copy()
            item['puntuacion'] = fused_scores[tid]
            result.append(item)
        return result

    return buscar
```