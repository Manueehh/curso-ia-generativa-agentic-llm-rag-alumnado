```python
import math
import unicodedata
from collections import Counter
from collections.abc import Callable


def _tokenizar(texto: str) -> list[str]:
    normalizado = unicodedata.normalize("NFD", texto.lower())
    return "".join(
        caracter if caracter.isalnum() else " "
        for caracter in normalizado
        if not unicodedata.category(caracter).startswith("M")
    ).split()


def crear_buscador(trozos: list[dict], embed) -> Callable:
    indice = [trozo.copy() for trozo in trozos]
    total = len(indice)
    frecuencias = [Counter(_tokenizar(trozo["texto"])) for trozo in indice]
    longitudes = [sum(conteo.values()) for conteo in frecuencias]
    longitud_media = sum(longitudes) / total if total else 0.0

    frecuencia_documental = Counter()
    for conteo in frecuencias:
        frecuencia_documental.update(conteo.keys())

    idf = {
        termino: math.log1p((total - frecuencia + 0.5) / (frecuencia + 0.5))
        for termino, frecuencia in frecuencia_documental.items()
    }

    vectores = embed([trozo["texto"] for trozo in indice]) if total else []
    normas = [math.hypot(*vector) for vector in vectores]
    k1, b = 1.5, 0.75
    normalizaciones = [
        k1 * (1 - b + b * longitud / longitud_media) if longitud_media else k1
        for longitud in longitudes
    ]

    def buscar(
        pregunta: str, k: int = 4, documentos: list[str] | None = None
    ) -> list[dict]:
        if not pregunta.strip() or not total or k <= 0:
            return []

        permitidos = set(documentos) if documentos is not None else None
        candidatos = [
            i
            for i, trozo in enumerate(indice)
            if permitidos is None or trozo["documento"] in permitidos
        ]
        if not candidatos:
            return []

        terminos = dict.fromkeys(_tokenizar(pregunta))
        vector_pregunta, = embed([pregunta])
        norma_pregunta = math.hypot(*vector_pregunta)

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
            if not norma_pregunta or not normas[i]:
                return 0.0
            return math.fsum(
                (a / norma_pregunta) * (b / normas[i])
                for a, b in zip(vector_pregunta, vectores[i], strict=True)
            )

        fusion = dict.fromkeys(candidatos, 0.0)
        for puntuar in (bm25, coseno):
            puntuaciones = {i: puntuar(i) for i in candidatos}
            clasificacion = sorted(
                candidatos, key=puntuaciones.__getitem__, reverse=True
            )
            # Las puntuaciones iguales reciben el mismo rango.
            anterior = None
            rango = 0
            for posicion, i in enumerate(clasificacion, start=1):
                puntuacion = puntuaciones[i]
                if puntuacion != anterior:
                    rango = posicion
                    anterior = puntuacion
                fusion[i] += 1.0 / (60 + rango)

        mejores = sorted(candidatos, key=fusion.__getitem__, reverse=True)[:k]
        return [{**indice[i], "puntuacion": fusion[i]} for i in mejores]

    return buscar
```