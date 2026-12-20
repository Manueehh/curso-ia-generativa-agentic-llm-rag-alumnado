```python
import math
import re
from typing import Callable, List, Dict, Optional

def crear_buscador(trozos: List[Dict], embed: Callable[[List[str]], List[List[float]]]) -> Callable:
    if not trozos:
        return lambda pregunta, k=4, documentos=None: []

    # Preprocesamiento de texto: minúsculas y sin tildes
    def normalizar(texto: str) -> str:
        tildes = {'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u', 'ñ': 'n'}
        texto = texto.lower()
        for tilde, simple in tildes.items():
            texto = texto.replace(tilde, simple)
        return re.sub(r'\W+', ' ', texto).strip()

    # Preparación de datos
    textos_para_embed = [t["texto"] for t in trozos]
    vectores_trozos = embed(textos_para_embed)
    
    # Construcción de índice BM25 (simplificado para biblioteca estándar)
    todas_las_palabras = []
    doc_frecuencias = []
    for t in trozos:
        tokens = normalizar(t["texto"]).split()
        todas_las_palabras.extend(tokens)
        doc_frecuencias.append(list(set(tokens)))
    
    vocabulario = sorted(list(set(todas_las_palabras)))
    df = {word: 0 for word in vocabulario}
    for f in doc_frecuencias:
        for word in f:
            df[word] += 1
    
    avg_dl = len(trozos)
    doc_lengths = [len(f) for f in doc_frecuencias]
    
    # Cálculo de vectores para similitud coseno
    def calcular_similitud_coseno(v1, v2):
        dot_product = sum(x * y for x, y in zip(v1, v2))
        mag1 = math.sqrt(sum(x**2 for x in v1))
        mag2 = math.sqrt(sum(y**2 for y in v2))
        return dot_product / (mag1 * mag2) if mag1 * mag2 != 0 else 0.0

    def buscar(pregunta: str, k: int = 4, documentos: Optional[List[str]] = None) -> List[Dict]:
        if not pregunta.strip():
            return []
        
        q_tokens = normalizar(pregunta).split()
        q_vector = embed([pregunta])[0]
        
        scores_bm25 = []
        scores_cosine = []
        
        for i, t in enumerate(trozos):
            # BM25
            score_bm25 = 0
            tokens_doc = doc_frecuencias[i]
            for token in q_tokens:
                if token in vocabulario:
                    tf = tokens_doc.count(token)
                    idf = math.log((len(trozos) - df[token] + 0.5) / (df[token] + 0.5))
                    score_bm25 += tf * idf
            
            # Cosine
            score_cosine = calcular_similitud_coseno(q_vector, vectores_trozos[i])
            
            scores_bm25.append(score_bm25)
            scores_cosine.append(score_cosine)

        # Reciprocal Rank Fusion (RRF)
        rrf_scores = []
        for i in range(len(trozos)):
            # Ranking BM25
            rank_bm25 = 1
            for j in range(len(trozos)):
                if scores_bm25[j] > scores_bm25[i]: rank_bm25 += 1
            
            # Ranking Cosine
            rank_cosine = 1
            for j in range(len(trozos)):
                if scores_cosine[j] > scores_cosine[i]: rank_cosine += 1
            
            rrf_score = (1 / (60 * rank_bm25)) + (1 / (60 * rank_cosine))
            rrf_scores.append(rrf_score)

        # Combinar y filtrar
        resultados = []
        for i, t in enumerate(trozos):
            if documentos is not None and t["documento"] not in documentos:
                continue
            resultados.append((rrf_scores[i], t))
        
        # Ordenar por puntuación descendente
        resultados.sort(key=lambda x: x[0], reverse=True)
        
        final = []
        for score, t in resultados[:k]:
            new_t = t.copy()
            new_t["puntuacion"] = score
            final.append(new_t)
            
        return final

    return buscar
```