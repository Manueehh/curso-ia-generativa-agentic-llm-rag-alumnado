```python
import math
import re
from collections import Counter
from typing import Callable, Optional

def crear_buscador(trozos: list[dict], embed) -> Callable:
    if not trozos:
        return lambda pregunta, k=4, documentos=None: []

    # Preprocesar textos para BM25: minúsculas, sin tildes, tokens
    def normalizar(texto: str) -> list[str]:
        # Quitar tildes
        texto = texto.lower()
        # Mapeo simple de tildes
        normalizado = ""
        for char in texto:
            if char in 'áàâãä':
                normalizado += 'a'
            elif char in 'éèêë':
                normalized += 'e'
            elif char in 'íìîï':
                normalizado += 'i'
            elif char in 'óòôõö':
                normalizado += 'o'
            elif char in 'úùûü':
                normalizado += 'u'
            elif char in 'ñ':
                normalizado += 'n'
            else:
                normalizado += char
        
        # Tokenizar: separar por espacios y puntuación
        tokens = re.findall(r'[a-z0-9]+', normalizado)
        return tokens

    # Calcular vectores de embedding una sola vez
    textos_trozos = [t["texto"] for t in trozos]
    vectores = embed(textos_trozos)
    
    # Calcular estadísticas BM25
    # 1. Longitud de cada documento (número de tokens)
    longitudes = [len(normalizar(t["texto"])) for t in trozos]
    n_docs = len(trozos)
    
    # 2. Frecuencia de términos en cada documento
    freq_docs = [Counter(normalizar(t["texto"])) for t in trozos]
    
    # 3. Frecuencia de términos en toda la colección (número de docs que contienen el término)
    df = Counter()
    for tokens in [normalizar(t["texto"]) for t in trozos]:
        df.update(set(tokens))
        
    # 4. Longitud media de los documentos
    avgdl = sum(longitudes) / n_docs if n_docs > 0 else 1
    
    # Parámetros BM25
    k1 = 1.5
    b = 0.75
    
    def bm25_score(query_tokens: list[str], doc_idx: int) -> float:
        if not query_tokens:
            return 0.0
        
        doc_tokens = freq_docs[doc_idx]
        doc_len = longitudes[doc_idx]
        
        score = 0.0
        for term, tf in doc_tokens.items():
            if term in query_tokens:
                # IDF
                df_val = df[term]
                idf = math.log((n_docs - df_val + 0.5) / (df_val + 0.5) + 1)
                
                # TF
                tf_norm = (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * (doc_len / avgdl)))
                
                score += idf * tf_norm
                
        return score

    def coseno_similitud(query_vec: list[float], doc_vec: list[float]) -> float:
        dot_product = sum(a * b for a, b in zip(query_vec, doc_vec))
        norm_a = math.sqrt(sum(a * a for a in query_vec))
        norm_b = math.sqrt(sum(b * b for b in doc_vec))
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
            
        return dot_product / (norm_a * norm_b)

    def buscar(pregunta: str, k: int = 4, documentos: Optional[list[str]] = None) -> list[dict]:
        if not pregunta or not trozos:
            return []

        query_tokens = normalizar(pregunta)
        if not query_tokens:
            return []

        # Obtener vector de consulta
        query_vec = embed([pregunta])[0]
        
        # Filtrar por documentos si se especifica
        indices_validos = set()
        if documentos:
            doc_ids_set = set(documentos)
            for i, t in enumerate(trozos):
                if t["id"] in doc_ids_set:
                    indices_validos.add(i)
        else:
            indices_validos = set(range(len(trozos)))

        if not indices_validos:
            return []

        # Calcular puntuaciones BM25 y Coseno para los documentos válidos
        scores_bm25 = {}
        scores_coseno = {}
        
        for i in indices_validos:
            scores_bm25[i] = bm25_score(query_tokens, i)
            scores_coseno[i] = coseno_similitud(query_vec, vectores[i])

        # Reciprocal Rank Fusion (RRF)
        # RRF score = sum(1 / (k + rank))
        # Aquí usamos k=60 como constante
        rrf_scores = {}
        
        # Para BM25: ordenar por score descendente y asignar ranks
        bm25_sorted = sorted(scores_bm25.items(), key=lambda x: x[1], reverse=True)
        for rank, (idx, score) in enumerate(bm25_sorted, 1):
            rrf_scores[idx] = rrf_scores.get(idx, 0) + 1 / (60 + rank)
            
        # Para Coseno: ordenar por score descendente y asignar ranks
        coseno_sorted = sorted(scores_coseno.items(), key=lambda x: x[1], reverse=True)
        for rank, (idx, score) in enumerate(coseno_sorted, 1):
            rrf_scores[idx] = rrf_scores.get(idx, 0) + 1 / (60 + rank)

        # Ordenar por RRF score descendente
        ranked_indices = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Tomar los mejores k
        result = []
        for idx, rrf_score in ranked_indices[:k]:
            # Crear una copia del trozo original
            resultado = dict(trozos[idx])
            resultado["puntuacion"] = rrf_score
            result.append(resultado)
            
        return result

    return buscar
```