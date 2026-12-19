"""Prepara la carpeta del segundo corrector: entregas codificadas, rúbrica y datos de referencia.

Usa la clave solo para localizar los datos de partida de cada código (prácticas 3 y 4).
No escribe ni muestra nombres de modelos. Uso: python -X utf8 preparar_neon.py <carpeta>
"""
import json
import re
import shutil
import sys
from pathlib import Path

import equipos_datos as ed
from motor import AQUI, RAIZ, RESULTADOS, soluciones

dest = Path(sys.argv[1])
ref = dest / "referencias"
ref.mkdir(parents=True, exist_ok=True)
cor = AQUI / "correccion"
clave = json.loads((cor / "_clave.json").read_text(encoding="utf8"))


def lee(p):
    return Path(p).read_text(encoding="utf8")


def escribe(nombre, texto):
    (ref / nombre).write_text(texto, encoding="utf8")


# 1. Entregas
agente = lee(cor / "agente.md")
bloques = re.split(r"(?=\n## E\d-\d\d · )", agente)
for n in (1, 2, 3):
    (dest / f"agente_e{n}.md").write_text("".join(b for b in bloques if b.startswith(f"\n## E{n}-")).lstrip(), encoding="utf8")
for f in cor.glob("p*.md"):
    shutil.copy(f, dest / f.name)

# 2. Rúbrica sin la sección sobre los correctores
(dest / "rubrica.md").write_text(lee(AQUI / "rubrica_ciega.md").split("## 3.")[0].rstrip() + "\n", encoding="utf8")

# 3. Material que recibieron los modelos
escribe("p1.md", ed.leer("01_presentacion_empresa.md"))
escribe("p2.md", ed.leer("03_politica_uso_ia.md") + "\n\n" + ed.leer("02_politica_seguridad_informacion.md"))
p3, p4 = [], []
for letra in "ABCDEFGH":
    m = RESULTADOS / clave[f"p3_cuaderno-{letra}"] / "e3_pmo_copilot"
    d = json.loads(lee(m / "evals/experimentos_p3.json"))
    for k in ("modelo", "motor", "equipo"):
        d.pop(k, None)
    if isinstance(d["temperatura"], str):
        d["temperatura"] = "sin medir"
    p3.append(f"## p3_cuaderno-{letra}\n```json\n{json.dumps(d, ensure_ascii=False, indent=1)}\n```")
    m = RESULTADOS / clave[f"p4_evaluacion-{letra}"] / "e1_devassist"
    r1, r2 = (json.loads(lee(m / f"evals/respuestas_{v}.json")) for v in ("v1", "v2"))
    media = [round(sum(f["curso"] for f in r) / len(r), 2) for r in (r1, r2)]
    p4.append(f"## p4_evaluacion-{letra}\nCobertura de palabras clave: v1={media[0]}, v2={media[1]}\n\n" + "\n\n".join(
        f"### {a['id']} · {a['entrada']}\nEsperado: {a['esperado']}\nv1: {a['respuesta'][:500]}\nv2: {b['respuesta'][:500]}" for a, b in list(zip(r1, r2))[::2][:5]))
escribe("p3.md", "# Mediciones que recibió cada entrega\n\n" + "\n\n".join(p3))
escribe("p4.md", "# Respuestas que tenía que evaluar cada entrega\n\nCada entrega evaluaba las suyas. Las respuestas se le mostraron cortadas a 500 caracteres.\n\n" + "\n\n".join(p4))
equipo = "e2_infrapilot"
prueba = "\n\n".join(f"{c['id']} · {c['entrada']}\nRecupera: " + "; ".join(t.referencia for t in ed.buscar(equipo, c["entrada"], 3)) for c in ed.golden(equipo)[:5])
escribe("p5.md", ed.documentos(equipo) + "\n\n## Prueba de concepto (troceado por secciones, k=3)\n" + prueba
        + "\n\n## Datos del troceado\n12 documentos dan 76 trozos por secciones (máximo de unos 1.000 caracteres) y 44 por caracteres (800 con solape de 100), que cortan tablas y apartados por la mitad.")
r = json.loads(lee(soluciones("sesion_06_embeddings_busqueda") / "practica/e3_pmo_copilot/docs/resultados_comparativa.json"))["resultados"]
tabla = {c: {k: v for k, v in d.items() if k != "filas"} for c, d in r.items()}
detalle = [dict(config=c, **{k: f[k] for k in ("id", "tipo", "fuente", "top3")}) for c, d in r.items() for f in d["filas"] if not f.get("hit1") and f.get("fuente")][:14]
escribe("p6.json", json.dumps(dict(resumen=tabla, fallos=detalle), ensure_ascii=False, indent=1))
for doc, eq, plantilla in (("p7", "e1_devassist", "ficha_patron_agente"), ("p8", "e3_pmo_copilot", "especificacion_agente")):
    _, esq, ef = ed.herramientas(eq, "lectura")
    lista = "\n".join(f"- {x['function']['name']}: {x['function']['description']}" + (" [con efectos]" if x["function"]["name"] in ef else " [solo lectura]") for x in esq)
    extra = "\n\nTarea: «" + ed.EQUIPOS[eq]["tarea"] + "». Límites reales: 10 pasos, 2 repeticiones, 600 s y contexto de 16.384 tokens." if doc == "p8" else ""
    escribe(f"{doc}.md", "# Herramientas disponibles\n" + lista + extra + "\n\n# Plantilla que había que rellenar\n\n" + lee(RAIZ / f"plantillas/{plantilla}.md"))

shutil.rmtree(RESULTADOS / "lectura", ignore_errors=True)  # la crea ed.herramientas

# 4. Comprobación: ningún nombre de modelo en los ficheros de referencia por código, y nada de la clave
nombres = set(clave.values())
for f in sorted(dest.rglob("*")):
    if f.is_file():
        t = lee(f)
        print(f"{f.relative_to(dest)!s:28} {len(t):7}  identificadores exactos: {sum(n in t for n in nombres)}")
