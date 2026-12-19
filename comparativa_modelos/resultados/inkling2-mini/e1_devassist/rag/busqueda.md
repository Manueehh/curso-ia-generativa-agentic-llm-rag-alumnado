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

def crear_buscador(trozos: list[dict], embed) -> Callable:
    # Pre-cálculo de vectores y estadísticas BM25
    textos = [t["texto"] for t in trozos]
    vectores = embed(textos) if textos else []
    # Normalizar vectores para coseno
    normas = []
    for v in vectores:
        n = math.sqrt(sum(x * x for x in v))
        normas.append(n if n > 0 else 1.0)
    vectores_norm = [[x / n for x in v] for v, n in zip(vectores, normas)]

    # Estadísticas BM25
    token_trozos = [_tokens(t["texto"]) for t in trozos]
    N = len(trozos)
    doc_freq = Counter()
    for toks in token_trozos:
        for tok in set(toks):
            doc_freq[tok] += 1
    avgdl = sum(len(toks) for toks in token_trozos) / N if N else 0.0

    def bm25(tokens_pregunta: list[str]) -> list[float]:
        scores = []
        k1, b = 1.5, 0.75
        for i, toks in enumerate(token_trozos):
            dl = len(toks)
            score = 0.0
            for tok in tokens_pregunta:
                if tok not in doc_freq:
                    continue
                df = doc_freq[tok]
                idf = math.log(1 + (N - df + 0.5) / (df + 0.5))
                tf = toks.count(tok)
                score += idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * dl / avgdl if avgdl > 0 else 1.0))
            scores.append(score)
        return scores

    def buscar(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]:
        if not trozos or not pregunta or not pregunta.strip():
            return []
        tokens_pregunta = _tokens(pregunta)
        if not tokens_pregunta:
            return []

        # Filtro por documentos
        indices = list(range(len(trozos)))
        if documentos is not None:
            docs_set = set(documentos)
            indices = [i for i in indices if trozos[i]["documento"] in docs_set]
        if not indices:
            return []

        # BM25
        bm25_scores = bm25(tokens_pregunta)

        # Coseno
        vec_pregunta = embed([pregunta])[0]
        n_p = math.sqrt(sum(x * x for x in vec_pregunta))
        vec_pregunta_norm = [x / n_p for x in vec_pregunta] if n_p > 0 else vec_pregunta
        cos_scores = []
        for i in indices:
            v = vectores_norm[i]
            cos = sum(a * b for a, b in zip(vec_pregunta_norm, v))
            cos_scores.append(cos)

        # RRF
        rrf = {}
        # Ranking BM25
        bm25_ranked = sorted(indices, key=lambda i: bm25_scores[i], reverse=True)
        for rank, i in enumerate(bm25_ranked):
            rrf[i] = rrf.get(i, 0.0) + 1.0 / (60 + rank + 1)
        # Ranking coseno
        cos_ranked = sorted(indices, key=lambda i: cos_scores[indices.index(i)], reverse=True)
        for rank, i in enumerate(cos_ranked):
            rrf[i] = rrf.get(i, 0.0) + 1.0 / (60 + rank + 1)

        # Ordenar por RRF
        resultados = sorted(rrf.items(), key=lambda kv: kv[1], reverse=True)[:k]

        salida = []
        for i, score in resultados:
            trozo = trozos[i]
            nuevo = {k_: trozo[k_] for k_ in trozo}
            nuevo["puntuacion"] = score
            salida.append(nuevo)
        return salida

    return buscar
```