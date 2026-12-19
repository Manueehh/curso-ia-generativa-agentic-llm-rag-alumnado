"""Pipeline documental de R1 · DevAssist.

Genera informes de revisión de código conformes a la guía de estilo ATL-DES-004:
- Estructura, incumplimientos (``comprobar_estilo``), ejecución de pruebas (``ejecutar_pruebas``),
  métricas AST y trazabilidad los calcula el código.
- El LLM redacta únicamente el resumen ejecutivo (3 líneas) y la explicación de la propuesta
  de refactorización a partir de los hallazgos verificados.
"""

from __future__ import annotations

import ast
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from comun import llm
from equipos.e1_devassist.herramientas import (
    CARPETA_CODIGO,
    comprobar_estilo,
    ejecutar_pruebas,
    leer_fichero,
)

from ...nucleo import (
    JuicioRubrica,
    MetadatosGeneracion,
    RegistroFuente,
    comprobar_trazabilidad_basica,
    extraer_seccion,
    extraer_titulos_h2,
    fecha_iso_actual,
    guardar_salida,
    huella_texto,
    juzgar_documento,
    ruta_fs,
    tabla_trazabilidad,
    veredicto_validacion,
)

CARPETA_EQUIPO = Path(__file__).resolve().parents[1]
CARPETA_ENTRADAS = Path(__file__).resolve().parent / "entradas"
CARPETA_SALIDAS = CARPETA_EQUIPO / "salidas"
NORMATIVA = "datos/atlantica/documentos/04_guia_estilo_python.md (ATL-DES-004 v3.2)"

SECCIONES = [
    "1. Resumen de revisión",
    "2. Incumplimientos de la guía de estilo (ATL-DES-004)",
    "3. Pruebas propuestas y resultado de ejecución",
    "4. Propuesta de refactorización explicada",
    "5. Lista de verificación para Merge Request (ATL-DES-004 §7)",
    "6. Trazabilidad y metadatos",
]

SECCION_NORMA_POR_REGLA = {
    "sintaxis": "ATL-DES-004 §1 (Python 3.12)",
    "longitud": "ATL-DES-004 §1 (máx. 100 caracteres)",
    "import_asterisco": "ATL-DES-004 §1 (ruff F403)",
    "print": "ATL-DES-004 §5 (logging obligatorio)",
    "except_generico": "ATL-DES-004 §5 (sin except genérico)",
    "comparacion_constante": "ATL-DES-004 §1 (ruff E711/E712)",
    "docstring": "ATL-DES-004 §3 (docstring estilo Google)",
    "tipos": "ATL-DES-004 §3 (anotaciones obligatorias)",
    "float_importe": "ATL-DES-004 §4 (Decimal en importes)",
}

ACCION_REFACTOR_POR_REGLA = {
    "sintaxis": "Corregir el error de sintaxis antes de cualquier cambio funcional.",
    "longitud": "Ajustar el formato con black a un máximo de 100 caracteres por línea.",
    "import_asterisco": "Sustituir «import *» por importaciones explícitas de los símbolos usados.",
    "print": "Reemplazar las llamadas a print por «logger = logging.getLogger(__name__)».",
    "except_generico": "Capturar excepciones específicas (o subclases de AtlanticaError) y registrar el fallo.",
    "comparacion_constante": "Reemplazar «== True» / «!= None» / «== None» por «is» / «is not» o la condición booleana directa.",
    "docstring": "Añadir docstrings en español con estilo Google (resumen, Args, Returns, Raises) en cada función pública.",
    "tipos": "Añadir anotaciones de tipo completas en parámetros y retorno de todas las funciones públicas.",
    "float_importe": "Sustituir literales float usados en importes o porcentajes por Decimal y redondear al final con ROUND_HALF_UP.",
}

SISTEMA_REDACCION = (
    "Eres un revisor técnico de Python en Atlántica Logística (guía ATL-DES-004). "
    "Redacta de forma clara y concisa usando EXCLUSIVAMENTE los datos suministrados. "
    "No inventes números de línea, nombres de funciones, reglas ni resultados de pruebas."
)

