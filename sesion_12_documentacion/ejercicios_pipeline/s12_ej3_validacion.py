"""Ejercicio 3. Leer el Markdown ya guardado y contrastarlo con el acta."""
import json
import random
import math
import re
import time

from pydantic import BaseModel

from .s12_ej1_extraccion import ACTAS, Acta, extraer, guardar, huella, leer, llm
from .s12_ej2_generacion import SECCIONES, generar_informe, opciones


class Juicio(BaseModel):
    cifras: bool
    fidelidad: bool
    claridad: bool
    escalado: bool
    motivo: str

    @property
    def nota(self):
        return 1 + sum((self.cifras, self.fidelidad, self.claridad, self.escalado))


RUBRICA = ("Evalúa el informe frente al acta. Cifras: puntos y porcentajes correctos. "
           "Fidelidad: no hay hechos inventados ni tareas omitidas. Claridad: resumen ejecutivo comprensible. "
           "Escalado: Sí solo para exposición >= 15. Sin dato es válido si falta evidencia. "
           "Indica true o false por criterio y un motivo breve en español.")


def muestra_revision(elementos, porcentaje, semilla=42, minimo=1):
    if not 0 <= porcentaje <= 100 or minimo < 0:
        raise ValueError("Muestra no válida")
    n = min(len(elementos), max(minimo, math.ceil(len(elementos)*porcentaje/100)))
    return [elementos[i] for i in sorted(random.Random(semilla).sample(range(len(elementos)), n))]


def comprobaciones(doc, datos, ruta):
    texto = leer(ruta)
    a = extraer(ruta, Acta.model_validate(datos["borrador"]))
    partes = re.split(r"^## .+$", doc, flags=re.M)
    partes += [""] * max(0, 7-len(partes))
    resumen = [l.strip() for l in partes[1].splitlines() if l.strip()]
    frase = resumen[0] if resumen else ""
    ref = re.split(r"^## .+$", generar_informe(a, frase), flags=re.M)
    filas = re.findall(r"^\| [^|\n]+ \| (\d+) \| (\d+) \| (\d+) \| (Sí|No) \|$", partes[5], re.M)
    tabla = [s for s in partes[2].splitlines() if s.startswith("|")]
    linea = partes[3].strip().split("\n")[0]
    x, y = a["completados"], a["comprometidos"]
    if x is None:
        esperado = f"{y} puntos comprometidos. Avance sin confirmar."
    else:
        esperado = f"{x} de {y} puntos completados ({round(100*x/y) if y else 0} %)."
    return {
        "fuente": huella(texto) == datos["sha256"] and all(datos.get(k) == v for k, v in a.items() if k != "modelo"),
        "secciones": re.findall(r"^## (.+)$", doc, re.M) == SECCIONES and partes[0] == ref[0],
        "tres_lineas": len(resumen) == 3,
        "resumen_fiel": frase in opciones(a) and partes[1] == ref[1],
        "semaforo": len(tabla) == 3 and tabla[2].count("|") == 4 and partes[2] == ref[2],
        "avance": linea == esperado + f" [L{a['linea_puntos']}]" and
                  partes[3].partition("### Acciones")[0] == ref[3].partition("### Acciones")[0],
        "acciones": partes[3].partition("### Acciones")[1:] == ref[3].partition("### Acciones")[1:],
        "hitos": partes[4] == ref[4],
        "riesgos": len(filas) == len(a["riesgos"]) and partes[5] == ref[5] and all(
            int(p)*int(i) == int(e) and (int(e) >= 15) == (s == "Sí") for p, i, e, s in filas),
        "decisiones_y_fuente": partes[6] == ref[6],
    }


def validar(carpeta):
    inicio = time.perf_counter()
    a = json.loads(leer(carpeta / "acta.json"))
    g = json.loads(leer(carpeta / "generacion.json"))
    ruta = ACTAS / a["archivo"]
    doc = leer(carpeta / "informe.md")
    reglas = comprobaciones(doc, a, ruta)
    reglas["version"] = huella(doc) == g["documento"]
    prompt = RUBRICA + "\nACTA\n" + leer(ruta) + "\nINFORME\n" + doc
    juicio = llm.estructurado(prompt, Juicio)
    causas = list(a["avisos"])
    if "Sin dato" in doc:
        causas.append("Faltan desviaciones para calcular el semáforo.")
    if "| Sí |" in doc:
        causas.append("Riesgo que requiere escalado.")
    if not all(reglas.values()) or juicio.nota < 5:
        causas.append("Revisar controles o discrepancias del juez.")
    estado = "REVISIÓN HUMANA" if causas else "APTO"
    resultado = dict(reglas=reglas, modelo=llm.MODELO_CHAT, documento=huella(doc),
                     prompt=huella(prompt), juicio=juicio.model_dump(), nota=juicio.nota,
                     estado=estado, causas=causas, segundos=round(time.perf_counter()-inicio, 2))
    guardar(carpeta / "validacion.json", resultado)
    filas = [f"# Validación · {a['fecha']}", "", f"**{estado}**", "", "| Control | Resultado |", "| --- | --- |"]
    filas += [f"| {k} | {'OK' if v else 'Fallo'} |" for k,v in reglas.items()]
    filas += ["", f"Juez · {juicio.nota}/5. {juicio.motivo}", ""] + ["- " + c for c in causas]
    (carpeta / "validacion.md").write_text("\n".join(filas)+"\n", encoding="utf8")
    print(a["fecha"], sum(reglas.values()), juicio.nota, estado, flush=True)
    return resultado

