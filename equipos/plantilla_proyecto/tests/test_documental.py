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


def test_fecha_relativa_usa_fecha_del_nombre_de_fuente():
    fuente = pipeline.Fuente(
        "2026-11-10_seguimiento_faro2.md",
        "Se acuerda presentar el coste estimado el lunes 17.",
    )

    assert pipeline._fecha_fuente(fuente).isoformat() == "2026-11-10"
    assert pipeline._fecha_en_texto(fuente.texto, fuente) == "17/11/2026"


def test_resumen_literal_omite_fecha_asistentes_y_titulo_de_reunion():
    fuente = pipeline.Fuente(
        "2026-11-24_seguimiento_faro2.md",
        "Reunión de seguimiento Faro 2.0 — 24/11/2026\n"
        "Fecha: 24/11/2026. Asistentes: Lucía, Andrés e Iván.\n"
        "Cerramos el sprint 22 con 30 de 34 puntos.\n"
        "Riesgo nuevo: ausencia de la diseñadora. Probabilidad 5, impacto 3.\n"
        "Se aprueba dedicar tiempo a las pruebas de carga.",
    )

    resumen = pipeline._resumen_literal([fuente])

    assert len(resumen.lineas) == 3
    assert all(
        "Reunión de seguimiento" not in linea.texto
        and "Asistentes:" not in linea.texto
        for linea in resumen.lineas
    )


def test_resumen_rechaza_avance_de_una_fuente_anterior():
    acta_anterior = pipeline.Fuente(
        "2026-11-17_seguimiento_faro2.md",
        "El sprint 22 llevaba 18 de 34 puntos completados a mitad de sprint.",
    )
    acta_cierre = pipeline.Fuente(
        "2026-11-24_seguimiento_faro2.md",
        "Cerramos el sprint 22 con 30 de 34 puntos.",
    )
    resumen_antiguo = pipeline.Resumen(lineas=[
        pipeline.LineaResumen(
            texto="18 de 34 puntos",
            referencia=pipeline.Referencia(
                archivo=acta_anterior.archivo,
                linea=1,
                cita=acta_anterior.texto,
            ),
        )
        for _ in range(3)
    ])
    resumen_actual = resumen_antiguo.model_copy(update={
        "lineas": [
            linea.model_copy(update={
                "texto": "30 de 34 puntos",
                "referencia": pipeline.Referencia(
                    archivo=acta_cierre.archivo,
                    linea=1,
                    cita=acta_cierre.texto,
                ),
            })
            for linea in resumen_antiguo.lineas
        ]
    })

    assert not pipeline._resumen_avance_actual(
        resumen_antiguo,
        [acta_anterior, acta_cierre],
    )
    assert pipeline._resumen_avance_actual(
        resumen_actual,
        [acta_anterior, acta_cierre],
    )


def test_estado_de_coste_se_lee_del_semaforo_documentado():
    fuente = pipeline.Fuente(
        "informe_estado_2026-11-20.md",
        "| General | Plazo | Coste | Alcance |\n"
        "| --- | --- | --- | --- |\n"
        "| Ámbar | Ámbar | Verde | Ámbar |",
    )

    estado = pipeline._estado_semaforo([fuente], "coste")

    assert estado is not None
    assert estado[0] == "Verde"
    assert estado[1].linea == 3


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
        ("Iván", "estudie una caché y presente el coste el lunes 17"),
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


def test_tablas_de_riesgos_y_hitos_se_extraen_con_sus_campos():
    fuente = pipeline.Fuente(
        "informe_estado_2026-11-20.md",
        "| Riesgo | Probabilidad | Impacto | Responsable | Plan de respuesta |\n"
        "| --- | ---: | ---: | --- | --- |\n"
        "| Plazo del piloto | 4 | 4 | Nerea | Reducir alcance si se retrasa |\n\n"
        "| Hito | Fecha | Estado |\n"
        "| --- | --- | --- |\n"
        "| Piloto con proveedor | 25/11/2026 | En riesgo |",
    )

    riesgos = pipeline._riesgos_tabulares([fuente])
    hitos = pipeline._hitos_tabulares([fuente])

    assert len(riesgos) == 1
    assert (riesgos[0].probabilidad, riesgos[0].impacto) == (4, 4)
    assert riesgos[0].plan_respuesta == "Reducir alcance si se retrasa"
    assert riesgos[0].responsable == "Nerea"
    assert len(hitos) == 1
    assert (hitos[0].fecha, hitos[0].estado) == ("25/11/2026", "En riesgo")


