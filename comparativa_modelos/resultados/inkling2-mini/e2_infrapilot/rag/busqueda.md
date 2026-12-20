```python
import math
import re
import unicodedata
from collections import Counter
from typing import Callable

def _normalizar(texto: str) -> str:
    texto = texto.lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto

def _tokens(texto: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", _normalizar(texto))

def _bm25_scores(tokens_pregunta, trozos_tokens, k1=1.5, b=0.75):
    n = len(trozos_tokens)
    if n == 0:
        return []
    doc_freq = Counter()
    for tokens in trozos_tokens:
        for t in set(tokens):
            doc_freq[t] += 1
    avgdl = sum(len(t) for t in trozos_tokens) / n
    scores = []
    for tokens in trozos_tokens:
        tf = Counter(tokens)
        dl = len(tokens)
        score = 0.0
        for t in set(tokens):
            if t not in doc_freq:
                continue
            df = doc_freq[t]
            idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
            f = tf[t]
            denom = f + k1 * (1 - b + b * dl / avgdl if avgdl > 0 else 1)
            score += idf * (f * (k1 + 1)) / denom
        scores.append(score)
    return scores

def _coseno(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)

def crear_buscador(trozos: list[dict], embed) -> Callable:
    trozos_copia = [dict(t) for t in trozos]
    tokens_trozos = [_tokens(t["texto"]) for t in trozos_copia]
    vectores = embed([t["texto"] for t in trozos_copia]) if trozos_copia else []
    if len(vectores) != len(trozos_copia):
        raise ValueError("embed debe devolver un vector por trozo")

    def buscar(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]:
        if not pregunta or not trozos_copia:
            return []
        if k <= 0:
            return []
        tokens_pregunta = _tokens(pregunta)
        if documentos is not None:
            doc_set = set(documentos)
            indices = [i for i, t in enumerate(trozos_copia) if t["documento"] in doc_set]
        else:
            indices = list(range(len(trozos_copia)))
        if not indices:
            return []
        sub_tokens = [tokens_trozos[i] for i in indices]
        sub_vectores = [vectores[i] for i in indices]
        bm25 = _bm25_scores(tokens_pregunta, sub_tokens)
        vec_pregunta = embed([pregunta])[0]
        cos = [_coseno(vec_pregunta, v) for v in sub_vectores]
        # RRF
        rrf = [0.0] * len(indices)
        # ranks
        bm25_order = sorted(range(len(indices)), key=lambda i: bm25[i], reverse=True)
        cos_order = sorted(range(len(indices)), key=lambda i: cos[i], reverse=True)
        for rank, i in enumerate(bm25_order):
            rrf[i] += 1.0 / (60 + rank + 1)
        for rank, i in enumerate(cos_order):
            rrf[i] += 1.0 / (60 + rank + 1)
        orden = sorted(range(len(indices)), key=lambda i: rrf[i], reverse=True)
        resultados = []
        for i in orden[:k]:
            t = dict(trozos_copia[indices[i]])
            t["puntuacion"] = rrf[i]
            resultados.append(t)
        return resultados

    return buscar
```