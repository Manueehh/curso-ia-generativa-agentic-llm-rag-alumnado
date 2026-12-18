import json

import pytest
from pydantic import ValidationError

from comun import llm
from documental import pipeline


ACTA = (
    "Sprint 22 cerró con 3 de 5 puntos. "
    "Iván prepara la prueba y muestra el resultado (5/12/2026). "
    "Riesgo: latencia. Probabilidad 4, impacto 4. "
    "Demo (10/12/2026), En riesgo. Solicitar apoyo de plataforma."
)
REFERENCIA_ACCION = {
    "archivo": "acta.md",
    "cita": "Iván prepara la prueba y muestra el resultado (5/12/2026)",
}
EXTRACCION = {
    "resumen": [
        {"texto": "El sprint 22 cerró con 3 de 5 puntos", "referencia": {
            "archivo": "acta.md", "cita": "Sprint 22 cerró con 3 de 5 puntos",
        }},
        {"texto": "La demo está en riesgo", "referencia": {
            "archivo": "acta.md", "cita": "Demo (10/12/2026), En riesgo",
        }},
        {"texto": "Se propone preparar una prueba de carga", "referencia": REFERENCIA_ACCION},
    ],
    "acciones": [{
        "responsable": "Iván",
        "descripcion": "Preparar la prueba y mostrar el resultado",
        "fecha": "5/12/2026",
        "referencia": REFERENCIA_ACCION,
    }],
    "riesgos": [{
        "descripcion": "Latencia en pruebas",
        "probabilidad": 4,
        "impacto": 4,
        "referencia": {
            "archivo": "acta.md",
            "linea": 1,
            "cita": "Riesgo: latencia",
        },
    }],
    "decisiones": [{
        "texto": "Solicitar apoyo de plataforma",
        "referencia": {
            "archivo": "acta.md",
            "linea": 1,
            "cita": "Solicitar apoyo de plataforma",
        },
    }],
    "hitos": [{
        "nombre": "Demo",
        "fecha": "10/12/2026",
        "estado": "En riesgo",
        "referencia": {
            "archivo": "acta.md",
            "linea": 1,
            "cita": "Demo (10/12/2026), En riesgo",
        },
    }],
    "historias": [{
        "referencia_accion": REFERENCIA_ACCION,
        "titulo": "Como equipo de pruebas quiero preparar la prueba de carga para verificar el entorno",
        "criterios": [
            "Dado un entorno de pruebas, cuando se prepara la carga, entonces queda listo para la demo.",
            "Dado que termina la preparación, cuando se verifica el entorno, entonces se registra el resultado.",
        ],
        "puntos": 3,
        "prioridad": "Alta",
    }],
}


def test_normalizar_fecha_valida_y_rechaza_fechas_invalidas():
    assert pipeline.normalizar_fecha("5/12/2026") == "2026-12-05"
    assert pipeline.normalizar_fecha("25/11") == "2026-11-25"
    assert pipeline.normalizar_fecha("2026-12-05") == "2026-12-05"
    assert pipeline.normalizar_fecha("15 de enero de 2027") == "2027-01-15"
    assert pipeline.normalizar_fecha("40/13") is None
    assert pipeline.normalizar_fecha(None) is None


def test_texto_para_modelo_omite_lineas_con_datos_de_salud():
    fuentes = [pipeline.Fuente(
        "acta.md",
        "Se aprueba el plan.\nUna persona está de baja médica.\nLa demo será el viernes.",
    )]

    texto = pipeline._texto_fuentes(fuentes)

    assert "baja médica" not in texto
    assert "Se aprueba el plan." in texto
    assert "La demo será el viernes." in texto


def test_acciones_de_tabla_preservan_responsable_fecha_y_cita():
    fuente = pipeline.Fuente(
        "acta.md",
        "## Acciones\n\n| Acción | Responsable | Fecha |\n| --- | --- | --- |\n"
        "| Preparar la prueba | Lucía Prieto | 5/12/2026 |",
    )

    acciones, archivos = pipeline._acciones_tabulares([fuente])

    assert archivos == {"acta.md"}
    assert len(acciones) == 1
    assert acciones[0].responsable == "Lucía Prieto"
    assert acciones[0].fecha == "5/12/2026"
    assert acciones[0].referencia.linea == 5