def test_cita_validada_falla_si_el_texto_no_coincide_con_la_fuente():
    fuente = pipeline.Fuente("acta.md", "El sprint completó 30 de 34 puntos.")
    mapa = {"acta.md": fuente}

    assert pipeline._cita_valida("acta.md", "1", "30 de 34 puntos", mapa)
    assert not pipeline._cita_valida("acta.md", "1", "31 de 34 puntos", mapa)
    assert not pipeline._cita_valida("acta.md", "2", "30 de 34 puntos", mapa)


def test_juicio_calcula_nota_y_veredicto_desde_criterios():
    juicio = pipeline.Juicio(
        criterios=[True, True, True, True, False],
        motivos=["Cuatro criterios cumplidos"],
    )

    assert juicio.puntuacion == 4
    assert juicio.cumple
    assert not pipeline.Juicio(
        criterios=[True, True, False, True, True],
        motivos=["No cumple un criterio obligatorio"],
    ).cumple


def test_juez_no_da_por_validada_una_muestra_sin_historias():
    llm.usar_llm_falso([json.dumps({
        "criterios": [True, True, True, True, True],
        "motivos": ["El informe es claro"],
    })])

    juicio, _ = pipeline.juzgar(
        "## 7. Historias propuestas\nNo se proponen historias.",
        [pipeline.Fuente("acta.md", ACTA)],
    )

    assert juicio.criterios[3] is False
    assert juicio.puntuacion == 4
    assert juicio.motivos[-1].startswith("No hay una historia propuesta")


def test_comprobaciones_no_aprueban_historias_si_no_hay_propuestas():
    fuente = pipeline.Fuente("acta.md", "El sprint 22 cerró con 3 de 5 puntos.")
    referencia = pipeline.Referencia(
        archivo=fuente.archivo,
        linea=1,
        cita=fuente.texto,
    )
    extraccion = pipeline.Extraccion(resumen=[
        pipeline.LineaResumen(texto=fuente.texto, referencia=referencia)
        for _ in range(3)
    ])
    informe = pipeline.generar_informe(
        pipeline.Caso("prueba", "semana de prueba", ()),
        [fuente],
        extraccion,
        "0" * 64,
        "llm-falso-test",
    )

    filas = pipeline.comprobaciones(informe, [fuente], extraccion)

    checks_historias = [
        fila for fila in filas
        if fila["comprobacion"] in {
            "historias_doR",
            "criterios_gherkin",
            "historias_conservan_alcance",
        }
    ]
    assert len(checks_historias) == 3
    assert all(not fila["ok"] for fila in checks_historias)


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
        json.dumps({
            "criterios": [True, True, True, True, True],
            "motivos": ["Citas y cálculos correctos"],
        }),
    ])
    caso = pipeline.Caso("prueba", "semana de prueba", ())
    fuentes = [pipeline.Fuente("acta.md", ACTA)]

    extraccion, huella = pipeline.extraer(fuentes)
    informe = pipeline.generar_informe(caso, fuentes, extraccion, huella, "llm-falso-test")
    filas = pipeline.comprobaciones(informe, fuentes, extraccion)
    juicio, _ = pipeline.juzgar(informe, fuentes)

    assert all(fila["ok"] for fila in filas)
    assert juicio.puntuacion == 5 and juicio.cumple
    assert "| Latencia en pruebas | 4 | 4 | 16 | Sí | No consta | No consta |" in informe
    assert "2026-12-05" in informe and "APTO" not in informe
    assert len(pipeline.SECCIONES) == 8
    assert huella and len(huella) == 64
    informe_cita_alterada = informe.replace(
        "Sprint 22 cerró con 3 de 5 puntos",
        "Sprint 22 cerró con 3 de 6 puntos",
    )
    fila_citas = next(
        fila for fila in pipeline.comprobaciones(informe_cita_alterada, fuentes, extraccion)
        if fila["comprobacion"] == "citas_en_fuentes"
    )
    assert not fila_citas["ok"]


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


def test_muestra_no_falla_si_se_anaden_mas_de_cuatro_actas(tmp_path, monkeypatch):
    for indice in range(5):
        (tmp_path / f"2026-11-{indice + 1:02d}_seguimiento_faro2.md").write_text(
            "Acta de prueba", encoding="utf-8"
        )
    monkeypatch.setattr(pipeline, "CARPETA_ACTAS", tmp_path)

    casos = pipeline.casos_muestra()

    assert len(casos) == 5
    assert len({caso.identificador for caso in casos}) == 5