PROMPT_RESUMEN = (
    "Fichero revisado: {ruta} ({total_lineas} líneas, funciones públicas: {funciones}).\n"
    "Incumplimientos detectados por comprobar_estilo: {num_incumplimientos} ({resumen_reglas}).\n"
    "Resultado real de ejecutar_pruebas: {estado_pruebas} ({resumen_pruebas}).\n"
    "Estado respecto a ATL-DES-004: {veredicto_guia}.\n\n"
    "Escribe un resumen ejecutivo de revisión de EXACTAMENTE tres líneas (sin viñetas ni numeración), "
    "usando únicamente estos datos."
)

PROMPT_REFACTOR = (
    "Fichero: {ruta}.\n"
    "Funciones públicas: {funciones}.\n"
    "Incumplimientos detectados por comprobar_estilo:\n{lista_incumplimientos}\n"
    "Resultado de las pruebas de regresión actuales: {estado_pruebas} ({resumen_pruebas}).\n\n"
    "Explica en un párrafo breve (máximo 5 frases) el orden recomendado para aplicar la refactorización "
    "sin romper el comportamiento actual cubierto por las pruebas. Si hay 0 incumplimientos, indica explícitamente "
    "que el fichero cumple ATL-DES-004 y no requiere refactorización de estilo."
)

HUELLA_PROMPT = huella_texto(SISTEMA_REDACCION + "\n" + PROMPT_RESUMEN + "\n" + PROMPT_REFACTOR)

RUBRICA_JUEZ = """C1 (Fidelidad de incumplimientos):
  0 = Omite incumplimientos detectados por comprobar_estilo o inventa incumplimientos/líneas inexistentes.
  1 = Recoge la mayoría pero con alguna imprecisión menor en el resumen o en la explicación.
  2 = El número, líneas y reglas de incumplimientos coinciden exactamente con comprobar_estilo.
C2 (Veracidad de las pruebas):
  0 = Contradice el resultado real de ejecutar_pruebas o inventa pruebas no ejecutadas.
  1 = Refleja el resultado global pero omite detalles relevantes del resumen de pytest.
  2 = Muestra el código ejecutado y el estado/resumen exacto devuelto por ejecutar_pruebas.
C3 (Calidad y pertinencia de la refactorización):
  0 = Propone cambios no relacionados con los hallazgos o ignora ATL-DES-004.
  1 = Plan correcto pero genérico o poco conectado con el fichero analizado.
  2 = Propuesta concreta, alineada con ATL-DES-004 y coherente con las pruebas de regresión.
C4 (Conformidad y trazabilidad):
  0 = Faltan secciones obligatorias o datos clave sin fuente/huella.
  1 = Estructura completa pero alguna referencia normativa o trazabilidad es incompleta.
  2 = Seis secciones en orden, todas las fuentes verificables y metadatos de modelo y huella presentes."""

HUELLA_RUBRICA = huella_texto(RUBRICA_JUEZ)


# ---------------------------------------------------------------- catálogo de 5 entradas
@dataclass(frozen=True)
class EntradaRevision:
    doc_id: str
    ruta_logica: str
    es_repo_atlantica: bool
    codigo_pruebas: str
    descripcion: str


