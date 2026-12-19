```python
import re
import math
from collections import defaultdict

def crear_buscador(trozos: list[dict], embed) -> Callable:
    if not trozos:
        return lambda pregunta, k=4, documentos=None: []
    
    # Preprocesar documentos
    documentos_pre = []
    ids = []
    textos = []
    for trozo in trozos:
        ids.append(trozo['id'])
        textos.append(trozo['texto'])
        documentos_pre.append(trozo['documento'])
    
    # Calcular vectores de los trozos
    vectores = embed(textos)
    
    # Preparar datos para BM25
    tokens = defaultdict(int)
    total_tokens = 0
    for texto in textos:
        for token in re.findall(r'\w+', texto.lower()):
            tokens[token] += 1
            total_tokens += 1
    
    def bm25_score(texto, query):
        tokens_query = re.findall(r'\w+', query.lower())
        freq_query = defaultdict(int)
        for token in tokens_query:
            freq_query[token] += 1
        
        score = 0.0
        for token in freq_query:
            if token not in tokens:
                continue
            freq_doc = tokens[token]
            freq_query_token = freq_query[token]
            idf = math.log((total_tokens - tokens[token] + 0.5) / (tokens[token] + 0.5))
            score += freq_query_token * (idf / (1 - 0.75 + 0.75 * (freq_doc / total_tokens)))
        return score
    
    def similitud_coseno(vec1, vec2):
        if len(vec1) != len(vec2):
            return 0.0
        dot = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a ** 2 for a in vec1))
        norm2 = math.sqrt(sum(b ** 2 for b in vec2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)
    
    def buscar(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]:
        if not pregunta or not trozos:
            return []
        
        if documentos:
            indices = [i for i, doc in enumerate(documentos_pre) if doc in documentos]
        else:
            indices = list(range(len(trozos)))
        
        resultados = []
        for i in indices:
            doc_id = ids[i]
            texto = textos[i]
            vector = vectores[i]
            score_bm25 = bm25_score(texto, pregunta)
            score_sim = similitud_coseno(vector, embed([pregunta])[0])
            score_total = (score_bm25 + 60 * score_sim) / 61
            resultados.append({
                'id': doc_id,
                'documento': documentos_pre[i],
                'texto': texto,
                'puntuacion': score_total
            })
        
        resultados.sort(key=lambda x: x['puntuacion'], reverse=True)
        return resultados[:k]
    
    return buscar
```