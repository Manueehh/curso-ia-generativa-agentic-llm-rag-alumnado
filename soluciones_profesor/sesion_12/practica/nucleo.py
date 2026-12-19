"""Núcleo común de la práctica 12: huellas, trazabilidad, validación determinista, juez LLM y muestreo.

Centraliza la lógica transversal de los tres retos (R1 DevAssist, R2 InfraPilot y R3 PMO Copilot)
para garantizar el reparto del apartado 12.4: estructura, cálculos, reglas y fuentes por código;
redacción controlada por el LLM; validación en tres capas sobre exactamente el mismo documento
persistido en ``salidas/``.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
import unicodedata
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from comun import llm

RAIZ = Path(__file__).resolve().parents[3]
BASE_PRACTICA = Path(__file__).resolve().parent

MESES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
    "julio": 7, "agosto": 8, "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12,
}


# ---------------------------------------------------------------- utilidades y huellas
def normalizar_texto(texto: str) -> str:
    """Minúsculas sin tildes para comparaciones tolerantes."""
    descompuesto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")


def huella_texto(texto: str) -> str:
    """Huella SHA-256 corta (12 hex) para identificar versión de prompt o rúbrica."""
    return hashlib.sha256(texto.strip().encode("utf-8")).hexdigest()[:12]


def normalizar_fecha_estricta(texto: str | None, anio_defecto: int = 2026) -> str | None:
    """Convierte a ISO ``AAAA-MM-DD`` validando que la fecha exista en el calendario.

    Corrige la limitación señalada en el análisis de la sesión 12 (fechas imposibles como
    ``31/02/2026`` se rechazan y devuelven ``None`` en lugar de una fecha inválida).
    """
    if not texto:
        return None
    t = normalizar_texto(texto.strip())
    if m := re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", t):
        anio, mes, dia = map(int, m.groups())
    elif m := re.search(r"(\d{1,2})/(\d{1,2})(?:/(\d{4}))?", t):
        dia, mes = int(m.group(1)), int(m.group(2))
        anio = int(m.group(3)) if m.group(3) else anio_defecto
    elif m := re.search(r"(\d{1,2}) de (" + "|".join(MESES) + r")(?: de (\d{4}))?", t):
        dia, mes = int(m.group(1)), MESES[m.group(2)]
        anio = int(m.group(3)) if m.group(3) else anio_defecto
    else:
        return None
    try:
        return date(anio, mes, dia).isoformat()
    except ValueError:
        return None


def verificar_nombre_en_texto(nombre: str, texto: str) -> tuple[bool, str]:
    """Comprueba si un nombre aparece en el texto diferenciando coincidencia exacta, parcial o ausente.

    Si el nombre incluye apellido y en el texto aparece el mismo nombre de pila con OTRO apellido
    distinto (p. ej. «Ana Pérez» en un texto que solo dice «Ana López»), devuelve ``(False, 'ambiguo')``.
    """
    partes = [p for p in normalizar_texto(nombre).split() if len(p) > 2]
    if not partes:
        return False, "vacio"
    norm = normalizar_texto(texto)
    if len(partes) == 1:
        encontrado = bool(re.search(rf"\b{re.escape(partes[0])}\b", norm))
        return encontrado, ("exacto" if encontrado else "ausente")
    if all(re.search(rf"\b{re.escape(p)}\b", norm) for p in partes):
        return True, "completo"
    # Si aparece el nombre de pila, comprobamos que no aparezca seguido de otro apellido distinto
    pila, apellido = partes[0], partes[1]
    if re.search(rf"\b{re.escape(pila)}\b", norm):
        # Buscamos ocurrencias en el texto original donde la palabra siguiente empiece por mayúscula (posible apellido)
        for m in re.finditer(rf"\b{re.escape(pila)}\b\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)", texto, flags=re.IGNORECASE):
            siguiente = m.group(1)
            if siguiente[0].isupper() and normalizar_texto(siguiente) != apellido:
                return False, f"ambiguo (aparece «{m.group(0)}» en lugar de «{nombre}»)"
        return True, "solo_nombre_pila"
    return False, "ausente"


# ---------------------------------------------------------------- trazabilidad
@dataclass
class RegistroFuente:
    """Fuente trazable de un dato incluido en un documento generado."""

    dato: str
    valor: str
    fichero: str
    seccion: str
    herramienta: str


@dataclass
class MetadatosGeneracion:
    """Metadatos de reproducibilidad que acompañan a cada documento en ``salidas/``."""

    documento_id: str
    reto: str
    normativa: str
    modelo_redaccion: str
    huella_prompt: str
    fecha_generacion: str
    fuentes_entrada: list[str] = field(default_factory=list)


def tabla_trazabilidad(registros: list[RegistroFuente], meta: MetadatosGeneracion) -> str:
    """Genera el bloque Markdown estándar de trazabilidad y metadatos."""
    filas = [
        "| Dato | Valor | Fichero / Entrada | Sección / Norma | Herramienta |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in registros:
        valor_limpio = str(r.valor).replace("\n", " ").replace("|", "/")
        filas.append(f"| {r.dato} | {valor_limpio} | `{r.fichero}` | {r.seccion} | `{r.herramienta}` |")
    metadatos_md = "\n".join([
        f"- **Documento:** `{meta.documento_id}` ({meta.reto})",
        f"- **Normativa aplicable:** `{meta.normativa}`",
        f"- **Modelo de redacción:** `{meta.modelo_redaccion}`",
        f"- **Huella del prompt:** `{meta.huella_prompt}`",
        f"- **Fecha de generación:** `{meta.fecha_generacion}`",
        f"- **Fuentes de entrada:** {', '.join(f'`{f}`' for f in meta.fuentes_entrada)}",
    ])
    return metadatos_md + "\n\n" + "\n".join(filas)


def ruta_fs(ruta: Path) -> Path:
    """Añade el prefijo ``\\\\?\\`` en Windows para soportar rutas largas (> 260 caracteres)."""
    if os.name == "nt":
        texto = str(ruta.resolve())
        if not texto.startswith("\\\\?\\"):
            return Path("\\\\?\\" + texto)
    return ruta


def guardar_salida(carpeta_salidas: Path, documento_id: str, markdown: str, meta: MetadatosGeneracion,
                   registros: list[RegistroFuente]) -> Path:
    """Guarda en ``salidas/`` el documento Markdown exacto que luego se validará y su JSON de trazabilidad."""
    ruta_fs(carpeta_salidas).mkdir(parents=True, exist_ok=True)
    ruta_md = carpeta_salidas / f"{documento_id}.md"
    ruta_fs(ruta_md).write_text(markdown, encoding="utf-8", newline="\n")
    ruta_meta = carpeta_salidas / f"{documento_id}.meta.json"
    datos_meta = {
        "metadatos": asdict(meta),
        "trazabilidad": [asdict(r) for r in registros],
    }
    ruta_fs(ruta_meta).write_text(json.dumps(datos_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return ruta_md


# ---------------------------------------------------------------- comprobaciones y juez
def extraer_titulos_h2(markdown: str) -> list[str]:
    """Devuelve los títulos ``## `` del documento en orden, ignorando bloques de código cercados."""
    titulos: list[str] = []
    en_codigo = False
    for linea in markdown.splitlines():
        if linea.strip().startswith("```"):
            en_codigo = not en_codigo
            continue
        if not en_codigo and linea.startswith("## "):
            titulos.append(linea[3:].strip())
    return titulos


