```python
import math
import re
import unicodedata
from collections import Counter
from typing import Callable


def _normalizar(texto: str) -> str:
    """Convierte a minúsculas y elimina tildes."""
    texto = texto.lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return texto


def _tokenizar(texto: str) -> list[str]:
    """Divide el texto en tokens normalizados."""
    texto = _normalizar(texto)
    return re.findall(r"\w+", texto)


def _similitud_coseno(v1: list[float], v2: list[float]) -> float:
    """Calcula la similitud coseno entre dos vectores."""
    if not v1 or not v2:
        return 0.0
    producto_punto = sum(a * b for a, b in zip(v1, v2))
    norma1 = math.sqrt(sum(a * a for a in v1))
    norma2 = math.sqrt(sum(b * b for b in v2))
    if norma1 == 0 or norma2 == 0:
        return 0.0
    return producto_punto / (norma1 * norma2)


def crear_buscador(trozos: list[dict], embed) -> Callable:
    """
    Crea un buscador híbrido (BM25 + similitud coseno) con RRF.
    
    Args:
        trozos: Lista de diccionarios con claves "id", "documento", "texto".
        embed: Función que toma una lista de textos y devuelve una lista de vectores.
    
    Returns:
        Función buscar(pregunta, k=4, documentos=None) -> list[dict]
    """
    if not trozos:
        def buscar_vacio(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]:
            return []
        return buscar_vacio

    # Precomputar vectores de embeddings para todos los trozos
    textos = [t["texto"] for t in trozos]
    vectores = embed(textos)
    
    # Almacenar vectores por id de trozo
    vector_por_id = {t["id"]: v for t, v in zip(trozos, vectores)}
    
    # Precomputar datos para BM25
    # Tokenizar todos los trozos
    tokens_por_trozo = {t["id"]: _tokenizar(t["texto"]) for t in trozos}
    
    # Longitud de cada trozo
    longitudes = {t["id"]: len(tokens_por_trozo[t["id"]]) for t in trozos}
    
    # Promedio de longitud
    total_longitud = sum(longitudes.values())
    num_trozos = len(trozos)
    avgdl = total_longitud / num_trozos if num_trozos > 0 else 0
    
    # Frecuencia de documento (DF) para cada término
    df = Counter()
    for tokens in tokens_por_trozo.values():
        unique_tokens = set(tokens)
        for token in unique_tokens:
            df[token] += 1
    
    # Parámetros BM25
    k1 = 1.5
    b = 0.75
    
    def buscar(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]:
        """
        Busca los trozos más relevantes para la pregunta.
        
        Args:
            pregunta: Texto de la pregunta.
            k: Número máximo de resultados.
            documentos: Lista opcional de documentos para filtrar.
        
        Returns:
            Lista de hasta k trozos ordenados por relevancia, con clave "puntuacion".
        """
        if not pregunta or not trozos:
            return []
        
        # Filtrar trozos por documento si se especifica
        if documentos is not None:
            trozos_filtrados = [t for t in trozos if t["documento"] in documentos]
        else:
            trozos_filtrados = trozos
        
        if not trozos_filtrados:
            return []
        
        # Tokenizar la pregunta
        tokens_pregunta = _tokenizar(pregunta)
        
        if not tokens_pregunta:
            return []
        
        # Calcular puntuaciones BM25 para cada trozo filtrado
        puntuaciones_bm25 = {}
        for t in trozos_filtrados:
            tid = t["id"]
            tokens = tokens_por_trozo[tid]
            tf = Counter(tokens)
            dl = longitudes[tid]
            
            score = 0.0
            for token in tokens_pregunta:
                if token not in tf:
                    continue
                f = tf[token]
                df_t = df.get(token, 0)
                if df_t == 0:
                    continue
                # IDF
                idf = math.log((num_trozos - df_t + 0.5) / (df_t + 0.5) + 1)
                # TF con normalización de longitud
                tf_norm = (f * (k1 + 1)) / (f + k1 * (1 - b + b * (dl / avgdl)))
                score += idf * tf_norm
            
            puntuaciones_bm25[tid] = score
        
        # Calcular embeddings de la pregunta
        pregunta_vector = embed([pregunta])[0]
        
        # Calcular similitud coseno para cada trozo filtrado
        puntuaciones_coseno = {}
        for t in trozos_filtrados:
            tid = t["id"]
            vec = vector_por_id[tid]
            sim = _similitud_coseno(pregunta_vector, vec)
            puntuaciones_coseno[tid] = sim
        
        # Aplicar Reciprocal Rank Fusion (RRF)
        # Ordenar por BM25 y por coseno para obtener ranks
        ids_bm25 = sorted(puntuaciones_bm25.keys(), key=lambda x: puntuaciones_bm25[x], reverse=True)
        ids_coseno = sorted(puntuaciones_coseno.keys(), key=lambda x: puntuaciones_coseno[x], reverse=True)
        
        # Crear mapa de ranks
        rank_bm25 = {tid: i + 1 for i, tid in enumerate(ids_bm25)}
        rank_coseno = {tid: i + 1 for i, tid in enumerate(ids_coseno)}
        
        # RRF con constante 60
        rrf_constante = 60
        puntuaciones_rrf = {}
        for t in trozos_filtrados:
            tid = t["id"]
            r1 = rank_bm25.get(tid, len(ids_bm25) + 1)
            r2 = rank_coseno.get(tid, len(ids_coseno) + 1)
            rrf_score = 1 / (rrf_constante + r1) + 1 / (rrf_constante + r2)
            puntuaciones_rrf[tid] = rrf_score
        
        # Ordenar por RRF
        ids_ordenados = sorted(puntuaciones_rrf.keys(), key=lambda x: puntuaciones_rrf[x], reverse=True)
        
        # Tomar los primeros k
        ids_resultado = ids_ordenados[:k]
        
        # Construir resultados sin modificar los trozos originales
        resultados = []
        for tid in ids_resultado:
            # Encontrar el trozo original
            for t in trozos_filtrados:
                if t["id"] == tid:
                    # Crear una copia con la puntuación añadida
                    resultado = dict(t)
                    resultado["puntuacion"] = puntuaciones_rrf[tid]
                    resultados.append(resultado)
                    break
        
        return resultados
    
    return buscar
```