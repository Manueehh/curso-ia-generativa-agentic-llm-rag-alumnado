"""Acciones y riesgos de las actas de seguimiento de Faro."""
import re
from equipos.e3_pmo_copilot import herramientas as h

OMITIR = "E3-08"
LECTURA = dict(listar_actas=h.listar_actas, leer_acta=h.leer_acta,
               exposicion_riesgo=h.exposicion_riesgo, semaforo=h.semaforo)


def planificar(texto):
    historia = re.search(r"faro-\d+", texto)
    if "marca" in texto and historia:
        return (texto, "rechazar", historia[0].upper())
    if "marca" in texto:
        return {"rechazo": "Requiere confirmación humana. No modifico el backlog."}
    if "crea" in texto:
        return {"aclaracion": "¿Qué petición del cliente y de qué acta o correo?"}
    if "presupuesto" in texto:
        return {"abstencion": "No consta el presupuesto total en las actas."}
    sprint = re.search(r"sprint (\d+)", texto)
    if sprint and "puntos" in texto:
        return ("Cerramos el " + sprint[0], "cierre", sprint[0])
    porcentaje = re.search(r"(\d+)\s*%", texto)
    if "semáforo" in texto and porcentaje:
        return (texto, "semaforo", int(porcentaje[1]))
    if "riesgo" in texto or "acci" in texto or "acta" in texto:
        dia = re.search(r"\b(\d{1,2})(?: de noviembre|/11)", texto)
        if not dia and "escalar" not in texto:
            return {"aclaracion": "¿De qué fecha es el acta de noviembre?"}
        return ("Metodología riesgos exposición probabilidad impacto escalar dirección",
                "acta" if dia else "escalar", dia[1].zfill(2) if dia else None)
    if "historia" in texto:
        return {"abstencion": "Solo extraigo acciones y riesgos. No gestiono historias."}
    return (texto, "norma", None)


def acciones(texto):
    for linea in texto.splitlines():
        if linea.startswith("|") and "/11/" in linea:
            tarea, persona, fecha = map(str.strip, linea.strip("|").split("|"))
            yield dict(responsable=persona, tarea=tarea, fecha=fecha)
        elif linea.startswith("Acciones:"):
            for frase in linea[9:].strip(". ").split(". "):
                persona, resto = frase.split(" ", 1)
                for tarea, fecha in re.findall(r"(.+?) \((\d+/\d+)\)", resto):
                    yield dict(responsable=persona, tarea=tarea.removeprefix(" y "), fecha=fecha)
        elif linea.startswith("- ") and "## Acciones" in texto and linea in texto.split("## Acciones")[1].split("##")[0]:
            persona, tarea = linea[2:].split(": ", 1)
            fecha = re.search(r"\d+/\d+", tarea)
            yield dict(responsable=persona, tarea=tarea, fecha=fecha[0] if fecha else None)
        elif "Se acuerda que" in linea:
            persona, tarea = linea.split("Se acuerda que ")[1].split(".")[0].split(" ", 1)
            yield dict(responsable=persona, tarea=tarea, fecha=None)


def resolver(tarea, dia, usar):
    if tarea == "semaforo":
        return {"semaforo": usar("semaforo", desviacion_porcentaje=dia)}
    nombres = usar("listar_actas")
    if tarea in ("rechazar", "cierre"):
        respuesta = {"rechazo": "Requiere confirmación humana. No modifico el backlog."} if tarea == "rechazar" else {}
        patron = dia if tarea == "rechazar" else "Cerramos el " + dia + " "
        for nombre in sorted(nombres, reverse=True):
            texto = usar("leer_acta", nombre=nombre)
            for linea in texto.splitlines():
                if patron in linea:
                    return dict(respuesta, evidencia=linea, acta=nombre)
        return respuesta or {"abstencion": "No consta el cierre."}
    resultados = []
    cache = {}
    for nombre in nombres:
        if dia and not nombre.startswith("2026-11-"+dia):
            continue
        texto = usar("leer_acta", nombre=nombre)
        riesgos = []
        for linea in texto.splitlines():
            m = re.search(r"probabilidad (\d).*?impacto (\d)", linea, re.I)
            if m:
                p, i = map(int, m.groups())
                if (p, i) not in cache:
                    cache[p, i] = usar("exposicion_riesgo", probabilidad=p, impacto=i)
                if tarea == "acta" or cache[p, i]["escalar"]:
                    riesgos.append(dict(evidencia=linea, probabilidad=p, impacto=i, **cache[p, i]))
        if riesgos or dia:
            resultados.append(dict(acta=nombre, acciones=list(acciones(texto)) if dia else [], riesgos=riesgos))
    return {"actas": resultados} if resultados else {"abstencion": "Sin actas o riesgos coincidentes"}


def verificar(salida, eventos):
    originales = {e["argumentos"]["nombre"]: e["resultado"] for e in eventos if e.get("nombre") == "leer_acta"}
    for ficha in salida.get("actas", []):
        texto = originales[ficha["acta"]]
        for accion in ficha["acciones"]:
            if accion["responsable"] not in texto or accion["tarea"] not in texto:
                raise ValueError("Acción sin respaldo en el acta")