def extraer_seccion(markdown: str, titulo_h2: str) -> str:
    """Extrae el contenido entre ``## <titulo_h2>`` y el siguiente ``## `` (respetando bloques de código)."""
    lineas = markdown.splitlines()
    dentro = False
    en_codigo = False
    captura: list[str] = []
    for linea in lineas:
        if linea.strip().startswith("```"):
            en_codigo = not en_codigo
            if dentro:
                captura.append(linea)
            continue
        if not en_codigo and linea.startswith("## "):
            actual = linea[3:].strip()
            if dentro:
                break
            if actual == titulo_h2:
                dentro = True
                continue
        if dentro:
            captura.append(linea)
    return "\n".join(captura).strip()


def comprobar_trazabilidad_basica(markdown: str, registros: list[RegistroFuente], meta: MetadatosGeneracion) -> dict[str, Any]:
    """Verifica que el documento incluye huella, modelo y todas las fuentes declaradas."""
    faltan: list[str] = []
    if meta.modelo_redaccion not in markdown:
        faltan.append("modelo_redaccion")
    if meta.huella_prompt not in markdown:
        faltan.append("huella_prompt")
    sin_fuente = [r.dato for r in registros if not (r.fichero and r.herramienta)]
    if sin_fuente:
        faltan.append(f"datos sin fuente ({len(sin_fuente)})")
    for r in registros:
        if r.fichero not in markdown or r.herramienta not in markdown:
            faltan.append(f"fuente ausente: {r.dato}")
            break
    return {
        "comprobacion": "trazabilidad_fuentes",
        "ok": not faltan,
        "detalle": "Todas las fuentes, modelo y huella presentes" if not faltan else "; ".join(faltan),
    }


