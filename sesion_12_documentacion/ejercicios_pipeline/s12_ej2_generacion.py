"""Ejercicio 2. El único dato de entrada es el JSON guardado por el ejercicio 1."""
import json
import re
from datetime import date, timedelta

from .s12_ej1_extraccion import huella, leer, llm
from sesion_12_documentacion.ejercicios.s12_ej2_generacion import SECCIONES, semaforo


def avance(a):
    x, y = a["completados"], a["comprometidos"]
    if x is None:
        return f"{y} puntos comprometidos. Avance sin confirmar."
    return f"{x} de {y} puntos completados ({round(100*x/y) if y else 0} %)."


def opciones(a):
    frases = []
    for n, s in a["evidencias"].items():
        if int(n) == a["linea_puntos"] or any(r["linea"] == int(n) for r in a["riesgos"]):
            for f in re.split(r"(?<=\.) ", s.strip("- ")):
                if len(f.split()) >= 5 and "probabilidad" not in f.lower():
                    frases.append(f"{f.replace('**','')} [L{n}]")
    return frases


def resumen_con_llm(a):
    candidatos = opciones(a)
    prompt = ("Elige y copia literalmente una sola línea, incluida su referencia, que explique "
              "el principal bloqueo o avance del sprint. Sin comentarios.\n" + "\n".join(candidatos))
    respuesta = llm.chat(prompt, temperatura=0, max_tokens=120).strip()
    if respuesta in candidatos:
        frase = respuesta
    else:
        frase = candidatos[0] if candidatos else "Sin extracto verificable."
    return dict(modelo=llm.MODELO_CHAT, prompt=prompt, huella=huella(prompt), respuesta=respuesta,
                frase=frase, sustitucion=frase != respuesta)


def colores(a):
    valores = [semaforo(a[k]) if a.get(k) is not None else "Sin dato"
               for k in ("desviacion_plazo", "desviacion_coste")]
    general = "Sin dato" if "Sin dato" in valores else max(valores, key=["Verde", "Ámbar", "Rojo"].index)
    return [general, *valores]


def generar_informe(a, frase):
    dia = date.fromisoformat(a["fecha"])
    lunes = dia - timedelta(days=dia.weekday())
    puntos = avance(a) + f" [L{a['linea_puntos']}]"
    riesgos = sorted(a["riesgos"], key=lambda r: -r["p"]*r["i"])
    resumen = "  \n".join([frase, f"Sprint {a['sprint']} · {puntos}",
                           f"Acciones registradas · {len(a['acciones'])}. Riesgos · {len(riesgos)}."])
    tabla = "| General | Plazo | Coste |\n| --- | --- | --- |\n| " + " | ".join(colores(a)) + " |"
    tareas = []
    for t in a["acciones"]:
        plazo = t["plazo"] or "Sin fecha explícita"
        iso = f" ({t['fecha']})" if t["fecha"] else ""
        tareas.append(f"- **{t['responsable']}** · {t['tarea']} · {plazo}{iso} [L{t['linea']}]")
    hitos = "\n".join(f"- {h['texto']} [L{h['linea']}]" for h in a["hitos"]) or "Sin hitos fechados identificados."
    filas = ["| Riesgo | P | I | Exposición | ¿Escalar? |", "| --- | --- | --- | --- | --- |"]
    for r in riesgos:
        p, i = r["p"], r["i"]
        filas.append(f"| {r['descripcion']} [L{r['linea']}] | {p} | {i} | {p*i} | {'Sí' if p*i >= 15 else 'No'} |")
    decisiones = "\n".join(f"- {d['texto']} [L{d['linea']}]" for d in a["decisiones"])
    partes = [resumen, tabla, puntos + "\n\n### Acciones\n\n" + "\n".join(tareas), hitos,
              "\n".join(filas), "Sin solicitud explícita identificada." +
              ("\n\n### Acuerdos recogidos\n\n" + decisiones if decisiones else "")]
    doc = f"# Informe de estado · Faro 2.0 · {lunes} a {lunes+timedelta(days=4)}"
    for titulo, cuerpo in zip(SECCIONES, partes):
        doc += f"\n\n## {titulo}\n\n{cuerpo}"
    return doc + f"\n\nFuente · {a['archivo']} · [L] indica la línea del acta.\n"


def generar(ruta):
    a = json.loads(leer(ruta))
    registro = resumen_con_llm(a)
    return generar_informe(a, registro["frase"]), registro