ENTRADAS_R1: list[EntradaRevision] = [
    EntradaRevision(
        doc_id="DEV-01_tarifas_calculo",
        ruta_logica="tarifas/calculo.py",
        es_repo_atlantica=True,
        descripcion="Módulo heredado real de cálculo de tarifas de transporte (Faro)",
        codigo_pruebas=(
            "from tarifas.calculo import calc, calc_iva, tabla\n\n"
            "def test_minimo_con_recargo_combustible():\n"
            "    assert calc('furgoneta', 10, 100) == 48.38\n\n"
            "def test_envio_con_cliente_nortia():\n"
            "    assert calc('furgoneta', 100, 500, cliente='nortia') == 58.65\n\n"
            "def test_tipo_invalido_y_km_cero():\n"
            "    assert calc('avion', 50, 100) is None\n"
            "    assert calc('furgoneta', 0, 100) is None\n\n"
            "def test_calc_iva_y_tabla():\n"
            "    assert calc_iva(100) == 121.0\n"
            "    assert tabla('furgoneta', [10]) == [(10, 48.38)]\n"
        ),
    ),
    EntradaRevision(
        doc_id="DEV-02_tarifas_descuentos",
        ruta_logica="tarifas/descuentos.py",
        es_repo_atlantica=True,
        descripcion="Módulo heredado real de descuentos comerciales por cliente",
        codigo_pruebas=(
            "from tarifas.descuentos import descuento_cliente\n\n"
            "def test_clientes_conocidos_sin_sensibilidad_mayusculas():\n"
            "    assert descuento_cliente('Nortia') == 0.12\n"
            "    assert descuento_cliente('frescamar') == 0.08\n"
            "    assert descuento_cliente('HOGARPLUS') == 0.04\n\n"
            "def test_cliente_desconocido_o_nulo():\n"
            "    assert descuento_cliente('inexistente') == 0\n"
            "    assert descuento_cliente(None) == 0\n"
        ),
    ),
    EntradaRevision(
        doc_id="DEV-03_envios_resumen",
        ruta_logica="entradas/envios_resumen.py",
        es_repo_atlantica=False,
        descripcion="Módulo auxiliar heredado de envíos asegurados con múltiples incumplimientos",
        codigo_pruebas=(
            "from envios_resumen import coste_envio_asegurado, resumen_lote\n\n"
            "def test_coste_sin_y_con_seguro():\n"
            "    assert coste_envio_asegurado(100.0, False) == 100.0\n"
            "    assert coste_envio_asegurado(100.0, True) == 101.5\n"
            "    assert coste_envio_asegurado(0) is None\n\n"
            "def test_resumen_lote_ignora_no_numericos():\n"
            "    assert resumen_lote([10, '20.5', 'error']) == 30.5\n"
        ),
    ),
    EntradaRevision(
        doc_id="DEV-04_validacion_clientes",
        ruta_logica="entradas/validacion_clientes.py",
        es_repo_atlantica=False,
        descripcion="Módulo de control limpio que cumple íntegramente ATL-DES-004 (0 incumplimientos)",
        codigo_pruebas=(
            "from decimal import Decimal\n"
            "import pytest\n"
            "from validacion_clientes import calcular_importe_neto\n\n"
            "def test_descuentos_validos():\n"
            "    assert calcular_importe_neto(Decimal('100.00'), 'oro') == Decimal('88.00')\n"
            "    assert calcular_importe_neto(Decimal('100.00'), 'desconocido') == Decimal('100.00')\n\n"
            "def test_importe_negativo_lanza_error():\n"
            "    with pytest.raises(ValueError):\n"
            "        calcular_importe_neto(Decimal('-1.00'), 'oro')\n"
        ),
    ),
    EntradaRevision(
        doc_id="DEV-05_facturacion_recargos",
        ruta_logica="entradas/facturacion_recargos.py",
        es_repo_atlantica=False,
        descripcion="Módulo de recargos de facturación con incumplimientos mixtos (float, == None, longitud, docstring)",
        codigo_pruebas=(
            "from decimal import Decimal\n"
            "import pytest\n"
            "from facturacion_recargos import aplicar_recargo_entrega\n\n"
            "def test_recargo_nocturno_e_islas():\n"
            "    assert aplicar_recargo_entrega(Decimal('100.00'), nocturno=True) == Decimal('115.00')\n"
            "    assert aplicar_recargo_entrega(Decimal('100.00'), False, 'zona_islas') == Decimal('112.50')\n\n"
            "def test_base_negativa():\n"
            "    with pytest.raises(ValueError):\n"
            "        aplicar_recargo_entrega(Decimal('-5.00'))\n"
        ),
    ),
]


@dataclass
class DatosRevision:
    doc_id: str
    ruta_logica: str
    fichero_fuente: str
    total_lineas: int
    funciones_publicas: list[str]
    incumplimientos: list[dict[str, Any]]
    codigo_pruebas: str
    resultado_pruebas: dict[str, Any]
    meta: MetadatosGeneracion
    registros: list[RegistroFuente] = field(default_factory=list)


