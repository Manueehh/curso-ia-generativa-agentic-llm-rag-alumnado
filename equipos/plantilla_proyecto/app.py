"""Interfaz de PMO Copilot (práctica 11): ``streamlit run app.py``.

Primer incremento del asistente:

- Bienvenida transparente: es una IA, qué hace, qué no hace y que hay que revisar las fuentes.
- Tres rutas (``agente/interfaz.py``): los cambios de estado explícitos se preparan en código, sin modelo;
  actas, riesgos e historias van al flujo LangGraph (práctica 10, ADR-004) y el resto (backlog, métricas,
  documentación) al agente ReAct con RAG (prácticas 8 y 9).
- Fuentes visibles bajo cada respuesta (documentos, actas y sistema de seguimiento) y pasos del agente.
- Confirmación humana acción a acción: el agente nunca ejecuta una acción con efectos durante la consulta.
  Si la propone, se guarda como pendiente en ``st.session_state`` y la persona la aprueba o la rechaza con
  el estado actual y lo que dicen las actas a la vista. Cada decisión queda en la traza con quién la tomó.

La API del backlog debe estar arrancada para las preguntas del backlog: ``python -m comun.api_backlog``.
"""

from __future__ import annotations

import streamlit as st

import entorno  # noqa: F401  (configura sys.path)
from agente.interfaz import BIENVENIDA, NOMBRE, como_markdown, consultar, contexto_de_decision, decidir
from comun import llm


# ---------- Interfaz ----------

def mensaje_inicial() -> list[dict]:
    return [{"rol": "assistant", "texto": BIENVENIDA, "fuentes": [], "pasos": [], "segundos": 0.0}]


def dibujar(mensaje: dict) -> None:
    with st.chat_message(mensaje["rol"]):
        st.markdown(como_markdown(mensaje["texto"]))
        if mensaje.get("fuentes"):
            st.caption("Fuentes: " + " · ".join(mensaje["fuentes"]))
        if mensaje.get("pasos"):
            with st.expander(f"Pasos del agente ({len(mensaje['pasos'])}) · {mensaje['segundos']:.1f} s"):
                for paso in mensaje["pasos"]:
                    rol = f"{paso['rol']} → " if paso.get("rol") else ""
                    st.markdown(f"{rol}**{paso['herramienta']}** `{paso['argumentos']}`")
                    st.code(str(paso["resultado"])[:1500])


def dibujar_pendiente(accion: dict, persona: str) -> None:
    argumentos, contexto = accion["argumentos"], accion["contexto"]
    with st.container(border=True):
        st.warning("⚠️ El asistente propone una acción que **modifica el backlog**. No se ejecutará sin tu aprobación.")
        if accion["herramienta"] == "actualizar_estado":
            historia = contexto.get("historia") or {}
            st.markdown(f"**Cambiar el estado de {argumentos['identificador']}**: "
                        f"«{historia.get('estado', '¿?')}» → **«{argumentos['estado']}»**")
            if historia:
                st.markdown(f"{historia.get('titulo', '')}  \nSprint {historia.get('sprint')} · "
                            f"{historia.get('puntos')} puntos · responsable: {historia.get('responsable') or '—'}")
            for mencion in contexto.get("segun_actas", []):
                st.caption(f"Según {mencion['acta']}: {mencion['texto']}")
            if not contexto.get("segun_actas") and "error" not in contexto:
                st.caption("Ninguna acta menciona esta historia.")
        else:
            st.markdown(f"**Crear la historia** «{argumentos.get('titulo')}»  \n"
                        f"{argumentos.get('puntos')} puntos · prioridad {argumentos.get('prioridad')} · "
                        f"sprint {argumentos.get('sprint') or 'sin asignar'}")
            for criterio in argumentos.get("criterios", []):
                st.markdown(f"- {criterio}")
            for problema in contexto.get("problemas_preparacion", []):
                st.error(f"No cumple la definición de preparado: {problema}")
            if contexto.get("nota"):
                st.caption(contexto["nota"])
        if "error" in contexto:
            st.error(f"No he podido consultar el estado actual: {contexto['error']}")
        if "aviso" in contexto:
            st.info(contexto["aviso"])
        if not persona:
            st.caption("Escribe tu nombre en el panel lateral para poder aprobar (queda registrado en la traza).")
        sin_informacion = contexto.get("bloquea", False)  # sin el estado actual no hay información para decidir
        aprobar, rechazar = st.columns(2)
        if aprobar.button("✅ Aprobar", type="primary", disabled=not persona or sin_informacion, key="aprobar"):
            texto = f"✅ Acción aprobada por {persona}. Resultado: `{decidir(accion, True, persona)[:300]}`"
            cerrar_pendiente(texto)
        if rechazar.button("❌ Rechazar", key="rechazar"):
            decidir(accion, False, persona or "sin identificar")
            cerrar_pendiente("❌ Acción rechazada. No se ha modificado el backlog.")


def cerrar_pendiente(texto: str) -> None:
    st.session_state.pendiente = None
    st.session_state.mensajes.append({"rol": "assistant", "texto": texto, "fuentes": [], "pasos": [], "segundos": 0.0})
    st.rerun()


st.set_page_config(page_title=NOMBRE, page_icon="📋")
st.title(f"📋 {NOMBRE}")
st.caption("Atlántica Logística · Oficina de Proyectos · respuestas generadas por IA con modelos locales: "
           "revisa las fuentes antes de actuar.")
st.session_state.setdefault("mensajes", mensaje_inicial())
st.session_state.setdefault("pendiente", None)
st.session_state.setdefault("ultimas_herramientas", [])
st.session_state.setdefault("ultima_ruta", "—")

with st.sidebar:
    st.subheader("Sesión")
    persona = st.text_input("Tu nombre (para aprobar acciones)", key="persona").strip()
    if st.button("Nueva conversación"):
        st.session_state.mensajes, st.session_state.pendiente = mensaje_inicial(), None
        st.session_state.ultimas_herramientas = []
    st.metric("Mensajes en la conversación", len(st.session_state.mensajes) - 1)
    st.caption("El agente aún no tiene memoria entre turnos: cada consulta se responde por separado.")
    st.markdown(f"**Último turno** · {st.session_state.ultima_ruta}")
    st.write("Herramientas: " + (", ".join(st.session_state.ultimas_herramientas) or "ninguna"))
    st.divider()
    st.caption(llm.describir_configuracion())

for mensaje in st.session_state.mensajes:
    dibujar(mensaje)

if st.session_state.pendiente:
    dibujar_pendiente(st.session_state.pendiente, persona)

pregunta = st.chat_input("Pregunta por las actas, los riesgos o el backlog de Faro 2.0",
                         disabled=bool(st.session_state.pendiente))
if pregunta:
    st.session_state.mensajes.append({"rol": "user", "texto": pregunta, "fuentes": [], "pasos": [], "segundos": 0.0})
    with st.spinner("Consultando actas, documentación y backlog..."):
        turno = consultar(pregunta)
    st.session_state.mensajes.append({"rol": "assistant", "texto": turno.texto, "fuentes": turno.fuentes,
                                      "pasos": turno.pasos, "segundos": turno.segundos})
    st.session_state.ultimas_herramientas = [p["herramienta"] for p in turno.pasos]
    st.session_state.ultima_ruta = turno.ruta
    if turno.propuestas:
        accion = turno.propuestas[0]  # una acción con efectos por consulta
        st.session_state.pendiente = accion if "contexto" in accion else {**accion,
                                                                          "contexto": contexto_de_decision(accion)}
    st.rerun()
