```python
import math
import re
from collections import Counter
from typing import Callable, Optional

def crear_buscador(trozos: list[dict], embed) -> Callable:
    if not trozos:
        def buscar(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]:
            return []
        return buscar

    # Preprocesamiento de texto: minúsculas y sin tildes
    def normalizar(texto: str) -> str:
        texto = texto.lower()
        # Eliminación de tildes
        texto = texto.replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ó', 'o').replace('ú', 'u')
        # Eliminación de caracteres no alfanuméricos para tokenización simple
        texto = re.sub(r'[^a-z0-9\s]', ' ', texto)
        return texto

    def tokenizar(texto: str) -> list[str]:
        texto_norm = normalizar(texto)
        return texto_norm.split()

    # Calcular vectores de embedding para todos los trozos
    textos_trozos = [t['texto'] for t in trozos]
    vectores = embed(textos_trozos)
    
    # Normalizar vectores para similitud coseno (opcional pero recomendado para estabilidad)
    # Aunque la similitud coseno es invariante a la escala, normalizar ayuda si los embeddings no están normalizados.
    # La fórmula de similitud coseno es (A.B) / (||A|| * ||B||).
    
    # Calcular estadísticas BM25
    # 1. Contar frecuencia de términos en cada documento (trozo)
    # 2. Contar frecuencia de términos en toda la colección
    # 3. Calcular IDF
    
    # Contar frecuencia de términos en cada trozo
    doc_term_freqs = []
    for t in trozos:
        tokens = tokenizar(t['texto'])
        doc_term_freqs.append(Counter(tokens))
        
    # Contar frecuencia total de términos en la colección
    total_term_freq = Counter()
    for freqs in doc_term_freqs:
        total_term_freq.update(freqs)
        
    num_docs = len(trozos)
    
    # Calcular longitud promedio de los documentos
    longitudes = [len(tokenizar(t['texto'])) for t in trozos]
    avg_doc_len = sum(longitudes) / num_docs if num_docs > 0 else 0
    
    # Calcular IDF para cada término único
    idf = {}
    for term, total_freq in total_term_freq.items():
        # Número de documentos que contienen el término
        num_docs_with_term = sum(1 for freqs in doc_term_freqs if term in freqs)
        # IDF logarítmico estándar: log((N - df + 0.5) / (df + 0.5))
        # O la fórmula clásica: log(N / df)
        # Usaremos la fórmula clásica de BM25: IDF(t) = log((N - df + 0.5) / (df + 0.5))
        # O la más común: IDF(t) = log(N / df) + 1 si se usa la variante de Robertson
        # La implementación estándar de BM25 usa: IDF(t) = log((N - df + 0.5) / (df + 0.5))
        # Vamos a usar la fórmula más común en bibliotecas como Lucene:
        # IDF(t) = log(1 + (N - df + 0.5) / (df + 0.5))
        # O simplemente: IDF(t) = log(N / df)
        # Para ser precisos con la implementación típica:
        # IDF(t) = log((N - df + 0.5) / (df + 0.5))
        if num_docs_with_term == 0:
            idf[term] = 0
        else:
            idf[term] = math.log((num_docs - num_docs_with_term + 0.5) / (num_docs_with_term + 0.5) + 1)
            
    # Función de puntuación BM25 para un documento dado
    def bm25_score(query_tokens: list[str], doc_term_freq: Counter, doc_len: int) -> float:
        score = 0.0
        k1 = 1.5
        b = 0.75
        
        for term, q_freq in Counter(query_tokens).items():
            if term in doc_term_freq:
                df = doc_term_freq[term]
                idf_val = idf.get(term, 0)
                # BM25 formula: IDF(t) * (f(t, D) * (k1 + 1)) / (f(t, D) + k1 * (1 - b + b * (|D| / avgdl)))
                numerator = df * (k1 + 1)
                denominator = df + k1 * (1 - b + b * (doc_len / avg_doc_len)) if avg_doc_len > 0 else df + k1
                score += idf_val * (numerator / denominator)
        return score

    # Función de similitud coseno
    def cos_sim(v1: list[float], v2: list[float]) -> float:
        dot_product = sum(a * b for a, b in zip(v1, v2))
        norm1 = math.sqrt(sum(a * a for a in v1))
        norm2 = math.sqrt(sum(b * b for b in v2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot_product / (norm1 * norm2)

    # Función de búsqueda híbrida con RRF
    def buscar(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]:
        if not pregunta or not trozos:
            return []
        
        query_tokens = tokenizar(pregunta)
        
        # Filtrar trozos por documentos si se especifica
        if documentos:
            indices_filtrados = {i for i, t in enumerate(trozos) if t['documento'] in documentos}
        else:
            indices_filtrados = set(range(len(trozos)))
            
        if not indices_filtrados:
            return []
            
        # Calcular puntuaciones BM25 para todos los trozos filtrados
        bm25_scores = {}
        for i in indices_filtrados:
            t = trozos[i]
            doc_term_freq = doc_term_freqs[i]
            doc_len = longitudes[i]
            bm25_scores[i] = bm25_score(query_tokens, doc_term_freq, doc_len)
            
        # Calcular puntuaciones de similitud coseno para todos los trozos filtrados
        cos_scores = {}
        query_vector = embed([pregunta])[0]
        for i in indices_filtrados:
            cos_scores[i] = cos_sim(query_vector, vectores[i])
            
        # Reciprocal Rank Fusion (RRF)
        # RRF(k) = sum(1 / (k + r_i))
        # Aquí usaremos k=60 como constante
        rrf_constant = 60
        rrf_scores = {}
        
        # Combinar BM25 y Coseno en un solo ranking para RRF
        # Primero, normalizamos las puntuaciones a rangos comparables o las tratamos como rankings separados
        # La implementación típica de RRF combina rankings de diferentes fuentes.
        # Aquí, BM25 y Coseno son dos fuentes de ranking.
        
        # Obtener rankings ordenados para BM25
        bm25_ranked = sorted(bm25_scores.items(), key=lambda x: x[1], reverse=True)
        # Obtener rankings ordenados para Coseno
        cos_ranked = sorted(cos_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Calcular RRF para cada documento
        for i in indices_filtrados:
            rrf_score = 0.0
            # Posición en BM25
            bm25_pos = next((pos for pos, (idx, _) in enumerate(bm25_ranked) if idx == i) + 1, len(bm25_ranked) + 1)
            rrf_score += 1 / (rrf_constant + bm25_pos - 1)
            
            # Posición en Coseno
            cos_pos = next((pos for pos, (idx, _) in enumerate(cos_ranked) if idx == i) + 1, len(cos_ranked) + 1)
            rrf_score += 1 / (rrf_constant + cos_pos - 1)
            
            rrf_scores[i] = rrf_score
            
        # Ordenar por RRF score descendente
        ranked_indices = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Tomar los primeros k
        result_indices = [idx for idx, _ in ranked_indices[:k]]
        
        # Construir resultados
        resultados = []
        for i in result_indices:
            t = trozos[i]
            # Copiar el trozo original y añadir puntuación
            resultado = {**t, 'puntuacion': rrf_scores[i]}
            resultados.append(resultado)
            
        return resultados

    return buscar
```