def leer_entrada(entrada: EntradaRevision) -> tuple[str, str]:
    """Devuelve ``(codigo_fuente, ruta_fuente_relativa)``."""
    if entrada.es_repo_atlantica:
        return leer_fichero(entrada.ruta_logica), f"datos/atlantica/codigo/{entrada.ruta_logica}"
    nombre = Path(entrada.ruta_logica).name
    ruta = CARPETA_ENTRADAS / nombre
    return ruta_fs(ruta).read_text(encoding="utf-8"), f"documental/entradas/{nombre}"


def analizar_ast(codigo: str) -> tuple[int, list[str]]:
    """Cuenta líneas y extrae funciones públicas de primer nivel."""
    lineas = len(codigo.splitlines())
    try:
        arbol = ast.parse(codigo)
    except SyntaxError:
        return lineas, []
    funciones = [n.name for n in arbol.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("_")]
    return lineas, funciones


def ejecutar_pruebas_entrada(entrada: EntradaRevision, codigo_fuente: str) -> dict[str, Any]:
    """Ejecuta las pruebas propuestas en un directorio temporal aislado."""
    if entrada.es_repo_atlantica:
        return ejecutar_pruebas(entrada.codigo_pruebas)
    with tempfile.TemporaryDirectory() as temporal:
        copia = Path(temporal) / "repo"
        shutil.copytree(CARPETA_CODIGO, copia)
        nombre_mod = Path(entrada.ruta_logica).name
        (copia / nombre_mod).write_text(codigo_fuente, encoding="utf-8")
        (copia / "test_generado.py").write_text(entrada.codigo_pruebas, encoding="utf-8")
        proceso = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "test_generado.py", "-p", "no:cacheprovider"],
            cwd=copia, capture_output=True, text=True, timeout=60,
        )
    salida = (proceso.stdout + proceso.stderr).strip()
    lineas = [linea for linea in salida.splitlines() if linea.strip()]
    return {"exito": proceso.returncode == 0, "resumen": lineas[-1] if lineas else "", "salida": salida[-2000:]}


def preparar_datos(entrada: EntradaRevision) -> DatosRevision:
    """Ejecuta la fase determinista (lectura, AST, comprobar_estilo y ejecutar_pruebas)."""
    codigo, fuente = leer_entrada(entrada)
    total_lineas, funciones = analizar_ast(codigo)
    incumplimientos = comprobar_estilo(codigo)
    pruebas = ejecutar_pruebas_entrada(entrada, codigo)
    meta = MetadatosGeneracion(
        documento_id=entrada.doc_id,
        reto="R1 · DevAssist",
        normativa=NORMATIVA,
        modelo_redaccion=llm.MODELO_CHAT,
        huella_prompt=HUELLA_PROMPT,
        fecha_generacion=fecha_iso_actual(),
        fuentes_entrada=[fuente],
    )
    herramienta_lectura = "leer_fichero" if entrada.es_repo_atlantica else "lectura_entrada"
    registros = [
        RegistroFuente("Tamaño del fichero", f"{total_lineas} líneas", fuente, "ATL-DES-004 §7", herramienta_lectura),
        RegistroFuente("Funciones públicas", ", ".join(funciones) or "ninguna", fuente, "ATL-DES-004 §3", "ast.parse"),
        RegistroFuente("Total de incumplimientos", str(len(incumplimientos)), fuente, "ATL-DES-004 §§1-5", "comprobar_estilo"),
        RegistroFuente("Resultado de pruebas", f"{'PASS' if pruebas['exito'] else 'FAIL'} ({pruebas['resumen']})",
                       fuente, "ATL-DES-004 §6", "ejecutar_pruebas"),
    ]
    for inc in incumplimientos:
        registros.append(RegistroFuente(
            dato=f"Incumplimiento L{inc['linea']} ({inc['regla']})",
            valor=inc["detalle"],
            fichero=fuente,
            seccion=SECCION_NORMA_POR_REGLA.get(inc["regla"], "ATL-DES-004"),
            herramienta="comprobar_estilo",
        ))
    return DatosRevision(
        doc_id=entrada.doc_id,
        ruta_logica=entrada.ruta_logica,
        fichero_fuente=fuente,
        total_lineas=total_lineas,
        funciones_publicas=funciones,
        incumplimientos=incumplimientos,
        codigo_pruebas=entrada.codigo_pruebas,
        resultado_pruebas=pruebas,
        meta=meta,
        registros=registros,
    )


