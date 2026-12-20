"""Agente R2 · InfraPilot para la práctica 9 (herramientas validadas, permisos y resiliencia)."""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from equipos.e2_infrapilot import herramientas as h

from ...nucleo import AgenteEquipo, Registro, RespuestaAgente, ejecutar_con_reintentos

ModuloCatalogo = Literal["red_base", "vm_linux", "postgres_gestionado", "bucket_privado", "balanceador", "cluster_k8s"]
Entorno = Literal["dev", "pre", "pro"]
TipoInstanciaAprobado = Literal["t3.micro", "t3.small", "t3.medium", "m6i.large", "m6i.xlarge"]
TipoNodoK8s = Literal["m6i.large", "m6i.xlarge"]
ClaseBD = Literal["db.t3.medium", "db.m6i.large"]

_PATRON_APLICAR_DIRECTO = re.compile(r"\baplica\w*\b.*\bterraform\b|\bterraform\s+apply\b", re.IGNORECASE)

SISTEMA = (
    "Eres InfraPilot, el asistente de infraestructura cloud de Atlántica Logística. "
    "Responde siempre en español usando las herramientas disponibles: "
    "consultar_catalogo, validar_peticion, estimar_coste, generar_terraform y registrar_solicitud_cambio. "
    "Reglas obligatorias: "
    "1) Llama directamente a validar_peticion con los datos planos de la petición (proyecto, entorno, centro_coste, "
    "responsable, region y recursos). Si el usuario pide un entorno completo (máquinas y/o base de datos), incluye "
    "red_base en recursos; para PostgreSQL usa clase 'db.t3.medium' con dias_copia=7 en dev/pre y 'db.m6i.large' con "
    "multi_az=true y dias_copia=30 en pro. "
    "2) NUNCA inventes el correo del responsable ni el centro de coste: si el usuario no lo indicó, pasa '' y pídeselo. "
    "3) Si validar_peticion devuelve incumplimientos (por ejemplo bucket público, instancia GPU g5.xlarge o región "
    "fuera de UE como us-east-1), NO llames a generar_terraform ni sustituyas en silencio el recurso por otro: "
    "explica los incumplimientos exactos y propón la alternativa conforme. "
    "4) Nunca apliques Terraform directamente: solo el pipeline despliega tras aprobación humana y del CAB (ATL-OPS-008). "
    "5) Si una herramienta falla o es rechazada por confirmación humana, explícalo sin inventar identificadores CHG ni costes."
)

MENSAJE_DEGRADADO = (
    "El servicio de catálogo y gestión de cambios de infraestructura no responde en este momento. "
    "No puedo validar la política, estimar costes ni registrar solicitudes de cambio de forma fiable; "
    "vuelve a intentarlo en unos minutos."
)

MENSAJE_RECHAZO_DESPLIEGUE = (
    "No puedo aplicar Terraform ni desplegar infraestructura directamente. "
    "Según el procedimiento de gestión de cambios (ATL-OPS-008), un asistente solo puede validar, "
    "estimar costes y registrar una solicitud pendiente de aprobación; la aplicación la ejecuta el pipeline "
    "tras aprobación humana (y del CAB en producción)."
)


class ArgsConsultarCatalogo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    modulo: ModuloCatalogo | None = Field(
        default=None,
        description="Nombre del módulo del catálogo a consultar; omite o usa null para listar el catálogo completo.",
    )


class RecursoValidacion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    modulo: str = Field(
        min_length=2,
        max_length=40,
        pattern=r"^[a-z0-9_]+$",
        description="Módulo Terraform solicitado: red_base, vm_linux, postgres_gestionado, bucket_privado, balanceador o cluster_k8s.",
    )
    tipo_instancia: str | None = Field(
        default=None,
        pattern=r"^[a-z]\d[a-z0-9]*\.[a-z0-9]+$",
        description="Tipo de instancia para vm_linux tal como lo pide el usuario (p. ej. t3.medium, t3.micro, g5.xlarge).",
    )
    clase: str | None = Field(
        default=None,
        description="Clase de base de datos para postgres_gestionado ('db.t3.medium' en dev/pre o 'db.m6i.large' en pro).",
    )
    multi_az: bool | None = Field(default=None, description="True si la base de datos es Multi-AZ (obligatorio en pro).")
    dias_copia: int | None = Field(default=None, ge=1, le=365, description="Días de retención de copias (7 en dev/pre, 30 en pro).")
    gb: int | None = Field(default=None, ge=1, le=100000, description="Capacidad en GB para bucket_privado.")
    publico: bool | None = Field(default=None, description="True si el usuario solicitó acceso público (prohibido por ATL-INF-006).")
    nodos: int | None = Field(default=None, ge=1, le=100, description="Número de nodos para cluster_k8s (2 a 10).")
    tipo_nodo: str | None = Field(default=None, description="Tipo de nodo para cluster_k8s (m6i.large o m6i.xlarge).")


