```python
import re
import math
from collections import defaultdict

def crear_buscador(trozos: list[dict], embed) -> Callable:
    if not trozos:
        return lambda pregunta, k=4, documentos=None: []
    
    # Preprocesar documentos
    documentos_pre = [d["documento"] for d in trozos]
    textos_pre = [d["texto"] for d in trozos]
    ids_pre = [d["id"] for d in trozos]
    
    # Calcular vectores
    vectores = embed(textos_pre)
    
    # Preparar BM25
    tokens = [re.findall(r'\w+', d.lower().replace('\'', '')) for d in documentos_pre]
    total_tokens = sum(len(t) for t in tokens)
    freq_tokens = defaultdict(int)
    for t in tokens:
        for token in t:
            freq_tokens[token] += 1
    
    def bm25_score(query_tokens, doc_tokens):
        k1 = 1.5
        b = 0.75
        doc_len = len(doc_tokens)
        avg_len = total_tokens / len(trozos)
        score = 0.0
        for token in query_tokens:
            if token not in freq_tokens or token not in doc_tokens:
                continue
            freq_token = freq_tokens[token]
            doc_freq = doc_tokens.count(token)
            score += (freq_token * (k1 + 1) * doc_freq) / (doc_freq + k1 * (1 - b + b * doc_len / avg_len))
        return score
    
    def buscar(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]:
        if not pregunta or not trozos:
            return []
        
        # Filtrar documentos
        if documentos:
            filtered = [d for d in trozos if d["documento"] in documentos]
        else:
            filtered = trozos
        
        if not filtered:
            return []
        
        # Preparar query
        query_tokens = re.findall(r'\w+', pregunta.lower().replace('\'', ''))
        
        # Calcular puntuaciones BM25
        bm25_scores = []
        for d in filtered:
            doc_tokens = re.findall(r'\w+', d["documento"].lower().replace('\'', ''))
            score = bm25_score(query_tokens, doc_tokens)
            bm25_scores.append((d, score))
        
        # Calcular puntuaciones coseno
        query_vector = embed([pregunta])[0]
        cos_scores = []
        for i, d in enumerate(filtered):
            cos_sim = sum(a * b for a, b in zip(query_vector, vectores[i])) / (math.sqrt(sum(a**2 for a in query_vector)) * math.sqrt(sum(b**2 for b in vectores[i])))
            cos_scores.append((d, cos_sim))
        
        # Combinar con Reciprocal Rank Fusion
        combined_scores = []
        for i, (d, bm25) in enumerate(bm25_scores):
            cos = cos_scores[i][1]
            combined = (bm25 + cos) / 2
            combined_scores.append((d, combined))
        
        # Ordenar por puntuación
        combined_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Limitar a k resultados
        resultados = combined_scores[:k]
        
        # Formatear respuesta
        respuesta = []
        for d, score in resultados:
            respuesta.append({
                "id": d["id"],
                "documento": d["documento"],
                "texto": d["texto"],
                "puntuacion": score
            })
        
        return respuesta
```