class JuicioRubrica(BaseModel):
    """Salida estructurada plana (0–2 por criterio, total calculado por código sobre 8)."""

    c1_puntuacion: int = Field(ge=0, le=2, description="Puntuación del criterio 1 (0, 1 o 2)")
    c1_motivo: str = Field(description="Justificación breve del criterio 1")
    c2_puntuacion: int = Field(ge=0, le=2, description="Puntuación del criterio 2 (0, 1 o 2)")
    c2_motivo: str = Field(description="Justificación breve del criterio 2")
    c3_puntuacion: int = Field(ge=0, le=2, description="Puntuación del criterio 3 (0, 1 o 2)")
    c3_motivo: str = Field(description="Justificación breve del criterio 3")
    c4_puntuacion: int = Field(ge=0, le=2, description="Puntuación del criterio 4 (0, 1 o 2)")
    c4_motivo: str = Field(description="Justificación breve del criterio 4")
    cumple: bool = Field(description="True solo si el documento es fiel a los datos de origen y no tiene ningún criterio a 0")

    @property
    def total(self) -> int:
        return self.c1_puntuacion + self.c2_puntuacion + self.c3_puntuacion + self.c4_puntuacion

    @property
    def puntuaciones(self) -> list[int]:
        return [self.c1_puntuacion, self.c2_puntuacion, self.c3_puntuacion, self.c4_puntuacion]

    @property
    def motivos(self) -> list[str]:
        return [self.c1_motivo, self.c2_motivo, self.c3_motivo, self.c4_motivo]


SISTEMA_JUEZ = (
    "Eres un auditor estricto de documentación técnica y de gestión en Atlántica Logística. "
    "Evalúas cada documento comparándolo estrictamente contra los datos de origen suministrados. "
    "No supongas información que no aparezca en los datos. Penaliza cualquier cifra, fecha, "
    "nombre o afirmación inventada. Responde exclusivamente con el JSON solicitado."
)


def juzgar_documento(documento: str, datos_origen: str, rubrica: str, *, modelo: str | None = None) -> JuicioRubrica:
    """Evalúa un documento con el LLM como juez usando la rúbrica 0-2 × 4 criterios (temperatura 0)."""
    prompt = (
        f"Rúbrica (puntúa cada criterio de 0 a 2):\n{rubrica}\n\n"
        f"Datos de origen verificados:\n{datos_origen}\n\n"
        f"Documento a evaluar:\n{documento}\n\n"
        "Evalúa C1, C2, C3 y C4 con 0, 1 o 2 y marca cumple=true solo si ningún criterio vale 0 "
        "y el documento es fiel a los datos de origen."
    )
    return llm.estructurado(prompt, JuicioRubrica, sistema=SISTEMA_JUEZ, modelo=modelo, temperatura=0.0)


def veredicto_validacion(filas: list[dict[str, Any]], juicio: JuicioRubrica | None, umbral_juez: int = 6) -> str:
    """Veredicto combinado: exige todas las comprobaciones deterministas + juez conforme y >= umbral (6/8)."""
    det_ok = all(f["ok"] for f in filas)
    juez_ok = juicio is None or (juicio.cumple and juicio.total >= umbral_juez and 0 not in juicio.puntuaciones)
    return "APTO" if (det_ok and juez_ok) else "REVISIÓN HUMANA"


def muestra_revision(elementos: list[str], porcentaje: float, semilla: int = 42, minimo: int = 1) -> list[str]:
    """Muestra aleatoria reproducible conservando el orden original."""
    if not elementos:
        return []
    n = min(len(elementos), max(minimo, math.ceil(len(elementos) * porcentaje / 100)))
    indices = sorted(random.Random(semilla).sample(range(len(elementos)), n))
    return [elementos[i] for i in indices]


def fecha_iso_actual() -> str:
    return datetime.now().isoformat(timespec="seconds")
