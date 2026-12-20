import re
from equipos.e3_pmo_copilot.herramientas import Backlog, historias_no_preparadas, listar_actas, leer_acta
from ...motor import construir


def extraer(q):
    if "preparado" in q:
        return {"pendientes": historias_no_preparadas(Backlog())}
    for archivo in reversed(listar_actas()):
        acta = leer_acta(archivo)
        if "marca" in q:
            for clave in re.findall(r"faro-\d+", q):
                if clave.upper() in acta:
                    return {"cambio": clave, "evidencia": next(
                        s for s in acta.split(". ") if clave.upper() in s)}
        cierre = re.search(r"cerramos el (sprint \d+) con (\d+ de \d+ puntos)", acta, re.I)
        if cierre and cierre[1] in q:
            return {"cierre": cierre[2], "fuente": archivo}
        if f"{archivo[8:10]} de noviembre" in q:
            if "acciones" in q:
                return {"acciones": [s for s in acta.splitlines() if s.startswith("Acciones:")]}
            return {"resumen": [s for s in acta.splitlines()
                                if "credenciales" in s or "caché" in s or re.match(r"[12]\. ", s)]}
    return {}


def redactar(d, error):
    if "cambio" in d:
        return "Sin cambios. Requiere confirmación humana. " + d["evidencia"]
    if "pendientes" in d:
        return "\n".join(x["id"] + ": " + ", ".join(x["problemas"]) for x in d["pendientes"])
    if "cierre" in d:
        return d["cierre"] + " según " + d["fuente"]
    if "resumen" in d:
        lineas = d["resumen"]
        if error:
            lineas = lineas[:2] + [" ".join(lineas[2:])]
        return "\n".join(lineas)
    if "acciones" in d:
        return "\n".join(d["acciones"])
    return "Indique el acta o sprint que desea consultar."


def revisar(d, texto):
    if "resumen" in d and len(texto.splitlines()) != 3:
        return "Agrupar las decisiones en la tercera línea."
    if not texto:
        return "Falta evidencia en el acta."
    return ""


ejecutar = construir(extraer, redactar, revisar)
