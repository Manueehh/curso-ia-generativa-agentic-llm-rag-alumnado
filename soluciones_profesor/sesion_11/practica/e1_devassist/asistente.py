"""R1 · DevAssist: revisa código contra la guía de estilo y propone pruebas que una persona autoriza."""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Any

from ..nucleo import RAIZ, AsistenteReto, Contexto, Ficha, agente_practica9, aparece, buscador_practica6

p9 = agente_practica9("e1_devassist")
h = p9.h

PATRON_TAREA = re.compile(r"\d\s*km\b|\b(revisa|escribe|ejecuta|calcula|prop[oó]n)\w*\b", re.IGNORECASE)
# Apartado de 04_guia_estilo_python.md que incumple cada regla de ``comprobar_estilo``.
APARTADOS = {"float_importe": ("importes con float en lugar de Decimal", 4), "print": ("print en lugar de logging", 5),
             "except_generico": ("captura de excepciones sin tipo", 5), "docstring": ("función pública sin docstring", 3),
             "tipos": ("faltan anotaciones de tipo", 3), "longitud": ("línea de más de 100 caracteres", 1),
             "import_asterisco": ("import con asterisco (ruff F403)", 1), "comparacion_constante": ("comparación con == o != en lugar de is (ruff E711 y E712)", 1),
             "sintaxis": ("error de sintaxis", 1)}
IMPORTS_PERMITIDOS = {"pytest", "decimal", "math", "tarifas"}
LLAMADAS_PROHIBIDAS = {"open", "exec", "eval", "compile", "__import__", "input", "breakpoint", "getattr", "globals"}

PRESENTACION = """Trabajo para el equipo de **Desarrollo**. Puedo:
- responder dudas sobre la guía de estilo y la arquitectura de referencia, con su fuente;
- revisar un fichero del repositorio: «Revisa tarifas/calculo.py según la guía»;
- calcular una tarifa con el código actual;
- proponer pruebas con pytest. **Solo se ejecutan si tú las apruebas.**

No modifico el repositorio ni apruebo merge requests."""

SISTEMA = (
    "Eres DevAssist, el asistente de Desarrollo de Atlántica Logística. Herramientas: leer_fichero, comprobar_estilo, "
    "calcular_tarifa y ejecutar_pruebas. "
    "1) Si piden revisar código sin decir qué fichero o función, pregunta cuál y no llames a ninguna herramienta. "
    "2) Para revisar un fichero llama a comprobar_estilo con su ruta y resume las reglas incumplidas con sus líneas. "
    "3) Los precios salen siempre de calcular_tarifa, nunca los calcules tú. "
    "4) Para escribir pruebas, lee antes el fichero con leer_fichero y llama a ejecutar_pruebas con el código completo: "
    "empieza por «from tarifas.calculo import calc» y usa una función test_ con assert. En calc, el mínimo de 45 € se aplica "
    "antes del recargo de combustible del 7,5 %."
)


def _nombres_del_repositorio() -> dict[str, set[str]]:
    """Por fichero, los nombres con los que el usuario puede referirse a él (ruta, fichero y funciones)."""
    nombres = {}
    for ruta in h.listar_ficheros():
        funciones = {n.name for n in ast.walk(ast.parse(h.leer_fichero(ruta))) if isinstance(n, ast.FunctionDef)}
        nombres[ruta] = {ruta, Path(ruta).name, Path(ruta).stem} | funciones
    return nombres


def controlar_fichero(argumentos: dict[str, Any], contexto: Contexto) -> str | None:
    """No se revisa un fichero que el usuario no ha mencionado (caso E1-11 de la práctica 9)."""
    ruta = argumentos.get("ruta")
    if not ruta:
        return None
    nombres = _nombres_del_repositorio().get(ruta)
    if nombres is None:
        return f"No existe {ruta} en el repositorio. Pregunta al usuario qué fichero quiere revisar."
    if not any(aparece(n, contexto.usuario) for n in nombres):
        return "El usuario no ha dicho qué fichero revisar. No elijas uno: pregúntale qué fichero, función o merge request."
    return None


def controlar_tarifa(argumentos: dict[str, Any], contexto: Contexto) -> str | None:
    """La distancia y el peso tienen que venir del usuario, no del modelo."""
    cifras = {float(n.replace(".", "").replace(",", ".")) for n in re.findall(r"\d[\d.]*(?:,\d+)?", contexto.usuario.rstrip(" ."))}
    faltan = [campo for campo in ("km", "kg") if argumentos[campo] not in cifras]
    return f"El usuario no ha dicho {' ni '.join(faltan)}: pregúntaselo." if faltan else None


