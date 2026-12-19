"""Pipeline documental de R3 · PMO Copilot.

Genera informes de estado semanales conformes a ATL-PMO-009 (cuatro semáforos, responsable
y plan de respuesta en cada riesgo) integrando extracción de actas, consulta del backlog y
propuesta de historias a partir de las acciones validadas con ``problemas_preparacion``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from comun import llm
from equipos.e3_pmo_copilot.herramientas import (
    CARPETA_ACTAS,
    ORIGEN as BACKLOG_ORIGEN,
    Backlog,
    exposicion_riesgo,
    historias_no_preparadas,
    problemas_preparacion,
    semaforo,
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
    normalizar_fecha_estricta,
    ruta_fs,
    tabla_trazabilidad,
    veredicto_validacion,
    verificar_nombre_en_texto,
)

CARPETA_EQUIPO = Path(__file__).resolve().parents[1]
CARPETA_ENTRADAS = Path(__file__).resolve().parent / "entradas"
CARPETA_SALIDAS = CARPETA_EQUIPO / "salidas"
NORMATIVA = "datos/atlantica/documentos/09_metodologia_proyectos.md (ATL-PMO-009 v4.2)"

SECCIONES = [
    "1. Resumen",
    "2. Semáforo",
    "3. Avance del sprint",
    "4. Hitos próximos",
    "5. Riesgos y problemas abiertos",
    "6. Decisiones que se necesitan de dirección",
    "7. Historias propuestas a partir de las acciones",
    "8. Trazabilidad y metadatos",
]

PATRON_GHERKIN = re.compile(r"^Dado .+,?\s+cuando .+,?\s+entonces .+", re.IGNORECASE)


# ---------------------------------------------------------------- esquemas Pydantic
class AccionActa(BaseModel):
    descripcion: str
    responsable: str | None = Field(default=None, description="Nombre de la persona responsable tal como aparece, o null")
    fecha: str | None = Field(default=None, description="Fecha límite tal como aparece en el acta, o null")


class RiesgoActa(BaseModel):
    descripcion: str
    probabilidad: int | None = Field(default=None, ge=1, le=5)
    impacto: int | None = Field(default=None, ge=1, le=5)


class ActaExtraida(BaseModel):
    fecha: str | None = Field(default=None, description="Fecha de la reunión tal como aparece en el acta, o null")
    asistentes: list[str] = Field(default_factory=list)
    decisiones: list[str] = Field(default_factory=list)
    acciones: list[AccionActa] = Field(default_factory=list)
    riesgos: list[RiesgoActa] = Field(default_factory=list)


class PropuestaHistoria(BaseModel):
    """Esquema plano para proponer una historia de usuario a partir de una acción del acta."""

    titulo: str = Field(description="Debe empezar por: Como <rol> quiero <objetivo> para <beneficio>")
    criterio_1: str = Field(description="Primer criterio Gherkin: Dado <contexto>, cuando <acción>, entonces <resultado>")
    criterio_2: str = Field(description="Segundo criterio Gherkin: Dado <contexto>, cuando <acción>, entonces <resultado>")
    puntos: int = Field(description="Estimación Fibonacci: 1, 2, 3, 5, 8 o 13")
    prioridad: str = Field(default="Alta", description="Alta, Media o Baja")


SISTEMA_EXTRACCION = (
    "Extraes información de actas de seguimiento de Atlántica Logística. "
    "Usa EXCLUSIVAMENTE lo que dice el acta: si un dato no aparece, devuelve null o una lista vacía. "
    "No inventes responsables, fechas ni riesgos. Copia nombres y fechas tal como aparecen."
)

SISTEMA_HISTORIAS = (
    "Eres un analista ágil de Atlántica Logística (ATL-PMO-009 §2). "
    "A partir de una acción real de un acta de Faro 2.0, propones una historia de usuario en formato "
    "«Como <rol> quiero <objetivo> para <beneficio>», con dos criterios de aceptación en formato Gherkin "
    "(«Dado ..., cuando ..., entonces ...») y una estimación válida de la serie 1, 2, 3, 5, 8 o 13 puntos. "
    "No inventes requisitos ni nombres ajenos a la acción suministrada."
)

SISTEMA_REDACCION = (
    "Eres un jefe de proyecto de Atlántica Logística (metodología ATL-PMO-009). "
    "Redactas el resumen ejecutivo semanal usando EXCLUSIVAMENTE los datos y fechas verificados que se te pasan. "
    "Copia las fechas y cifras exactamente tal como aparecen; no cambies ni un solo día ni un solo punto."
)

PROMPT_RESUMEN = (
    "Proyecto: {proyecto} · Semana: {semana}.\n"
    "Semáforo: General={sem_general}, Plazo={sem_plazo}, Coste={sem_coste}, Alcance={sem_alcance}.\n"
    "Sprint {sprint}: {completados} de {comprometidos} puntos completados ({porcentaje} %).\n"
    "Hitos próximos: {hitos}.\n"
    "Riesgos abiertos: {riesgos}.\n"
    "Decisiones que se necesitan de dirección: {decisiones}.\n\n"
    "Escribe un resumen ejecutivo de EXACTAMENTE tres líneas (sin viñetas ni numeración) usando solo estos datos."
)

HUELLA_PROMPT = huella_texto(SISTEMA_EXTRACCION + "\n" + SISTEMA_HISTORIAS + "\n" + SISTEMA_REDACCION + "\n" + PROMPT_RESUMEN)

RUBRICA_JUEZ = """C1 (Exactitud de cifras, fechas y semáforo):
  0 = Alguna cifra de sprint, fecha de hito o color del semáforo (4 columnas) contradice los datos de origen.
  1 = Cifras y semáforo correctos pero alguna imprecisión menor en la redacción del resumen.
  2 = Todas las cifras, fechas y los 4 colores del semáforo coinciden exactamente con los datos verificados.
