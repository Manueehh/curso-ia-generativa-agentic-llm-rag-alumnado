"""Sesión 4 - Ejercicio 3: zero-shot, few-shot y cadena de pensamiento. SOLUCIÓN.

    python sesion_04_alucinaciones_prompting/ejercicios/s04_ej3_tecnicas.py
"""

from __future__ import annotations

import re
import sys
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
    # >>> SOLUCION
    bajo = texto.lower()
    apariciones = [(bajo.find(c), c) for c in CATEGORIAS if c in bajo]
    return min(apariciones)[1] if apariciones else None
    # <<< SOLUCION


def zero_shot(incidencia: str) -> str | None:
    """Clasifica la incidencia sin ejemplos, con temperatura 0. Devuelve la categoría normalizada."""
    # >>> SOLUCION
    prompt = f"Clasifica la incidencia en una de estas categorías: {', '.join(CATEGORIAS)}. Responde solo con la categoría.\n\nIncidencia: {incidencia}"
    return normalizar_categoria(llm.chat(prompt, temperatura=0))
    # <<< SOLUCION


def mensajes_few_shot(incidencia: str) -> list[dict]:
    """Mensajes: uno de sistema con la instrucción y las categorías, un par user/assistant por
    cada ejemplo de ``EJEMPLOS`` y, al final, la incidencia como mensaje user."""
    # >>> SOLUCION
    mensajes = [{"role": "system", "content": f"Clasifica incidencias en: {', '.join(CATEGORIAS)}. Responde solo con la categoría."}]
    for texto, categoria in EJEMPLOS:
        mensajes += [{"role": "user", "content": texto}, {"role": "assistant", "content": categoria}]
    mensajes.append({"role": "user", "content": incidencia})
    return mensajes
    # <<< SOLUCION


def few_shot(incidencia: str) -> str | None:
    """Clasifica con los mensajes few-shot y temperatura 0."""
    # >>> SOLUCION
    return normalizar_categoria(llm.chat(mensajes_few_shot(incidencia), temperatura=0))
    # <<< SOLUCION


def extraer_respuesta_final(texto: str) -> str:
    """Devuelve lo que va detrás de la ÚLTIMA aparición de «Respuesta final:» (sin distinguir
    mayúsculas), sin espacios en los extremos. Si no aparece, devuelve la última línea no vacía."""
    # >>> SOLUCION
    coincidencias = list(re.finditer(r"respuesta final\s*:", texto, flags=re.IGNORECASE))
    if coincidencias:
        return texto[coincidencias[-1].end():].strip()
    lineas = [l.strip() for l in texto.splitlines() if l.strip()]
    return lineas[-1] if lineas else ""
    # <<< SOLUCION


def con_razonamiento(pregunta: str) -> tuple[str, str]:
    """Pide razonar paso a paso y terminar con «Respuesta final: …». Devuelve ``(texto_completo, respuesta_final)``."""
    # >>> SOLUCION
    texto = llm.chat(f"{pregunta}\n\nRazona paso a paso y termina con una línea que empiece por «Respuesta final:».",
                     temperatura=0)
    return texto, extraer_respuesta_final(texto)
    # <<< SOLUCION


if __name__ == "__main__":
    for incidencia in ["La carretilla del pasillo 3 no arranca", "El portal da error 500 al descargar albaranes",
                       "Retraso en Burgos por un pinchazo"]:
        print(f"{incidencia[:45]:46} zero-shot={zero_shot(incidencia)}  few-shot={few_shot(incidencia)}")
    pregunta = ("Un envío en rígido recorre 120 km con 1.500 kg. El precio es 0,95 €/km más 0,02 € por kg por encima "
                "de 1.000 kg y por cada 100 km. ¿Cuál es el precio base antes de recargos?")
    _, respuesta = con_razonamiento(pregunta)
    print("\nCon razonamiento:", respuesta, "(correcto: 126 €)")
