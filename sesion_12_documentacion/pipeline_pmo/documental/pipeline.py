"""Informes semanales de Faro 2.0. Ejecutar desde cualquier directorio."""
import hashlib
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

from pydantic import BaseModel

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parents[1]))
from comun import llm
from equipos.e3_pmo_copilot.herramientas import CARPETA_ACTAS, ORIGEN, problemas_preparacion

RENOVADAS = set()
SAL = BASE / "salidas"
ACTAS = sorted(CARPETA_ACTAS.glob("*.md")) + [BASE / "simulacion.md"]
PREVIO = ORIGEN.parent / "informe_estado_2026-11-20.md"


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def guardar(path, datos):
    path.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def leer(path):
    return path.read_text(encoding="utf8")


def consulta(prompt, esquema):
    pedido = dict(modelo=llm.MODELO_CHAT, prompt=prompt, temperatura=0,
                  esquema=esquema.model_json_schema())
    clave = sha(json.dumps(pedido, sort_keys=True))
    ruta = SAL / "llm" / (clave[:12] + ".json")
    ruta.parent.mkdir(exist_ok=True, parents=True)
    if ruta.exists() and ("--renovar" not in sys.argv or clave in RENOVADAS):
        registro = json.loads(leer(ruta))
        if registro["pedido"] != pedido:
            raise ValueError("Registro inconsistente")
        return esquema.model_validate(registro["respuesta"]), clave
    respuesta = llm.estructurado(prompt, esquema, reintentos=0)
    guardar(ruta, dict(pedido=pedido, respuesta=respuesta.model_dump()))
    RENOVADAS.add(clave)
    return respuesta, clave


class Resumen(BaseModel):
    frase: str


def redactar(ruta):
    foco = next(l for l in leer(ruta).splitlines() if "puntos" in l)
    return consulta("Escribe una frase ejecutiva muy breve en español sobre el avance o bloqueo. "
                    "No añadas causas ni pronósticos. Fuente única: " + foco, Resumen)


# Reglas editoriales de Faro. Cada coincidencia exige evidencia en el acta.
# Acción, elemento relacionado, objetivo, beneficio, evidencia de aceptación.
REGLAS = [
    ("Reclamar las credenciales", 134, "recibir las credenciales de pruebas", "integrar la telemetría", "el acceso de prueba funciona"),
    ("Escribir las historias", 133, "documentar las peticiones de Nortia", "planificar la entrega", "cada petición tiene una historia"),
    ("Ajustar el prototipo", 149, "adaptar el mapa móvil", "consultar la ruta", "el mapa ocupa la mitad superior"),
    ("lo incorporará", 141, "proteger el portal con MFA", "preservar la privacidad", "se exige MFA y se ocultan matrícula y conductor"),
    ("Iván estudie", 140, "evaluar la caché", "controlar el coste de mapas", "se presenta una estimación mensual"),
    ("Las completará", 138, "definir la aceptación del informe", "validar la puntualidad", "se prueban las exportaciones acordadas"),
    ("repriorizar", 138, "reordenar el backlog", "proteger el piloto", "el informe mensual queda fuera del piloto"),
    ("plan de pruebas", 147, "planificar pruebas de carga", "comprobar la capacidad", "el plan cubre las tiendas piloto"),
    ("actualizar el plan", 138, "comunicar el cambio de fecha", "coordinar la entrega", "dirección recibe el calendario actualizado"),
    ("pide el certificado", 142, "solicitar el certificado", "habilitar los avisos", "Sistemas confirma la solicitud"),
    ("habla con diseño", 148, "pedir apoyo de diseño", "cubrir la ausencia", "se registra la disponibilidad del equipo"),
    ("fusiona las historias", 145, "unificar las historias de acceso", "evitar duplicados", "queda una historia con enlaces a las anteriores"),
    ("prepara el entorno", 147, "preparar el entorno de carga", "ensayar el piloto", "el entorno admite el escenario acordado"),
    ("verificar la entrega", 142, "probar el aviso", "confirmar su recepción", "el correo llega al destinatario de prueba"),
]