def redactar_con_llm(datos: DatosRevision) -> tuple[str, str]:
    """Pide al LLM únicamente el resumen (3 líneas) y la explicación del plan de refactorización."""
    conteo_reglas: dict[str, int] = {}
    for inc in datos.incumplimientos:
        conteo_reglas[inc["regla"]] = conteo_reglas.get(inc["regla"], 0) + 1
    resumen_reglas = ", ".join(f"{r}: {n}" for r, n in sorted(conteo_reglas.items())) or "ninguno"
    estado_pruebas = "PASS" if datos.resultado_pruebas["exito"] else "FAIL"
    veredicto_guia = "Conforme con ATL-DES-004" if not datos.incumplimientos else "No conforme con ATL-DES-004"

    prompt_res = PROMPT_RESUMEN.format(
        ruta=datos.ruta_logica,
        total_lineas=datos.total_lineas,
        funciones=", ".join(datos.funciones_publicas) or "ninguna",
        num_incumplimientos=len(datos.incumplimientos),
        resumen_reglas=resumen_reglas,
        estado_pruebas=estado_pruebas,
        resumen_pruebas=datos.resultado_pruebas["resumen"],
        veredicto_guia=veredicto_guia,
    )
    resumen = llm.chat(prompt_res, sistema=SISTEMA_REDACCION, temperatura=0.0)

    lista_inc = "\n".join(
        f"- Línea {i['linea']} [{i['regla']}]: {i['detalle']} ({SECCION_NORMA_POR_REGLA.get(i['regla'], 'ATL-DES-004')})"
        for i in datos.incumplimientos
    ) or "- Ningún incumplimiento detectado."
    prompt_ref = PROMPT_REFACTOR.format(
        ruta=datos.ruta_logica,
        funciones=", ".join(datos.funciones_publicas) or "ninguna",
        lista_incumplimientos=lista_inc,
        estado_pruebas=estado_pruebas,
        resumen_pruebas=datos.resultado_pruebas["resumen"],
    )
    explicacion = llm.chat(prompt_ref, sistema=SISTEMA_REDACCION, temperatura=0.0)
    return resumen.strip(), explicacion.strip()


