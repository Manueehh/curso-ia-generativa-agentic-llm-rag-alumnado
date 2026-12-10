"""Sesión 5 - Ejercicio 1: cargar y trocear documentos.

    python sesion_05_rag_arquitectura/ejercicios/s05_ej1_documentos.py
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from pathlib import Path

CARPETA = Path(__file__).resolve().parents[2] / "datos" / "atlantica" / "documentos"


@dataclass
class Documento:
    nombre: str
    titulo: str
    texto: str
    metadatos: dict[str, str] = field(default_factory=dict)


@dataclass
class Trozo:
    id: str
    documento: str
    seccion: str
    texto: str


def leer_front_matter(texto: str) -> tuple[dict[str, str], str]:
    """Separa la cabecera de metadatos del cuerpo.

    La cabecera empieza con una línea ``---`` al principio del texto y termina en la siguiente
    línea ``---``. Cada línea intermedia es ``clave: valor`` (el valor puede contener «:»).
    Devuelve ``(metadatos, cuerpo)``, con el cuerpo sin saltos de línea iniciales.
    Si no hay cabecera, devuelve ``({}, texto)``.
    """
    lineas = texto.splitlines(keepends=True)
    if not lineas or lineas[0].strip() != "---":
        return {}, texto

    for indice in range(1, len(lineas)):
        if lineas[indice].strip() == "---":
            metadatos: dict[str, str] = {}
            for linea in lineas[1:indice]:
                if ":" not in linea:
                    continue
                clave, valor = linea.split(":", 1)
                clave = clave.strip()
                if clave:
                    metadatos[clave] = valor.strip()
            cuerpo = "".join(lineas[indice + 1:])
            return metadatos, cuerpo.lstrip("\r\n")

    return {}, texto


def cargar_documentos(carpeta: Path = CARPETA) -> list[Documento]:
    """Carga los ``.md`` de la carpeta en orden alfabético. El título es el campo ``titulo`` de la
    cabecera; si no existe, el nombre del fichero sin extensión."""
    documentos: list[Documento] = []
    for ruta in sorted(carpeta.glob("*.md"), key=lambda item: item.name):
        metadatos, cuerpo = leer_front_matter(ruta.read_text(encoding="utf-8"))
        titulo = metadatos.get("titulo", ruta.stem)
        documentos.append(Documento(ruta.name, titulo, cuerpo, metadatos))
    return documentos


def trocear_por_caracteres(texto: str, tamano: int, solape: int) -> list[str]:
    """Trozos de ``tamano`` caracteres; cada uno empieza ``tamano - solape`` caracteres después del anterior.
    El último trozo puede ser más corto. Se descartan trozos vacíos o solo con espacios.
    Lanza ``ValueError`` si ``tamano <= 0``, ``solape < 0`` o ``solape >= tamano``.
    """
    if tamano <= 0:
        raise ValueError("tamano debe ser mayor que 0")
    if solape < 0 or solape >= tamano:
        raise ValueError("solape debe estar entre 0 y tamano - 1")

    paso = tamano - solape
    trozos: list[str] = []
    inicio = 0
    while inicio < len(texto):
        trozo = texto[inicio:inicio + tamano].strip()
        if trozo:
            trozos.append(trozo)
        if inicio + tamano >= len(texto):
            break
        inicio += paso
    return [trozo for trozo in trozos if trozo]


def trocear_por_secciones(documento: Documento) -> list[Trozo]:
    """Un trozo por cada sección que empieza con ``## ``.

    - El texto anterior a la primera sección (sin contar la línea del título ``# ``) forma la sección «Introducción», si no está vacío.
    - Cada trozo tiene ``id`` = ``<nombre sin extensión>#<n>`` (n empieza en 0), ``documento`` = nombre del fichero,
      ``seccion`` = título de la sección sin ``## `` y ``texto`` = ``"<titulo del documento> — <seccion>\\n\\n<contenido>"``.
    - El contenido no incluye la línea del título de la sección y no tiene espacios en los extremos.
    - Se omiten las secciones sin contenido.
    """
    lineas = documento.texto.splitlines()
    linea_inicio_cuerpo = 0
    for indice, linea in enumerate(lineas):
        if linea.startswith("# ") and not linea.startswith("## "):
            linea_inicio_cuerpo = indice + 1
            break

    cuerpo = "\n".join(lineas[linea_inicio_cuerpo:])
    secciones: list[tuple[str, str]] = []

    pos = 0
    contenido_intro = cuerpo
    primera_seccion = next(
        (indice for indice, linea in enumerate(cuerpo.splitlines()) if linea.startswith("## ")),
        None,
    )
    if primera_seccion is not None:
        contenido_intro = "\n".join(cuerpo.splitlines()[:primera_seccion])
        pos = primera_seccion

    contenido_intro = contenido_intro.strip()
    if contenido_intro:
        secciones.append(("Introducción", contenido_intro))

    lineas_cuerpo = cuerpo.splitlines()
    indice = pos
    while indice < len(lineas_cuerpo):
        linea = lineas_cuerpo[indice]
        if not linea.startswith("## "):
            indice += 1
            continue
        titulo_seccion = linea[3:].strip()
        inicio = indice + 1
        indice += 1
        while indice < len(lineas_cuerpo) and not lineas_cuerpo[indice].startswith("## "):
            indice += 1
        contenido = "\n".join(lineas_cuerpo[inicio:indice]).strip()
        if contenido:
            secciones.append((titulo_seccion, contenido))

    nombre_base = Path(documento.nombre).stem
    return [
        Trozo(
            id=f"{nombre_base}#{n}",
            documento=documento.nombre,
            seccion=titulo,
            texto=f"{documento.titulo} — {titulo}\n\n{contenido}",
        )
        for n, (titulo, contenido) in enumerate(secciones)
    ]


def estadisticas(textos: list[str]) -> dict[str, float]:
    """``{"n", "media", "minimo", "maximo"}`` de las longitudes en caracteres (media con 1 decimal)."""
    if not textos:
        return {"n": 0, "media": 0.0, "minimo": 0, "maximo": 0}
    longitudes = [len(texto) for texto in textos]
    return {
        "n": len(longitudes),
        "media": round(statistics.mean(longitudes), 1),
        "minimo": min(longitudes),
        "maximo": max(longitudes),
    }


if __name__ == "__main__":
    documentos = cargar_documentos()
    por_secciones = [t.texto for d in documentos for t in trocear_por_secciones(d)]
    por_caracteres = [t for d in documentos for t in trocear_por_caracteres(d.texto, 800, 100)]
    print(f"{len(documentos)} documentos")
    print("Por secciones:   ", estadisticas(por_secciones))
    print("Por caracteres:  ", estadisticas(por_caracteres))
    print("\nEjemplo de trozo por secciones:\n", por_secciones[5][:400])
    print("\nEjemplo de trozo por caracteres:\n", por_caracteres[5][:400])