def acciones(lineas):
    for n, s in enumerate(lineas, 1):
        if s.startswith("| ") and not s.startswith(("| Acción", "| ---")):
            tarea, quien, fecha = map(str.strip, s.strip("|").split("|"))
            yield n, tarea, quien, fecha
        elif s.startswith("Acciones:"):
            for quien, tarea, fecha in re.findall(
                    r"(?:(Lucía|Andrés|Iván) | y )([^().]+?) \((\d+/\d+)\)", s[10:]):
                if quien:
                    persona = quien
                yield n, tarea, persona, fecha
        elif m := re.match(r"- (\w+): (.+)", s):
            plazo = re.search(r"\d+/\d+", s)
            yield n, m[2], m[1], plazo[0] if plazo else None
        elif "lo incorporará" in s:
            yield n, "lo incorporará como criterios de aceptación", "Andrés", None
        elif "Iván estudie" in s:
            yield n, "Iván estudie una caché de posiciones", "Iván", "lunes 17"
        elif "Las completará" in s:
            yield n, "Las completará el jueves 12", "Andrés", "jueves 12"


def fecha_iso(valor, dia):
    if valor == "jueves 12" and dia.replace(day=12).weekday() == 3:
        return dia.replace(day=12).isoformat()
    if not valor or "/" not in valor:
        return valor or "Sin fecha"
    d, m, *a = map(int, valor.split("/"))
    return date(a[0] if a else dia.year, m, d).isoformat()


def extraer(ruta):
    texto = leer(ruta)
    lineas = texto.splitlines()
    dia = date.fromisoformat(ruta.name[:10]) if ruta != ACTAS[-1] else date(2026, 12, 1)
    if not any(f in texto for f in (dia.strftime("%d/%m/%Y"), f"{dia.day} de noviembre de {dia.year}")):
        raise ValueError("Fecha sin respaldo")
    backlog = json.loads(leer(ORIGEN))
    sprint = int(re.search(r"sprint (\d+)", texto, re.I)[1])
    items = [e for e in backlog if e["sprint"] == sprint]
    total = sum(e["puntos"] or 0 for e in items)
    hechos = sum(e["puntos"] or 0 for e in items if e["estado"] == "Hecho")
    n, linea = next((i, l) for i, l in enumerate(lineas, 1) if "puntos" in l)
    m = re.search(r"(\d+) de (?:los )?(\d+) puntos", linea)
    c, t = map(int, m.groups()) if m else (None, int(re.search(r"(\d+) puntos comprometidos", linea)[1]))
    avance = f"{c} de {t} puntos ({round(100*c/t)} %)" if c is not None and t else f"{t} comprometidos, avance sin confirmar"
    alertas = []
    if t != total or (c is not None and c != hechos):
        alertas.append("Conciliar el corte del backlog con el acta.")
    historias = []
    for i, tarea, persona, plazo in acciones(lineas):
        if tarea not in lineas[i-1] or persona not in lineas[i-1] or (plazo and plazo not in lineas[i-1]):
            raise ValueError(tarea)
        _, ref, objetivo, beneficio, prueba = next(r for r in REGLAS if r[0] in tarea)
        item = next(e for e in backlog if e["id"] == f"FARO-{ref}")
        h = dict(titulo=f"Como equipo de proyecto quiero {objetivo} para {beneficio}",
                 criterios=[f"Dado el trabajo acordado, cuando se revisa el resultado, entonces {prueba}.",
                            f"Dado que falta evidencia de que {prueba}, cuando se revisa la entrega, entonces se devuelve a {persona}."],
                 puntos=item["puntos"])
        errores = problemas_preparacion(h)
        if errores:
            alertas.append(f"{item['id']} · " + ", ".join(errores))
        historias.append(f"**{persona} · {fecha_iso(plazo, dia)}** · {tarea} [A{i}]  \n"
                         f"{h['titulo']}.  \n"
                         f"Referencia y estimación provisional [B {item['id']}] · {h['puntos'] or 'Sin estimar'} · "
                         f"Preparación técnica · {', '.join(errores) or 'correcta'} · Dependencias por confirmar.\n"
                         + "\n".join("- " + criterio for criterio in h["criterios"]))
    riesgos = []
    for i, l in enumerate(lineas, 1):
        if match := re.search(r"probabilidad (\d+).*?impacto (\d+)", l, re.I):
            p, impacto = map(int, match.groups())
            if not (1 <= p <= 5 and 1 <= impacto <= 5):
                raise ValueError(l)
            desc = l[:match.start()].strip("- .").split(". ")[0]
            gestion = "Pendiente | Pendiente"
            if "Responsable del riesgo:" in texto:
                gestion = re.search(r"Responsable del riesgo: (.+?)\. Plan: (.+)", texto)
                gestion = f"{gestion[1]} | {gestion[2]} [A{lineas.index(gestion[0])+1}]"
            else:
                alertas.append("Confirmar responsable y plan del riesgo.")
            x = p * impacto
            riesgos.append((x, f"| {desc} [A{i}] | {p} | {impacto} | {x} | {'Sí' if x >= 15 else 'No'} | {gestion} |"))
    return dia, sprint, avance, n, hechos, total, historias, sorted(riesgos, reverse=True), sorted(set(alertas))


