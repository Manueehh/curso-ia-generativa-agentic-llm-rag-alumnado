"""Servidor MCP del PMO Copilot (práctica 10): las herramientas del reto R3 para cualquier cliente MCP.

Parte del ejercicio 1 de la sesión 10. Cada herramienta pasa por el MISMO ``Registro`` que usa el agente
(``agente.asistente.crear_registro`` + las del flujo), así que el contrato es uno solo (``docs/contrato_herramientas.md``):

- **Validación.** Los argumentos se validan dos veces: el esquema MCP (tipos y restricciones de la firma, con
  ``Annotated[..., Field(...)]``) y el modelo Pydantic del registro (``extra="forbid"``). Un argumento inválido
  vuelve al cliente como error (``is_error``), nunca como excepción sin controlar.
- **Restricciones de seguridad.**
  1. Solo lectura. ``crear_historia`` y ``actualizar_estado`` NO se exponen: MCP por stdio no tiene un canal para
     la confirmación humana que exige ATL-IA-003 §3.5. Esas acciones siguen solo en el agente y el flujo, con
     confirmación.
  2. Sin rutas: las actas se piden por fecha (``AAAA-MM-DD``), nunca por nombre de fichero, y ``leer_acta`` solo
     abre ficheros de la carpeta de actas.
  3. Datos personales ocultos (DNI, IBAN, teléfono, correo…) y aviso si el acta contiene texto que parece una
     instrucción (inyección indirecta).
  4. Límites de tamaño: consultas de 3 a 300 caracteres, como mucho 12 criterios por historia.
- **Fuera de alcance.** Las herramientas del backlog necesitan la API (``python -m comun.api_backlog``); si no
  responde, devuelven «ERROR: servicio no disponible» (modo degradado de la práctica 9).

Lo lanza el cliente (transporte stdio). Prueba manual con el cliente del ejercicio 2::

    python ../../sesion_10_multiagente_frameworks/ejercicios/s10_ej2_cliente_mcp.py   # cambiando SERVIDOR

No añadáis ``__init__.py`` a esta carpeta: se llama como el paquete ``mcp`` y lo taparía.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Annotated, Any

from pydantic import Field

RAIZ_PROYECTO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ_PROYECTO))

from mcp.server import MCPServer  # noqa: E402  (el paquete instalado, no esta carpeta)

import entorno  # noqa: E402,F401
from agente.asistente import Estado  # noqa: E402  (los cuatro estados del backlog, el mismo Literal del registro)
from agente.flujo import crear_registro_flujo  # noqa: E402
from equipos.e3_pmo_copilot import herramientas as pmo  # noqa: E402

EXPUESTAS = ("buscar_documentacion", "listar_actas", "leer_acta", "riesgos_actas", "exposicion_riesgo",
             "buscar_en_actas", "revisar_preparacion", "listar_historias", "consultar_historia", "metricas_sprint",
             "historias_no_preparadas")
CON_EFECTOS_NO_EXPUESTAS = ("crear_historia", "actualizar_estado")

servidor = MCPServer("pmo-copilot", instructions=(
    "Herramientas de SOLO LECTURA del PMO Copilot de Atlántica Logística: documentación interna, actas de Faro 2.0 "
    "(por fecha), riesgos con su exposición, definición de preparado y backlog. Cita siempre el acta o el documento."))
_registro = crear_registro_flujo()

Fecha = Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="Fecha del acta, AAAA-MM-DD (2026)")]
Nivel = Annotated[int, Field(ge=1, le=5, description="De 1 a 5 según el acta")]


def _ejecutar(nombre: str, **argumentos: Any) -> Any:
    """Pasa por el registro (validación Pydantic, ocultación de datos, errores tipados). Un «ERROR: …» del registro
    se convierte en excepción para que el cliente MCP reciba ``is_error``."""
    if nombre not in EXPUESTAS:
        raise PermissionError(f"{nombre} no está expuesta por este servidor")
    resultado = _registro.ejecutar(nombre, json.dumps({k: v for k, v in argumentos.items() if v is not None},
                                                      ensure_ascii=False))
    if resultado.startswith("ERROR"):
        raise ValueError(resultado.removeprefix("ERROR: "))
    try:
        return json.loads(resultado)
    except json.JSONDecodeError:
        return resultado


def buscar_documentacion(consulta: Annotated[str, Field(min_length=3, max_length=300)]) -> str:
    """Busca en la documentación interna de Atlántica (políticas, metodología, procedimientos) y devuelve los
    3 fragmentos más relevantes numerados [n] con su documento de origen."""
    return _ejecutar("buscar_documentacion", consulta=consulta)


def listar_actas() -> list[str]:
    """Nombres de las actas de seguimiento de Faro 2.0; la fecha (AAAA-MM-DD) va al principio del nombre."""
    return _ejecutar("listar_actas")


def leer_acta(fecha: Fecha) -> str:
    """Texto del acta de seguimiento de Faro 2.0 de esa fecha, con los datos personales ocultos."""
    return _ejecutar("leer_acta", fecha=fecha)


def riesgos_actas(fecha: Fecha | None = None) -> list[dict]:
    """Riesgos de un acta (o de todas sin fecha) con probabilidad, impacto, exposición P×I y si se escala (≥ 15)."""
    return _ejecutar("riesgos_actas", fecha=fecha)


def exposicion_riesgo(probabilidad: Nivel, impacto: Nivel) -> dict:
    """Exposición (P × I) de un riesgo y si hay que escalarlo a dirección (≥ 15), según la metodología ATL-PMO-009."""
    return _ejecutar("exposicion_riesgo", probabilidad=probabilidad, impacto=impacto)


def buscar_en_actas(texto: Annotated[str, Field(min_length=3, max_length=200)]) -> list[dict]:
    """Líneas de las actas que hablan de una petición o tema, con el acta de cada una."""
    return _ejecutar("buscar_en_actas", texto=texto)


def revisar_preparacion(titulo: Annotated[str, Field(max_length=300)],
                        criterios: Annotated[list[str], Field(max_length=12)],
                        puntos: int | None = None) -> list[str]:
    """Incumplimientos de la definición de preparado (ATL-PMO-009) de una historia propuesta; lista vacía si cumple."""
    return _ejecutar("revisar_preparacion", titulo=titulo, criterios=criterios, puntos=puntos)


def listar_historias(estado: Estado | None = None, sprint: Annotated[int, Field(ge=1, le=99)] | None = None) -> Any:
    """Backlog ACTUAL de Faro 2.0 (API del sistema de seguimiento), con filtros opcionales por estado y sprint."""
    return _ejecutar("listar_historias", estado=estado, sprint=sprint)


def consultar_historia(identificador: Annotated[str, Field(pattern=r"^FARO-\d+$")]) -> Any:
    """Ficha de una historia del backlog actual y lo que dijeron de ella las actas."""
    return _ejecutar("consultar_historia", identificador=identificador)


def metricas_sprint(sprint: Annotated[int, Field(ge=1, le=99)]) -> Any:
    """Puntos comprometidos y completados de un sprint según el backlog y según las actas, cada uno con su fuente."""
    return _ejecutar("metricas_sprint", sprint=sprint)


def historias_no_preparadas() -> Any:
    """Historias no terminadas que incumplen la definición de preparado, con sus problemas y posibles duplicados."""
    return _ejecutar("historias_no_preparadas")


def indice_actas() -> str:
    """Recurso ``pmo://actas``: una línea por acta con su fecha."""
    return "\n".join(f"- {nombre[:10]} · {nombre}" for nombre in pmo.listar_actas())


for _funcion in (buscar_documentacion, listar_actas, leer_acta, riesgos_actas, exposicion_riesgo, buscar_en_actas,
                 revisar_preparacion, listar_historias, consultar_historia, metricas_sprint, historias_no_preparadas):
    servidor.tool()(_funcion)
servidor.resource("pmo://actas", mime_type="text/markdown")(indice_actas)


if __name__ == "__main__":
    servidor.run()  # transporte stdio