def ensamblar_documento(datos: DatosRevision, resumen: str, explicacion_refactor: str) -> str:
    """Construye el informe de revisión en Markdown según ATL-DES-004."""
    estado_pruebas = "PASS" if datos.resultado_pruebas["exito"] else "FAIL"
    if datos.incumplimientos:
        filas_inc = [
            f"Se han detectado **{len(datos.incumplimientos)} incumplimientos** mediante `comprobar_estilo` sobre `{datos.fichero_fuente}`.",
            "",
            "| Línea | Regla | Detalle | Referencia normativa | Fuente |",
            "| ---: | --- | --- | --- | --- |",
        ]
        for inc in datos.incumplimientos:
            norma = SECCION_NORMA_POR_REGLA.get(inc["regla"], "ATL-DES-004")
            filas_inc.append(
                f"| {inc['linea']} | `{inc['regla']}` | {inc['detalle']} | {norma} | `{datos.fichero_fuente}:L{inc['linea']}` (`comprobar_estilo`) |"
            )
        seccion_inc = "\n".join(filas_inc)
    else:
        seccion_inc = (
            f"Sin incumplimientos detectados (**0 incumplimientos**) por `comprobar_estilo` sobre `{datos.fichero_fuente}`."
        )

    seccion_pruebas = "\n".join([
        f"- **Estado:** `{estado_pruebas}` (`ejecutar_pruebas`)",
        f"- **Resumen pytest:** `{datos.resultado_pruebas['resumen']}`",
        "",
        "```python",
        datos.codigo_pruebas.rstrip(),
        "```",
    ])

    reglas_unicas = sorted({i["regla"] for i in datos.incumplimientos})
    if reglas_unicas:
        acciones_md = "\n".join(
            f"- **{r}** ({SECCION_NORMA_POR_REGLA.get(r, 'ATL-DES-004')}): {ACCION_REFACTOR_POR_REGLA.get(r, 'Corregir según guía.')}"
            for r in reglas_unicas
        )
    else:
        acciones_md = "- No se requieren cambios de estilo: el módulo ya cumple `ATL-DES-004`."
    seccion_refactor = f"{acciones_md}\n\n**Explicación del orden de refactorización:**\n\n{explicacion_refactor}"

    mr_tamano = "✅" if datos.total_lineas <= 400 else "❌"
    mr_pruebas = "✅" if datos.resultado_pruebas["exito"] else "❌"
    mr_estilo = "✅" if not datos.incumplimientos else "❌"
    seccion_mr = "\n".join([
        "| Requisito ATL-DES-004 §7 | Estado | Detalle |",
        "| --- | --- | --- |",
        f"| Tamaño ≤ 400 líneas | {mr_tamano} | {datos.total_lineas} líneas en `{datos.ruta_logica}` |",
        f"| Pruebas pytest en verde | {mr_pruebas} | {estado_pruebas} · `{datos.resultado_pruebas['resumen']}` |",
        f"| Sin incumplimientos de estilo | {mr_estilo} | {len(datos.incumplimientos)} incumplimientos (`comprobar_estilo`) |",
        "| Aprobación humana de MR | ⏳ Pendiente | Requerida aprobación de otra persona del equipo antes de fusionar |",
    ])

    partes = [
        f"# Informe de revisión de código · `{datos.ruta_logica}`",
        f"## {SECCIONES[0]}\n\n{resumen}",
        f"## {SECCIONES[1]}\n\n{seccion_inc}",
        f"## {SECCIONES[2]}\n\n{seccion_pruebas}",
        f"## {SECCIONES[3]}\n\n{seccion_refactor}",
        f"## {SECCIONES[4]}\n\n{seccion_mr}",
        f"## {SECCIONES[5]}\n\n{tabla_trazabilidad(datos.registros, datos.meta)}",
    ]
    return "\n\n".join(partes) + "\n"


def comprobaciones_revision(documento: str, datos: DatosRevision) -> list[dict[str, Any]]:
    """Cinco comprobaciones deterministas específicas del informe de revisión ATL-DES-004."""
    titulos = extraer_titulos_h2(documento)
    c1 = {
        "comprobacion": "secciones_atl_des_004",
        "ok": titulos == SECCIONES,
        "detalle": f"{len(titulos)}/{len(SECCIONES)} secciones en orden",
    }

    sec2 = extraer_seccion(documento, SECCIONES[1])
    if datos.incumplimientos:
        faltan_inc = [
            f"L{i['linea']}:{i['regla']}"
            for i in datos.incumplimientos
            if not re.search(rf"\|\s*{i['linea']}\s*\|\s*`{re.escape(i['regla'])}`\s*\|", sec2)
        ]
        conteo_ok = f"**{len(datos.incumplimientos)} incumplimientos**" in sec2
        c2_ok = conteo_ok and not faltan_inc
        c2_det = f"{len(datos.incumplimientos)} incumplimientos verificados" if c2_ok else f"Faltan: {', '.join(faltan_inc) or 'conteo'}"
    else:
        c2_ok = "0 incumplimientos" in sec2
        c2_det = "0 incumplimientos confirmados" if c2_ok else "No indica explícitamente 0 incumplimientos"
    c2 = {"comprobacion": "incumplimientos_completos", "ok": c2_ok, "detalle": c2_det}

    sec3 = extraer_seccion(documento, SECCIONES[2])
    estado_esp = "PASS" if datos.resultado_pruebas["exito"] else "FAIL"
    resumen_esp = datos.resultado_pruebas["resumen"]
    c3_ok = f"`{estado_esp}`" in sec3 and (not resumen_esp or resumen_esp in sec3)
    c3 = {"comprobacion": "resultado_pruebas", "ok": c3_ok, "detalle": f"{estado_esp} · {resumen_esp}"}

    c4 = comprobar_trazabilidad_basica(documento, datos.registros, datos.meta)
    lineas_citadas = [int(n) for n in re.findall(r":L(\d+)`", sec2)]
    fuera_rango = [n for n in lineas_citadas if not (1 <= n <= datos.total_lineas)]
    if fuera_rango:
        c4["ok"] = False
        c4["detalle"] = f"Líneas fuera de rango (1..{datos.total_lineas}): {fuera_rango}"

    sec1 = extraer_seccion(documento, SECCIONES[0])
    lineas_res = [l for l in sec1.splitlines() if l.strip()]
    sec4 = extraer_seccion(documento, SECCIONES[3])
    # Comprueba que las líneas mencionadas en prosa existan dentro del fichero
    lineas_prosa = [int(m) for m in re.findall(r"\bl[ií]neas?\s+(\d+)\b", sec1 + "\n" + sec4, flags=re.IGNORECASE)]
    lineas_inexistentes = [n for n in lineas_prosa if not (1 <= n <= datos.total_lineas)]
    c5_ok = len(lineas_res) == 3 and not lineas_inexistentes
    detalle_c5 = f"{len(lineas_res)} líneas en resumen"
    if lineas_inexistentes:
        detalle_c5 += f"; líneas inexistentes citadas: {lineas_inexistentes}"
    c5 = {"comprobacion": "resumen_y_fidelidad", "ok": c5_ok, "detalle": detalle_c5}

    return [c1, c2, c3, c4, c5]