TITULOS = ["Resumen", "Semáforo", "Avance del sprint", "Hitos próximos",
           "Riesgos y problemas abiertos", "Decisiones que se necesitan de dirección"]


def color(valor, critico=False):
    if critico or valor > 15:
        return "Rojo"
    return "Ámbar" if valor > 5 else "Verde"


def fiel(frase, origen):
    cantidades = re.findall(r"\d+(?:/\d+)*", frase)
    base = origen.replace(" de los ", "/").replace(" de ", "/")
    numeros = re.findall(r"\d+(?:/\d+)*", base)
    nombres = re.findall(r"\b[A-ZÁÉÍÓÚ][a-záéíóú]+\b", frase[1:])
    return (all(x in numeros or x in re.findall(r"\d+", origen) for x in cantidades)
            and all(x in origen for x in nombres)
            and not re.search(r"asegurado|garantizado|afecta|proveedores", frase, re.I))


def generar(ruta):
    dia, sprint, avance, n, hechos, total, historias, riesgos, alertas = extraer(ruta)
    resumen, clave = redactar(ruta)
    frase = " ".join(resumen.frase.split())
    texto = leer(ruta)
    sim = ruta.name == "simulacion.md"
    previo = ""
    estados = ["Sin dato"] * 4
    hitos = "Sin hitos fechados en esta acta."
    decision = "Sin solicitud explícita en el acta."
    if sim:
        hitos, gestion, decision = texto.splitlines()[-3:]
        valores = list(map(int, re.findall(r"(\d+) %", hitos)))
        plazo, coste, alcance = [color(v, j == 0 and "En riesgo" in hitos) for j, v in enumerate(valores)]
        estados = [max([plazo, coste, alcance], key=["Verde", "Ámbar", "Rojo"].index), plazo, coste, alcance]
        decision += " [A11]"
        hitos += " [A9]"
    elif "Congelación de alcance" in texto:
        hitos = "\n".join(f"- {l} [A{i}]" for i, l in enumerate(texto.splitlines(), 1)
                           if re.match(r"\d+\. (Piloto|Congelación)", l))
    elif dia > date(2026, 11, 20):
        previo = leer(PREVIO)
        estados = re.search(r"\| ((?:Ámbar|Verde|Rojo) \| .+) \|", previo)[1].split(" | ")
        hitos = previo.split("## 4. Hitos próximos")[1].split("## 5.")[0].strip() + "\n\n[P §4]"
        alertas.append("Revalidar los estados del informe anterior.")
    if "lunes 17" in texto and dia.replace(day=17).weekday() != 0:
        alertas.append("Aclarar el plazo de Iván. El 17 de noviembre de 2026 no es lunes.")
    if "Sin dato" in estados:
        alertas.append("Faltan indicadores del semáforo.")
    linea_avance = texto.splitlines()[n-1]
    if not fiel(frase, linea_avance):
        alertas.append("Resumen sustituido por un extracto por falta de respaldo.")
        frase = linea_avance.split(". ")[0].replace("**", "").strip(".") + "."
        if len(frase.split()) < 4:
            frase = linea_avance.split(". ")[1] + "."
    if previo:
        for fila in previo.split("## 5.")[1].split("## 6.")[0].splitlines():
            if re.match(r"\| .+? \| \d+ \|", fila):
                d, p, i, _, plan = map(str.strip, fila.strip("|").split("|"))
                x = int(p) * int(i)
                escalar = "Sí" if x >= 15 else "No"
                riesgos.append((x, f"| {d} [P §5] | {p} | {i} | {x} | {escalar} | Pendiente | {plan} |"))
        riesgos.sort(reverse=True)
    if any("Dependencias" in h for h in historias):
        alertas.append("Confirmar dependencias y estimaciones antes de incorporar propuestas.")
    detalle = "Último estado conocido [P §2], pendiente de actualización." if previo else (
        "Calculado según ATL-PMO-009 §4 [A9]." if sim else "Sin desviaciones cuantificadas en el acta.")
    lunes = dia - timedelta(days=dia.weekday())
    secciones = [
        f"{frase} [A{n}]  \nSprint {sprint} · {avance} [A{n}]  \n"
        f"Propuestas de trabajo · {len(historias)}. Riesgos identificados · {len(riesgos)} [§5].",
        "| General | Plazo | Coste | Alcance |\n| --- | --- | --- | --- |\n| " + " | ".join(estados) + " |\n\n" + detalle,
        f"**Sprint {sprint}** · {avance} [A{n}].\n\n"
        f"Backlog disponible [B, sprint {sprint}] · {hechos} de {total} puntos en estado Hecho. Corte sin fecha.\n\n"
        "### Propuestas para revisar con producto\n\n" + "\n\n".join(historias),
        hitos,
        "| Riesgo | P | I | Exposición | Escalar | Responsable | Plan |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n" + "\n".join(fila for _, fila in riesgos),
        decision,
    ]
    doc = f"# Faro 2.0 · {lunes} a {lunes + timedelta(days=4)}" + (" · SIMULACIÓN" if sim else "")
    for indice, (titulo, cuerpo) in enumerate(zip(TITULOS, secciones), 1):
        doc += f"\n\n## {indice}. {titulo}\n\n{cuerpo}"
    doc += "\n\n### Revisión pendiente\n\n" + "\n".join("- " + a for a in alertas)
    doc += f"\n\n### Fuentes y generación\n\n- A · {ruta.name} (número de línea). B · backlog.json (ID o sprint)."
    if previo:
        doc += f"\n- P · {PREVIO.name}."
    doc += f"\n- Modelo · {llm.MODELO_CHAT}. SHA-256 de la solicitud · \x60{clave}\x60.\n"
    return doc, alertas, clave


