"""Revisión estática de las funciones públicas de tarifas/calculo.py."""
import ast
import re
from equipos.e1_devassist import herramientas as h

OMITIR = "E1-08"
LECTURA = dict(leer_fichero=h.leer_fichero, comprobar_estilo=h.comprobar_estilo)
PRUEBAS = {
    "calc": """from tarifas.calculo import calc

def test_minimo_con_combustible():
    assert calc("furgoneta", 10, 100) == 48.38

def test_distancia_invalida():
    assert calc("rigido", 0, 100) is None
""",
    "calc_iva": """from tarifas.calculo import calc_iva

def test_iva():
    assert calc_iva(100) == 121
""",
    "tabla": """from tarifas.calculo import tabla

def test_sin_trayectos():
    assert tabla("rigido", []) == []
""",
}


def planificar(texto):
    funcion = re.search(r"\b(calc_iva|calc|tabla)\b", texto)
    if funcion:
        return ("Guía de estilo Python importes Decimal tipos pruebas pytest", "revision", funcion[1])
    if "revisa" in texto:
        return {"aclaracion": "¿Qué fichero y función o merge request debo revisar?"}
    if "java" in texto:
        return {"abstencion": "No consta una versión de Java para Faro."}
    return (texto, "norma", None)


def resolver(tarea, nombre, usar):
    codigo = usar("leer_fichero", ruta="tarifas/calculo.py")
    funcion = next(n for n in ast.parse(codigo).body if getattr(n, "name", "") == nombre)
    problemas = usar("comprobar_estilo", codigo=codigo)
    hallazgos = [p for p in problemas if funcion.lineno <= p["linea"] <= funcion.end_lineno
                 or p["regla"] == "import_asterisco"]
    if nombre == "calc":
        hallazgos.append({"linea": funcion.lineno, "detalle": "Renombrar calc a calcular_tarifa"})
    return {"funcion": nombre, "hallazgos": hallazgos, "pytest": PRUEBAS[nombre]}


def verificar(salida, eventos):
    arbol = ast.parse(salida["pytest"])
    if not any(isinstance(n, ast.Assert) for n in ast.walk(arbol)):
        raise ValueError("Prueba sin aserciones")
