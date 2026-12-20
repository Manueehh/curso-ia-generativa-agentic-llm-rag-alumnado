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
        embed: Función que toma una lista de textos y devuelve una lista de vectores.
    
    Returns:
        Función buscar(pregunta, k=4, documentos=None) -> list[dict]
    """
    if not trozos:
        return lambda pregunta, k=4, documentos=None: []

    # Precomputar vectores de embeddings para todos los trozos
    textos = [t["texto"] for t in trozos]
    vectores = embed(textos)
    
    # Almacenar vectores por id de trozo
    vector_por_id = {}
    for trozo, vector in zip(trozos, vectores):
        vector_por_id[trozo["id"]] = vector

    # Precomputar datos para BM25
    # Frecuencia de términos por documento (trozo)
    tf_por_trozo = {}
    # Longitud de cada documento (número de tokens)
    len_por_trozo = {}
    # Frecuencia de términos en todo el corpus (para IDF)
    df = Counter()
    
    for trozo in trozos:
        tokens = _tokenizar(trozo["texto"])
        tf = Counter(tokens)
        tf_por_trozo[trozo["id"]] = tf
        len_por_trozo[trozo["id"]] = len(tokens)
        for token in set(tokens):
            df[token] += 1
    
    # Promedio de longitud de documentos
    total_len = sum(len_por_trozo.values())
    avg_len = total_len / len(trozos) if trozos else 0
    
    # Parámetros BM25
    k1 = 1.5
    b = 0.75
    N = len(trozos)
    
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
        
        # Tokenizar pregunta
        tokens_pregunta = _tokenizar(pregunta)
        if not tokens_pregunta:
            return []
        
        # Calcular scores BM25 para cada trozo filtrado
        scores_bm25 = {}
        for trozo in trozos_filtrados:
            tid = trozo["id"]
            tf = tf_por_trozo[tid]
            doc_len = len_por_trozo[tid]
            score = 0.0
            for token in tokens_pregunta:
                if token not in tf:
                    continue
                f = tf[token]
                # IDF
                df_token = df.get(token, 0)
                idf = math.log((N - df_token + 0.5) / (df_token + 0.5) + 1)
                # TF part
                tf_norm = (f * (k1 + 1)) / (f + k1 * (1 - b + b * (doc_len / avg_len)))
                score += idf * tf_norm
            scores_bm25[tid] = score
        
        # Calcular scores de similitud coseno
        # Embedding de la pregunta
        pregunta_vector = embed([pregunta])[0]
        
        scores_coseno = {}
        for trozo in trozos_filtrados:
            tid = trozo["id"]
            vec = vector_por_id[tid]
            scores_coseno[tid] = _similitud_coseno(pregunta_vector, vec)
        
        # Aplicar RRF para combinar rankings
        # Ordenar por BM25 y asignar ranks
        trozos_bm25_ordenados = sorted(
            trozos_filtrados,
            key=lambda t: scores_bm25[t["id"]],
            reverse=True
        )
        rank_bm25 = {}
        for rank, trozo in enumerate(trozos_bm25_ordenados, start=1):
            rank_bm25[trozo["id"]] = rank
        
        # Ordenar por coseno y asignar ranks
        trozos_coseno_ordenados = sorted(
            trozos_filtrados,
            key=lambda t: scores_coseno[t["id"]],
            reverse=True
        )
        rank_coseno = {}
        for rank, trozo in enumerate(trozos_coseno_ordenados, start=1):
            rank_coseno[trozo["id"]] = rank
        
        # Calcular RRF score
        rrf_scores = {}
        for trozo in trozos_filtrados:
            tid = trozo["id"]
            rrf_bm25 = 1.0 / (rrf_constante + rank_bm25[tid])
            rrf_coseno = 1.0 / (rrf_constante + rank_coseno[tid])
            rrf_scores[tid] = rrf_bm25 + rrf_coseno
        
        # Ordenar por RRF score descendente
        trozos_ordenados = sorted(
            trozos_filtrados,
            key=lambda t: rrf_scores[t["id"]],
            reverse=True
        )
        
        # Tomar los primeros k
        resultados = trozos_ordenados[:k]
        
        # Crear copias con puntuación
        resultado_final = []
        for trozo in resultados:
            copia = dict(trozo)
            copia["puntuacion"] = rrf_scores[trozo["id"]]
            resultado_final.append(copia)
        
        return resultado_final

    return buscar
```