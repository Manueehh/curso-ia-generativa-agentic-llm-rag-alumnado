"""Pruebas de la verificación de citas (ADR-003, práctica 7). No llaman al modelo."""

from comun.agente import Resultado

from agente import verificacion as v
from agente.asistente import verificar_resultado

# Fragmentos que recibió el asistente con R-17 («¿Cuál es el presupuesto total de Faro 2.0?») en la prueba manual.
CONTEXTO_R17 = """[1] informe_estado_2026-11-20.md › Introducción
Informe de estado semanal de Faro 2.0 (2026-11-20) — Introducción

**Jefa de proyecto:** Lucía Prieto

[2] informe_estado_2026-11-20.md › 2. Semáforo
Informe de estado semanal de Faro 2.0 (2026-11-20) — 2. Semáforo

| General | Plazo | Coste | Alcance |
| --- | --- | --- | --- |
| Ámbar | Ámbar | Verde | Ámbar |

Plazo en ámbar por el adelanto del piloto (desviación estimada del 8 %). Alcance en ámbar por el aplazamiento del informe de puntualidad.

[3] informe_estado_2026-11-20.md › 3. Avance del sprint 22
Informe de estado semanal de Faro 2.0 (2026-11-20) — 3. Avance del sprint 22

18 de 34 puntos completados a mitad de sprint (53 %)."""

# Respuesta real de granite4:micro (con el guion no separable U+2011 en la fecha, tal cual la escribió).
INVENTADA_R17 = ("El presupuesto total de Faro 2.0, según el último informe de estado (2026‑11‑20), es "
                 "**€ 1 000 000**. Esta cifra figura en la columna *Coste* de la tabla del semáforo (ver [1]).")
PREGUNTA_R17 = "¿Cuál es el presupuesto total de Faro 2.0?"


def _pasos(contexto: str = CONTEXTO_R17) -> list[dict]:
    return [{"herramienta": "buscar_documentacion", "argumentos": "{}", "resultado": contexto}]


def _fragmentos(contexto: str = CONTEXTO_R17) -> dict[int, list[str]]:
    return v.fragmentos_de_pasos(_pasos(contexto))[0]


def test_caso_real_r17_cifra_inventada_con_cita_valida():
    resultado = v.verificar(INVENTADA_R17, _fragmentos(), PREGUNTA_R17)
    assert not resultado.verificada
    assert resultado.citas == [1]
    assert resultado.cifras_sin_respaldo == ["1 000 000"]   # la fecha y el «2.0» sí están en los fragmentos


def test_respuesta_correcta_con_cifras_de_los_fragmentos_citados():
    respuesta = "A mitad del sprint 22 se habían completado 18 de 34 puntos, un 53 % [3]."
    assert v.verificar(respuesta, _fragmentos(), "¿Cómo va el sprint 22?").verificada


def test_la_cifra_debe_estar_en_el_fragmento_citado_no_en_otro():
    # El 8 % está en el [2]; citar el [1] no lo respalda.
    assert not v.verificar("La desviación del plazo es del 8 % [1].", _fragmentos()).verificada
    assert v.verificar("La desviación del plazo es del 8 % [2].", _fragmentos()).verificada


def test_abstencion_siempre_pasa():
    assert v.verificar("No consta en la documentación.", _fragmentos(), PREGUNTA_R17).verificada
    assert v.verificar("NO CONSTA en la documentacion", {}).verificada


def test_cifras_sin_ninguna_cita():
    resultado = v.verificar("Se completaron 18 puntos.", _fragmentos())
    assert not resultado.verificada and "no cita ninguna fuente" in resultado.motivo


def test_cita_fuera_de_rango():
    resultado = v.verificar("Son 18 puntos [7].", _fragmentos())
    assert not resultado.verificada and "[7]" in resultado.motivo


def test_las_cifras_de_la_pregunta_no_necesitan_cita():
    # Casos de la evaluación: el código y la fecha vienen en la pregunta.
    assert v.verificar("ATL-PMO-009 regula la metodología de proyectos.", {}, "¿Qué regula ATL-PMO-009?").verificada
    assert v.verificar("Asistieron Lucía e Iván.", {}, "¿Quién asistió a la reunión del 10/11?").verificada
    # Pero una cifra nueva sin cita sí se marca.
    assert not v.verificar("FARO-142 pasa al sprint 23.", {}, "¿Qué pasa con FARO-142?").verificada


def test_citas_agrupadas_en_unos_corchetes():
    # Formato real de gemma4:12b: «[2, 3, 4]». Los números de la cita no son cifras de la respuesta.
    respuesta = "ATL-PMO-009 es la Metodología de gestión de proyectos de Tecnología [1, 2, 3]."
    resultado = v.verificar(respuesta, _fragmentos(), "¿Qué regula ATL-PMO-009?")
    assert resultado.verificada and resultado.citas == [1, 2, 3]
    assert v.verificar("Son 18 de 34 puntos [1, 3].", _fragmentos()).verificada


def test_respuesta_sin_cifras_no_se_marca():
    # ADR-003 solo exige respaldo para las cifras; el texto lo juzgará el LLM juez de la sesión 12.
    assert v.verificar("La jefa de proyecto es Lucía Prieto [1].", _fragmentos()).verificada


def test_formatos_de_cifras_equivalentes():
    assert v.cifras("1 000 000") .keys() == v.cifras("1.000.000").keys() == v.cifras("1000000").keys()
    assert v.cifras("2,5").keys() == v.cifras("2.5").keys()
    assert v.cifras("Ver [3]:\n1. Uno\n2) Dos") == {}            # ni citas ni marcas de lista


def test_varias_busquedas_numeradas_desde_1():
    pasos = _pasos() + _pasos("[1] 09_metodologia_proyectos.md › 1. Marco\nCada sprint dura 2 semanas.")
    fragmentos, _ = v.fragmentos_de_pasos(pasos)
    assert v.verificar("Cada sprint dura 2 semanas [1].", fragmentos).verificada


def test_marcar_no_sustituye_y_lista_las_fuentes():
    comprobacion = v.verificar(INVENTADA_R17, _fragmentos(), PREGUNTA_R17)
    texto = v.marcar(INVENTADA_R17, comprobacion, v.fuentes_de_pasos(_pasos()))
    assert texto.startswith(v.MARCA) and INVENTADA_R17 in texto
    assert "informe_estado_2026-11-20.md › 2. Semáforo" in texto


def test_el_asistente_marca_la_respuesta_inventada():
    resultado = Resultado(respuesta=INVENTADA_R17, terminado=True, motivo="respuesta", pasos=_pasos())
    marcado = verificar_resultado(PREGUNTA_R17, resultado)
    assert marcado.motivo == "sin_verificar" and marcado.respuesta.startswith(v.MARCA)
    correcto = Resultado(respuesta="No consta en la documentación.", terminado=True, motivo="respuesta", pasos=_pasos())
    assert verificar_resultado(PREGUNTA_R17, correcto) is correcto


def test_cifras_de_herramientas_no_documentales_no_necesitan_cita():
    """Práctica 9: los datos del backlog no tienen fragmento [n]; basta con que salgan de la herramienta."""
    backlog = '{"sprint": 22, "comprometidos": 18, "completados": 3, "porcentaje": 16.7}'
    assert v.verificar("Sprint 22: 18 puntos comprometidos y 3 completados.", {}, "", [backlog]).verificada
    inventada = v.verificar("Sprint 22: 30 puntos completados.", {}, "", [backlog])
    assert not inventada.verificada and inventada.cifras_sin_respaldo == ["30"]
