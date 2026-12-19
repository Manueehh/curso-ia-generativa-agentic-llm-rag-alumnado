"""Audita el lote guardado sin regenerarlo ni contactar con Ollama."""
import json

from pipeline import ACTAS, SAL, ORIGEN, PREVIO, Juicio, leer, sha


def comprobar(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def verificar():
    registros = json.loads(leer(SAL / "validacion.json"))
    fuentes = {r.name: r for r in [*ACTAS, ORIGEN, PREVIO]}
    comprobar(len({r["fecha"] for r in registros}) == len(registros) == len(ACTAS), "Lote incompleto")
    for r in registros:
        fecha = r["fecha"]
        doc = leer(SAL / (fecha + ".md"))
        comprobar(sha(doc) == r["documento"], f"Documento alterado {fecha}")
        comprobar(len(r["reglas"]) == 8 and all(r["reglas"].values()), f"Fallo de integridad {fecha}")
        for nombre, huella in r["fuentes"].items():
            comprobar(sha(leer(fuentes[nombre])) == huella, f"Fuente modificada {nombre}")
        for tipo in ("generacion", "juez"):
            clave = r[tipo]
            registro = json.loads(leer(SAL / "llm" / (clave[:12] + ".json")))
            pedido = registro["pedido"]
            comprobar(sha(json.dumps(pedido, sort_keys=True)) == clave, f"Solicitud alterada {fecha}")
            if tipo == "juez":
                comprobar(pedido["prompt"].endswith("\nDOCUMENTO\n" + doc), f"Versión incorrecta {fecha}")
                juicio = Juicio.model_validate(registro["respuesta"])
                comprobar(dict(nota=juicio.nota, **juicio.model_dump()) == r["juicio"], f"Juicio diferente {fecha}")
            else:
                comprobar(clave in doc and pedido["modelo"] in doc, f"Metadatos ausentes {fecha}")
        print(fecha, "OK")


if __name__ == "__main__":
    verificar()