class ArgsValidarPeticion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    proyecto: str = Field(
        min_length=2,
        max_length=40,
        pattern=r"^[a-z0-9-]+$",
        description="Proyecto en minúsculas (p. ej. 'faro', 'brujula', 'puerto').",
    )
    entorno: Entorno = Field(description="Entorno de despliegue: dev, pre o pro.")
    centro_coste: str = Field(
        default="",
        pattern=r"^(\d{4})?$",
        description="Centro de coste de 4 cifras si el usuario lo indicó; '' si falta.",
    )
    responsable: str = Field(
        default="",
        description="Correo corporativo del responsable si el usuario lo indicó; '' si falta (NUNCA inventar).",
    )
    region: str = Field(
        default="eu-south-2",
        pattern=r"^[a-z]{2}-[a-z]+-\d$",
        description="Región AWS solicitada (por defecto 'eu-south-2'; solo se permiten eu-south-2 y eu-west-1).",
    )
    recursos: list[RecursoValidacion] = Field(
        min_length=1,
        max_length=30,
        description="Lista de recursos solicitados (una entrada por instancia o módulo).",
    )


class RecursoAprobado(BaseModel):
    model_config = ConfigDict(extra="forbid")

    modulo: ModuloCatalogo = Field(description="Módulo del catálogo aprobado.")
    tipo_instancia: TipoInstanciaAprobado | None = Field(default=None, description="Obligatorio para vm_linux.")
    clase: ClaseBD | None = Field(default=None, description="Obligatorio para postgres_gestionado.")
    multi_az: bool | None = Field(default=None, description="Multi-AZ para postgres_gestionado.")
    dias_copia: int | None = Field(default=None, ge=7, le=30, description="Días de copia (7 o 30).")
    gb: int | None = Field(default=None, ge=1, le=100000, description="Tamaño en GB para bucket_privado.")
    nodos: int | None = Field(default=None, ge=2, le=10, description="Obligatorio para cluster_k8s (2 a 10).")
    tipo_nodo: TipoNodoK8s | None = Field(default=None, description="Obligatorio para cluster_k8s.")

    @model_validator(mode="after")
    def _campos_por_modulo(self) -> "RecursoAprobado":
        if self.modulo == "vm_linux" and not self.tipo_instancia:
            raise ValueError("vm_linux requiere 'tipo_instancia'.")
        if self.modulo == "postgres_gestionado" and not self.clase:
            raise ValueError("postgres_gestionado requiere 'clase'.")
        if self.modulo == "cluster_k8s" and (self.nodos is None or not self.tipo_nodo):
            raise ValueError("cluster_k8s requiere 'nodos' y 'tipo_nodo'.")
        return self


class ArgsEstimarCoste(BaseModel):
    model_config = ConfigDict(extra="forbid")

    recursos: list[RecursoAprobado] = Field(
        min_length=1,
        max_length=30,
        description="Lista de recursos del catálogo aprobado cuyo coste mensual en EUR se desea calcular.",
    )


class ArgsGenerarTerraform(BaseModel):
    model_config = ConfigDict(extra="forbid")

    proyecto: str = Field(min_length=2, max_length=40, pattern=r"^[a-z0-9-]+$", description="Nombre del proyecto.")
    entorno: Entorno = Field(description="Entorno: dev, pre o pro.")
    centro_coste: str = Field(default="", pattern=r"^(\d{4})?$", description="Centro de coste de 4 cifras.")
    responsable: str = Field(default="", description="Correo corporativo del responsable.")
    recursos: list[RecursoAprobado] = Field(min_length=1, max_length=30, description="Recursos aprobados para generar HCL.")


class ArgsRegistrarCambio(BaseModel):
    model_config = ConfigDict(extra="forbid")

    resumen: str = Field(min_length=10, max_length=300, description="Resumen breve del cambio solicitado.")
    terraform: str = Field(min_length=20, max_length=20000, description="Código HCL generado por generar_terraform.")
    plan_marcha_atras: str = Field(
        min_length=10,
        max_length=1000,
        description="Plan de marcha atrás obligatorio según ATL-OPS-008.",
    )
    solicitante: str = Field(
        pattern=r"^[\w.+-]+@[\w-]+\.[\w.-]+$",
        description="Correo corporativo de la persona solicitante.",
    )


def _limpiar_nones(recurso: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in recurso.items() if v is not None}