def test_acciones_narrativas_conservan_tarea_responsable_y_fecha():
    fuente = pipeline.Fuente(
        "acta.md",
        "Acciones: Lucía pide el certificado (25/11) y habla con diseño (26/11). "
        "Andrés fusiona las historias (26/11).",
    )

    acciones, archivos = pipeline._acciones_narrativas([fuente])

    assert archivos == {"acta.md"}
    assert [(accion.responsable, accion.descripcion, accion.fecha) for accion in acciones] == [
        ("Lucía", "pide el certificado", "25/11"),
        ("Lucía", "habla con diseño", "26/11"),
        ("Andrés", "fusiona las historias", "26/11"),
    ]
    assert all(
        pipeline._resolver_referencia(accion.referencia, {"acta.md": fuente})
        for accion in acciones
    )


def test_acciones_narrativas_lee_compromisos_y_seccion_de_viñetas():
    fuente = pipeline.Fuente(
        "acta.md",
        "Marcos pide autenticación multifactor y que el portal no muestre la matrícula "
        "ni el nombre del conductor. Andrés está de acuerdo y lo incorporará como criterios "
        "de aceptación.\n"
        "Se acuerda que Iván estudie una caché y presente el coste el lunes 17.\n"
        "Andrés presenta las historias. Faltan los criterios de aceptación del informe. "
        "Las completará el jueves 12.\n"
        "## Acciones\n"
        "- Lucía: actualizar el plan antes del 19/11.\n",
    )

    acciones, archivos = pipeline._acciones_narrativas([fuente])

    assert archivos == {"acta.md"}
    assert [(accion.responsable, accion.descripcion) for accion in acciones] == [
        (
            "Andrés",
            "Incorporar autenticación multifactor y ocultar la matrícula "
            "y el nombre del conductor como criterios de aceptación",
        ),
        ("Iván", "estudie una caché y presente el coste el lunes 17"),
        ("Andrés", "Completar los criterios de aceptación del informe"),
        ("Lucía", "actualizar el plan antes del 19/11"),
    ]
    assert acciones[-1].fecha == "19/11"
    assert all(
        pipeline._resolver_referencia(accion.referencia, {"acta.md": fuente})
        for accion in acciones
    )


def test_riesgos_con_probabilidad_e_impacto_se_extraen_desde_la_fuente():
    fuente = pipeline.Fuente(
        "acta.md",
        "- Riesgo nuevo: ausencia de la única diseñadora. Probabilidad 5 (es segura), impacto 3.",
    )

    riesgos = pipeline._riesgos_explicitos([fuente])

    assert len(riesgos) == 1
    assert riesgos[0].descripcion == "ausencia de la única diseñadora"
    assert riesgos[0].probabilidad == 5
    assert riesgos[0].impacto == 3
    assert pipeline._resolver_referencia(
        riesgos[0].referencia, {"acta.md": fuente}
    ).cita == "Riesgo nuevo: ausencia de la única diseñadora. Probabilidad 5 (es segura), impacto 3."


def test_decisiones_de_direccion_se_extraen_de_su_seccion():
    fuente = pipeline.Fuente(
        "informe.md",
        "## 6. Decisiones que se necesitan de dirección\n"
        "Confirmar la fecha del piloto sabiendo que el riesgo de plazo tiene exposición 16.\n"
        "## 7. Historias propuestas\n",
    )

    decisiones = pipeline._decisiones_abiertas([fuente])

    assert len(decisiones) == 1
    assert decisiones[0].texto.startswith("Confirmar la fecha del piloto")
    assert pipeline._resolver_referencia(
        decisiones[0].referencia, {"informe.md": fuente}
    ).linea == 2


def test_esquema_rechaza_historias_fuera_del_dor():
    with pytest.raises(ValidationError):
        pipeline.ListaHistorias.model_validate({"historias": [{
            "indice_accion": 0,
            "titulo": "Una historia sin formato",
            "criterios": ["Dado un caso, entonces se valida."],
            "puntos": 4,
        }]})
    assert not pipeline._criterios_gherkin_validos([
        "Dado un caso, entonces se valida.",
        "Dado un error, cuando se corrige, entonces continúa.",
    ])
    assert pipeline._criterios_gherkin_validos([
        "Dado un caso, cuando se valida, entonces se registra.",
        "Dado un error, cuando se corrige, entonces continúa.",
    ])
    assert not pipeline._cifras_tienen_respaldo(
        "Se completó el 83%.",
        "26 de los 31 puntos comprometidos.",
    )


