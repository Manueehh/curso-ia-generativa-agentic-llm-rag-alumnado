"""Ejecutar con python -m sesion_12_documentacion.ejercicios_pipeline.pipeline."""
import argparse
import json
import time
from .s12_ej3_validacion import validar, muestra_revision, comprobaciones, RUBRICA

from .s12_ej1_extraccion import ACTAS, SAL, Acta, extraer, guardar, leer, huella
from .s12_ej2_generacion import generar


def producir(ruta, comparar=False):
    inicio = time.perf_counter()
    dia = ruta.name[:10]
    carpeta = SAL / dia
    origen = SAL / "original" / (dia + ".json")
    borrador = Acta.model_validate(json.loads(leer(origen))["acta"]) if comparar else None
    datos = extraer(ruta, borrador)
    datos["modo"] = "borrador original normalizado" if comparar else "extracción nueva"
    guardar(carpeta / "acta.json", datos)
    intermedio = time.perf_counter()
    doc, registro = generar(carpeta / "acta.json")
    (carpeta / "informe.md").write_text(doc, encoding="utf8")
    registro.update(documento=huella(doc), segundos_extraccion=round(intermedio-inicio, 3),
                    segundos_generacion=round(time.perf_counter()-intermedio, 3))
    guardar(carpeta / "generacion.json", registro)
    print(dia, len(datos["acciones"]), registro["frase"], flush=True)


def verificar(carpeta, ruta):
    a = json.loads(leer(carpeta / "acta.json"))
    g = json.loads(leer(carpeta / "generacion.json"))
    r = json.loads(leer(carpeta / "validacion.json"))
    doc = leer(carpeta / "informe.md")
    prompt = RUBRICA + "\nACTA\n" + leer(ruta) + "\nINFORME\n" + doc
    controles = comprobaciones(doc, a, ruta)
    controles["version"] = huella(doc) == g["documento"] == r["documento"]
    if (not all(controles.values()) or controles != r["reglas"]
            or huella(prompt) != r["prompt"] or huella(g["prompt"]) != g["huella"]):
        raise ValueError(f"Resultados inconsistentes para {ruta.name}")
    print(a["fecha"], "OK", len(controles))
    return r


def ejecutar(comparar=False, solo_validar=False, verificar_lote=False):
    inicio = time.perf_counter()
    resultados = {}
    for ruta in sorted(ACTAS.glob("*.md")):
        dia = ruta.name[:10]
        if verificar_lote:
            resultados[dia] = verificar(SAL / dia, ruta)
            continue
        if not solo_validar:
            producir(ruta, comparar)
        resultados[dia] = validar(SAL / dia)
    if not resultados:
        raise FileNotFoundError(ACTAS)
    guardar(SAL / "lote.json", dict(
        operacion="verificar" if verificar_lote else "validar" if solo_validar else "generar y validar",
        segundos_operacion=round(time.perf_counter()-inicio, 2),
        muestra_20=muestra_revision(list(resultados), 20),
        revision_obligatoria=[d for d, r in resultados.items() if r["estado"] != "APTO"],
        informes={d: r["documento"] for d, r in resultados.items()}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group()
    opciones.add_argument("--comparar", action="store_true", help="Reutilizar borradores de original.py")
    opciones.add_argument("--solo-validar", action="store_true", help="Evaluar sin regenerar Markdown")
    opciones.add_argument("--verificar", action="store_true", help="Comprobar el lote sin llamar al modelo")
    args = parser.parse_args()
    ejecutar(args.comparar, args.solo_validar, args.verificar)

