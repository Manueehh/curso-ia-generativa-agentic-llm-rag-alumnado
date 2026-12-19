import ast
import re
from equipos.e1_devassist.herramientas import leer_fichero, comprobar_estilo, calcular_tarifa
from ...motor import construir


def analizar(q):
    ruta = re.search(r"[\w/]+\.py", q)
    if "revisa" in q and ruta:
        codigo = leer_fichero(ruta[0])
        return {"reglas": sorted({x["regla"] for x in comprobar_estilo(codigo)}),
                "cortos": [n.name for n in ast.walk(ast.parse(codigo))
                           if isinstance(n, ast.FunctionDef) and len(n.name) <= 4]}
    if "pytest" in q and "calc" in q and "mínimo" in q:
        return {"minimo": calcular_tarifa("furgoneta", 10, 100)}
    viaje = re.search(r"rígido de (\d+) km y ([\d.]+) kg para (\w+)", q)
    if viaje:
        km, kg, cliente = viaje.groups()
        return {"precio": calcular_tarifa("rigido", int(km), int(kg.replace(".", "")),
                                          cliente, "urgente" in q)}
    return {}


def generar(d, error):
    if "reglas" in d:
        if "comparacion_constante" in d["reglas"]:
            return (f"Reglas incumplidas: {d['reglas']}. Nombres poco descriptivos: {d['cortos']}. "
                    "Sustituir == True por la condición directa, != None por is not None y print por logging.")
        return f"Reglas incumplidas: {d['reglas']}. Nombres poco descriptivos: {d['cortos']}"
    if "minimo" in d:
        return ("from tarifas.calculo import calc\n\ndef test_minimo():\n"
                "    assert calc('furgoneta', 10, 100) == 48.38")
    if "precio" in d:
        return f"{d['precio']:.2f} €"
    return "¿Qué fichero, función o merge request quieres revisar?"


def verificar(d, texto):
    if "minimo" in d:
        esperado = ast.parse(texto).body[1].body[0].test.comparators[0].value
        if esperado != d["minimo"]:
            return "El resultado actual difiere del requisito de mínimo más combustible."
    return ""


ejecutar = construir(analizar, generar, verificar)
