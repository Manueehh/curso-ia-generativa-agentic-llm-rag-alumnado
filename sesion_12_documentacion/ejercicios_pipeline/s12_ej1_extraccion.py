"""Ejercicio 1. Contrastar el borrador del modelo con evidencias del acta."""
import hashlib
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

from pydantic import BaseModel, Field

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parents[1]))
from comun import DATOS, llm
from sesion_12_documentacion.ejercicios.s12_ej1_extraccion import Acta, SISTEMA, MESES

ACTAS = DATOS / "proyectos" / "actas"
SAL = BASE / "salidas"


def leer(ruta):
    return ruta.read_text(encoding="utf8")


def huella(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


def guardar(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def normalizar_fecha(texto, anio=2026):
    t = (texto or "").lower().strip()
    if m := re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", t):
        a, mes, d = map(int, m.groups())
    elif m := re.fullmatch(r"(\d{1,2})/(\d{1,2})(?:/(\d{4}))?", t):
        d, mes, a = int(m[1]), int(m[2]), int(m[3] or anio)
    elif m := re.fullmatch(r"(\d{1,2}) de (\w+)(?: de (\d{4}))?", t):
        d, mes, a = int(m[1]), MESES.get(m[2], 0), int(m[3] or anio)
    else:
        return None
    try:
        return date(a, mes, d).isoformat()
    except ValueError:
        return None


def normal(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.casefold()) if not unicodedata.combining(c))


def aparece(nombre, texto):
    return bool(nombre.strip() and re.search(r"\b" + re.escape(normal(nombre)) + r"\b", normal(texto)))


class Accion(BaseModel):
    responsable: str
    tarea: str
    plazo: str | None
    fecha: date | None
    linea: int


class Riesgo(BaseModel):
    descripcion: str
    p: int = Field(ge=1, le=5)
    i: int = Field(ge=1, le=5)
    linea: int


def candidatas(lineas):
    """Tabla, viñetas, acuerdos en prosa y lista compacta con sujeto compartido."""
    for n, s in enumerate(lineas, 1):
        if s.startswith("| ") and not s.startswith(("| Acción", "| ---")):
            tarea, quien, fecha = map(str.strip, s.strip("|").split("|"))
            yield n, quien, tarea, fecha
        elif m := re.match(r"- (\w+): (.+)", s):
            plazo = re.search(r"antes del \d+/\d+|el viernes|del viernes", s)
            yield n, m[1], m[2], plazo[0] if plazo else None
        elif s.startswith("Acciones: "):
            for frase in s[10:].strip(".").split(". "):
                quien, resto = frase.split(" ", 1)
                for tarea, plazo in re.findall(r"(?:^| y )(.+?) \((\d+/\d+)\)", resto):
                    yield n, quien, tarea, plazo
        elif "lo incorporará" in s:
            yield n, s.split(". ")[-1].split()[0], s, None
        elif "Se acuerda que " in s:
            acuerdo = s.split("Se acuerda que ")[1].split(". ")[0]
            yield n, acuerdo.split()[0], acuerdo, acuerdo.split(" el ")[-1]
        elif "Las completará" in s:
            yield n, s.split()[0], s, s.split("Las completará el ")[1].rstrip(".")


def extraer(ruta, borrador=None):
    texto = leer(ruta)
    lineas = texto.splitlines()
    dia = date.fromisoformat(ruta.name[:10])
    evidencia = {}
    avisos = []

    def fuente(n):
        evidencia[str(n)] = lineas[n-1]
        return n

    def buscar(patron):
        for n, s in enumerate(lineas, 1):
            if m := re.search(patron, s, re.I):
                return fuente(n), m
        raise ValueError(f"{ruta.name}: falta {patron}")

    nfecha, fecha = buscar(r"\d{1,2}/\d{1,2}/\d{4}|\d{1,2} de \w+ de \d{4}|\d{4}-\d\d-\d\d")
    if normalizar_fecha(fecha[0]) != dia.isoformat():
        raise ValueError("Fecha contradictoria")
    if borrador is None:
        borrador = llm.estructurado(texto, Acta, sistema=SISTEMA)
    if normalizar_fecha(borrador.fecha) != dia.isoformat():
        avisos.append("Fecha del modelo corregida desde la cabecera.")
    asistentes = []
    na, _ = buscar(r"asistentes|estuvimos")
    presentes = re.split(r"asistentes:|estuvimos ", lineas[na-1], flags=re.I)[-1].split(". ")[0]
    for nombre in borrador.asistentes:
        nombre = nombre.split(" (")[0].strip()
        if aparece(nombre, presentes):
            asistentes.append(nombre)
        else:
            avisos.append(f"Asistente sin coincidencia exacta en la lista: {nombre}")
    acciones = []
    for n, quien, tarea, plazo in candidatas(lineas):
        valor = normalizar_fecha((plazo or "").removeprefix("antes del "), dia.year)
        if plazo and not valor:
            if m := re.fullmatch(r"(\w+) (\d+)", plazo):
                candidato = normalizar_fecha(f"{m[2]}/{dia.month}", dia.year)
                dias = "lunes martes miércoles jueves viernes sábado domingo".split()
                if candidato and dias[date.fromisoformat(candidato).weekday()] == m[1]:
                    valor = candidato
            if not valor:
                avisos.append(f"L{n} · Confirmar plazo literal «{plazo}».")
        if not aparece(quien, lineas[n-1]):
            raise ValueError(quien)
        acciones.append(Accion(responsable=quien, tarea=tarea, plazo=plazo, fecha=valor, linea=fuente(n)))
    if not acciones and borrador.acciones:
        raise ValueError("Formato de acciones sin reconocer. Revisar acta.")
    if len(acciones) != len(borrador.acciones):
        avisos.append(f"Acciones del modelo {len(borrador.acciones)}, documentadas {len(acciones)}.")
    for b in borrador.acciones:
        if not any(aparece(a.responsable, b.responsable) and
                   set(normal(a.tarea).split()) & {w for w in normal(b.descripcion).split() if len(w)>4}
                   for a in acciones):
            avisos.append(f"Contrastar propuesta del modelo: {b.descripcion}")
    riesgos = []
    for n, s in enumerate(lineas, 1):
        if m := re.search(r"probabilidad (\d+).*?impacto (\d+)", s, re.I):
            descripcion = s[:m.start()].strip("- .").split(". ")[0]
            riesgos.append(Riesgo(descripcion=descripcion, p=m[1], i=m[2], linea=fuente(n)))
    if len(riesgos) != len(borrador.riesgos):
        avisos.append("Revisar riesgos sin respaldo o sin puntuación completa.")
    ns, sprint = buscar(r"sprint (\d+)")
    np, puntos = buscar(r"(?:(\d+) de (?:los )?)?(\d+) puntos")
    decisiones, hitos = [], []
    for n, s in enumerate(lineas, 1):
        if re.match(r"^\d+\. ", s) or "Se aprueba." in s or "Se acuerda que" in s:
            decisiones.append(dict(texto=re.sub(r"^(?:- |\d+\. )", "", s), linea=fuente(n)))
        if re.match(r"^\d+\. .*?\d+ de \w+", s):
            hitos.append(dict(texto=s.split(". ", 1)[1], linea=fuente(n)))
    return dict(archivo=ruta.name, sha256=huella(texto), fecha=dia.isoformat(), linea_fecha=nfecha,
                asistentes=asistentes, linea_asistentes=na, decisiones=decisiones, hitos=hitos,
                sprint=int(sprint[1]), linea_sprint=ns, comprometidos=int(puntos[2]),
                completados=int(puntos[1]) if puntos[1] else None, linea_puntos=np,
                acciones=[a.model_dump(mode="json") for a in acciones],
                riesgos=[r.model_dump() for r in riesgos], evidencias=evidencia, avisos=avisos,
                borrador=borrador.model_dump(), modelo=llm.MODELO_CHAT, prompt=huella(SISTEMA+texto))

