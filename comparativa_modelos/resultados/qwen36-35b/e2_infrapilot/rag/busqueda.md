```python
import math
import re
from typing import Callable, Optional

def crear_buscador(trozos: list[dict], embed) -> Callable:
    if not trozos:
        return lambda pregunta, k=4, documentos=None: []

    # Preprocesar textos para BM25: minúsculas, sin tildes
    def normalizar(texto: str) -> str:
        # Eliminar tildes
        texto = texto.lower()
        # Mapeo simple de vocales con tilde a sin tilde
        vocales_tildadas = 'áéíóúü'
        vocales_normales = 'aeiouu'
        texto = texto.translate(str.maketrans(vocales_tildadas, vocales_normales))
        # Separar en tokens (solo alfanuméricos)
        tokens = re.findall(r'[a-z0-9]+', texto)
        return tokens

    # Calcular vectores de embedding una sola vez
    textos_para_embed = [t["texto"] for t in trozos]
    vectores = embed(textos_para_embed)

    # Preprocesar tokens para BM25
    trozos_tokens = [normalizar(t["texto"]) for t in trozos]
    
    # Calcular longitud de cada documento en tokens
    longitudes_doc = [len(tokens) for tokens in trozos_tokens]
    n_docs = len(trozos)
    
    # Calcular TF-IDF promedio para BM25 (necesario para la normalización)
    # BM25 requiere: IDF(t) = log((N - n(t) + 0.5) / (n(t) + 0.5) + 1)
    # Pero para simplificar y ser eficiente, calcularemos los términos necesarios.
    # Sin embargo, BM25 estándar necesita contar la frecuencia de cada término en cada doc
    # y la frecuencia de doc que contiene el término en toda la colección.
    
    # Construir diccionario de frecuencia de términos en toda la colección (df)
    df = {}
    for tokens in trozos_tokens:
        unique_tokens = set(tokens)
        for token in unique_tokens:
            df[token] = df.get(token, 0) + 1
            
    # Calcular IDF para cada término
    idf = {}
    for token, count in df.items():
        idf[token] = math.log((n_docs - count + 0.5) / (count + 0.5) + 1)
        
    # Función BM25 para un documento dado
    def calcular_bm25_doc(doc_tokens, query_tokens):
        score = 0.0
        k1 = 1.5
        b = 0.75
        avgdl = sum(longitudes_doc) / n_docs if n_docs > 0 else 1
        
        # Contar frecuencia de términos de consulta en el documento
        doc_freq = {}
        for token in doc_tokens:
            doc_freq[token] = doc_freq.get(token, 0) + 1
            
        for token in query_tokens:
            if token in doc_freq:
                tf = doc_freq[token]
                idf_val = idf.get(token, 0)
                numerator = tf * (k1 + 1)
                denominator = tf + k1 * (1 - b + b * (longitudes_doc[0] / avgdl)) # Error: longitudes_doc[0] es fijo, debería ser la longitud del doc actual
                # Corregir: la longitud del doc actual es longitudes_doc[i]
                # Pero esta función se llama por doc, así que necesitamos pasar la longitud del doc
                pass
        return 0 # Placeholder, redefinir abajo

    # Redefinir cálculo BM25 por documento
    def calcular_bm25_para_doc(doc_idx, query_tokens):
        doc_tokens = trozos_tokens[doc_idx]
        doc_len = longitudes_doc[doc_idx]
        avgdl = sum(longitudes_doc) / n_docs if n_docs > 0 else 1
        
        score = 0.0
        k1 = 1.5
        b = 0.75
        
        # Frecuencia de términos en este documento
        doc_freq = {}
        for token in doc_tokens:
            doc_freq[token] = doc_freq.get(token, 0) + 1
            
        for token in query_tokens:
            if token in doc_freq:
                tf = doc_freq[token]
                idf_val = idf.get(token, 0)
                # Fórmula BM25: IDF(t) * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * (dl / avgdl)))
                numerator = tf * (k1 + 1)
                denominator = tf + k1 * (1 - b + b * (doc_len / avgdl))
                if denominator > 0:
                    score += idf_val * (numerator / denominator)
        return score

    # Pre-calcular BM25 para todos los documentos y todas las consultas? No, la consulta cambia.
    # Pero los datos de los documentos son fijos.
    # Sin embargo, BM25 depende de la consulta. Así que se calcula en cada búsqueda.
    # Para optimizar, podríamos pre-calcular IDF y longitudes, ya hecho.
    
    # Función de búsqueda híbrida
    def buscar(pregunta: str, k: int = 4, documentos: Optional[list[str]] = None) -> list[dict]:
        if not pregunta or not trozos:
            return []
            
        # Normalizar pregunta
        query_tokens = normalizar(pregunta)
        if not query_tokens:
            return []
            
        # Filtrar por documentos si se especifica
        indices_validos = []
        for i, t in enumerate(trozos):
            if documentos is None or t["id"] in documentos:
                indices_validos.append(i)
                
        if not indices_validos:
            return []
            
        # Calcular puntuaciones BM25 para los documentos válidos
        bm25_scores = {}
        for i in indices_validos:
            bm25_scores[i] = calcular_bm25_para_doc(i, query_tokens)
            
        # Calcular similitud coseno para los documentos válidos
        # Vector de la pregunta
        query_vector = embed([pregunta])[0]
        
        cos_scores = {}
        for i in indices_validos:
            vec_doc = vectores[i]
            # Producto punto
            dot_product = sum(a * b for a, b in zip(query_vector, vec_doc))
            # Norma query
            norm_q = math.sqrt(sum(a * a for a in query_vector))
            # Norma doc
            norm_d = math.sqrt(sum(a * a for a in vec_doc))
            
            if norm_q > 0 and norm_d > 0:
                cos_scores[i] = dot_product / (norm_q * norm_d)
            else:
                cos_scores[i] = 0.0
                
        # Reciprocal Rank Fusion (RRF)
        # RRF = sum_{d in D} 1 / (k + rank(d))
        # Aquí k es la constante 60.
        # Necesitamos ordenar por BM25 y por Coseno por separado para obtener rangos.
        
        # Ordenar por BM25 descendente
        sorted_bm25 = sorted(indices_validos, key=lambda i: bm25_scores[i], reverse=True)
        # Asignar rangos (1-based)
        bm25_ranks = {}
        for rank, idx in enumerate(sorted_bm25, 1):
            bm25_ranks[idx] = rank
            
        # Ordenar por Coseno descendente
        sorted_cos = sorted(indices_validos, key=lambda i: cos_scores[i], reverse=True)
        cos_ranks = {}
        for rank, idx in enumerate(sorted_cos, 1):
            cos_ranks[idx] = rank
            
        # Calcular RRF para cada documento
        rrf_scores = {}
        constant_rrf = 60
        for i in indices_validos:
            rrf = 0.0
            if i in bm25_ranks:
                rrf += 1 / (constant_rrf + bm25_ranks[i])
            if i in cos_ranks:
                rrf += 1 / (constant_rrf + cos_ranks[i])
            rrf_scores[i] = rrf
            
        # Ordenar por RRF descendente
        sorted_rrf = sorted(indices_validos, key=lambda i: rrf_scores[i], reverse=True)
        
        # Tomar los primeros k
        top_k_indices = sorted_rrf[:k]
        
        # Construir resultados
        resultados = []
        for i in top_k_indices:
            t = trozos[i]
            # Copiar el diccionario original y añadir puntuación
            resultado = {k: v for k, v in t.items()}
            resultado["puntuacion"] = rrf_scores[i]
            resultados.append(resultado)
            
        return resultados

    return buscar
```