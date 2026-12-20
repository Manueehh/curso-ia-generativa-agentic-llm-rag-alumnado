```python
import re
from collections import defaultdict
from heapq import nlargest
from math import log, exp

def crear_buscador(trozos: list[dict], embed) -> Callable:
    if not trozos:
        return lambda pregunta, k=4, documentos=None: []
    
    # Preprocesar documentos
    documentos_pre = [d['documento'] for d in trozos]
    textos_pre = [d['texto'] for d in trozos]
    ids_pre = [d['id'] for d in trozos]
    
    # Calcular vectores de los trozos
    vectores = embed(textos_pre)
    
    # Preparar índice BM25
    tokens = [re.findall(r'\w+', d.lower().replace('\'', '')) for d in documentos_pre]
    total_tokens = sum(len(t) for t in tokens)
    freq_tokens = defaultdict(int)
    for t in tokens:
        for token in t:
            freq_tokens[token] += 1
    
    def bm25_score(query_tokens, doc_tokens):
        if not doc_tokens:
            return 0
        k1 = 1.5
        b = 0.75
        len_doc = len(doc_tokens)
        len_collection = total_tokens
        avg_len = len_collection / len(trozos)
        score = 0
        for token in query_tokens:
            if token not in freq_tokens:
                continue
            freq_token = freq_tokens[token]
            doc_freq = doc_tokens.count(token)
            score += (k1 + 1) * doc_freq / (k1 * (1 - b + b * len_doc / avg_len) + doc_freq)
        return score
    
    def buscar(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]:
        if not pregunta or not trozos:
            return []
        
        if documentos:
            filtered = [d for d in trozos if d['documento'] in documentos]
        else:
            filtered = trozos
        
        if not filtered:
            return []
        
        query_tokens = re.findall(r'\w+', pregunta.lower().replace('\'', ''))
        scores = []
        for i, doc in enumerate(filtered):
            doc_tokens = tokens[i]
            score = bm25_score(query_tokens, doc_tokens)
            scores.append((score, i, doc))
        
        # Calcular similitud coseno
        query_vector = embed([pregunta])[0]
        doc_vectors = [v for v in vectores]
        cosine_scores = []
        for i, doc in enumerate(filtered):
            if i >= len(doc_vectors):
                continue
            dot_product = sum(a * b for a, b in zip(query_vector, doc_vectors[i]))
            norm_query = sum(a ** 2 for a in query_vector) ** 0.5
            norm_doc = sum(a ** 2 for a in doc_vectors[i]) ** 0.5
            if norm_query == 0 or norm_doc == 0:
                cosine_score = 0
            else:
                cosine_score = dot_product / (norm_query * norm_doc)
            cosine_scores.append((cosine_score, i, doc))
        
        # Combinar scores con Reciprocal Rank Fusion
        combined_scores = []
        for i, (bm25, idx, doc) in enumerate(scores):
            if i >= len(cosine_scores):
                continue
            cosine = cosine_scores[i][0]
            combined = (bm25 + 60 * cosine) / 61
            combined_scores.append((combined, idx, doc))
        
        # Ordenar por puntuación descendente
        combined_scores.sort(reverse=True)
        top_k = nlargest(k, combined_scores)
        
        # Preparar resultados
        resultados = []
        for score, idx, doc in top_k:
            doc_id = ids_pre[idx]
            doc_documento = documentos_pre[idx]
            resultados.append({
                'id': doc_id,
                'documento': doc_documento,
                'texto': doc['texto'],
                'puntuacion': score
            })
        
        return resultados
```