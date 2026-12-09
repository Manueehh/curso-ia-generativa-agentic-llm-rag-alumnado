"""Sesión 3 - Ejercicio 1: tokens y coste."""

from __future__ import annotations

import tiktoken

CODIFICACION = "o200k_base"


def _codificador(nombre: str = CODIFICACION):
    return tiktoken.get_encoding(nombre)


def _coste_sin_redondear(tokens_entrada: int, tokens_salida: int, precio_entrada: float,
                         precio_salida: float) -> float:
    """Coste en euros sin redondear (precios por millón de tokens). Lo comparten las dos funciones de coste."""
    return (tokens_entrada * precio_entrada + tokens_salida * precio_salida) / 1_000_000


def contar_tokens(texto: str, codificacion: str = CODIFICACION) -> int:
    """Número de tokens del texto con la codificación indicada."""
    return len(_codificador(codificacion).encode(texto))


def trozos(texto: str, codificacion: str = CODIFICACION) -> list[str]:
    """Lista de tokens como texto (cada id decodificado por separado)."""
    codificador = _codificador(codificacion)
    return [codificador.decode([token]) for token in codificador.encode(texto)]


def tokens_por_palabra(texto: str) -> float:
    """Tokens divididos entre palabras (separadas por espacios), con 2 decimales. 0.0 si no hay palabras."""
    palabras = texto.split()
    if not palabras:
        return 0.0
    return round(contar_tokens(texto) / len(palabras), 2)


def estimar_coste(tokens_entrada: int, tokens_salida: int, precio_entrada: float, precio_salida: float) -> float:
    """Coste en euros con precios por millón de tokens, redondeado a 4 decimales."""
    return round(_coste_sin_redondear(tokens_entrada, tokens_salida, precio_entrada, precio_salida), 4)


def coste_mensual(peticiones_dia: int, tokens_entrada: int, tokens_salida: int,
                  precio_entrada: float, precio_salida: float, dias: int = 22) -> float:
    """Coste de un mes de uso (por defecto 22 días laborables), redondeado a 2 decimales.

    Redondea solo el resultado final: usar el coste por petición ya redondeado a 4 decimales acumula error."""
    coste_peticion = _coste_sin_redondear(tokens_entrada, tokens_salida, precio_entrada, precio_salida)
    return round(peticiones_dia * dias * coste_peticion, 2)


def comparar_textos(textos: dict[str, str]) -> list[dict]:
    """Para cada texto devuelve ``{"nombre", "palabras", "tokens", "tokens_por_palabra"}``, en el mismo orden."""
    return [{"nombre": nombre, "palabras": len(texto.split()), "tokens": contar_tokens(texto),
             "tokens_por_palabra": tokens_por_palabra(texto)} for nombre, texto in textos.items()]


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