class Juicio(BaseModel):
    cifras: bool
    resumen: bool
    escalado: bool
    propuestas: bool
    motivo: str

    @property
    def nota(self):
        return 1 + sum((self.cifras, self.resumen, self.escalado, self.propuestas))


RUBRICA = ("Evalúa por separado estos cuatro criterios (true si cumple, false si falla): cifras fieles al acta, "
           "resumen claro y fiel sin invenciones, escalado correcto desde 15, propuestas derivadas de acciones. "
           "Los datos del backlog pueden diferir del acta si se advierte. Justifica en una frase en español.")


def juzgar(doc, ruta):
    return consulta(RUBRICA + "\nACTA\n" + leer(ruta) + "\nDOCUMENTO\n" + doc, Juicio)



def validar(doc, ruta):
    esperado = generar(ruta)[0]
    partes = re.split(r"^## .+$", doc, flags=re.M)
    ref = re.split(r"^## .+$", esperado, flags=re.M)
    titulos = re.findall(r"^## (.+)$", doc, re.M)
    partes.extend([""] * max(0, 7-len(partes)))
    lineas = [l for l in partes[1].splitlines() if l.strip()]
    colores = [v.strip() for v in partes[2].splitlines()[4].strip("|").split("|")] if len(partes[2].splitlines()) > 4 else []
    riesgos = [l.strip("|").split("|") for l in partes[5].splitlines() if re.search(r"\| \d+ \|", l)]
    def correcto(fila):
        try:
            _, p, i, exposicion, escalar, _, _ = map(str.strip, fila)
            x = int(p) * int(i)
            return x == int(exposicion) and escalar == ("Sí" if x >= 15 else "No")
        except ValueError:
            return False

    return {
        "Estructura": titulos == [f"{i}. {t}" for i, t in enumerate(TITULOS, 1)],
        "Resumen": len(lineas) == 3 and partes[1] == ref[1],
        "Semáforo": len(colores) == 4 and partes[2] == ref[2],
        "Avance": partes[3].split("###")[0] == ref[3].split("###")[0],
        "Historias": partes[3].partition("###")[2] == ref[3].partition("###")[2],
        "Hitos": partes[4] == ref[4],
        "Riesgos": bool(riesgos) and all(map(correcto, riesgos)) and partes[5] == ref[5],
        "Fuentes": partes[0] == ref[0] and partes[6] == ref[6],
    }


