```python
import math
import re
from collections import defaultdict
from typing import Callable, List, Dict, Any
from functools import lru_cache

def crear_buscador(trozos: List[Dict[str, Any]], embed) -> Callable:
    if not trozos:
        def buscar(pregunta: str, k: int = 4, documentos: List[str] = None) -> List[Dict]:
            return []
        return buscar

    # Preprocesamiento de texto para BM25
    def preprocesar(texto: str) -> List[str]:
        # Convertir a minúsculas y eliminar tildes
        texto = texto.lower()
        texto = re.sub(r'[áàäâãå]', 'a', texto)
        texto = re.sub(r'[éèëêẽ]', 'e', texto)
        texto = re.sub(r'[íìïîĩ]', 'i', texto)
        texto = re.sub(r'[óòöôõ]', 'o', texto)
        texto = re.sub(r'[úùüûũ]', 'u', texto)
        # Tokenizar por espacios y signos de puntuación
        tokens = re.findall(r'\b\w+\b', texto)
        return tokens

    # Calcular frecuencias de términos para BM25
    frecuencias = defaultdict(lambda: defaultdict(int))
    documentos_tokens = {}
    total_docs = len(trozos)
    doc_lengths = []
    avg_length = 0.0

    for trozo in trozos:
        doc_id = trozo["id"]
        texto = trozo["texto"]
        tokens = preprocesar(texto)
        documentos_tokens[doc_id] = tokens
        doc_length = len(tokens)
        doc_lengths.append(doc_length)
        avg_length += doc_length
        for token in tokens:
            frecuencias[token][doc_id] += 1

    avg_length /= total_docs

    # Calcular IDF para BM25
    idf = {}
    for token, docs in frecuencias.items():
        idf[token] = math.log((total_docs - len(docs) + 0.5) / (len(docs) + 0.5))

    # Vectorizar trozos
    textos = [t["texto"] for t in trozos]
    vectores = embed(textos)

    # Asociar vectores a IDs
    vector_dict = dict(zip([t["id"] for t in trozos], vectores))

    # Función de búsqueda
    def buscar(pregunta: str, k: int = 4, documentos: List[str] = None) -> List[Dict]:
        if not pregunta or not trozos:
            return []

        # Filtrar trozos por documentos si se especifica
        if documentos is not None:
            trozos_filtrados = [t for t in trozos if t["id"] in documentos]
        else:
            trozos_filtrados = trozos

        if not trozos_filtrados:
            return []

        # Preprocesar pregunta
        pregunta_tokens = preprocesar(pregunta)

        # BM25 scores
        bm25_scores = defaultdict(float)
        pregunta_frec = defaultdict(int)
        for token in pregunta_tokens:
            pregunta_frec[token] += 1

        k1 = 1.5
        b = 0.75

        for doc in trozos_filtrados:
            doc_id = doc["id"]
            doc_tokens = documentos_tokens[doc_id]
            doc_length = len(doc_tokens)
            score = 0.0
            for token in pregunta_frec:
                if token not in frecuencias:
                    continue
                tf = frecuencias[token][doc_id]
                idf_val = idf[token]
                numerator = tf * (k1 + 1)
                denominator = tf + k1 * (1 - b + b * (doc_length / avg_length))
                score += idf_val * (numerator / denominator)
            bm25_scores[doc_id] = score

        # Cosine similarity
        pregunta_vector = embed([pregunta])[0]
        cosine_scores = {}

        for doc in trozos_filtrados:
            doc_id = doc["id"]
            if doc_id not in vector_dict:
                cosine_scores[doc_id] = 0.0
                continue
            vec = vector_dict[doc_id]
            dot_product = sum(a * b for a, b in zip(pregunta_vector, vec))
            norm_a = math.sqrt(sum(a * a for a in pregunta_vector))
            norm_b = math.sqrt(sum(b * b for b in vec))
            if norm_a == 0 or norm_b == 0:
                cosine_scores[doc_id] = 0.0
            else:
                cosine_scores[doc_id] = dot_product / (norm_a * norm_b)

        # Fusionar scores con Reciprocal Rank Fusion (RRF)
        fused_scores = {}
        rrf_k = 60.0
        for doc in trozos_filtrados:
            doc_id = doc["id"]
            bm25 = bm25_scores[doc_id]
            cosine = cosine_scores[doc_id]
            # Normalizar BM25 a [0,1] si es necesario, pero usar directamente
            # RRF: 1 / (k + rank_bm25) + 1 / (k + rank_cosine)
            # Para simplificar, usamos una combinación ponderada
            # Alternativa: usar RRF con ranking
            # Aquí usamos una aproximación simple de combinación
            # Pero para RRF, necesitamos rankings
            # Vamos a usar una fórmula más directa:
            # score = w1 * bm25 + w2 * cosine
            # O bien, RRF:
            # rank_bm25 = 1 + sum(1 for s in bm25_scores.values() if s > bm25_scores[doc_id])
            # rank_cosine = 1 + sum(1 for s in cosine_scores.values() if s > cosine_scores[doc_id])
            # rrf = 1/(rrf_k + rank_bm25) + 1/(rrf_k + rank_cosine)
            # Pero esto requiere ordenar, así que mejor usar una aproximación
            # Usamos: (bm25 + cosine) / 2
            # O mejor aún: (bm25 + cosine) * 0.5
            # O usar RRF directamente con ranking
            # Para RRF, necesitamos rankings de cada método
            # Vamos a calcular rankings
            sorted_bm25 = sorted(bm25_scores.items(), key=lambda x: x[1], reverse=True)
            sorted_cosine = sorted(cosine_scores.items(), key=lambda x: x[1], reverse=True)
            rank_bm25 = 1 + sum(1 for d, s in sorted_bm25 if s > bm25_scores[doc_id])
            rank_cosine = 1 + sum(1 for d, s in sorted_cosine if s > cosine_scores[doc_id])
            rrf = 1 / (rrf_k + rank_bm25) + 1 / (rrf_k + rank_cosine)
            fused_scores[doc_id] = rrf

        # Ordenar por puntuación y devolver top-k
        sorted_items = sorted(fused_scores.items(), key=lambda x: x[1], reverse=True)
        top_ids = [doc_id for doc_id, score in sorted_items[:k]]

        # Devolver trozos con puntuación
        result = []
        for doc in trozos_filtrados:
            if doc["id"] in top_ids:
                item = doc.copy()
                item["puntuacion"] = fused_scores[doc["id"]]
                result.append(item)

        # Ordenar por puntuación
        result.sort(key=lambda x: x["puntuacion"], reverse=True)
        return result

    return buscar
```