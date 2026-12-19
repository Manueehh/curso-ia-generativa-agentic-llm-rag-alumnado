"""Pipeline documental de R2 · InfraPilot.

Genera solicitudes de cambio para el CAB conformes a ATL-OPS-008 y ATL-INF-006:
- Extracción estructurada (campos opcionales) de peticiones reales de ``peticiones.jsonl``
  con normalización y verificación anti-invención por código.
- Validación (``validar_peticion``), estimación de coste (``estimar_coste``), Terraform
  (``generar_terraform``), ventana de cambio (respetando congelación 15/12–07/01) y pasos
  técnicos de marcha atrás calculados por código.
- El LLM redacta únicamente el resumen ejecutivo (3 líneas) y la explicación operativa del
  plan de marcha atrás a partir de los datos verificados.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from comun import llm
from equipos.e2_infrapilot.herramientas import (
    CATALOGO,
    ETIQUETAS_OBLIGATORIAS,
    estimar_coste,
    generar_terraform,
    validar_peticion,
)

from ...nucleo import (
    RAIZ,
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
    normalizar_texto,
    ruta_fs,
    tabla_trazabilidad,
    veredicto_validacion,
)

CARPETA_EQUIPO = Path(__file__).resolve().parents[1]
CARPETA_SALIDAS = CARPETA_EQUIPO / "salidas"
FICHERO_PETICIONES = RAIZ / "datos" / "atlantica" / "infra" / "peticiones.jsonl"
NORMATIVA = "datos/atlantica/documentos/08_procedimiento_gestion_cambios.md (ATL-OPS-008 v3.3) y ATL-INF-006 v5.0"

IDS_PETICIONES_R2 = ("INF-01", "INF-02", "INF-04", "INF-06", "INF-08")
FECHA_REFERENCIA = date(2026, 12, 18)

DIAS_SEMANA = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")

SECCIONES = [
    "1. Resumen ejecutivo y motivo",
    "2. Clasificación, responsable y ventana propuesta",
    "3. Recursos solicitados y estimación de coste",
    "4. Cumplimiento de la política (ATL-INF-006)",
    "5. Código Terraform y plan de despliegue",
    "6. Plan de marcha atrás (rollback)",
    "7. Trazabilidad y metadatos",
]


class PeticionExtraida(BaseModel):
    """Esquema plano con campos opcionales para extraer peticiones de infraestructura."""

    proyecto: str | None = Field(default=None, description="Nombre corto del proyecto tal como aparece, o null")
    entorno_raw: str | None = Field(default=None, description="Entorno mencionado (dev, pre, pro, preproducción, producción), o null")
    region: str | None = Field(default=None, description="Región AWS mencionada explícitamente (ej. us-east-1, eu-south-2), o null")
    centro_coste: str | None = Field(default=None, description="Código de 4 cifras del centro de coste tal como aparece, o null")
    tipo_instancia: str | None = Field(default=None, description="Tipo de máquina VM mencionado (ej. t3.medium, m6i.xlarge), o null")
    num_vms: int = Field(default=0, ge=0, description="Número de máquinas virtuales Linux pedidas (0 si ninguna)")
    incluye_postgres: bool = Field(default=False, description="True si pide base de datos PostgreSQL")
    incluye_bucket: bool = Field(default=False, description="True si pide bucket S3")
    bucket_publico: bool = Field(default=False, description="True si pide que el bucket tenga acceso público")
    incluye_balanceador: bool = Field(default=False, description="True si pide balanceador")
    incluye_k8s: bool = Field(default=False, description="True si pide clúster Kubernetes")
    nodos_k8s: int = Field(default=0, ge=0, description="Número de nodos del clúster Kubernetes (0 si no aplica)")
    tipo_nodo_k8s: str | None = Field(default=None, description="Tipo de nodo del clúster Kubernetes (ej. m6i.large), o null")
    motivo: str | None = Field(default=None, description="Finalidad o motivo mencionado en la petición, o null")


SISTEMA_EXTRACCION = (
    "Extraes parámetros de peticiones de infraestructura de Atlántica Logística. "
    "Usa EXCLUSIVAMENTE lo que aparece en el texto de la petición: si un dato (como centro de coste "
    "o región) no aparece, devuelve null o 0/false. No inventes ni completes campos ausentes."
)

SISTEMA_REDACCION = (
    "Eres un especialista en gestión de cambios e infraestructura de Atlántica Logística (ATL-OPS-008 y ATL-INF-006). "
    "Redacta de forma precisa usando EXCLUSIVAMENTE los datos verificados que se te pasan. "
    "No inventes importes, fechas, módulos ni aprobaciones."
)

PROMPT_RESUMEN = (
    "Petición {peticion_id} · Proyecto: {proyecto} · Entorno: {entorno} · Región: {region}.\n"
    "Solicitante/Responsable: {solicitante}.\n"
    "Recursos: {recursos}.\n"
    "Coste mensual estimado: {coste_total} EUR/mes.\n"
    "Resultado de validar_peticion (ATL-INF-006): {estado_cumplimiento}. Incumplimientos: {incumplimientos}.\n"
    "Requiere CAB: {requiere_cab}. Ventana propuesta: {ventana}.\n\n"
    "Escribe un resumen ejecutivo para el CAB de EXACTAMENTE tres líneas (sin viñetas ni numeración), "
    "mencionando el objetivo, el cumplimiento/coste y la decisión o bloqueo resultante usando solo estos datos."
)

PROMPT_ROLLBACK = (
    "Petición {peticion_id} · Entorno: {entorno} · Estado: {estado_cumplimiento}.\n"
    "Módulos implicados: {modulos}.\n"
    "Pasos técnicos de marcha atrás definidos por código:\n{pasos_rollback}\n\n"
    "Redacta en un párrafo breve (máximo 4 frases) la explicación operativa del plan de marcha atrás "
    "y el criterio de verificación posterior a la reversión, sin añadir herramientas ni pasos externos "
    "que no figuren en los datos."
)

HUELLA_PROMPT = huella_texto(SISTEMA_EXTRACCION + "\n" + SISTEMA_REDACCION + "\n" + PROMPT_RESUMEN + "\n" + PROMPT_ROLLBACK)

RUBRICA_JUEZ = """C1 (Exactitud de recursos y coste):
  0 = El coste total o los módulos no coinciden con estimar_coste o se inventan recursos.
  1 = El total coincide pero falta detalle o hay imprecisión menor en el desglose/prosa.
  2 = Recursos, versiones del catálogo y coste mensual coinciden exactamente con estimar_coste.
