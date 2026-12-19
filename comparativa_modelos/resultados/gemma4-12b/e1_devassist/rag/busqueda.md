```python
import math
import re
from typing import Callable, List, Dict, Optional

def crear_buscador(trozos: List[Dict], embed: Callable[[List[str]], List[List[float]]]) -> Callable:
    if not trozos:
        return lambda pregunta, k=4, documentos=None: []

    # Preprocesamiento de texto: minúsculas y sin tildes
    def normalizar(texto: str) -> str:
        tildes = {
            'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
            'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U',
            'ñ': 'n', 'Ñ': 'N'
        }
        texto = "".join(tildes.get(c, c) for c in texto).lower()
        return re.sub(r'\W+', ' ', texto).strip()

    # Preparación de datos
    textos_para_embed = [t["texto"] for t in trozos]
    vectores_trozos = embed(textos_para_embed)
    
    # Construcción de índice BM25
    todas_las_palabras = []
    doc_frecuencias = []
    for t in trozos:
        norm = normalizar(t["texto"])
        palabras = norm.split()
        todas_las_palabras.extend(palabras)
        doc_frecuencias.append(list(set(palabras)))
    
    vocabulario = sorted(list(set(todas_las_palabras)))
    vocab_map = {palabra: i for i, palabra in enumerate(vocabulario)}
    
    df = [0] * len(vocabulario)
    for doc_frec in doc_frecuencias:
        for palabra in doc_frec:
            if palabra in vocab_map:
                df[vocab_map[palabra]] += 1
    
    avg_dl = len(trozos)
    sum_sq_dl = sum(len(doc_frec) ** 2 for doc_frec in doc_frecuencias)
    
    def calcular_bm25(query_norm: str) -> List[float]:
        query_palabras = query_norm.split()
        puntuaciones = []
        for i, t in enumerate(trozos):
            score = 0.0
            doc_frec_set = doc_frecuencias[i]
            for palabra in query_palabras:
                if palabra in vocab_map:
                    idx = vocab_map[palabra]
                    if palabra in doc_frec_set:
                        # Simplificación de frecuencia de término en documento (f_t) como 1
                        # para cumplir con la estructura de búsqueda básica solicitada
                        df_val = df[idx]
                        score += (1.0 * (df_val * (avg_dl - len(doc_frec_set) + 1)) / 
                                  ((avg_dl - len(doc_frec_set) + 1) * (sum_sq_dl - df_val**2) + df_val**2))
            puntuaciones.append(score)
        return puntuaciones

    # Cálculo de magnitudes para similitud coseno
    magnitudes = []
    for v in vectores_trozos:
        magnitudes.append(math.sqrt(sum(x**2 for x in v)))

    def buscar(pregunta: str, k: int = 4, documentos: Optional[List[str]] = None) -> List[Dict]:
        if not pregunta.strip():
            return []
        
        query_norm = normalizar(pregunta)
        
        # Obtener puntuaciones BM25 y Similitud Coseno
        scores_bm25 = calcular_bm25(query_norm)
        
        # Vector de la pregunta
        vector_pregunta = embed([query_norm])[0]
        mag_pregunta = math.sqrt(sum(x**2 for x in vector_pregunta))
        
        scores_cosine = []
        for i, v in enumerate(vectores_trozos):
            if magnitudes[i] == 0 or mag_pregunta == 0:
                scores_cosine.append(0.0)
            else:
                dot_product = sum(p * v_i for p, v_i in zip(vector_pregunta, v))
                scores_cosine.append(dot_product / (mag_pregunta * magnitudes[i]))

        # Reciprocal Rank Fusion (RRF)
        # Primero ordenamos por BM25 y por Coseno para obtener ranks
        indices_bm25 = sorted(range(len(trozos)), key=lambda i: scores_bm25[i], reverse=True)
        indices_cosine = sorted(range(len(trozos)), key=lambda i: scores_cosine[i], reverse=True)
        
        rrf_scores = {}
        constant = 60
        
        for rank, idx in enumerate(indices_bm25):
            rrf_scores[idx] = rrf_scores.get(idx, 0) + 1 / (constant + rank + 1)
        for rank, idx in enumerate(indices_cosine):
            rrf_scores[idx] = rrf_scores.get(idx, 0) + 1 / (constant + rank + 1)

        # Filtrado y selección
        resultados = []
        for i, t in enumerate(trozos):
            if documentos is not None and t["documento"] not in documentos:
                continue
            
            puntuacion_final = rrf_scores.get(i, 0)
            resultados.append((i, puntuacion_final))
        
        # Ordenar por puntuación RRF descendente
        resultados.sort(key=lambda x: x[1], reverse=True)
        
        # Construir respuesta final
        final_output = []
        for i, _ in resultados[:k]:
            nuevo_trozo = trozos[i].copy()
            nuevo_trozo["puntuacion"] = rrf_scores.get(i, 0)
            final_output.append(nuevo_trozo)
            
        return final_output

    return buscar
```