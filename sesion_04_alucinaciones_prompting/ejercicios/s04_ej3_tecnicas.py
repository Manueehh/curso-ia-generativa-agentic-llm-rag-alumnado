"""Sesión 4 - Ejercicio 3: zero-shot, few-shot y cadena de pensamiento.

    python sesion_04_alucinaciones_prompting/ejercicios/s04_ej3_tecnicas.py
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import llm  # noqa: E402

CATEGORIAS = ["transporte", "almacén", "sistemas"]
EJEMPLOS = [
    ("El camión 4312 lleva dos horas parado en la AP-9", "transporte"),
    ("Faltan 12 palés en la ubicación B-14", "almacén"),
    ("Faro no carga la lista de envíos", "sistemas"),
]


def normalizar_categoria(texto: str) -> str | None:
    """Categoría de ``CATEGORIAS`` que aparece antes en el texto (la de menor posición, sin
    distinguir mayúsculas), o None si no aparece ninguna. No es la primera de la lista: en
    «transporte o sistemas» devuelve "transporte"."""
    def normal(valor: str) -> str:
        sin_tildes = unicodedata.normalize("NFD", valor.lower())
        return "".join(caracter for caracter in sin_tildes if unicodedata.category(caracter) != "Mn")

    texto_normalizado = normal(texto)
    posiciones = [(texto_normalizado.find(normal(categoria)), categoria) for categoria in CATEGORIAS
                  if texto_normalizado.find(normal(categoria)) >= 0]
    return min(posiciones, key=lambda elemento: elemento[0])[1] if posiciones else None


def zero_shot(incidencia: str) -> str | None:
    """Clasifica la incidencia sin ejemplos, con temperatura 0. Devuelve la categoría normalizada."""
    sistema = ("Clasifica la incidencia en exactamente una de estas categorías: "
               "transporte, almacén o sistemas. Responde solo con la categoría.")
    respuesta = llm.chat(incidencia, sistema=sistema, temperatura=0)
    return normalizar_categoria(respuesta)


def mensajes_few_shot(incidencia: str) -> list[dict]:
    """Mensajes: uno de sistema con la instrucción y las categorías, un par user/assistant por
    cada ejemplo de ``EJEMPLOS`` y, al final, la incidencia como mensaje user."""
    sistema = ("Clasifica la incidencia en exactamente una de estas categorías: "
               "transporte, almacén o sistemas. Responde solo con la categoría.")
    mensajes = [{"role": "system", "content": sistema}]
    for ejemplo, categoria in EJEMPLOS:
        mensajes.extend([
            {"role": "user", "content": ejemplo},
            {"role": "assistant", "content": categoria},
        ])
    mensajes.append({"role": "user", "content": incidencia})
    return mensajes


def few_shot(incidencia: str) -> str | None:
    """Clasifica con los mensajes few-shot y temperatura 0."""
    respuesta = llm.chat(mensajes_few_shot(incidencia), temperatura=0)
    return normalizar_categoria(respuesta)


def extraer_respuesta_final(texto: str) -> str:
    """Devuelve lo que va detrás de la ÚLTIMA aparición de «Respuesta final:» (sin distinguir
    mayúsculas), sin espacios en los extremos. Si no aparece, devuelve la última línea no vacía."""
    coincidencias = list(re.finditer(r"respuesta\s+final\s*:", texto, flags=re.IGNORECASE))
    if coincidencias:
        return texto[coincidencias[-1].end():].strip()
    return next((linea.strip() for linea in reversed(texto.splitlines()) if linea.strip()), "")


def con_razonamiento(pregunta: str) -> tuple[str, str]:
    """Pide razonar paso a paso y terminar con «Respuesta final: …». Devuelve ``(texto_completo, respuesta_final)``."""
    sistema = "Razona paso a paso y termina la respuesta con «Respuesta final: …»."
    texto = llm.chat(pregunta, sistema=sistema, temperatura=0)
    return texto, extraer_respuesta_final(texto)


if __name__ == "__main__":
    for incidencia in ["La carretilla del pasillo 3 no arranca", "El portal da error 500 al descargar albaranes",
                       "Retraso en Burgos por un pinchazo"]:
        print(f"{incidencia[:45]:46} zero-shot={zero_shot(incidencia)}  few-shot={few_shot(incidencia)}")
    pregunta = ("Un envío en rígido recorre 120 km con 1.500 kg. El precio es 0,95 €/km más 0,02 € por kg por encima "
                "de 1.000 kg y por cada 100 km. ¿Cuál es el precio base antes de recargos?")
    _, respuesta = con_razonamiento(pregunta)
    print("\nCon razonamiento:", respuesta, "(correcto: 126 €)")
