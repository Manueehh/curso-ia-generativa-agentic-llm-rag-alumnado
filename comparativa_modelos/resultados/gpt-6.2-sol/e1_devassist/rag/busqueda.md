```python
from collections import Counter
from collections.abc import Callable
from math import fsum, hypot, log1p
import re
import unicodedata


def _tokens(texto: str) -> list[str]:
    normalizado = unicodedata.normalize("NFD", texto.lower())
    sin_tildes = "".join(
        caracter
        for caracter in normalizado
        if unicodedata.category(caracter) != "Mn"
    )
    return re.findall(r"[^\W_]+", sin_tildes)


def _vector_unitario(vector: list[float]) -> tuple[float, ...]:
    norma = hypot(*vector)
    return tuple(valor / norma for valor in vector) if norma else tuple(vector)


def crear_buscador(trozos: list[dict], embed) -> Callable:
    indice = [trozo.copy() for trozo in trozos]
    total = len(indice)
    k1, b = 1.5, 0.75
    constante_rrf = 60

    frecuencias = [Counter(_tokens(trozo["texto"])) for trozo in indice]
    longitudes = [sum(conteo.values()) for conteo in frecuencias]
    longitud_media = (sum(longitudes) / total if total else 0.0) or 1.0

    frecuencia_documental = Counter()
    for conteo in frecuencias:
        frecuencia_documental.update(conteo.keys())

    idf = {
        termino: log1p((total - frecuencia + 0.5) / (frecuencia + 0.5))
        for termino, frecuencia in frecuencia_documental.items()
    }
    normalizaciones = [
        k1 * (1 - b + b * longitud / longitud_media)
        for longitud in longitudes
    ]
    vectores = (
        [_vector_unitario(vector) for vector in embed(
            [trozo["texto"] for trozo in indice]
        )]
        if indice else []
    )

    def buscar(
        pregunta: str, k: int = 4, documentos: list[str] | None = None
    ) -> list[dict]:
        if not pregunta.strip() or not indice or k <= 0:
            return []

        permitidos = set(documentos) if documentos is not None else None
        candidatos = [
            i for i, trozo in enumerate(indice)
            if permitidos is None or trozo["documento"] in permitidos
        ]
        if not candidatos:
            return []

        terminos = [
            termino for termino in dict.fromkeys(_tokens(pregunta))
            if termino in idf
        ]
        vector_pregunta = _vector_unitario(embed([pregunta])[0])

        def bm25(i: int) -> float:
            puntuacion = 0.0
            for termino in terminos:
                frecuencia = frecuencias[i][termino]
                if frecuencia:
                    puntuacion += (
                        idf[termino] * frecuencia * (k1 + 1)
                        / (frecuencia + normalizaciones[i])
                    )
            return puntuacion

        def coseno(i: int) -> float:
            return fsum(
                a * b for a, b in zip(vector_pregunta, vectores[i], strict=True)
            )

        puntuaciones = dict.fromkeys(candidatos, 0.0)
        for calcular in (bm25, coseno):
            puntuaciones_orden = {i: calcular(i) for i in candidatos}
            orden = sorted(candidatos, key=puntuaciones_orden.__getitem__, reverse=True)
            anterior = None
            for posicion, i in enumerate(orden, start=1):
                valor = puntuaciones_orden[i]
                if valor != anterior:
                    rango = posicion
                    anterior = valor
                puntuaciones[i] += 1 / (constante_rrf + rango)

        orden_final = sorted(candidatos, key=puntuaciones.__getitem__, reverse=True)
        return [
            {**indice[i], "puntuacion": puntuaciones[i]}
            for i in orden_final[:k]
        ]

    return buscar
```