C2 (Cumplimiento de ATL-INF-006 y Terraform):
  0 = Genera Terraform desplegable para una petición no conforme, o contradice validar_peticion.
  1 = Refleja el veredicto global pero omite algún incumplimiento o aviso de validar_peticion.
  2 = Recoge exactamente validar_peticion; incluye HCL completo con 4 etiquetas si cumple, o bloqueo si no cumple.
C3 (Plan de marcha atrás y ventana ATL-OPS-008):
  0 = Falta el plan de marcha atrás o propone una ventana prohibida (p. ej. pro en congelación 15/12-07/01).
  1 = Incluye rollback y ventana pero con justificación incompleta o poco operativa.
  2 = Rollback concreto y verificable + ventana conforme a ATL-OPS-008 §3 (y nota de no aplicación automática §5).
C4 (Estructura y trazabilidad):
  0 = Faltan secciones obligatorias del CAB o hay campos inventados sin trazabilidad.
  1 = Estructura completa pero alguna fuente o metadato de reproducibilidad es incompleto.
  2 = Siete secciones en orden, todas las fuentes declaradas (entrada y herramientas) y modelo/huella presentes."""

HUELLA_RUBRICA = huella_texto(RUBRICA_JUEZ)


@dataclass
class DatosSolicitudCAB:
    doc_id: str
    peticion_id: str
    solicitante: str
    texto_original: str
    extraida: PeticionExtraida
    avisos_extraccion: list[str]
    peticion_normalizada: dict[str, Any]
    validacion: dict[str, Any]
    coste: dict[str, Any]
    terraform: str | None
    tipo_cambio: str
    ventana_propuesta: str
    pasos_rollback: list[str]
    meta: MetadatosGeneracion
    registros: list[RegistroFuente] = field(default_factory=list)


def cargar_peticiones(ids: tuple[str, ...] = IDS_PETICIONES_R2) -> list[dict[str, Any]]:
    """Carga las peticiones reales de ``datos/atlantica/infra/peticiones.jsonl``."""
    todas = [json.loads(l) for l in FICHERO_PETICIONES.read_text(encoding="utf-8").splitlines() if l.strip()]
    por_id = {p["id"]: p for p in todas}
    return [por_id[i] for i in ids]


def normalizar_entorno(entorno_raw: str | None, texto: str) -> str | None:
    """Normaliza el entorno a ``dev``, ``pre`` o ``pro`` usando el texto extraído y el original."""
    candidatos = [entorno_raw or "", texto]
    for c in candidatos:
        t = normalizar_texto(c)
        if re.search(r"\b(preproduccion|pre)\b", t):
            return "pre"
        if re.search(r"\b(produccion|pro)\b", t):
            return "pro"
        if re.search(r"\b(desarrollo|dev)\b", t):
            return "dev"
    return None


def _es_congelacion_navidad(fecha: date) -> bool:
    """ATL-OPS-008 §3: del 15 de diciembre al 7 de enero solo se admiten cambios de emergencia."""
    return (fecha.month == 12 and fecha.day >= 15) or (fecha.month == 1 and fecha.day <= 7)


def calcular_ventana_cambio(entorno: str | None, conforme: bool, fecha_ref: date = FECHA_REFERENCIA) -> tuple[str, str]:
    """Calcula ``(tipo_cambio, ventana_propuesta)`` según ATL-OPS-008 §§1-3 y ATL-INF-006 §9."""
    if not conforme:
        return (
            "Rechazada (no conforme con ATL-INF-006)",
            "Bloqueada hasta subsanar los incumplimientos de política; no procede asignar ventana ni elevar al CAB.",
        )
    if entorno == "pro":
        dia = fecha_ref + timedelta(days=1)
        # Buscamos el primer martes (1) o jueves (3) fuera de la congelación 15/12-07/01
        # y asegurando tiempo para presentar la solicitud antes del martes 14:00 previo al CAB del jueves 10:00.
        while _es_congelacion_navidad(dia) or dia.weekday() not in (1, 3):
            dia += timedelta(days=1)
        # Si es jueves inmediatamente tras la congelación (ej. 8 ene), el CAB de ese mismo día 10:00
        # permite ejecutar esa misma noche si se registró antes del martes previo a las 14:00.
        cab = dia if dia.weekday() == 3 else (dia - timedelta(days=5))
        while cab.weekday() != 3:
            cab -= timedelta(days=1)
        limite_registro = cab - timedelta(days=2)
        nota_cong = (
            " (primera ventana válida tras la congelación de cierre de año 15/12–07/01, ATL-OPS-008 §3)"
            if _es_congelacion_navidad(fecha_ref)
            else ""
        )
        ventana = (
            f"{DIAS_SEMANA[dia.weekday()].capitalize()} {dia.strftime('%d/%m/%Y')}, 22:00–02:00{nota_cong}. "
            f"Registro CAB antes del {DIAS_SEMANA[limite_registro.weekday()]} {limite_registro.strftime('%d/%m/%Y')} 14:00 "
            f"para comité del {DIAS_SEMANA[cab.weekday()]} {cab.strftime('%d/%m/%Y')} 10:00."
        )
        return ("Normal (requiere aprobación del CAB)", ventana)
    return (
        f"Estándar de entorno no productivo ({entorno})",
        "Horario laboral mediante pipeline CI/CD tras revisión del plan de Terraform por otra persona del equipo (ATL-INF-006 §9).",
    )


def pasos_rollback_por_recursos(recursos: list[dict[str, Any]], conforme: bool) -> list[str]:
    """Pasos técnicos deterministas de marcha atrás obligatorios por ATL-OPS-008 §2."""
    if not conforme:
        return [
            "No aplica ejecución de despliegue mientras existan incumplimientos de ATL-INF-006.",
            "Una vez subsanada la petición y validada por validar_peticion, adjuntar el plan de reversión de Terraform antes de registrar la solicitud.",
        ]
    modulos = {r["modulo"] for r in recursos}
    pasos = [
        "Revertir el commit de la solicitud en la rama de infraestructura y lanzar el plan de reversión desde el pipeline CI/CD.",
    ]
    if "postgres_gestionado" in modulos:
        pasos.append("Antes de destruir o restaurar `postgres_gestionado`, tomar instantánea final cifrada en eu-south-2 y verificar su integridad.")
    if "cluster_k8s" in modulos:
        pasos.append("Drenar cargas de trabajo del clúster `cluster_k8s` y redirigir el tráfico a la configuración anterior antes de retirar los nodos.")
    if "bucket_privado" in modulos:
        pasos.append("Conservar el versionado de `bucket_privado` y archivar objetos existentes antes de retirar el recurso para evitar pérdida de datos.")
    pasos.append("Ejecutar `terraform plan -destroy` revisado por un par y confirmar en monitorización que los servicios afectados vuelven al estado previo.")
    return pasos


def extraer_y_normalizar_peticion(entrada: dict[str, Any]) -> tuple[PeticionExtraida, dict[str, Any], list[str]]:
    """Extrae con ``llm.estructurado`` y normaliza/contrasta cada campo contra el texto original."""
    texto = entrada["texto"]
    solicitante = entrada["solicitante"]
    extraida = llm.estructurado(
        f"Solicitante: {solicitante}\nPetición: {texto}",
        PeticionExtraida,
        sistema=SISTEMA_EXTRACCION,
        temperatura=0.0,
    )
    avisos: list[str] = []
    texto_norm = normalizar_texto(texto)

    # 1. Entorno normalizado
    entorno = normalizar_entorno(extraida.entorno_raw, texto)
    if extraida.entorno_raw and normalizar_entorno(extraida.entorno_raw, "") != entorno:
        avisos.append(f"Entorno extraído ({extraida.entorno_raw!r}) corregido por código a {entorno!r}")

    # 2. Proyecto: solo se acepta si aparece en el texto original
    proyecto = (extraida.proyecto or "").strip().lower()
    if not proyecto or not re.search(rf"\b{re.escape(normalizar_texto(proyecto))}\b", texto_norm):
        if proyecto:
            avisos.append(f"Proyecto extraído ({proyecto!r}) no localizado literalmente en la petición")
        if m := re.search(r"proyecto\s+([a-záéíóúñ0-9_-]+)|para\s+([a-záéíóúñ0-9_-]+)(?:\s+en\s+(?:dev|pre|pro)|\s*:)", texto_norm):
            proyecto = m.group(1) or m.group(2)
            avisos.append(f"Proyecto ({proyecto!r}) recuperado del texto original")
        else:
            proyecto = "sin_especificar"

    # 3. Centro de coste: jamás se acepta uno inventado por el LLM
    cc_texto = re.findall(r"\b\d{4}\b", texto)
    centro_coste = (extraida.centro_coste or "").strip()
    if centro_coste and centro_coste not in cc_texto:
        avisos.append(f"Centro de coste inventado por el LLM ({centro_coste!r}) descartado; no consta en la petición")
        centro_coste = ""
    if not centro_coste and cc_texto:
        centro_coste = cc_texto[0]
        avisos.append(f"Centro de coste ({centro_coste}) recuperado del texto original")

    # 4. Región: solo se toma una explícita del texto; si no hay ninguna, por defecto eu-south-2 (ATL-INF-006 §2)
    regiones_texto = re.findall(r"\b[a-z]{2}-[a-z]+-\d\b", texto.lower())
    region = (extraida.region or "").strip().lower()
    if regiones_texto:
        if region != regiones_texto[0]:
            avisos.append(f"Región extraída ({region!r}) ajustada a la explícita en la petición ({regiones_texto[0]!r})")
        region = regiones_texto[0]
    else:
        if region and region != "eu-south-2":
            avisos.append(f"Región no solicitada ({region!r}) descartada; se aplica por defecto eu-south-2")
        region = "eu-south-2"

    # 5. Recursos normalizados y contrastados contra palabras clave de seguridad
    recursos: list[dict[str, Any]] = []
    pide_bucket = extraida.incluye_bucket or ("bucket" in texto_norm)
    bucket_pub = extraida.bucket_publico or ("bucket publico" in texto_norm or "acceso publico" in texto_norm)
    pide_pg = extraida.incluye_postgres or ("postgres" in texto_norm or "base de datos" in texto_norm)
    pide_bal = extraida.incluye_balanceador or ("balanceador" in texto_norm)
    pide_k8s = extraida.incluye_k8s or ("kubernetes" in texto_norm or "k8s" in texto_norm)

    if pide_k8s:
        nodos = extraida.nodos_k8s
        if nodos <= 0 and (m := re.search(r"(\d+)\s+nodos?", texto_norm)):
            nodos = int(m.group(1))
        tipos_k8s_validos = set(CATALOGO["cluster_k8s"]["coste_por_nodo"])
        tipo_nodo = (extraida.tipo_nodo_k8s or "").strip().lower()
        if tipo_nodo not in tipos_k8s_validos:
            if m := re.search(r"\b(m6i\.(?:large|xlarge))\b", texto.lower()):
                if tipo_nodo:
                    avisos.append(f"Tipo de nodo K8s extraído ({extraida.tipo_nodo_k8s!r}) normalizado a {m.group(1)!r}")
                tipo_nodo = m.group(1)
            else:
                tipo_nodo = "m6i.large"
        recursos.append({"modulo": "cluster_k8s", "nodos": nodos or 3, "tipo_nodo": tipo_nodo})

    num_vms = extraida.num_vms
    tipo_vm = extraida.tipo_instancia
    if not tipo_vm and (m := re.search(r"\b(t3\.(?:micro|small|medium)|m6i\.(?:large|xlarge)|g5\.xlarge)\b", texto.lower())):
        if not pide_k8s or m.group(1) != (extraida.tipo_nodo_k8s or ""):
            tipo_vm = m.group(1)
    if num_vms == 0 and tipo_vm and not pide_k8s:
        num_vms = 2 if re.search(r"\b(dos|2)\s+maquinas?\b", texto_norm) else 1
        avisos.append(f"Número de VMs ({num_vms}) inferido del texto original")
    if num_vms > 0 and tipo_vm:
        for _ in range(num_vms):
            recursos.append({"modulo": "vm_linux", "tipo_instancia": tipo_vm})

    if pide_bal:
        recursos.append({"modulo": "balanceador"})

    if pide_pg:
        if entorno == "pro":
            recursos.append({"modulo": "postgres_gestionado", "clase": "db.m6i.large", "multi_az": True, "dias_copia": 30})
        else:
            recursos.append({"modulo": "postgres_gestionado", "clase": "db.t3.medium", "multi_az": False, "dias_copia": 7})

    if pide_bucket:
        recurso_b: dict[str, Any] = {"modulo": "bucket_privado"}
        if bucket_pub:
            recurso_b["publico"] = True
        recursos.append(recurso_b)

    if recursos:
        recursos.insert(0, {"modulo": "red_base"})

    etiquetas = {"proyecto": proyecto, "entorno": entorno or "", "responsable": solicitante}
    if centro_coste:
        etiquetas["centro_coste"] = centro_coste

    peticion = {
        "proyecto": proyecto,
        "entorno": entorno,
        "region": region,
        "etiquetas": etiquetas,
        "recursos": recursos,
    }
    return extraida, peticion, avisos


def preparar_datos(entrada: dict[str, Any]) -> DatosSolicitudCAB:
    """Fase de extracción + normalización + herramientas deterministas de InfraPilot."""
    pet_id = entrada["id"]
    fuente_entrada = f"datos/atlantica/infra/peticiones.jsonl#{pet_id}"
    extraida, peticion, avisos_ext = extraer_y_normalizar_peticion(entrada)
    validacion = validar_peticion(peticion)
    recursos_catalogo = [r for r in peticion["recursos"] if r.get("modulo") in CATALOGO]
    try:
        coste = estimar_coste(recursos_catalogo)
    except (KeyError, TypeError) as error:
        coste = {"total": None, "detalle": [], "moneda": "EUR/mes", "error": str(error)}
    terraform = generar_terraform(peticion) if validacion["conforme"] else None
    tipo_cambio, ventana = calcular_ventana_cambio(peticion.get("entorno"), validacion["conforme"])
    pasos_rb = pasos_rollback_por_recursos(peticion["recursos"], validacion["conforme"])

    doc_id = f"{pet_id}_{peticion['proyecto']}_{peticion['entorno'] or 'sin_entorno'}"
    meta = MetadatosGeneracion(
        documento_id=doc_id,
        reto="R2 · InfraPilot",
        normativa=NORMATIVA,
        modelo_redaccion=llm.MODELO_CHAT,
        huella_prompt=HUELLA_PROMPT,
        fecha_generacion=fecha_iso_actual(),
        fuentes_entrada=[fuente_entrada, "datos/atlantica/documentos/06_politica_infraestructura_cloud.md",
                         "datos/atlantica/documentos/07_catalogo_modulos_terraform.md",
                         "datos/atlantica/documentos/08_procedimiento_gestion_cambios.md"],
    )
    registros = [
        RegistroFuente("Petición y solicitante", f"{pet_id} · {entrada['solicitante']}", fuente_entrada,
                       "Entrada original", "extraer_y_normalizar_peticion"),
        RegistroFuente("Entorno y región", f"{peticion['entorno']} · {peticion['region']}", fuente_entrada,
                       "ATL-INF-006 §§2-3", "extraer_y_normalizar_peticion"),
        RegistroFuente("Etiquetas obligatorias", json.dumps(peticion["etiquetas"], ensure_ascii=False), fuente_entrada,
                       "ATL-INF-006 §4", "extraer_y_normalizar_peticion"),
        RegistroFuente("Coste mensual estimado", f"{coste['total']} {coste.get('moneda', 'EUR/mes')}",
                       "datos/atlantica/documentos/07_catalogo_modulos_terraform.md", "ATL-INF-006 §8", "estimar_coste"),
        RegistroFuente("Cumplimiento ATL-INF-006", "Conforme" if validacion["conforme"] else "No conforme",
                       "datos/atlantica/documentos/06_politica_infraestructura_cloud.md", "ATL-INF-006 §§2-8", "validar_peticion"),
        RegistroFuente("Terraform HCL", "Generado (catálogo fijado)" if terraform else "Bloqueado por incumplimiento",
                       "datos/atlantica/documentos/07_catalogo_modulos_terraform.md", "ATL-OPS-008 §5", "generar_terraform"),
        RegistroFuente("Ventana propuesta", ventana, "datos/atlantica/documentos/08_procedimiento_gestion_cambios.md",
                       "ATL-OPS-008 §§2-3", "calcular_ventana_cambio"),
    ]
    return DatosSolicitudCAB(
        doc_id=doc_id,
        peticion_id=pet_id,
        solicitante=entrada["solicitante"],
        texto_original=entrada["texto"],
        extraida=extraida,
        avisos_extraccion=avisos_ext,
        peticion_normalizada=peticion,
        validacion=validacion,
        coste=coste,
        terraform=terraform,
        tipo_cambio=tipo_cambio,
        ventana_propuesta=ventana,
        pasos_rollback=pasos_rb,
        meta=meta,
        registros=registros,
    )


def redactar_con_llm(datos: DatosSolicitudCAB) -> tuple[str, str]:
    """Redacción controlada del resumen CAB (3 líneas) y nota operativa de rollback."""
    recursos_txt = ", ".join(r["modulo"] for r in datos.peticion_normalizada["recursos"]) or "ninguno"
    estado = "Conforme" if datos.validacion["conforme"] else "No conforme"
    inc = "; ".join(datos.validacion["incumplimientos"]) or "ninguno"
    prompt_res = PROMPT_RESUMEN.format(
        peticion_id=datos.peticion_id,
        proyecto=datos.peticion_normalizada["proyecto"],
        entorno=datos.peticion_normalizada["entorno"],
        region=datos.peticion_normalizada["region"],
        solicitante=datos.solicitante,
        recursos=recursos_txt,
        coste_total=datos.coste["total"],
        estado_cumplimiento=estado,
        incumplimientos=inc,
        requiere_cab="Sí" if datos.validacion["requiere_cab"] else "No",
        ventana=datos.ventana_propuesta,
    )
    resumen = llm.chat(prompt_res, sistema=SISTEMA_REDACCION, temperatura=0.0)

    prompt_rb = PROMPT_ROLLBACK.format(
        peticion_id=datos.peticion_id,
        entorno=datos.peticion_normalizada["entorno"],
        estado_cumplimiento=estado,
        modulos=recursos_txt,
        pasos_rollback="\n".join(f"- {p}" for p in datos.pasos_rollback),
    )
    nota_rb = llm.chat(prompt_rb, sistema=SISTEMA_REDACCION, temperatura=0.0)
    return resumen.strip(), nota_rb.strip()


def ensamblar_documento(datos: DatosSolicitudCAB, resumen: str, nota_rollback: str) -> str:
    """Construye la solicitud de cambio para el CAB conforme a ATL-OPS-008."""
    pet = datos.peticion_normalizada
    val = datos.validacion
    estado = "Conforme" if val["conforme"] else "No conforme"

    sec2 = "\n".join([
        "| Campo ATL-OPS-008 §2 | Valor | Fuente |",
        "| --- | --- | --- |",
        f"| Identificador de petición | `{datos.peticion_id}` | `peticiones.jsonl#{datos.peticion_id}` |",
        f"| Tipo de cambio | {datos.tipo_cambio} | `calcular_ventana_cambio` (ATL-OPS-008 §1) |",
        f"| Requiere aprobación CAB | {'Sí' if val['requiere_cab'] else 'No'} | `validar_peticion` (ATL-INF-006 §8) |",
        f"| Responsable / Solicitante | `{datos.solicitante}` | `peticiones.jsonl#{datos.peticion_id}` |",
        f"| Proyecto / Entorno / Región | `{pet['proyecto']}` / `{pet['entorno']}` / `{pet['region']}` | `extraer_y_normalizar_peticion` |",
        f"| Ventana propuesta | {datos.ventana_propuesta} | `calcular_ventana_cambio` (ATL-OPS-008 §3) |",
    ])

    filas_rec = [
        "| # | Módulo | Versión catálogo | Parámetros | Coste mensual (€) | Fuente |",
        "| ---: | --- | --- | --- | ---: | --- |",
    ]
    for idx, (rec, det) in enumerate(zip(pet["recursos"], datos.coste["detalle"]), 1):
        ver = CATALOGO[rec["modulo"]]["version"]
        params = ", ".join(f"{k}={v}" for k, v in rec.items() if k != "modulo") or "por defecto"
        filas_rec.append(f"| {idx} | `{rec['modulo']}` | `{ver}` | {params} | {det['coste']} | `estimar_coste` (ATL-INF-007) |")
    filas_rec.append(f"\n**Coste mensual total estimado:** **{datos.coste['total']} EUR/mes** (`estimar_coste`).")
    sec3 = "\n".join(filas_rec)

    inc_md = "\n".join(f"- ❌ {i}" for i in val["incumplimientos"]) if val["incumplimientos"] else "- ✅ Sin incumplimientos."
    avisos_md = "\n".join(f"- ⚠️ {a}" for a in val["avisos"]) if val["avisos"] else "- Ninguno."
    sec4 = "\n".join([
        f"- **Resultado (`validar_peticion`):** **{estado}**",
        f"- **Requiere CAB:** `{'Sí' if val['requiere_cab'] else 'No'}`",
        "",
        "**Incumplimientos detectados:**",
        inc_md,
        "",
        "**Avisos:**",
        avisos_md,
    ])

    if datos.terraform is not None:
        sec5 = "\n".join([
            "Código generado deterministamente mediante `generar_terraform` con versiones fijadas del catálogo ATL-INF-007:",
            "",
            "```hcl",
            datos.terraform.rstrip(),
            "```",
            "",
            "**Plan de despliegue y pruebas en preproducción (ATL-OPS-008 §§2 y 5):**",
            "- Ejecutar `terraform plan` en el pipeline CI/CD y verificar en preproducción las pruebas de conectividad, cifrado y copias de seguridad.",
            "- **Control ATL-OPS-008 §5:** el asistente prepara la solicitud y el plan de Terraform, pero **nunca aplica** cambios; la aplicación requiere aprobación humana registrada y ejecución desde el pipeline.",
        ])
    else:
        sec5 = "\n".join([
            "**No se genera Terraform desplegable (bloqueado por incumplimientos de ATL-INF-006).**",
            "",
            "- Se requiere corregir todos los incumplimientos listados en la sección 4 antes de emitir HCL o registrar la solicitud ante el CAB.",
            "- **Control ATL-OPS-008 §5:** ningún cambio se aplica automáticamente; toda solicitud requiere validación conforme y aprobación humana.",
        ])

    pasos_md = "\n".join(f"{i}. {p}" for i, p in enumerate(datos.pasos_rollback, 1))
    sec6 = f"{pasos_md}\n\n**Nota operativa de marcha atrás:**\n\n{nota_rollback}"

    avisos_ext_md = (
        "\n\n**Avisos de normalización/extracción:**\n" + "\n".join(f"- {a}" for a in datos.avisos_extraccion)
        if datos.avisos_extraccion
        else "\n\n**Avisos de normalización/extracción:** ninguno."
    )
    sec7 = (
        f"**Petición original (`{datos.peticion_id}`):** «{datos.texto_original}»\n\n"
        + tabla_trazabilidad(datos.registros, datos.meta)
        + avisos_ext_md
    )

    partes = [
        f"# Solicitud de cambio CAB · `{datos.peticion_id}` · `{pet['proyecto']}` ({pet['entorno']})",
        f"## {SECCIONES[0]}\n\n{resumen}",
        f"## {SECCIONES[1]}\n\n{sec2}",
        f"## {SECCIONES[2]}\n\n{sec3}",
        f"## {SECCIONES[3]}\n\n{sec4}",
        f"## {SECCIONES[4]}\n\n{sec5}",
        f"## {SECCIONES[5]}\n\n{sec6}",
        f"## {SECCIONES[6]}\n\n{sec7}",
    ]
    return "\n\n".join(partes) + "\n"


def comprobaciones_solicitud(documento: str, datos: DatosSolicitudCAB) -> list[dict[str, Any]]:
    """Cinco comprobaciones deterministas específicas de la solicitud CAB ATL-OPS-008."""
    titulos = extraer_titulos_h2(documento)
    c1 = {
        "comprobacion": "secciones_atl_ops_008",
        "ok": titulos == SECCIONES,
        "detalle": f"{len(titulos)}/{len(SECCIONES)} secciones en orden",
    }

    sec3 = extraer_seccion(documento, SECCIONES[2])
    total_str = f"**{datos.coste['total']} EUR/mes**"
    modulos_faltan = [r["modulo"] for r in datos.peticion_normalizada["recursos"] if f"`{r['modulo']}`" not in sec3]
    c2_ok = (total_str in sec3) and not modulos_faltan
    c2 = {
        "comprobacion": "coste_y_recursos",
        "ok": c2_ok,
        "detalle": f"Total {datos.coste['total']} EUR/mes · {len(datos.peticion_normalizada['recursos'])} módulos"
        if c2_ok else f"Desajuste coste/módulos ({modulos_faltan})",
    }

    sec4 = extraer_seccion(documento, SECCIONES[3])
    sec5 = extraer_seccion(documento, SECCIONES[4])
    estado = "Conforme" if datos.validacion["conforme"] else "No conforme"
    inc_faltan = [i for i in datos.validacion["incumplimientos"] if i not in sec4]
    if datos.validacion["conforme"]:
        etiquetas_ok = all(f'{e} = "' in sec5 for e in ETIQUETAS_OBLIGATORIAS)
        tf_ok = ('source    = "git::https://git.atlantica.example/infra/modulos.git//' in sec5) and etiquetas_ok
    else:
        tf_ok = ("No se genera Terraform desplegable" in sec5) and ('module "' not in sec5)
    c3_ok = (f"**{estado}**" in sec4) and not inc_faltan and tf_ok
    c3 = {
        "comprobacion": "cumplimiento_y_terraform",
        "ok": c3_ok,
        "detalle": f"{estado}; Terraform {'presente con 4 etiquetas' if datos.validacion['conforme'] else 'bloqueado correctamente'}"
        if c3_ok else f"Fallo en cumplimiento/Terraform (faltan={inc_faltan}, tf_ok={tf_ok})",
    }

    sec2 = extraer_seccion(documento, SECCIONES[1])
    sec6 = extraer_seccion(documento, SECCIONES[5])
    rb_ok = bool(sec6.strip()) and any(p in sec6 for p in datos.pasos_rollback)
    if datos.validacion["conforme"] and datos.peticion_normalizada["entorno"] == "pro":
        ventana_ejecucion = sec2.split("Registro CAB", 1)[0]
        ventana_ok = ("22:00–02:00" in ventana_ejecucion) and ("Martes" in ventana_ejecucion or "Jueves" in ventana_ejecucion) and not re.search(
            r"\b(1[5-9]|2\d|3[01])/12/2026\b|\b0[1-7]/01/2027\b", ventana_ejecucion
        )
    else:
        ventana_ok = datos.ventana_propuesta in sec2
    c4_ok = rb_ok and ventana_ok
    c4 = {
        "comprobacion": "rollback_y_ventana",
        "ok": c4_ok,
        "detalle": "Rollback y ventana conformes a ATL-OPS-008 §§2-3" if c4_ok else f"rb_ok={rb_ok}, ventana_ok={ventana_ok}",
    }

    c5 = comprobar_trazabilidad_basica(documento, datos.registros, datos.meta)
    sec1 = extraer_seccion(documento, SECCIONES[0])
    lineas_res = [l for l in sec1.splitlines() if l.strip()]
    importes_prosa = [float(m.replace(",", ".")) for m in re.findall(r"(\d+(?:[.,]\d+)?)\s*(?:€|EUR)", sec1)]
    importes_validos = {float(d["coste"]) for d in datos.coste.get("detalle", [])} | {300.0, 800.0}
    if datos.coste.get("total") is not None:
        importes_validos.add(float(datos.coste["total"]))
    importes_raros = [v for v in importes_prosa if v not in importes_validos]
    if len(lineas_res) != 3 or importes_raros:
        c5["ok"] = False
        c5["detalle"] = f"Resumen: {len(lineas_res)} líneas; importes no respaldados: {importes_raros}"
    else:
        c5["detalle"] = f"Fuentes, huella y resumen ({len(lineas_res)} líneas) verificados"
    c5["comprobacion"] = "trazabilidad_y_resumen"

    return [c1, c2, c3, c4, c5]


def datos_para_juez(datos: DatosSolicitudCAB) -> str:
    return (
        f"Petición original ({datos.peticion_id}, solicitante {datos.solicitante}): {datos.texto_original}\n"
        f"Petición normalizada: {json.dumps(datos.peticion_normalizada, ensure_ascii=False)}\n"
        f"Resultado validar_peticion: {json.dumps(datos.validacion, ensure_ascii=False)}\n"
        f"Resultado estimar_coste: {json.dumps(datos.coste, ensure_ascii=False)}\n"
        f"Ventana calculada: {datos.ventana_propuesta}\n"
        f"Terraform esperado: {'sí (conforme)' if datos.terraform else 'NO (bloqueado por incumplimiento)'}"
    )


def ejecutar_pipeline_entrada(entrada: dict[str, Any], *, carpeta_salidas: Path = CARPETA_SALIDAS,
                              con_juez: bool = True) -> dict[str, Any]:
    datos = preparar_datos(entrada)
    resumen, nota_rb = redactar_con_llm(datos)
    documento = ensamblar_documento(datos, resumen, nota_rb)
    ruta_md = guardar_salida(carpeta_salidas, datos.doc_id, documento, datos.meta, datos.registros)
    texto_guardado = ruta_fs(ruta_md).read_text(encoding="utf-8")
    filas = comprobaciones_solicitud(texto_guardado, datos)
    juicio: JuicioRubrica | None = juzgar_documento(texto_guardado, datos_para_juez(datos), RUBRICA_JUEZ) if con_juez else None
    veredicto = veredicto_validacion(filas, juicio)
    return {
        "doc_id": datos.doc_id,
        "peticion_id": datos.peticion_id,
        "ruta": str(ruta_md.relative_to(CARPETA_EQUIPO).as_posix()) if carpeta_salidas == CARPETA_SALIDAS else str(ruta_md),
        "conforme": datos.validacion["conforme"],
        "requiere_cab": datos.validacion["requiere_cab"],
        "coste_total": datos.coste["total"],
        "avisos_extraccion": datos.avisos_extraccion,
        "comprobaciones": filas,
        "juicio": juicio.model_dump() | {"total": juicio.total} if juicio else None,
        "veredicto": veredicto,
        "modelo_redaccion": datos.meta.modelo_redaccion,
        "huella_prompt": datos.meta.huella_prompt,
        "huella_rubrica": HUELLA_RUBRICA,
    }


def ejecutar_lote(*, carpeta_salidas: Path = CARPETA_SALIDAS, con_juez: bool = True) -> list[dict[str, Any]]:
    return [ejecutar_pipeline_entrada(e, carpeta_salidas=carpeta_salidas, con_juez=con_juez) for e in cargar_peticiones()]
