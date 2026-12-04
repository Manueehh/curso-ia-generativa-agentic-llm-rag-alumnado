"""Sesión 3 - Ejercicio 1: tokens y coste."""

from __future__ import annotations

import codecs

import tiktoken

CODIFICACION = "o200k_base"


def _codificador(nombre: str = CODIFICACION):
    return tiktoken.get_encoding(nombre)


def contar_tokens(texto: str, codificacion: str = CODIFICACION) -> int:
    """Número de tokens del texto con la codificación indicada."""
    return len(_codificador(codificacion).encode(texto))


def trozos(texto: str, codificacion: str = CODIFICACION) -> list[str]:
    """Lista de tokens como texto (cada id decodificado por separado)."""
    codificador = _codificador(codificacion)
    tokens = codificador.encode(texto)
    decodificador = codecs.getincrementaldecoder("utf-8")()
    return [
        decodificador.decode(
            codificador.decode_single_token_bytes(token),
            final=indice == len(tokens) - 1,
        )
        for indice, token in enumerate(tokens)
    ]


def tokens_por_palabra(texto: str) -> float:
    """Tokens divididos entre palabras (separadas por espacios), con 2 decimales. 0.0 si no hay palabras."""
    palabras = texto.split()
    return round(contar_tokens(texto) / len(palabras), 2) if palabras else 0.0


def estimar_coste(tokens_entrada: int, tokens_salida: int, precio_entrada: float, precio_salida: float) -> float:
    """Coste en euros con precios por millón de tokens, redondeado a 4 decimales."""
    coste = (tokens_entrada * precio_entrada + tokens_salida * precio_salida) / 1_000_000
    return round(coste, 4)


def coste_mensual(peticiones_dia: int, tokens_entrada: int, tokens_salida: int,
                  precio_entrada: float, precio_salida: float, dias: int = 22) -> float:
    """Coste de un mes de uso (por defecto 22 días laborables), redondeado a 2 decimales.

    Redondea solo el resultado final: usar el coste por petición ya redondeado a 4 decimales acumula error."""
    coste_por_peticion = (tokens_entrada * precio_entrada + tokens_salida * precio_salida) / 1_000_000
    return round(peticiones_dia * dias * coste_por_peticion, 2)


def comparar_textos(textos: dict[str, str]) -> list[dict]:
    """Para cada texto devuelve ``{"nombre", "palabras", "tokens", "tokens_por_palabra"}``, en el mismo orden."""
    filas = []
    for nombre, texto in textos.items():
        palabras = len(texto.split())
        tokens = contar_tokens(texto)
        filas.append({
            "nombre": nombre,
            "palabras": palabras,
            "tokens": tokens,
            "tokens_por_palabra": round(tokens / palabras, 2) if palabras else 0.0,
        })
    return filas


if __name__ == "__main__":
    filas = comparar_textos({
        "español": "La logística inversa recupera los palés vacíos de las tiendas.",
        "inglés": "Reverse logistics recovers empty pallets from the stores.",
    })
    for fila in filas:
        print(fila)
    # Asistente con 2.000 tokens de entrada y 400 de salida, 300 peticiones al día,
    # a 0,40 € y 1,60 € por millón (precios orientativos de un modelo comercial pequeño):
    print("Coste mensual estimado:", coste_mensual(300, 2000, 400, 0.40, 1.60), "€")
