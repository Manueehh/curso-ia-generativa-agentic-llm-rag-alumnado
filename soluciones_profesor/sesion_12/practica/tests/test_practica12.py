"""Batería de pruebas deterministas de la práctica 12 para los tres retos.

Usa ``comun.llm.LLMFalso`` (activado automáticamente por ``conftest.py``) para validar
sin servidor LLM la extracción, normalización, plantillas normativas, comprobaciones
deterministas, regresión frente a alteraciones y coherencia de los entregables generados.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from comun import llm
from soluciones_profesor.sesion_12.practica import nucleo
from soluciones_profesor.sesion_12.practica.e1_devassist.documental import pipeline as p1
from soluciones_profesor.sesion_12.practica.e2_infrapilot.documental import pipeline as p2
from soluciones_profesor.sesion_12.practica.e3_pmo_copilot.documental import pipeline as p3

JUICIO_OK = json.dumps({
    "c1_puntuacion": 2, "c1_motivo": "Cifras exactas",
    "c2_puntuacion": 2, "c2_motivo": "Cumplimiento verificado",
    "c3_puntuacion": 2, "c3_motivo": "Propuesta alineada",
    "c4_puntuacion": 2, "c4_motivo": "Estructura y trazabilidad completas",
    "cumple": True,
})


# ---------------------------------------------------------------- núcleo común
@pytest.mark.parametrize("texto, esperado", [
    ("3 de noviembre de 2026", "2026-11-03"),
    ("10/11/2026", "2026-11-10"),
    ("25/11", "2026-11-25"),
    ("2026-11-03", "2026-11-03"),
    ("31/02/2026", None),   # regresión ANALISIS_12: fecha inexistente en el calendario
    ("29/02/2026", None),   # 2026 no es bisiesto
    ("el jueves 12", None),
    (None, None),
])
def test_normalizar_fecha_estricta(texto, esperado):
    assert nucleo.normalizar_fecha_estricta(texto, anio_defecto=2026) == esperado


def test_verificar_nombre_rechaza_apellido_ambiguo():
    ok, modo = nucleo.verificar_nombre_en_texto("Lucía Prieto", "Asistió Lucía Prieto")
    assert ok and modo == "completo"
    ok_pila, modo_pila = nucleo.verificar_nombre_en_texto("Lucía Prieto", "Estuvimos Lucía, Andrés e Iván")
    assert ok_pila and modo_pila == "solo_nombre_pila"
    # Regresión ANALISIS_12: Ana Pérez no debe coincidir con «Ana López»
    ok_amb, modo_amb = nucleo.verificar_nombre_en_texto("Ana Pérez", "Responsable: Ana López")
    assert not ok_amb and "ambiguo" in modo_amb


def test_huella_y_muestra_reproducible():
    assert len(nucleo.huella_texto("prompt v1")) == 12
    assert nucleo.huella_texto("prompt v1") != nucleo.huella_texto("prompt v2")
    elementos = [f"doc_{i}" for i in range(10)]
    m1 = nucleo.muestra_revision(elementos, 20, semilla=42)
    m2 = nucleo.muestra_revision(elementos, 20, semilla=42)
    assert m1 == m2 and len(m1) == 2 and m1 == sorted(m1, key=elementos.index)


def test_veredicto_exige_umbral_y_sin_ceros():
    filas_ok = [{"comprobacion": "a", "ok": True, "detalle": "ok"}]
    j_ok = nucleo.JuicioRubrica(
        c1_puntuacion=2, c1_motivo="x", c2_puntuacion=2, c2_motivo="x",
        c3_puntuacion=1, c3_motivo="x", c4_puntuacion=1, c4_motivo="x", cumple=True,
    )
    assert nucleo.veredicto_validacion(filas_ok, j_ok) == "APTO"
    j_cero = j_ok.model_copy(update={"c3_puntuacion": 0, "c4_puntuacion": 2})  # total 6 pero con un 0
    assert nucleo.veredicto_validacion(filas_ok, j_cero) == "REVISIÓN HUMANA"
    j_bajo = j_ok.model_copy(update={"c1_puntuacion": 1, "c2_puntuacion": 1})  # total 4 < 6
    assert nucleo.veredicto_validacion(filas_ok, j_bajo) == "REVISIÓN HUMANA"


# ---------------------------------------------------------------- R1 DevAssist
def test_r1_pipeline_completo_y_caso_limpio(tmp_path: Path):
    llm.usar_llm_falso(["Línea 1.\nLínea 2.\nLínea 3.", "Primero tipos, luego Decimal.", JUICIO_OK])
    r1 = p1.ejecutar_pipeline_entrada(p1.ENTRADAS_R1[0], carpeta_salidas=tmp_path)
    assert r1["veredicto"] == "APTO"
    assert r1["num_incumplimientos"] == 19 and r1["pruebas_exito"] is True
    assert all(c["ok"] for c in r1["comprobaciones"])
    assert (tmp_path / f"{p1.ENTRADAS_R1[0].doc_id}.md").is_file()
    assert (tmp_path / f"{p1.ENTRADAS_R1[0].doc_id}.meta.json").is_file()

    # Control limpio (0 incumplimientos)
    llm.usar_llm_falso(["Línea 1.\nLínea 2.\nLínea 3.", "Cumple ATL-DES-004.", JUICIO_OK])
    r4 = p1.ejecutar_pipeline_entrada(p1.ENTRADAS_R1[3], carpeta_salidas=tmp_path)
    assert r4["num_incumplimientos"] == 0 and r4["veredicto"] == "APTO"


def test_r1_comprobaciones_detectan_alteraciones(tmp_path: Path):
    llm.usar_llm_falso(["Línea 1.\nLínea 2.\nLínea 3.", "Explicación.", JUICIO_OK])
    datos = p1.preparar_datos(p1.ENTRADAS_R1[1])
    doc = p1.ensamblar_documento(datos, "Línea 1.\nLínea 2.\nLínea 3.", "Explicación correcta.")
    assert all(c["ok"] for c in p1.comprobaciones_revision(doc, datos))

    alterado = (
        doc.replace("`PASS`", "`FAIL`")
           .replace("Línea 3.", "")
           .replace("Explicación correcta.", "Ver línea 999 inexistente.")
           .replace("**6 incumplimientos**", "**5 incumplimientos**")
    )
    res = {c["comprobacion"]: c["ok"] for c in p1.comprobaciones_revision(alterado, datos)}
    assert res["incumplimientos_completos"] is False
    assert res["resultado_pruebas"] is False
    assert res["resumen_y_fidelidad"] is False


# ---------------------------------------------------------------- R2 InfraPilot
def test_r2_congelacion_navidad_y_ventana_cab():
    tipo, ventana = p2.calcular_ventana_cambio("pro", True, fecha_ref=date(2026, 12, 18))
    assert "CAB" in tipo
    assert "22:00–02:00" in ventana
    assert "08/01/2027" in ventana or "12/01/2027" in ventana
    assert "15/12" in ventana and "07/01" in ventana
    tipo_nc, ventana_nc = p2.calcular_ventana_cambio("pro", False, fecha_ref=date(2026, 12, 18))
    assert "Rechazada" in tipo_nc and "Bloqueada" in ventana_nc


def test_r2_anti_invencion_y_bloqueo_no_conforme(tmp_path: Path):
    peticiones = {p["id"]: p for p in p2.cargar_peticiones()}
    # INF-02 (bucket público en pro sin centro de coste): aunque el LLM invente centro_coste=9999 y diga bucket_publico=False, el código lo corrige
    extraccion_mala = json.dumps({
        "proyecto": "faro", "entorno_raw": "pro", "centro_coste": "9999",
        "incluye_bucket": True, "bucket_publico": False,
    })
    llm.usar_llm_falso([extraccion_mala, "Línea 1.\nLínea 2.\nLínea 3.", "Nota de rollback.", JUICIO_OK])
    res = p2.ejecutar_pipeline_entrada(peticiones["INF-02"], carpeta_salidas=tmp_path)
    assert res["conforme"] is False
    assert any("9999" in a for a in res["avisos_extraccion"])
    assert all(c["ok"] for c in res["comprobaciones"])
    texto = (tmp_path / f"{res['doc_id']}.md").read_text(encoding="utf-8")
    assert "No se genera Terraform desplegable" in texto and 'module "' not in texto

    # INF-04 (pro conforme con CAB): genera Terraform con las 4 etiquetas obligatorias y coste 755 EUR/mes
    ext_04 = json.dumps({
        "proyecto": "puerto", "entorno_raw": "producción", "centro_coste": "4200",
        "incluye_k8s": True, "nodos_k8s": 3, "tipo_nodo_k8s": "m6i.large", "incluye_postgres": True,
    })
    llm.usar_llm_falso([ext_04, "Línea 1.\nLínea 2.\nLínea 3.", "Nota de rollback.", JUICIO_OK])
    res04 = p2.ejecutar_pipeline_entrada(peticiones["INF-04"], carpeta_salidas=tmp_path)
    assert res04["conforme"] is True and res04["requiere_cab"] is True and res04["coste_total"] == 755
    assert res04["veredicto"] == "APTO"


def test_r2_comprobaciones_detectan_importe_inventado_en_prosa():
    peticiones = {p["id"]: p for p in p2.cargar_peticiones()}
    ext_01 = json.dumps({
        "proyecto": "faro", "entorno_raw": "preproducción", "centro_coste": "4120",
        "tipo_instancia": "t3.medium", "num_vms": 2, "incluye_postgres": True,
    })
    llm.usar_llm_falso([ext_01])
    datos = p2.preparar_datos(peticiones["INF-01"])
    doc = p2.ensamblar_documento(datos, "Petición INF-01 de faro.\nCoste estimado de 999 € mensuales.\nPendiente de revisión.", "Rollback OK.")
    res = {c["comprobacion"]: c["ok"] for c in p2.comprobaciones_solicitud(doc, datos)}
    assert res["trazabilidad_y_resumen"] is False


# ---------------------------------------------------------------- R3 PMO Copilot
def test_r3_pipeline_completo_y_validacion_dor(tmp_path: Path):
    acta_json = json.dumps({
        "fecha": "24/11/2026",
        "asistentes": ["Lucía", "Andrés", "Iván", "Nerea"],
        "decisiones": ["FARO-142 pasa al sprint 23"],
        "acciones": [
            {"descripcion": "Pedir el certificado de correo", "responsable": "Lucía", "fecha": "25/11"},
            {"descripcion": "Fusionar historias duplicadas", "responsable": "Andrés", "fecha": "26/11"},
        ],
        "riesgos": [{"descripcion": "Ausencia de la única diseñadora", "probabilidad": 5, "impacto": 3}],
    })
    h1_valida = json.dumps({
        "titulo": "Como jefa de proyecto quiero obtener el certificado de correo para activar los avisos",
        "criterio_1": "Dado un certificado solicitado a Sistemas, cuando se emite, entonces queda instalado en pre",
        "criterio_2": "Dado el certificado instalado, cuando se envía un aviso, entonces la tienda lo recibe",
        "puntos": 3, "prioridad": "Alta",
    })
    h2_invalida = json.dumps({
        "titulo": "Fusionar duplicados",   # incumple formato Como... quiero... para...
        "criterio_1": "Un solo criterio sin Gherkin",
        "criterio_2": "",
        "puntos": 4,                      # incumple Fibonacci
        "prioridad": "Media",
    })
    resumen = (
        "El sprint 22 cierra con 30 de 34 puntos completados (88 %).\n"
        "El semáforo general está en Rojo por el piloto del 15/01/2027 en riesgo y dos riesgos escalados.\n"
        "Se solicita a dirección confirmar apoyo de diseño ante la congelación del 11/12/2026."
    )
    llm.usar_llm_falso([acta_json, h1_valida, h2_invalida, resumen, JUICIO_OK])
    res = p3.ejecutar_pipeline_semana(p3.SEMANAS_R3[3], carpeta_salidas=tmp_path)
    assert res["veredicto"] == "APTO"
    assert res["historias_propuestas"] == 2 and res["historias_preparadas"] == 1
    assert all(c["ok"] for c in res["comprobaciones"])


def test_r3_regresion_ataques_analisis_12():
    """Reproduce exactamente los casos que burlaban el validador del ejercicio 3 (ANALISIS_12)."""
    acta_json = json.dumps({
        "fecha": "24/11/2026", "asistentes": ["Lucía"], "decisiones": [], "acciones": [],
        "riesgos": [{"descripcion": "Ausencia de la diseñadora", "probabilidad": 5, "impacto": 3}],
    })
    llm.usar_llm_falso([acta_json])
    datos = p3.preparar_datos(p3.SEMANAS_R3[3])
    resumen_ok = "Línea 1 del sprint 22.\nCongelación el 11/12/2026.\nPiloto el 15/01/2027."
    doc = p3.ensamblar_documento(datos, resumen_ok)
    assert all(c["ok"] for c in p3.comprobaciones_informe(doc, datos))

    # 1) Alteración de semáforo, porcentaje, «130 de 34» y escalado Sí->No (caso literal de ANALISIS_12)
    doc_alterado = (
        doc.replace("| Rojo | Rojo | Verde | Ámbar |", "| Verde | Verde | Verde | Verde |")
           .replace("88 %", "99 %")
           .replace("30 de 34", "130 de 34")
           .replace("| Sí |", "| No |")
           .replace("11/12/2026", "12/12/2026", 1)  # alucinación de fecha en el resumen
    )
    res = {c["comprobacion"]: c["ok"] for c in p3.comprobaciones_informe(doc_alterado, datos)}
    assert res["semaforo_cuatro_columnas"] is False
    assert res["cifras_y_escalado"] is False
    assert res["resumen_y_fechas_prosa"] is False


# ---------------------------------------------------------------- coherencia de entregables
@pytest.mark.parametrize("equipo", ["e1_devassist", "e2_infrapilot", "e3_pmo_copilot"])
def test_entregables_equipo_completos(equipo: str):
    base = nucleo.BASE_PRACTICA / equipo
    salidas = base / "salidas"
    validacion_json = salidas / "validacion.json"
    informe_md = base / "docs" / "informe_validacion.md"

    assert nucleo.ruta_fs(validacion_json).is_file(), f"Falta {validacion_json}"
    datos = json.loads(nucleo.ruta_fs(validacion_json).read_text(encoding="utf-8"))
    assert len(datos["documentos"]) == 5
    for doc in datos["documentos"]:
        md = base / doc["ruta"]
        assert nucleo.ruta_fs(md).is_file(), f"Falta documento generado {md}"
        texto = nucleo.ruta_fs(md).read_text(encoding="utf-8")
        assert doc["modelo_redaccion"] in texto
        assert doc["huella_prompt"] in texto
        assert len(doc["comprobaciones"]) >= 4

    assert nucleo.ruta_fs(informe_md).is_file(), f"Falta {informe_md}"
    informe = nucleo.ruta_fs(informe_md).read_text(encoding="utf-8")
    for seccion in (
        "## 1. Configuración",
        "## 2. Comprobaciones deterministas",
        "## 3. Rúbrica del juez",
        "## 4. Calibración: juez frente a personas",
        "## 5. Errores encontrados y capa que los detectó",
        "## 6. Trazabilidad",
        "## 7. Política de revisión humana",
    ):
        assert seccion in informe, f"Falta «{seccion}» en {informe_md}"