def test_pipeline_descarta_historias_derivadas_de_acciones_administrativas():
    accion = pipeline.Accion(
        responsable="Andrés",
        descripcion="Repriorizar el backlog para el piloto",
        referencia=pipeline.Referencia(archivo="acta.md", cita="Andrés reprioriza el backlog"),
    )
    historia = pipeline.HistoriaBorrador(
        indice_accion=0,
        titulo="Como dirección quiero repriorizar el backlog para asegurar el lanzamiento",
        criterios=[
            "Dado un backlog, cuando se reprioriza, entonces queda listo.",
            "Dado un piloto, cuando se revisa el plan, entonces se confirma el orden.",
        ],
        puntos=3,
    )

    aceptadas, errores = pipeline._validar_borradores([historia], [accion])

    assert not aceptadas
    assert len(errores) == 1
    assert "no define un cambio de producto" in errores[0]


def test_pipeline_descarta_acciones_sin_responsable_y_avisa():
    accion = dict(EXTRACCION["acciones"][0], responsable=None)
    llm.usar_llm_falso([
        json.dumps({"acciones": [accion]}, ensure_ascii=False),
        json.dumps({"riesgos": [], "decisiones": [], "hitos": []}),
        json.dumps({"lineas": EXTRACCION["resumen"]}, ensure_ascii=False),
    ])

    extraccion, _ = pipeline.extraer([pipeline.Fuente("acta.md", ACTA)])

    assert not extraccion.acciones
    assert any("sin responsable explícito" in warning for warning in extraccion.advertencias)


def test_trazabilidad_rechaza_cita_que_no_existe():
    datos = dict(EXTRACCION)
    datos["acciones"] = [dict(EXTRACCION["acciones"][0], referencia={
        "archivo": "acta.md", "cita": "texto inventado",
    })]
    with pytest.raises(ValueError, match="ambigua o inexistente"):
        pipeline.validar_trazabilidad(
            pipeline.Extraccion.model_validate(datos),
            [pipeline.Fuente("acta.md", ACTA)],
        )


def test_trazabilidad_rechaza_encabezado_como_cita():
    datos = dict(EXTRACCION)
    datos["acciones"] = [dict(EXTRACCION["acciones"][0], referencia={
        "archivo": "acta.md", "cita": "Acciones",
    })]
    with pytest.raises(ValueError, match="no puede ser un encabezado"):
        pipeline.validar_trazabilidad(
            pipeline.Extraccion.model_validate(datos),
            [pipeline.Fuente("acta.md", ACTA)],
        )


def test_trazabilidad_infiere_archivo_truncado_solo_con_cita_unica():
    fuente = pipeline.Fuente("2026-11-24_seguimiento_faro2.md", ACTA)
    otra_fuente = pipeline.Fuente(
        "2026-11-17_seguimiento_faro2.md",
        "El sprint avanza según lo previsto.",
    )
    referencia = pipeline.Referencia(
        archivo="seguimiento_faro2.md",
        cita="Sprint 22 cerró con 3 de 5 puntos",
    )

    resuelta = pipeline._resolver_referencia(
        referencia,
        {fuente.archivo: fuente, otra_fuente.archivo: otra_fuente},
    )

    assert resuelta.archivo == fuente.archivo
    assert resuelta.linea == 1


def test_trazabilidad_normaliza_marcadores_markdown_de_la_fuente():
    fuente = pipeline.Fuente(
        "acta.md",
        "**Petición de Nortia.** Lucía solicita aviso cuando el camión esté a 30 minutos.",
    )
    referencia = pipeline.Referencia(
        archivo="acta.md",
        cita="1. Peticion de Nortia. Lucia solicita aviso cuando el camion este a 30 minutos.",
    )

    resuelta = pipeline._resolver_referencia(referencia, {"acta.md": fuente})

    assert resuelta.linea == 1
    assert resuelta.cita == "Petición de Nortia. Lucía solicita aviso cuando el camión esté a 30 minutos."


