"""Pruebas del comprobador de la comparativa de la práctica 10 (``evals/ejecutar_casos_s10.comprobar``)."""

from __future__ import annotations

from evals.ejecutar_casos_s10 import comprobar

E3_02_FECHAS_ISO = """- Lucía | Pedir certificado de correo corporativo | 2026-11-25
- Lucía | Hablar con diseño del portal de empleados | 2026-11-26
- Andrés | Fusionar historias duplicadas de inicio de sesión | 2026-11-26
- Iván | Preparar entorno de pruebas de carga | 2026-11-28
Fuente: 2026-11-24_seguimiento_faro2.md"""


def historia(titulo: str) -> str:
    return (f"HISTORIA (borrador): {titulo}\nCriterios de aceptación:\n"
            "- Dado un camión en ruta, cuando esté a 30 minutos de la tienda, entonces la tienda recibe un aviso\n"
            "- Dado un aviso enviado, cuando el camión se retrasa, entonces la tienda recibe la hora nueva\n"
            "Estimación: 3 puntos · Prioridad: Media\nFuente: 2026-11-03_seguimiento_faro2.md (petición) y "
            "09_metodologia_proyectos.md (definición de preparado)")


def test_e3_02_acepta_las_fechas_en_formato_iso():
    """Respuesta real del agente sin framework con qwen3:8b (revisión de Manuel): correcta, con fechas AAAA-MM-DD."""
    assert comprobar("E3-02", E3_02_FECHAS_ISO, creo_historia=False) == (True, [])


def test_e3_02_sigue_exigiendo_las_cuatro_acciones():
    sin_lucia_26 = "\n".join(linea for linea in E3_02_FECHAS_ISO.splitlines() if "2026-11-26" not in linea or "Andrés" in linea)
    correcto, fallos = comprobar("E3-02", sin_lucia_26, creo_historia=False)
    assert not correcto and fallos == ["falta la acción de lucia del 26/11"]


def test_e3_03_exige_el_rol_tienda_y_el_aviso():
    bien = historia("Como tienda quiero recibir un aviso cuando el camión esté a 30 minutos para preparar la descarga")
    assert comprobar("E3-03", bien, creo_historia=False) == (True, [])


def test_e3_03_rechaza_un_nombre_de_persona_como_rol():
    """Título de qwen3:8b en la revisión de Manuel."""
    paula = historia("Como Paula, quiero recibir un aviso cuando el camión esté a 30 minutos para organizar la descarga")
    correcto, fallos = comprobar("E3-03", paula, creo_historia=False)
    assert not correcto and "el rol del título no es «tienda»" in fallos


def test_e3_03_rechaza_tienda_con_dos_peticiones_juntas():
    """Título de granite4:micro al probar la revisión: rol bien, pero junta la hora estimada y el aviso."""
    junta = historia("Como tienda quiero ver la hora estimada de llegada de cada camión con un margen de error de ±15 "
                     "minutos y recibir un aviso cuando el camión esté a 30 minutos para mejorar la puntualidad")
    correcto, fallos = comprobar("E3-03", junta, creo_historia=False)
    assert not correcto and fallos == ["el título junta otras peticiones del acta (hora estimada o informe)"]


def test_e3_03_rechaza_la_historia_que_junta_tres_peticiones():
    """Título de granite4:micro en la comparativa: hora estimada + aviso + informe en una sola historia."""
    junta = historia("Como gerente de tiendas de Nortia quiero ver la hora estimada de llegada de cada camión con un margen "
                     "de error de ±15 minutos y recibir un aviso cuando el camión esté a 30 minutos, para optimizar la "
                     "gestión de nuestras tiendas")
    correcto, fallos = comprobar("E3-03", junta, creo_historia=False)
    assert not correcto and "el rol del título no es «tienda»" in fallos