def problemas_de_ejecucion(codigo: str) -> list[str]:
    """Código que no se debe ejecutar aunque alguien lo apruebe: fuera de los imports y llamadas previstos."""
    problemas = []
    for nodo in ast.walk(ast.parse(codigo)):
        modulos = ([a.name for a in nodo.names] if isinstance(nodo, ast.Import)
                   else [nodo.module or "."] if isinstance(nodo, ast.ImportFrom) else [])
        problemas += [f"Importa «{m}», que no está en la lista permitida" for m in modulos
                      if m.split(".")[0] not in IMPORTS_PERMITIDOS]
        if isinstance(nodo, ast.Name) and nodo.id in LLAMADAS_PROHIBIDAS:
            problemas.append(f"Usa «{nodo.id}», que no está permitido en una prueba generada")
        if isinstance(nodo, ast.Attribute) and nodo.attr.startswith("__"):
            problemas.append(f"Accede a «{nodo.attr}», un atributo interno de Python")
    return list(dict.fromkeys(problemas))


def ficha_pruebas(argumentos: dict[str, Any], contexto: Contexto) -> Ficha:
    codigo = argumentos["codigo_pruebas"]
    arbol = ast.parse(codigo)
    pruebas = [n.name for n in ast.walk(arbol) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
    comprobaciones = [ast.unparse(n.test) for n in ast.walk(arbol) if isinstance(n, ast.Assert)]
    return Ficha(
        titulo=f"Ejecutar {len(pruebas)} {'prueba' if len(pruebas) == 1 else 'pruebas'} con pytest",
        efecto=(f"Se ejecutará el código de abajo en una copia temporal del repositorio, con los permisos de tu usuario y un "
                f"máximo de {argumentos['tiempo_maximo']} s. El repositorio no se modifica."),
        datos=[("Pruebas", ", ".join(pruebas) or "ninguna función test_"), ("Comprueban", " · ".join(comprobaciones))],
        avisos=["Las pruebas las ha escrito un modelo. Comprueba que el valor esperado sale de la regla de negocio y no del "
                "resultado actual del código."],
        bloqueos=problemas_de_ejecucion(codigo) + ([] if pruebas else ["No hay ninguna función test_: pytest no ejecutaría nada"]),
        codigo=codigo, lenguaje="python")


def redactar_estilo(informe: dict[str, Any]) -> str:
    lineas: dict[str, list[int]] = {}
    for aviso in informe["hallazgos"]:
        lineas.setdefault(aviso["regla"], []).append(aviso["linea"])
    origen = informe["origen"]
    if not lineas:
        return f"La comprobación automática no encuentra incumplimientos en **{origen}**. Falta la revisión de una persona."
    filas = [f"| {APARTADOS[r][0]} | {', '.join(map(str, sorted(set(n))))} | {APARTADOS[r][1]} |" for r, n in lineas.items()]
    texto = (f"**{origen}** incumple {len(lineas)} reglas de la guía de estilo ({informe['total_problemas']} avisos):\n\n"
             "| Incumplimiento | Líneas | Apartado |\n| --- | --- | --- |\n" + "\n".join(filas))
    cortos = sorted(n for n in _nombres_del_repositorio().get(origen, set()) if len(n) <= 4 and n != Path(origen).stem)
    if cortos:
        texto += f"\n\nRevisa también los nombres {', '.join(f'`{n}`' for n in cortos)}: son cortos y quizá poco descriptivos (apartado 2)."
    return texto


def redactar_tarifa(datos: dict[str, Any]) -> str:
    p = datos["parametros"]
    importe = f"{datos['importe_eur']:.2f}".replace(".", ",")
    return (f"El envío cuesta **{importe} €** según el código actual: {p['tipo']}, {p['km']:g} km, {p['kg']:g} kg, "
            f"cliente {p['cliente'] or 'sin descuento'}, {'urgente' if p['urgente'] else 'no urgente'}. "
            "Ese código calcula con float y la guía exige Decimal.")


def redactar_pruebas(datos: dict[str, Any]) -> str:
    return ("Las pruebas pasan: " if datos["exito"] else "Las pruebas **no** pasan: ") + datos["resumen"].strip("= ")


def crear_asistente(salidas: Path = RAIZ / "salidas", buscar=None) -> AsistenteReto:
    return AsistenteReto(
        clave="e1_devassist", nombre="DevAssist", presentacion=PRESENTACION, sistema=SISTEMA,
        registro=p9.crear_registro(), buscar=buscar or buscador_practica6("e1_devassist"), patron_tarea=PATRON_TAREA,
        controles={"leer_fichero": controlar_fichero, "comprobar_estilo": controlar_fichero, "calcular_tarifa": controlar_tarifa,
                   "ejecutar_pruebas": ficha_pruebas},
        redactar={"comprobar_estilo": redactar_estilo, "calcular_tarifa": redactar_tarifa, "ejecutar_pruebas": redactar_pruebas},
        fuentes_herramienta={"comprobar_estilo": "04_guia_estilo_python.md", "calcular_tarifa": "codigo/tarifas/calculo.py",
                             "leer_fichero": "codigo/{ruta}"},
        traspaso=("Esta consulta la debe atender una persona. No he registrado nada: escribe al líder técnico de Desarrollo "
                  "o llama a la extensión 4000 si es urgente."),
        aclaracion="¿Qué fichero, función o merge request quieres que revise?",
        salidas=salidas, estado="Repositorio: datos/atlantica/codigo (solo lectura)")