def test_pipeline_genera_informe_trazable_y_lo_valida():
    llm.usar_llm_falso([
        json.dumps({"acciones": EXTRACCION["acciones"]}, ensure_ascii=False),
        json.dumps({
            "riesgos": EXTRACCION["riesgos"],
            "decisiones": EXTRACCION["decisiones"],
            "hitos": EXTRACCION["hitos"],
        }, ensure_ascii=False),
        json.dumps({"lineas": EXTRACCION["resumen"]}, ensure_ascii=False),
        json.dumps({"historias": [{
            "indice_accion": 0,
            "titulo": EXTRACCION["historias"][0]["titulo"],
            "criterios": EXTRACCION["historias"][0]["criterios"],
            "puntos": EXTRACCION["historias"][0]["puntos"],
            "prioridad": EXTRACCION["historias"][0]["prioridad"],
        }]}, ensure_ascii=False),
        json.dumps({"puntuacion": 5, "cumple": True, "motivos": ["Citas y cálculos correctos"]}),
    ])
    caso = pipeline.Caso("prueba", "semana de prueba", ())
    fuentes = [pipeline.Fuente("acta.md", ACTA)]

    extraccion, huella = pipeline.extraer(fuentes)
    informe = pipeline.generar_informe(caso, fuentes, extraccion, huella, "llm-falso-test")
    filas = pipeline.comprobaciones(informe, fuentes, extraccion)
    juicio, _ = pipeline.juzgar(informe, fuentes)

    assert all(fila["ok"] for fila in filas)
    assert juicio.puntuacion == 5 and juicio.cumple
    assert "| Latencia en pruebas | 4 | 4 | 16 | Sí |" in informe
    assert "2026-12-05" in informe and "APTO" not in informe
    assert len(pipeline.SECCIONES) == 8
    assert huella and len(huella) == 64


@pytest.mark.parametrize("historias, esperadas", [
    ([{
        "indice_accion": 1,
        "titulo": "Como equipo quiero preparar la prueba para reducir errores",
        "criterios": [
            "Dado un flujo, cuando se valida, entonces se registra el resultado.",
            "Dado un error, cuando se corrige, entonces el flujo continúa.",
        ],
        "puntos": 3,
    }], 0),
    ([
        {
            "indice_accion": 0,
            "titulo": "Como equipo quiero preparar la prueba para reducir errores",
            "criterios": [
                "Dado un flujo, cuando se valida, entonces se registra el resultado.",
                "Dado un error, cuando se corrige, entonces el flujo continúa.",
            ],
            "puntos": 3,
        },
        {
            "indice_accion": 0,
            "titulo": "Como usuario quiero verificar la prueba para evitar errores",
            "criterios": [
                "Dado un flujo, cuando se valida, entonces se registra el resultado.",
                "Dado un error, cuando se corrige, entonces el flujo continúa.",
            ],
            "puntos": 3,
        },
    ], 1),
    ([{
        "indice_accion": 0,
        "titulo": "Como usuario quiero mostrar el perfil para gestionar mi cuenta",
        "criterios": [
            "Dado un perfil, cuando se muestra, entonces aparece la información.",
            "Dado un usuario, cuando edita, entonces se guarda el cambio.",
        ],
        "puntos": 3,
    }], 0),
])
def test_pipeline_descarta_historias_no_validas_y_avisa(historias, esperadas):
    historias_json = json.dumps({"historias": historias}, ensure_ascii=False)
    llm.usar_llm_falso([
        json.dumps({"acciones": EXTRACCION["acciones"]}, ensure_ascii=False),
        json.dumps({"riesgos": [], "decisiones": [], "hitos": []}),
        json.dumps({"lineas": EXTRACCION["resumen"]}, ensure_ascii=False),
        historias_json,
        historias_json,
    ])
    extraccion, _ = pipeline.extraer([pipeline.Fuente("acta.md", ACTA)])

    assert len(extraccion.historias) == esperadas
    assert len(extraccion.advertencias) == 1


def test_pipeline_corrige_indice_de_accion_en_un_reintento():
    borrador = {
        "indice_accion": 0,
        "titulo": "Como equipo quiero preparar la prueba para verificar el entorno",
        "criterios": [
            "Dado un entorno, cuando se prepara la prueba, entonces queda listo.",
            "Dado que termina la preparación, cuando se verifica, entonces se registra el resultado.",
        ],
        "puntos": 3,
    }
    llm.usar_llm_falso([
        json.dumps({"acciones": EXTRACCION["acciones"]}, ensure_ascii=False),
        json.dumps({"riesgos": [], "decisiones": [], "hitos": []}),
        json.dumps({"lineas": EXTRACCION["resumen"]}, ensure_ascii=False),
        json.dumps({"historias": [dict(borrador, indice_accion=1)]}, ensure_ascii=False),
        json.dumps({"historias": [borrador]}, ensure_ascii=False),
    ])

    extraccion, _ = pipeline.extraer([pipeline.Fuente("acta.md", ACTA)])

    assert len(extraccion.historias) == 1
    assert extraccion.historias[0].referencia_accion.linea == 1


