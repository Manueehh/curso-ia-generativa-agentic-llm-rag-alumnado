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
    """Tokeniza en palabras minúsculas sin tildes."""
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
        embed: Función que recibe una lista de textos y devuelve una lista de vectores.
    
    Returns:
        Función buscar(pregunta, k=4, documentos=None) que devuelve los trozos más relevantes.
    """
    if not trozos:
        def buscar_vacio(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]:
            return []
        return buscar_vacio

    # Precomputar vectores de embeddings para todos los trozos
    textos = [t["texto"] for t in trozos]
    vectores = embed(textos)
    
    # Almacenar vectores por id de trozo
    vector_por_id = {}
    for trozo, vector in zip(trozos, vectores):
        vector_por_id[trozo["id"]] = vector
    
    # Precomputar datos para BM25
    # Frecuencia de términos por trozo
    tf_por_trozo = {}
    # Longitud de cada trozo (en tokens)
    longitud_por_trozo = {}
    # Frecuencia de documento (DF) para cada término
    df = Counter()
    
    for trozo in trozos:
        tokens = _tokenizar(trozo["texto"])
        tf = Counter(tokens)
        tf_por_trozo[trozo["id"]] = tf
        longitud_por_trozo[trozo["id"]] = len(tokens)
        for token in set(tokens):
            df[token] += 1
    
    # Promedio de longitud de los trozos
    total_longitud = sum(longitud_por_trozo.values())
    num_trozos = len(trozos)
    avgdl = total_longitud / num_trozos if num_trozos > 0 else 0
    
    # Parámetros BM25
    k1 = 1.5
    b = 0.75
    # Constante RRF
    rrf_constante = 60
    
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
        bm25_scores = {}
        for trozo in trozos_filtrados:
            tid = trozo["id"]
            tf = tf_por_trozo[tid]
            dl = longitud_por_trozo[tid]
            score = 0.0
            for token in tokens_pregunta:
                if token not in tf:
                    continue
                f = tf[token]
                # IDF
                n = df[token]
                idf = math.log((num_trozos - n + 0.5) / (n + 0.5) + 1)
                # TF part
                tf_norm = (f * (k1 + 1)) / (f + k1 * (1 - b + b * (dl / avgdl)))
                score += idf * tf_norm
            bm25_scores[tid] = score
        
        # Calcular similitud coseno para cada trozo filtrado
        # Embedding de la pregunta
        pregunta_vector = embed([pregunta])[0]
        
        coseno_scores = {}
        for trozo in trozos_filtrados:
            tid = trozo["id"]
            vec = vector_por_id[tid]
            coseno_scores[tid] = _similitud_coseno(pregunta_vector, vec)
        
        # Aplicar RRF para combinar los rankings
        # Ordenar por BM25 y asignar ranks
        bm25_ranked = sorted(bm25_scores.items(), key=lambda x: x[1], reverse=True)
        bm25_rank = {tid: rank + 1 for rank, (tid, _) in enumerate(bm25_ranked)}
        
        # Ordenar por similitud coseno y asignar ranks
        coseno_ranked = sorted(coseno_scores.items(), key=lambda x: x[1], reverse=True)
        coseno_rank = {tid: rank + 1 for rank, (tid, _) in enumerate(coseno_ranked)}
        
        # Calcular RRF score para cada trozo
        rrf_scores = {}
        for trozo in trozos_filtrados:
            tid = trozo["id"]
            rank_bm25 = bm25_rank.get(tid, len(trozos_filtrados) + 1)
            rank_coseno = coseno_rank.get(tid, len(trozos_filtrados) + 1)
            rrf_score = 1 / (rrf_constante + rank_bm25) + 1 / (rrf_constante + rank_coseno)
            rrf_scores[tid] = rrf_score
        
        # Ordenar por RRF score descendente
        trozos_ordenados = sorted(trozos_filtrados, key=lambda t: rrf_scores[t["id"]], reverse=True)
        
        # Tomar los primeros k
        resultados = trozos_ordenados[:k]
        
        # Crear copias con la puntuación añadida
        resultado_final = []
        for trozo in resultados:
            copia = dict(trozo)
            copia["puntuacion"] = rrf_scores[trozo["id"]]
            resultado_final.append(copia)
        
        return resultado_final
    
    return buscar
```