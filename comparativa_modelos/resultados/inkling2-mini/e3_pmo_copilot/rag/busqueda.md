```python
import math
import re
import unicodedata
from collections import Counter
from typing import Callable, Iterable

def _normalizar(texto: str) -> str:
    texto = texto.lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto

def _tokens(texto: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", _normalizar(texto))

def _bm25_scores(tokens_pregunta: list[str], trozos: list[dict], k1: float = 1.5, b: float = 0.75) -> list[float]:
    if not trozos:
        return []
    token_trozos = [_tokens(t["texto"]) for t in trozos]
    n = len(trozos)
    doc_freq = Counter()
    for toks in token_trozos:
        for t in set(toks):
            doc_freq[t] += 1
    avgdl = sum(len(toks) for toks in token_trozos) / n if n else 0.0
    scores = []
    for toks in token_trozos:
        dl = len(toks)
        score = 0.0
        tf = Counter(toks)
        for t in set(tokens_pregunta):
            if t not in tf:
                continue
            df = doc_freq.get(t, 0)
            idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
            f = tf[t]
            denom = f + k1 * (1 - b + b * dl / avgdl) if avgdl > 0 else f + k1
            score += idf * (f * (k1 + 1)) / denom
        scores.append(score)
    return scores

def _coseno(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)

def crear_buscador(trozos: list[dict], embed) -> Callable:
    trozos_orig = [dict(t) for t in trozos]
    vectores = embed([t["texto"] for t in trozos_orig]) if trozos_orig else []
    token_trozos = [_tokens(t["texto"]) for t in trozos_orig]
    n = len(trozos_orig)
    doc_freq = Counter()
    for toks in token_trozos:
        for t in set(toks):
            doc_freq[t] += 1
    avgdl = sum(len(toks) for toks in token_trozos) / n if n else 0.0

    def buscar(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]:
        if not pregunta or not trozos_orig:
            return []
        tokens_pregunta = _tokens(pregunta)
        if not tokens_pregunta:
            return []
        if documentos is not None:
            indices = [i for i, t in enumerate(trozos_orig) if t["documento"] in documentos]
        else:
            indices = list(range(n))
        if not indices:
            return []
        # BM25
        bm25 = []
        for i in indices:
            toks = token_trozos[i]
            dl = len(toks)
            tf = Counter(toks)
            score = 0.0
            for t in set(tokens_pregunta):
                if t not in tf:
                    continue
                df = doc_freq.get(t, 0)
                idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                f = tf[t]
                denom = f + 1.5 * (1 - 0.75 + 0.75 * dl / avgdl) if avgdl > 0 else f + 1.5
                score += idf * (f * 2.5) / denom
            bm25.append(score)
        # Coseno
        vec_pregunta = embed([pregunta])[0]
        cos = []
        for i in indices:
            cos.append(_coseno(vec_pregunta, vectores[i]))
        # RRF
        rrf = []
        for rank, (i, s) in enumerate(sorted(zip(indices, bm25), key=lambda x: -x[1])):
            pass
        # Calcular ranks
        bm25_sorted = sorted(indices, key=lambda i: -bm25[indices.index(i)])
        cos_sorted = sorted(indices, key=lambda i: -cos[indices.index(i)])
        rrf_scores = {}
        for rank, i in enumerate(bm25_sorted):
            rrf_scores[i] = rrf_scores.get(i, 0.0) + 1.0 / (60 + rank + 1)
        for rank, i in enumerate(cos_sorted):
            rrf_scores[i] = rrf_scores.get(i, 0.0) + 1.0 / (60 + rank + 1)
        resultados = []
        for i in indices:
            resultados.append({
                **trozos_orig[i],
                "puntuacion": rrf_scores.get(i, 0.0)
            })
        resultados.sort(key=lambda x: -x["puntuacion"])
        return resultados[:k]

    return buscar
```