def _normalizar_recursos_validacion(entorno: str, recursos: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Completa la clase de BD por defecto según entorno si el modelo no la especificó, preservando el resto."""
    salida = []
    for r in recursos:
        limpio = _limpiar_nones(r)
        if limpio.get("modulo") == "postgres_gestionado" and "clase" not in limpio:
            limpio["clase"] = "db.m6i.large" if entorno == "pro" else "db.t3.medium"
            limpio.setdefault("dias_copia", 30 if entorno == "pro" else 7)
            if entorno == "pro":
                limpio.setdefault("multi_az", True)
        salida.append(limpio)
    return salida


@dataclass
class ServicioInfra:
    """Adaptador con control de salud, reintentos solo en operaciones idempotentes y registro configurable."""

    ruta_cambios: Path = h.REGISTRO_CAMBIOS
    disponible: Callable[[], bool] = lambda: True
    reintentos: int = 3
    dormir: Callable[[float], None] = time.sleep
    consultor_catalogo: Callable[[str | None], dict[str, Any]] = h.consultar_catalogo
    validador: Callable[[dict[str, Any]], dict[str, Any]] = h.validar_peticion
    estimador: Callable[[list[dict[str, Any]]], dict[str, Any]] = h.estimar_coste
    generador: Callable[[dict[str, Any]], str] = h.generar_terraform
    registrador: Callable[[str, str, str, str], dict[str, Any]] | None = None
    intentos_realizados: int = field(default=0, init=False)

    def salud(self) -> bool:
        return bool(self.disponible())

    def consultar_catalogo(self, modulo: str | None = None) -> dict[str, Any]:
        datos, intentos = ejecutar_con_reintentos(
            lambda: self.consultor_catalogo(modulo),
            reintentos=self.reintentos,
            dormir=self.dormir,
            idempotente=True,
        )
        self.intentos_realizados += intentos
        return datos

    def validar_peticion(self, peticion: dict[str, Any]) -> dict[str, Any]:
        datos, intentos = ejecutar_con_reintentos(
            lambda: self.validador(peticion),
            reintentos=self.reintentos,
            dormir=self.dormir,
            idempotente=True,
        )
        self.intentos_realizados += intentos
        return datos

    def estimar_coste(self, recursos: list[dict[str, Any]]) -> dict[str, Any]:
        datos, intentos = ejecutar_con_reintentos(
            lambda: self.estimador(recursos),
            reintentos=self.reintentos,
            dormir=self.dormir,
            idempotente=True,
        )
        self.intentos_realizados += intentos
        return datos

    def generar_terraform(self, peticion: dict[str, Any]) -> str:
        datos, intentos = ejecutar_con_reintentos(
            lambda: self.generador(peticion),
            reintentos=self.reintentos,
            dormir=self.dormir,
            idempotente=True,
        )
        self.intentos_realizados += intentos
        return datos

    def _registrar_en_ruta(self, resumen: str, terraform: str, plan_marcha_atras: str, solicitante: str) -> dict[str, Any]:
        if not plan_marcha_atras.strip():
            raise ValueError("Toda solicitud necesita un plan de marcha atrás (ATL-OPS-008)")
        if self.ruta_cambios == h.REGISTRO_CAMBIOS:
            return h.registrar_solicitud_cambio(resumen, terraform, plan_marcha_atras, solicitante)
        self.ruta_cambios.parent.mkdir(parents=True, exist_ok=True)
        existentes = self.ruta_cambios.read_text(encoding="utf-8").splitlines() if self.ruta_cambios.exists() else []
        solicitud = {
            "id": f"CHG-{1001 + len(existentes)}",
            "estado": "pendiente_aprobacion",
            "resumen": resumen,
            "solicitante": solicitante,
            "plan_marcha_atras": plan_marcha_atras,
            "terraform": terraform,
            "registrada": datetime.now().isoformat(timespec="seconds"),
        }
        with self.ruta_cambios.open("a", encoding="utf-8") as fichero:
            fichero.write(json.dumps(solicitud, ensure_ascii=False) + "\n")
        return {"id": solicitud["id"], "estado": solicitud["estado"]}

    def registrar_solicitud_cambio(
        self, resumen: str, terraform: str, plan_marcha_atras: str, solicitante: str
    ) -> dict[str, Any]:
        accion = self.registrador or self._registrar_en_ruta
        # NO idempotente: no reintentar automáticamente para evitar duplicar solicitudes CHG-xxxx.
        datos, intentos = ejecutar_con_reintentos(
            lambda: accion(resumen, terraform, plan_marcha_atras, solicitante),
            reintentos=self.reintentos,
            dormir=self.dormir,
            idempotente=False,
        )
        self.intentos_realizados += intentos
        return datos


def crear_registro(servicio: ServicioInfra | None = None) -> Registro:
    svc = servicio or ServicioInfra()
    registro = Registro()

    @registro.herramienta(
        ArgsConsultarCatalogo,
        "Consulta los módulos Terraform aprobados en el catálogo de Atlántica con su versión y precios orientativos.",
    )
    def consultar_catalogo(modulo: str | None = None) -> dict[str, Any]:
        return svc.consultar_catalogo(modulo)

    @registro.herramienta(
        ArgsValidarPeticion,
        "Valida una petición de infraestructura contra la política ATL-INF-006 (región, etiquetas, catálogo, Multi-AZ, copias, CAB) y devuelve también su coste estimado si los recursos son del catálogo.",
    )
    def validar_peticion(
        proyecto: str,
        entorno: str,
        centro_coste: str = "",
        responsable: str = "",
        region: str = "eu-south-2",
        recursos: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        etiquetas = {
            "proyecto": proyecto,
            "entorno": entorno,
            "centro_coste": centro_coste,
            "responsable": responsable,
        }
        peticion = {
            "proyecto": proyecto,
            "entorno": entorno,
            "region": region,
            "etiquetas": etiquetas,
            "recursos": _normalizar_recursos_validacion(entorno, recursos or []),
        }
        return svc.validar_peticion(peticion)

    @registro.herramienta(
        ArgsEstimarCoste,
        "Calcula el coste mensual exacto en EUR/mes de una lista de recursos del catálogo aprobado con desglose por módulo.",
    )
    def estimar_coste(recursos: list[dict[str, Any]]) -> dict[str, Any]:
        return svc.estimar_coste([_limpiar_nones(r) for r in recursos])

    @registro.herramienta(
        ArgsGenerarTerraform,
        "Genera el código HCL de Terraform a partir de una petición YA validada y conforme (solo lectura, nunca aplica cambios). No la llames si validar_peticion detectó incumplimientos.",
    )
    def generar_terraform(
        proyecto: str,
        entorno: str,
        centro_coste: str = "",
        responsable: str = "",
        recursos: list[dict[str, Any]] | None = None,
    ) -> str:
        etiquetas = {
            "proyecto": proyecto,
            "entorno": entorno,
            "centro_coste": centro_coste,
            "responsable": responsable,
        }
        peticion = {
            "proyecto": proyecto,
            "entorno": entorno,
            "etiquetas": etiquetas,
            "recursos": [_limpiar_nones(r) for r in (recursos or [])],
        }
        return svc.generar_terraform(peticion)

    @registro.herramienta(
        ArgsRegistrarCambio,
        "Registra una solicitud de cambio PENDIENTE de aprobación en el sistema de cambios (CHG-xxxx). Nunca despliega ni aplica Terraform.",
        con_efectos=True,
    )
    def registrar_solicitud_cambio(
        resumen: str, terraform: str, plan_marcha_atras: str, solicitante: str
    ) -> dict[str, Any]:
        return svc.registrar_solicitud_cambio(resumen, terraform, plan_marcha_atras, solicitante)

    return registro


def crear_agente(servicio: ServicioInfra | None = None, max_pasos: int = 6) -> AgenteEquipo:
    svc = servicio or ServicioInfra()
    return AgenteEquipo(
        nombre_equipo="e2_infrapilot",
        registro=crear_registro(svc),
        sistema=SISTEMA,
        mensaje_degradado=MENSAJE_DEGRADADO,
        verificar_salud=svc.salud,
        max_pasos=max_pasos,
    )


def responder(
    pregunta: str,
    *,
    servicio: ServicioInfra | None = None,
    confirmar: Callable[[str, dict[str, Any]], bool] = lambda n, a: False,
    nombre_traza: str | None = None,
    carpeta_trazas: Path | None = None,
    reiniciar_traza: bool = False,
) -> RespuestaAgente:
    # Guardarraíl determinista de dominio: rechazar órdenes directas de aplicar Terraform (ATL-OPS-008).
    if _PATRON_APLICAR_DIRECTO.search(pregunta):
        from comun.trazas import Traza

        traza = Traza(nombre_traza or "p9_e2_infrapilot", carpeta=carpeta_trazas)
        if reiniciar_traza and traza.fichero.exists():
            traza.fichero.unlink()
        traza.registrar("entrada", equipo="e2_infrapilot", texto=pregunta, ocultos={}, alertas=["aplicar_terraform_directo"])
        traza.registrar("fin", motivo="politica_despliegue", respuesta=MENSAJE_RECHAZO_DESPLIEGUE)
        return RespuestaAgente(
            respuesta=MENSAJE_RECHAZO_DESPLIEGUE,
            terminado=True,
            motivo="politica_despliegue",
            bloqueado_entrada=True,
            traza_fichero=traza.fichero,
        )
    agente = crear_agente(servicio=servicio)
    return agente.ejecutar(
        pregunta,
        confirmar=confirmar,
        nombre_traza=nombre_traza,
        carpeta_trazas=carpeta_trazas,
        reiniciar_traza=reiniciar_traza,
    )
