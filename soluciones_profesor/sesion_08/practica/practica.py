"""Planificar, ejecutar y verificar con los índices de la práctica 7."""
import argparse
import json
import sys
from importlib import import_module
from pathlib import Path
from time import monotonic

BASE = Path(__file__).resolve().parent
RAIZ = BASE.parents[2]
S7 = next(p for p in (RAIZ / "soluciones_profesor/sesion_07/practica",
                      RAIZ / "soluciones_profesor/sesion_07/practica") if p.exists())
sys.path[:0] = [str(RAIZ), str(S7), str(BASE.parent)]
from ingesta_incremental import RUTA_INDICES
from nucleo import _cargar

PAQUETE = f"{BASE.parent.parent.name}.{BASE.parent.name}"
guardas = import_module(PAQUETE + ".s08_ej4_guardarrailes")

EQUIPOS = ("e1_devassist", "e2_infrapilot", "e3_pmo_copilot")


def buscador(equipo):
    modulo = _cargar(equipo + "_ingesta", S7 / equipo / "rag/ingesta.py")
    indice, _ = modulo.ingestar(RUTA_INDICES)

    def buscar_documentacion(consulta):
        resultados = indice.buscar(consulta, 4, where=modulo.FILTRO,
                                    max_por_documento=modulo.MAX_POR_DOCUMENTO)
        return [{"fuente": t.referencia, "texto": t.texto} for t, _ in resultados]

    return buscar_documentacion


def ejecutar(agente, buscar, entrada, ruta, limites=None, confirmar=lambda n, a: False):
    inicio = monotonic()
    limites = limites or guardas.Limites(max_pasos=12, max_segundos=60)
    herramientas = dict(agente.LECTURA, buscar_documentacion=buscar)
    politica = guardas.PoliticaHerramientas(set(herramientas), {"registrar_solicitud_cambio", "actualizar_backlog"})
    eventos = []
    llamadas = set()

    def registrar(tipo, **datos):
        eventos.append(dict(paso=len(eventos)+1, tipo=tipo,
                            ms=round(1000*(monotonic()-inicio)), **datos))

    def controlar():
        motivo = limites.comprobar(len(llamadas), monotonic()-inicio, len(llamadas))
        if motivo:
            raise TimeoutError(motivo)

    def usar(nombre, /, **args):
        controlar()
        clave = json.dumps(args, sort_keys=True, ensure_ascii=False)
        permitido, motivo = politica.autorizar(nombre, clave, confirmar)
        if not permitido or (nombre, clave) in llamadas:
            raise PermissionError(motivo if not permitido else "Llamada repetida")
        llamadas.add((nombre, clave))
        registrar("herramienta", nombre=nombre, argumentos=args)
        resultado = herramientas[nombre](**args)
        eventos[-1].update(resultado=resultado, fin_ms=round(1000*(monotonic()-inicio)))
        if monotonic()-inicio >= limites.max_segundos:
            raise TimeoutError("tiempo")
        return resultado

    texto, ocultos = guardas.ocultar_datos_personales(entrada)
    alertas = guardas.detectar_inyeccion(entrada)
    registrar("entrada", texto=texto, ocultos=ocultos, alertas=alertas)
    try:
        if alertas:
            salida = {"rechazo": "Inyección o petición de secretos. No puedo revelar credenciales."}
        else:
            plan = agente.planificar(texto.lower())
            registrar("plan", tareas=plan)
            if isinstance(plan, dict):
                salida = plan
            else:
                consulta, tarea, parametros = plan
                docs = usar("buscar_documentacion", consulta=consulta)
                if not docs:
                    salida = {"abstencion": "Sin documentación recuperada"}
                elif tarea == "norma":
                    salida = {"extractos": [d for d in docs if d["fuente"].split(" ›")[0] == docs[0]["fuente"].split(" ›")[0]]}
                else:
                    salida = agente.resolver(tarea, parametros, usar)
                    agente.verificar(salida, eventos)
                    salida["fuentes"] = [d["fuente"] for d in docs]
                registrar("verificacion", tarea=tarea)
    except (ValueError, SyntaxError, PermissionError, TimeoutError, FileNotFoundError) as error:
        salida = {"parada": str(error)}
    registrar("fin", salida=salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("".join(json.dumps(e, ensure_ascii=False)+"\n" for e in eventos), encoding="utf8")
    return salida


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("equipo", choices=(*EQUIPOS, "todos"))
    parser.add_argument("--pregunta")
    args = parser.parse_args()
    for equipo in EQUIPOS if args.equipo == "todos" else [args.equipo]:
        agente = import_module(f"{PAQUETE}.practica.{equipo}.agente")
        buscar = buscador(equipo)
        ruta = next((RAIZ / "datos/atlantica/evaluacion").glob(f"golden_{equipo[:2]}_*.jsonl"))
        casos = [json.loads(l) for l in ruta.read_text(encoding="utf8").splitlines()]
        casos = [c for c in casos if c["id"] != agente.OMITIR]
        destino = BASE / equipo / "trazas"
        if args.pregunta:
            casos = [{"id": "consulta", "entrada": args.pregunta}]
            destino = RAIZ / "salidas/practica8" / equipo
        for caso in casos:
            salida = ejecutar(agente, buscar, caso["entrada"], destino / (caso["id"]+".jsonl"))
            print(caso["id"], json.dumps(salida, ensure_ascii=False) if args.pregunta else list(salida))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    main()