def test_pipeline_reintenta_resumen_con_cita_no_verificable():
    borrador = {
        "indice_accion": 0,
        "titulo": "Como equipo quiero preparar la prueba para verificar el entorno",
        "criterios": [
            "Dado un entorno, cuando se prepara la prueba, entonces queda listo.",
            "Dado que termina la preparación, cuando se verifica, entonces se registra el resultado.",
        ],
        "puntos": 3,
    }
    resumen_invalido = json.loads(json.dumps(EXTRACCION["resumen"], ensure_ascii=False))
    resumen_invalido[0]["referencia"]["cita"] = "Fuente: acta.md"
    llm.usar_llm_falso([
        json.dumps({"acciones": EXTRACCION["acciones"]}, ensure_ascii=False),
        json.dumps({"riesgos": [], "decisiones": [], "hitos": []}),
        json.dumps({"lineas": resumen_invalido}, ensure_ascii=False),
        json.dumps({"lineas": EXTRACCION["resumen"]}, ensure_ascii=False),
        json.dumps({"historias": [borrador]}, ensure_ascii=False),
    ])

    extraccion, _ = pipeline.extraer([pipeline.Fuente("acta.md", ACTA)])

    assert extraccion.resumen[0].referencia.cita == "Sprint 22 cerró con 3 de 5 puntos"


def test_pipeline_sustituye_cifra_no_respaldada_por_cita_literal():
    borrador = {
        "indice_accion": 0,
        "titulo": "Como equipo quiero preparar la prueba para verificar el entorno",
        "criterios": [
            "Dado un entorno, cuando se prepara la prueba, entonces queda listo.",
            "Dado que termina la preparación, cuando se verifica, entonces se registra el resultado.",
        ],
        "puntos": 3,
    }
    resumen_invalido = json.loads(json.dumps(EXTRACCION["resumen"], ensure_ascii=False))
    resumen_invalido[0]["texto"] = "El sprint completó el 83%."
    llm.usar_llm_falso([
        json.dumps({"acciones": EXTRACCION["acciones"]}, ensure_ascii=False),
        json.dumps({"riesgos": [], "decisiones": [], "hitos": []}),
        json.dumps({"lineas": resumen_invalido}, ensure_ascii=False),
        json.dumps({"lineas": resumen_invalido}, ensure_ascii=False),
        json.dumps({"historias": [borrador]}, ensure_ascii=False),
    ])

    extraccion, _ = pipeline.extraer([pipeline.Fuente("acta.md", ACTA)])

    assert extraccion.resumen[0].texto == extraccion.resumen[0].referencia.cita
    assert any("cifras no respaldadas" in warning for warning in extraccion.advertencias)


def test_pipeline_respalda_resumen_con_tres_citas_literales_si_cita_falla():
    resumen_invalido = json.loads(json.dumps(EXTRACCION["resumen"], ensure_ascii=False))
    for linea in resumen_invalido:
        linea["referencia"]["cita"] = "cita inventada"
    borrador = {
        "indice_accion": 0,
        "titulo": "Como equipo quiero preparar la prueba para verificar el entorno",
        "criterios": [
            "Dado un entorno, cuando se prepara la prueba, entonces queda listo.",
            "Dado que termina la preparación, cuando se verifica, entonces se registra el resultado.",
        ],
        "puntos": 3,
    }
    llm.usar_llm_falso([
        json.dumps({"acciones": EXTRACCION["acciones"]}, ensure_ascii=False),
        json.dumps({"riesgos": [], "decisiones": [], "hitos": []}),
        json.dumps({"lineas": resumen_invalido}, ensure_ascii=False),
        json.dumps({"lineas": resumen_invalido}, ensure_ascii=False),
        json.dumps({"historias": [borrador]}, ensure_ascii=False),
    ])

    extraccion, _ = pipeline.extraer([pipeline.Fuente("acta.md", ACTA)])

    assert len(extraccion.resumen) == 3
    assert all(
        linea.texto == linea.referencia.cita
        and pipeline._resolver_referencia(linea.referencia, {"acta.md": pipeline.Fuente("acta.md", ACTA)})
        for linea in extraccion.resumen
    )
    assert any("citas literales" in warning for warning in extraccion.advertencias)


def test_muestra_contiene_cinco_entradas_distintas():
    casos = pipeline.casos_muestra()
    assert len(casos) == 5
    assert len({caso.identificador for caso in casos}) == 5
    assert len({tuple(path.name for path in caso.archivos) for caso in casos}) == 5