C2 (Gestión de riesgos y escalado ATL-PMO-009 §5):
  0 = Omite riesgos abiertos, falla el cálculo P×I o no marca «Sí» en riesgos con exposición ≥ 15.
  1 = Cálculo y escalado correctos pero falta detalle operativo en responsable o plan de respuesta.
  2 = Todos los riesgos ordenados por exposición con P, I, escalado ≥ 15, responsable y plan de respuesta.
C3 (Historias propuestas y validación DoR):
  0 = No propone historias desde las acciones o ignora los resultados de problemas_preparacion.
  1 = Propone historias con validación pero con redacción poco fiel a las acciones del acta.
  2 = Historias derivadas de acciones reales del acta y validadas rigurosamente con problemas_preparacion y Gherkin.
C4 (Conformidad, no invención y trazabilidad):
  0 = Faltan secciones obligatorias, inventa datos ajenos al acta/backlog o faltan fuentes/huella.
  1 = Estructura completa pero alguna advertencia de trazabilidad o fuente queda incompleta.
  2 = Ocho secciones en orden, cero invenciones en el resumen, todas las fuentes y huella del prompt presentes."""

HUELLA_RUBRICA = huella_texto(RUBRICA_JUEZ)


# ---------------------------------------------------------------- 5 entradas semanales reales
@dataclass(frozen=True)
class SemanaPMO:
    doc_id: str
    proyecto: str
    semana: str
    nombre_acta: str
    es_acta_repo: bool
    sprint: int
    comprometidos: int
    completados: int
    desviacion_plazo: float
    desviacion_coste: float
    desviacion_alcance: float
    hitos: list[tuple[str, str, str, str]]        # (hito, fecha, estado, fuente)
    riesgos_base: list[tuple[str, int, int, str, str, str]]  # (desc, P, I, responsable, plan, fuente)
    decisiones_direccion: list[tuple[str, str]]   # (decision, fuente)
    fuentes_extra: list[str] = field(default_factory=list)


SEMANAS_R3: list[SemanaPMO] = [
    SemanaPMO(
        doc_id="PMO-01_11-03",
        proyecto="Faro 2.0",
        semana="2 al 6 de noviembre de 2026",
        nombre_acta="2026-11-03_seguimiento_faro2.md",
        es_acta_repo=True,
        sprint=21,
        comprometidos=31,
        completados=26,
        desviacion_plazo=4.0,
        desviacion_coste=0.0,
        desviacion_alcance=0.0,
        hitos=[
            ("Entrega de credenciales de telemetría frigoríficos", "14/11/2026", "En plazo", "2026-11-03_seguimiento_faro2.md"),
            ("Arranque del sprint 22 con historias de Nortia", "09/11/2026", "En plazo", "2026-11-03_seguimiento_faro2.md"),
        ],
        riesgos_base=[],
        decisiones_direccion=[],
    ),
    SemanaPMO(
        doc_id="PMO-02_11-10",
        proyecto="Faro 2.0",
        semana="9 al 13 de noviembre de 2026",
        nombre_acta="2026-11-10_seguimiento_faro2.md",
        es_acta_repo=True,
        sprint=22,
        comprometidos=34,
        completados=0,
        desviacion_plazo=4.0,
        desviacion_coste=0.0,
        desviacion_alcance=0.0,
        hitos=[
            ("Estudio de coste de caché de posiciones de mapas", "17/11/2026", "En plazo", "2026-11-10_seguimiento_faro2.md"),
            ("Entrega de credenciales de telemetría frigoríficos", "14/11/2026", "En plazo", "2026-11-03_seguimiento_faro2.md"),
        ],
        riesgos_base=[
            ("Retraso en credenciales de telemetría de frigoríficos", 3, 4, "Lucía Prieto",
             "Escalado al director comercial del proveedor", "2026-11-10_seguimiento_faro2.md"),
        ],
        decisiones_direccion=[],
    ),
    SemanaPMO(
        doc_id="PMO-03_11-17",
        proyecto="Faro 2.0",
        semana="16 al 20 de noviembre de 2026",
        nombre_acta="2026-11-17_seguimiento_faro2.md",
        es_acta_repo=True,
        sprint=22,
        comprometidos=34,
        completados=18,
        desviacion_plazo=8.0,
        desviacion_coste=0.0,
        desviacion_alcance=8.0,
        hitos=[
            ("Congelación de alcance del piloto", "11/12/2026", "En plazo", "informe_estado_2026-11-20.md"),
            ("Piloto con 20 tiendas de Nortia", "15/01/2027", "En riesgo", "informe_estado_2026-11-20.md"),
        ],
        riesgos_base=[],
        decisiones_direccion=[
            ("Confirmar la fecha del piloto del 15/01/2027 sabiendo que el riesgo de plazo tiene exposición 16",
             "informe_estado_2026-11-20.md"),
        ],
        fuentes_extra=["datos/atlantica/proyectos/informe_estado_2026-11-20.md"],
    ),
    SemanaPMO(
        doc_id="PMO-04_11-24",
        proyecto="Faro 2.0",
        semana="23 al 27 de noviembre de 2026",
        nombre_acta="2026-11-24_seguimiento_faro2.md",
        es_acta_repo=True,
        sprint=22,
        comprometidos=34,
        completados=30,
        desviacion_plazo=8.0,
        desviacion_coste=0.0,
        desviacion_alcance=8.0,
        hitos=[
            ("Congelación de alcance del piloto", "11/12/2026", "En plazo", "informe_estado_2026-11-20.md"),
            ("Piloto con 20 tiendas de Nortia", "15/01/2027", "En riesgo", "informe_estado_2026-11-20.md"),
        ],
        riesgos_base=[
            ("Plazo ajustado del piloto por Navidad y congelación de cambios", 4, 4, "Lucía Prieto",
             "Escalado a dirección; priorizar alcance mínimo y pruebas de carga", "informe_estado_2026-11-20.md"),
            ("Equipo de diseño de una sola persona", 2, 3, "Lucía Prieto",
             "Identificar apoyo en el equipo de diseño del portal de empleados", "informe_estado_2026-11-20.md"),
        ],
        decisiones_direccion=[
            ("Confirmar el apoyo temporal del equipo de diseño del portal de empleados durante la baja del 9 al 20 de diciembre",
             "2026-11-24_seguimiento_faro2.md"),
        ],
        fuentes_extra=["datos/atlantica/proyectos/informe_estado_2026-11-20.md"],
    ),
    SemanaPMO(
        doc_id="PMO-05_12-01",
        proyecto="Faro 2.0",
        semana="30 de noviembre al 4 de diciembre de 2026",
        nombre_acta="acta_12_01.md",
        es_acta_repo=False,
        sprint=23,
        comprometidos=32,
        completados=16,
        desviacion_plazo=8.0,
        desviacion_coste=0.0,
        desviacion_alcance=4.0,
        hitos=[
            ("Congelación de alcance del piloto", "11/12/2026", "En plazo", "acta_12_01.md"),
            ("Piloto con 20 tiendas de Nortia", "15/01/2027", "En riesgo", "acta_12_01.md"),
        ],
        riesgos_base=[],
        decisiones_direccion=[
            ("Validar con Operaciones la ventana de despliegue del piloto tras el 7 de enero",
             "acta_12_01.md"),
        ],
    ),
]


@dataclass
class HistoriaValidada:
    accion_origen: str
    responsable_origen: str
    titulo: str
    criterios: list[str]
    puntos: int
    prioridad: str
    problemas_dor: list[str]
    gherkin_ok: bool
    estado_validacion: str


@dataclass
class DatosInformePMO:
    semana_cfg: SemanaPMO
    fuente_acta: str
    texto_acta: str
    acta: ActaExtraida
    avisos_trazabilidad_acta: list[str]
    semaforos: dict[str, str]
    porcentaje_sprint: int
    riesgos_consolidados: list[dict[str, Any]]
    historias_propuestas: list[HistoriaValidada]
    backlog_resumen: dict[str, Any]
    backlog_sin_dor: list[dict[str, Any]]
    meta: MetadatosGeneracion
    registros: list[RegistroFuente] = field(default_factory=list)


def leer_texto_acta(cfg: SemanaPMO) -> tuple[str, str]:
    if cfg.es_acta_repo:
        ruta = CARPETA_ACTAS / cfg.nombre_acta
        return ruta_fs(ruta).read_text(encoding="utf-8"), f"datos/atlantica/proyectos/actas/{cfg.nombre_acta}"
    ruta = CARPETA_ENTRADAS / cfg.nombre_acta
    return ruta_fs(ruta).read_text(encoding="utf-8"), f"documental/entradas/{cfg.nombre_acta}"


def extraer_y_verificar_acta(texto: str) -> tuple[ActaExtraida, list[str]]:
    """Extrae el acta con ``llm.estructurado``, normaliza fechas estrictamente y verifica trazabilidad."""
    acta = llm.estructurado(texto, ActaExtraida, sistema=SISTEMA_EXTRACCION, temperatura=0.0)
    fecha_norm = normalizar_fecha_estricta(acta.fecha)
    anio_reunion = int(fecha_norm[:4]) if fecha_norm else 2026
    if fecha_norm:
        acta.fecha = fecha_norm
    avisos: list[str] = []
    if not fecha_norm:
        avisos.append(f"Fecha de reunión no normalizable a ISO: {acta.fecha!r}")

    for asistente in acta.asistentes:
        ok, modo = verificar_nombre_en_texto(asistente, texto)
        if not ok:
            avisos.append(f"Asistente no verificado en el acta: {asistente} ({modo})")
    for accion in acta.acciones:
        if accion.fecha:
            fn = normalizar_fecha_estricta(accion.fecha, anio_defecto=anio_reunion)
            if fn:
                accion.fecha = fn
            else:
                avisos.append(f"Fecha de acción no normalizable (se conserva original): {accion.fecha!r}")
        if accion.responsable:
            ok, modo = verificar_nombre_en_texto(accion.responsable, texto)
            if not ok:
                avisos.append(f"Responsable no verificado en el acta: {accion.responsable} ({modo})")
        else:
            avisos.append(f"Acción sin responsable explícito: {accion.descripcion}")
    for riesgo in acta.riesgos:
        if riesgo.probabilidad is None or riesgo.impacto is None:
            avisos.append(f"Riesgo sin probabilidad o impacto en extracción: {riesgo.descripcion}")
    return acta, avisos


def proponer_y_validar_historias(acta: ActaExtraida, limite: int = 3) -> list[HistoriaValidada]:
    """Propone historias a partir de las acciones extraídas y las valida con ``problemas_preparacion``."""
    historias: list[HistoriaValidada] = []
    for accion in acta.acciones[:limite]:
        prompt = (
            f"Acción del acta: {accion.descripcion}\n"
            f"Responsable mencionado: {accion.responsable or 'sin asignar'}\n"
            f"Fecha límite: {accion.fecha or 'sin fecha'}\n\n"
            "Propón una historia de usuario conforme a ATL-PMO-009 §2 (título «Como ... quiero ... para ...», "
            "dos criterios Gherkin «Dado ..., cuando ..., entonces ...» y puntos Fibonacci 1/2/3/5/8/13)."
        )
        prop = llm.estructurado(prompt, PropuestaHistoria, sistema=SISTEMA_HISTORIAS, temperatura=0.0)
        criterios = [c.strip() for c in (prop.criterio_1, prop.criterio_2) if c and c.strip()]
        problemas = problemas_preparacion({"titulo": prop.titulo, "criterios": criterios, "puntos": prop.puntos})
        gherkin_ok = len(criterios) >= 2 and all(bool(PATRON_GHERKIN.match(c)) for c in criterios)
        if not gherkin_ok:
            problemas = list(problemas) + ["Algún criterio de aceptación no sigue el formato Gherkin (Dado..., cuando..., entonces...)"]
        estado = "Preparada" if not problemas else "Requiere ajuste"
        historias.append(HistoriaValidada(
            accion_origen=accion.descripcion,
            responsable_origen=accion.responsable or "Sin asignar",
            titulo=prop.titulo.strip(),
            criterios=criterios,
            puntos=prop.puntos,
            prioridad=prop.prioridad,
            problemas_dor=problemas,
            gherkin_ok=gherkin_ok,
            estado_validacion=estado,
        ))
    return historias


def calcular_semaforos(cfg: SemanaPMO) -> dict[str, str]:
    """Calcula los cuatro semáforos ATL-PMO-009 §4: General, Plazo, Coste y Alcance."""
    hito_peligro = any(estado == "En riesgo" for _, _, estado, _ in cfg.hitos)
    plazo = semaforo(cfg.desviacion_plazo, hito_peligro)
    coste = semaforo(cfg.desviacion_coste, False)
    alcance = semaforo(cfg.desviacion_alcance, False)
    orden = ["Verde", "Ámbar", "Rojo"]
    general = max([plazo, coste, alcance], key=orden.index)
    return {"General": general, "Plazo": plazo, "Coste": coste, "Alcance": alcance}


def consolidar_riesgos(cfg: SemanaPMO, acta: ActaExtraida, fuente_acta: str) -> list[dict[str, Any]]:
    """Combina riesgos heredados + riesgos extraídos del acta, calcula exposición y ordena descendente."""
    consolidados: list[dict[str, Any]] = []
    vistos: set[str] = set()
    for desc, p, i, resp, plan, fuente in cfg.riesgos_base:
        exp = exposicion_riesgo(p, i)
        consolidados.append({
            "descripcion": desc, "p": p, "i": i, "exposicion": exp["exposicion"],
            "escalar": exp["escalar"], "responsable": resp, "plan": plan, "fuente": fuente,
        })
        vistos.add(desc.lower()[:28])

    for r in acta.riesgos:
        if r.probabilidad is None or r.impacto is None:
            continue
        clave = r.descripcion.lower()[:28]
        if clave in vistos:
            continue
        exp = exposicion_riesgo(r.probabilidad, r.impacto)
        plan = (
            "Escalar al comité de dirección y activar mitigación en seguimiento semanal (ATL-PMO-009 §5)"
            if exp["escalar"]
            else "Monitorizar en la reunión semanal de seguimiento"
        )
        consolidados.append({
            "descripcion": r.descripcion, "p": r.probabilidad, "i": r.impacto,
            "exposicion": exp["exposicion"], "escalar": exp["escalar"],
            "responsable": "Lucía Prieto", "plan": plan, "fuente": fuente_acta,
        })
        vistos.add(clave)
    consolidados.sort(key=lambda item: (-item["exposicion"], item["descripcion"]))
    return consolidados


def preparar_datos(cfg: SemanaPMO) -> DatosInformePMO:
    """Fase de extracción del acta + consulta de backlog + propuesta y validación DoR + cálculos."""
    texto_acta, fuente_acta = leer_texto_acta(cfg)
    acta, avisos_acta = extraer_y_verificar_acta(texto_acta)
    semaforos = calcular_semaforos(cfg)
    porcentaje = round(100 * cfg.completados / cfg.comprometidos) if cfg.comprometidos else 0
    riesgos = consolidar_riesgos(cfg, acta, fuente_acta)
    historias = proponer_y_validar_historias(acta)

    # Lectura sin escritura sobre el backlog de referencia del curso
    backlog = Backlog(ruta=BACKLOG_ORIGEN, reiniciar=False)
    metricas_bl = backlog.metricas_sprint(cfg.sprint)
    sin_dor = historias_no_preparadas(backlog)

    fuentes_entrada = [fuente_acta, "datos/atlantica/proyectos/backlog.json"] + list(cfg.fuentes_extra)
    meta = MetadatosGeneracion(
        documento_id=cfg.doc_id,
        reto="R3 · PMO Copilot",
        normativa=NORMATIVA,
        modelo_redaccion=llm.MODELO_CHAT,
        huella_prompt=HUELLA_PROMPT,
        fecha_generacion=fecha_iso_actual(),
        fuentes_entrada=fuentes_entrada,
    )
    registros = [
        RegistroFuente("Fecha del acta", acta.fecha or "desconocida", fuente_acta, "ATL-PMO-009 §6", "extraer_y_verificar_acta"),
        RegistroFuente("Semáforo (4 ejes)", " / ".join(f"{k}={v}" for k, v in semaforos.items()),
                       fuente_acta, "ATL-PMO-009 §4", "semaforo"),
        RegistroFuente(f"Avance sprint {cfg.sprint}", f"{cfg.completados} de {cfg.comprometidos} puntos ({porcentaje} %)",
                       fuente_acta, "ATL-PMO-009 §4", "calcular_avance"),
        RegistroFuente("Backlog de referencia", f"{len(backlog.listar())} elementos ({len(sin_dor)} historias sin DoR)",
                       "datos/atlantica/proyectos/backlog.json", "ATL-PMO-009 §§2-3", "historias_no_preparadas"),
        RegistroFuente("Riesgos consolidados", f"{len(riesgos)} ({sum(1 for r in riesgos if r['escalar'])} a escalar)",
                       fuente_acta, "ATL-PMO-009 §5", "exposicion_riesgo"),
        RegistroFuente("Historias propuestas", f"{len(historias)} ({sum(1 for h in historias if h.estado_validacion == 'Preparada')} preparadas)",
                       fuente_acta, "ATL-PMO-009 §2", "problemas_preparacion"),
    ]
    return DatosInformePMO(
        semana_cfg=cfg,
        fuente_acta=fuente_acta,
        texto_acta=texto_acta,
        acta=acta,
        avisos_trazabilidad_acta=avisos_acta,
        semaforos=semaforos,
        porcentaje_sprint=porcentaje,
        riesgos_consolidados=riesgos,
        historias_propuestas=historias,
        backlog_resumen=metricas_bl,
        backlog_sin_dor=sin_dor,
        meta=meta,
        registros=registros,
    )


def redactar_resumen(datos: DatosInformePMO) -> str:
    cfg = datos.semana_cfg
    hitos_txt = "; ".join(f"{h} el {f} ({e})" for h, f, e, _ in cfg.hitos) or "ninguno"
    riesgos_txt = "; ".join(
        f"{r['descripcion']} (exposición {r['exposicion']}, escalar: {'Sí' if r['escalar'] else 'No'})"
        for r in datos.riesgos_consolidados
    ) or "ninguno"
    dec_txt = "; ".join(d for d, _ in cfg.decisiones_direccion) or "ninguna"
    prompt = PROMPT_RESUMEN.format(
        proyecto=cfg.proyecto,
        semana=cfg.semana,
        sem_general=datos.semaforos["General"],
        sem_plazo=datos.semaforos["Plazo"],
        sem_coste=datos.semaforos["Coste"],
        sem_alcance=datos.semaforos["Alcance"],
        sprint=cfg.sprint,
        completados=cfg.completados,
        comprometidos=cfg.comprometidos,
        porcentaje=datos.porcentaje_sprint,
        hitos=hitos_txt,
        riesgos=riesgos_txt,
        decisiones=dec_txt,
    )
    return llm.chat(prompt, sistema=SISTEMA_REDACCION, temperatura=0.0).strip()


def ensamblar_documento(datos: DatosInformePMO, resumen: str) -> str:
    cfg = datos.semana_cfg
    s = datos.semaforos
    sec2 = (
        "| General | Plazo | Coste | Alcance |\n"
        "| --- | --- | --- | --- |\n"
        f"| {s['General']} | {s['Plazo']} | {s['Coste']} | {s['Alcance']} |\n\n"
        f"Desviaciones registradas: plazo {cfg.desviacion_plazo:g} %, coste {cfg.desviacion_coste:g} % "
        f"(sin desviación negativa reportada), alcance {cfg.desviacion_alcance:g} % (`semaforo`, ATL-PMO-009 §4)."
    )

    bl = datos.backlog_resumen
    sec3 = (
        f"Sprint {cfg.sprint}: **{cfg.completados} de {cfg.comprometidos} puntos completados ({datos.porcentaje_sprint} %)** "
        f"(fuente: `{datos.fuente_acta}`).\n\n"
        f"Contraste con `datos/atlantica/proyectos/backlog.json` (`metricas_sprint({cfg.sprint})`): "
        f"{bl['elementos']} elementos registrados en el backlog para el sprint {cfg.sprint} "
        f"({bl['completados']}/{bl['comprometidos']} puntos en estado `Hecho`; "
        f"{len(datos.backlog_sin_dor)} historias abiertas en el backlog incumplen DoR según `historias_no_preparadas`)."
    )

    sec4 = "| Hito | Fecha | Estado | Fuente |\n| --- | --- | --- | --- |\n" + "\n".join(
        f"| {h} | {f} | {e} | `{src}` |" for h, f, e, src in cfg.hitos
    )

    if datos.riesgos_consolidados:
        sec5 = (
            "| Riesgo | P | I | Exposición | ¿Escalar? | Responsable | Plan de respuesta | Fuente |\n"
            "| --- | ---: | ---: | ---: | --- | --- | --- | --- |\n"
            + "\n".join(
                f"| {r['descripcion']} | {r['p']} | {r['i']} | {r['exposicion']} | "
                f"{'Sí' if r['escalar'] else 'No'} | {r['responsable']} | {r['plan']} | `{r['fuente']}` |"
                for r in datos.riesgos_consolidados
            )
        )
    else:
        sec5 = "Sin riesgos abiertos con evaluación P × I registrada."

    sec6 = (
        "\n".join(f"- {d} (fuente: `{src}`)" for d, src in cfg.decisiones_direccion)
        if cfg.decisiones_direccion
        else "Ninguna."
    )

    if datos.historias_propuestas:
        filas_h = [
            "| # | Acción origen | Historia propuesta | Puntos | Validación DoR (`problemas_preparacion`) | Estado |",
            "| ---: | --- | --- | ---: | --- | --- |",
        ]
        detalles_h: list[str] = []
        for idx, h in enumerate(datos.historias_propuestas, 1):
            prob_txt = "Sin incumplimientos" if not h.problemas_dor else "; ".join(h.problemas_dor)
            filas_h.append(
                f"| {idx} | {h.accion_origen.replace('|', '/')} ({h.responsable_origen}) | "
                f"{h.titulo.replace('|', '/')} | {h.puntos} | {prob_txt.replace('|', '/')} | **{h.estado_validacion}** |"
            )
            crits = "\n".join(f"  - {c}" for c in h.criterios) or "  - (sin criterios)"
            detalles_h.append(f"- **H{idx}. {h.titulo}** (`{h.puntos}` pts, prioridad `{h.prioridad}` · `{h.estado_validacion}`):\n{crits}")
        sec7 = "\n".join(filas_h) + "\n\n**Criterios de aceptación propuestos:**\n" + "\n".join(detalles_h)
    else:
        sec7 = "No se extrajeron acciones del acta para proponer historias."

    avisos_md = (
        "\n\n**Avisos de trazabilidad de extracción del acta:**\n"
        + "\n".join(f"- ⚠️ {a}" for a in datos.avisos_trazabilidad_acta)
        if datos.avisos_trazabilidad_acta
        else "\n\n**Avisos de trazabilidad de extracción del acta:** ninguno."
    )
    sec8 = tabla_trazabilidad(datos.registros, datos.meta) + avisos_md

    partes = [
        f"# Informe de estado semanal · {cfg.proyecto} · {cfg.semana}",
        f"## {SECCIONES[0]}\n\n{resumen}",
        f"## {SECCIONES[1]}\n\n{sec2}",
        f"## {SECCIONES[2]}\n\n{sec3}",
        f"## {SECCIONES[3]}\n\n{sec4}",
        f"## {SECCIONES[4]}\n\n{sec5}",
        f"## {SECCIONES[5]}\n\n{sec6}",
        f"## {SECCIONES[6]}\n\n{sec7}",
        f"## {SECCIONES[7]}\n\n{sec8}",
    ]
    return "\n\n".join(partes) + "\n"


def comprobaciones_informe(documento: str, datos: DatosInformePMO) -> list[dict[str, Any]]:
    """Seis comprobaciones deterministas específicas del informe semanal ATL-PMO-009."""
    cfg = datos.semana_cfg
    titulos = extraer_titulos_h2(documento)
    c1 = {
        "comprobacion": "secciones_atl_pmo_009",
        "ok": titulos == SECCIONES,
        "detalle": f"{len(titulos)}/{len(SECCIONES)} secciones en orden",
    }

    sec2 = extraer_seccion(documento, SECCIONES[1])
    esperado_sem = f"| {datos.semaforos['General']} | {datos.semaforos['Plazo']} | {datos.semaforos['Coste']} | {datos.semaforos['Alcance']} |"
    m_sem = re.search(r"\| General \| Plazo \| Coste \| Alcance \|\n\| --- \| --- \| --- \| --- \|\n(\|.+\|)", sec2)
    c2_ok = bool(m_sem and m_sem.group(1).strip() == esperado_sem)
    c2 = {
        "comprobacion": "semaforo_cuatro_columnas",
        "ok": c2_ok,
        "detalle": m_sem.group(1).strip() if m_sem else "Tabla de 4 semáforos ausente o alterada",
    }

    sec3 = extraer_seccion(documento, SECCIONES[2])
    patron_cifras = rf"\b{cfg.completados} de {cfg.comprometidos} puntos completados \({datos.porcentaje_sprint} %\)"
    cifras_ok = bool(re.search(patron_cifras, sec3))
    sec5 = extraer_seccion(documento, SECCIONES[4])
    exposiciones_tabla: list[int] = []
    escalado_ok = True
    for r in datos.riesgos_consolidados:
        marca = "Sí" if r["escalar"] else "No"
        if f"| {r['p']} | {r['i']} | {r['exposicion']} | {marca} |" not in sec5:
            escalado_ok = False
        exposiciones_tabla.append(r["exposicion"])
    orden_ok = exposiciones_tabla == sorted(exposiciones_tabla, reverse=True)
    c3 = {
        "comprobacion": "cifras_y_escalado",
        "ok": cifras_ok and escalado_ok and orden_ok,
        "detalle": f"cifras={cifras_ok}, escalado={escalado_ok}, orden={orden_ok}",
    }

    sec1 = extraer_seccion(documento, SECCIONES[0])
    lineas_res = [l for l in sec1.splitlines() if l.strip()]
    fechas_permitidas = {f for _, f, _, _ in cfg.hitos}
    fechas_permitidas.update(re.findall(r"\b\d{1,2}/\d{1,2}/\d{4}\b", datos.texto_acta))
    fechas_prosa = re.findall(r"\b\d{1,2}/\d{1,2}/\d{4}\b", sec1)
    fechas_inventadas = [f for f in fechas_prosa if f not in fechas_permitidas]
    c4_ok = len(lineas_res) == 3 and not fechas_inventadas
    det_c4 = f"{len(lineas_res)} líneas en resumen"
    if fechas_inventadas:
        det_c4 += f"; fechas no respaldadas en prosa: {fechas_inventadas}"
    c4 = {"comprobacion": "resumen_y_fechas_prosa", "ok": c4_ok, "detalle": det_c4}

    sec7 = extraer_seccion(documento, SECCIONES[6])
    dor_ok = True
    for h in datos.historias_propuestas:
        if h.problemas_dor and f"{h.titulo.replace('|', '/')} | {h.puntos} | Sin incumplimientos | **Preparada**" in sec7:
            dor_ok = False
        if h.estado_validacion not in sec7:
            dor_ok = False
    c5 = {
        "comprobacion": "historias_validadas_dor",
        "ok": dor_ok and (bool(datos.historias_propuestas) or "No se extrajeron acciones" in sec7),
        "detalle": f"{len(datos.historias_propuestas)} historias validadas con problemas_preparacion",
    }

    c6 = comprobar_trazabilidad_basica(documento, datos.registros, datos.meta)
    return [c1, c2, c3, c4, c5, c6]


def datos_para_juez(datos: DatosInformePMO) -> str:
    cfg = datos.semana_cfg
    return (
        f"Proyecto {cfg.proyecto} · Semana {cfg.semana} · Acta fuente: {datos.fuente_acta}\n"
        f"Semáforo calculado: {datos.semaforos}\n"
        f"Sprint {cfg.sprint}: {cfg.completados} de {cfg.comprometidos} puntos ({datos.porcentaje_sprint} %)\n"
        f"Hitos: {cfg.hitos}\n"
        f"Riesgos consolidados: {datos.riesgos_consolidados}\n"
        f"Decisiones dirección: {cfg.decisiones_direccion}\n"
        f"Acciones extraídas del acta: {[a.model_dump() for a in datos.acta.acciones]}\n"
        f"Avisos trazabilidad acta: {datos.avisos_trazabilidad_acta}"
    )


def ejecutar_pipeline_semana(cfg: SemanaPMO, *, carpeta_salidas: Path = CARPETA_SALIDAS,
                             con_juez: bool = True) -> dict[str, Any]:
    datos = preparar_datos(cfg)
    resumen = redactar_resumen(datos)
    documento = ensamblar_documento(datos, resumen)
    ruta_md = guardar_salida(carpeta_salidas, cfg.doc_id, documento, datos.meta, datos.registros)
    texto_guardado = ruta_fs(ruta_md).read_text(encoding="utf-8")
    filas = comprobaciones_informe(texto_guardado, datos)
    juicio: JuicioRubrica | None = juzgar_documento(texto_guardado, datos_para_juez(datos), RUBRICA_JUEZ) if con_juez else None
    veredicto = veredicto_validacion(filas, juicio)
    return {
        "doc_id": cfg.doc_id,
        "ruta": str(ruta_md.relative_to(CARPETA_EQUIPO).as_posix()) if carpeta_salidas == CARPETA_SALIDAS else str(ruta_md),
        "sprint": cfg.sprint,
        "puntos": f"{cfg.completados}/{cfg.comprometidos}",
        "semaforos": datos.semaforos,
        "riesgos_escalados": sum(1 for r in datos.riesgos_consolidados if r["escalar"]),
        "historias_propuestas": len(datos.historias_propuestas),
        "historias_preparadas": sum(1 for h in datos.historias_propuestas if h.estado_validacion == "Preparada"),
        "avisos_trazabilidad_acta": datos.avisos_trazabilidad_acta,
        "comprobaciones": filas,
        "juicio": juicio.model_dump() | {"total": juicio.total} if juicio else None,
        "veredicto": veredicto,
        "modelo_redaccion": datos.meta.modelo_redaccion,
        "huella_prompt": datos.meta.huella_prompt,
        "huella_rubrica": HUELLA_RUBRICA,
    }


def ejecutar_lote(*, carpeta_salidas: Path = CARPETA_SALIDAS, con_juez: bool = True) -> list[dict[str, Any]]:
    return [ejecutar_pipeline_semana(s, carpeta_salidas=carpeta_salidas, con_juez=con_juez) for s in SEMANAS_R3]