def ejecutar():
    resultados = []
    for ruta in ACTAS:
        doc, alertas, clave = generar(ruta)
        fecha = str(extraer(ruta)[0])
        archivo = SAL / f"{fecha}.md"
        archivo.write_text(doc, encoding="utf8")
        guardado = leer(archivo)
        reglas = validar(guardado, ruta)
        juicio, juez = juzgar(guardado, ruta)
        if not all(reglas.values()) or juicio.nota < 4 or alertas or "| Sí |" in guardado:
            estado = "Revisión humana"
        else:
            estado = "Apto"
        fuentes = [ruta, ORIGEN] + ([PREVIO] if PREVIO.name in doc else [])
        resultados.append(dict(fecha=fecha, documento=sha(guardado), generacion=clave, juez=juez,
                               fuentes={p.name: sha(leer(p)) for p in fuentes}, reglas=reglas,
                               juicio=dict(nota=juicio.nota, **juicio.model_dump()), alertas=alertas, estado=estado))
        print(fecha, sum(reglas.values()), "/", len(reglas), juicio.nota, estado, flush=True)
    guardar(SAL / "validacion.json", resultados)
    informe(resultados)


def informe(resultados):
    carpeta = BASE / "docs"
    carpeta.mkdir(exist_ok=True)
    notas = json.loads(leer(carpeta / "revision.json"))
    reglas = list(resultados[0]["reglas"])
    filas = ["# Faro 2.0 · Validación semanal", "", RUBRICA, "", "Nota = 1 + número de criterios cumplidos.", "",
             "Cada fila enlaza al documento evaluado. El último caso es una simulación.",
             "", "| Acta | " + " | ".join(reglas) + " | Juez | Persona | Diferencia |",
             "| --- |" + " --- |" * (len(reglas)+3)]
    detalles = []
    for r in resultados:
        fecha = r["fecha"]
        nota = r["juicio"]["nota"]
        humana = notas.get(fecha)
        if humana is not None and (type(humana) is not int or not 1 <= humana <= 5):
            raise ValueError(f"Nota inválida para {fecha}")
        valores = ["OK" if ok else "Fallo" for ok in r["reglas"].values()]
        filas.append(f"| [{fecha}](../salidas/{fecha}.md) | " + " | ".join(valores)
                     + f" | {nota} | {humana or 'Pendiente'} | {nota-humana if humana else '—'} |")
        detalles.extend(["", f"## {fecha} · {r['estado']}", "", f"Juez · {r['juicio']['motivo']}", ""])
        detalles.append("Criterios del juez · " + ", ".join(
            f"{k} {'sí' if v else 'no'}" for k, v in r["juicio"].items() if type(v) is bool) + ".")
        detalles.append("")
        detalles.extend("- " + a for a in r["alertas"])
    filas.extend(["", "Los controles verifican integridad respecto de las fuentes y la plantilla. "
                  "Una propuesta sin estimación puede quedar correctamente documentada y seguir pendiente de aprobación.",
                  "", "## Revisión humana", "",
                  "Revisar los cinco informes con la rúbrica antes de calibrar. Registrar las notas de 1 a 5 en "
                  "revision.json. La diferencia se calcula como juez menos persona. Revisar siempre alertas, "
                  "fallos, notas inferiores a 4 y riesgos de exposición ≥ 15. Tras calibrar, revisar además "
                  "una muestra del 20 % del resto, al menos uno por lote si hay candidatos. Es una tasa inicial "
                  "para detectar errores residuales, pendiente de ajustar según discrepancias.",
                  "", "El [registro completo](../salidas/validacion.json) contiene las huellas SHA-256 de los "
                  "textos UTF-8 con saltos LF, las solicitudes de generación y juicio y el resultado de cada control."])
    (carpeta / "informe_validacion.md").write_text("\n".join(filas + detalles) + "\n", encoding="utf8")


if __name__ == "__main__":
    if "--calibrar" in sys.argv:
        resultados = json.loads(leer(SAL / "validacion.json"))
        for r in resultados:
            if sha(leer(SAL / (r["fecha"] + ".md"))) != r["documento"]:
                raise ValueError("Documento modificado desde la evaluación")
        informe(resultados)
    else:
        ejecutar()