def datos_para_juez(datos: DatosRevision) -> str:
    inc = [f"L{i['linea']} {i['regla']}: {i['detalle']}" for i in datos.incumplimientos]
    return (
        f"Fichero: {datos.fichero_fuente} ({datos.total_lineas} líneas)\n"
        f"Funciones públicas: {datos.funciones_publicas}\n"
        f"Incumplimientos comprobar_estilo ({len(inc)}): {inc or ['ninguno']}\n"
        f"Resultado ejecutar_pruebas: exito={datos.resultado_pruebas['exito']}, resumen={datos.resultado_pruebas['resumen']!r}"
    )


def ejecutar_pipeline_entrada(entrada: EntradaRevision, *, carpeta_salidas: Path = CARPETA_SALIDAS,
                              con_juez: bool = True) -> dict[str, Any]:
    """Ejecuta extracción/herramientas → redacción LLM → guardado en ``salidas/`` → validación."""
    datos = preparar_datos(entrada)
    resumen, explicacion = redactar_con_llm(datos)
    documento = ensamblar_documento(datos, resumen, explicacion)
    ruta_md = guardar_salida(carpeta_salidas, entrada.doc_id, documento, datos.meta, datos.registros)
    # Validamos exactamente el documento persistido en salidas/
    texto_guardado = ruta_fs(ruta_md).read_text(encoding="utf-8")
    filas = comprobaciones_revision(texto_guardado, datos)
    juicio: JuicioRubrica | None = juzgar_documento(texto_guardado, datos_para_juez(datos), RUBRICA_JUEZ) if con_juez else None
    veredicto = veredicto_validacion(filas, juicio)
    return {
        "doc_id": entrada.doc_id,
        "ruta": str(ruta_md.relative_to(CARPETA_EQUIPO).as_posix()) if carpeta_salidas == CARPETA_SALIDAS else str(ruta_md),
        "fichero_analizado": datos.fichero_fuente,
        "total_lineas": datos.total_lineas,
        "num_incumplimientos": len(datos.incumplimientos),
        "pruebas_exito": datos.resultado_pruebas["exito"],
        "pruebas_resumen": datos.resultado_pruebas["resumen"],
        "comprobaciones": filas,
        "juicio": juicio.model_dump() | {"total": juicio.total} if juicio else None,
        "veredicto": veredicto,
        "modelo_redaccion": datos.meta.modelo_redaccion,
        "huella_prompt": datos.meta.huella_prompt,
        "huella_rubrica": HUELLA_RUBRICA,
    }


def ejecutar_lote(*, carpeta_salidas: Path = CARPETA_SALIDAS, con_juez: bool = True) -> list[dict[str, Any]]:
    return [ejecutar_pipeline_entrada(e, carpeta_salidas=carpeta_salidas, con_juez=con_juez) for e in ENTRADAS_R1]
