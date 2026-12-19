"""Interfaz Streamlit común. Solo dibuja: las decisiones están en ``AsistenteReto``."""

from __future__ import annotations

from typing import Callable

import streamlit as st

from comun import llm

from .nucleo import AsistenteReto, Pendiente, RespuestaReto


def _empezar(asistente: AsistenteReto) -> None:
    asistente.reiniciar()
    st.session_state["mensajes"] = [{"rol": "assistant", "texto": asistente.bienvenida()}]
    st.session_state["ultimo"] = []
    st.session_state.pop("pendiente", None)


def _anadir(respuesta: RespuestaReto) -> None:
    st.session_state["mensajes"].append({
        "rol": "assistant", "texto": respuesta.texto, "fuentes": respuesta.fuentes, "consultadas": respuesta.consultadas,
        "herramientas": respuesta.herramientas, "detalle": respuesta.detalle, "segundos": respuesta.segundos})
    st.session_state["ultimo"] = respuesta.herramientas
    if respuesta.pendiente:
        st.session_state["pendiente"] = respuesta.pendiente
        st.session_state["turno"] = st.session_state.get("turno", 0) + 1


def dibujar_mensaje(mensaje: dict) -> None:
    with st.chat_message(mensaje["rol"]):
        st.markdown(mensaje["texto"])
        if mensaje.get("detalle"):
            with st.expander("Salida de la acción"):
                st.code(mensaje["detalle"])
        if mensaje.get("fuentes"):
            st.caption("Fuentes: " + " · ".join(mensaje["fuentes"]))
        if mensaje.get("herramientas"):
            st.caption("Herramientas: " + " · ".join(dict.fromkeys(mensaje["herramientas"])))
        if mensaje.get("consultadas"):
            st.caption("Consultado, sin citar en la respuesta: " + " · ".join(mensaje["consultadas"]))
        if mensaje.get("segundos"):
            st.caption(f"{mensaje['segundos']:.1f} s")


def tabla(datos: list[tuple[str, str]]) -> str:
    """Tabla en Markdown. ``st.table`` carga pandas, y Windows puede bloquear sus DLL justo al mostrar la ficha."""
    def celda(texto: str) -> str:
        return " ".join(str(texto).split()).replace("|", "\\|").replace("<", "&lt;")
    return "\n".join(["| Dato | Valor |", "| --- | --- |", *(f"| {celda(d)} | {celda(v)} |" for d, v in datos)])


def dibujar_ficha(asistente: AsistenteReto, pendiente: Pendiente, persona: str) -> None:
    """Confirmación humana: qué pasará, con qué datos y qué conviene mirar antes de decidir."""
    ficha, turno = pendiente.ficha, st.session_state["turno"]
    with st.container(border=True):
        st.subheader(f"Pendiente de tu decisión: {ficha.titulo}")
        st.info(ficha.efecto)
        st.markdown(tabla(ficha.datos))
        for aviso in ficha.avisos:
            st.warning(aviso)
        for bloqueo in ficha.bloqueos:
            st.error(f"No se puede aprobar: {bloqueo}")
        if ficha.codigo:
            with st.expander("Código que se usará", expanded=ficha.lenguaje == "python"):
                st.code(ficha.codigo, language=ficha.lenguaje)
        completado = None
        if ficha.editable:
            completado = st.text_area(ficha.etiqueta_editable, value=pendiente.argumentos.get(ficha.editable, ""),
                                      key=f"editable_{turno}")
        faltan = []
        if not persona.strip():
            faltan.append("Para decidir, escribe tu nombre en la barra lateral.")
        if ficha.editable and len((completado or "").strip()) < 10:
            faltan.append("Para aprobar, completa el campo anterior y haz clic fuera de él.")
        if faltan:
            st.caption(" ".join(faltan))
        izquierda, derecha = st.columns(2)
        aprobar = izquierda.button("Aprobar", type="primary", key=f"aprobar_{turno}", disabled=bool(faltan or ficha.bloqueos))
        rechazar = derecha.button("Rechazar", key=f"rechazar_{turno}", disabled=not persona.strip())
    if aprobar or rechazar:
        # Se retira antes de ejecutar: si Streamlit repite el script, la acción no se ejecuta dos veces.
        del st.session_state["pendiente"]
        _anadir(asistente.decidir(pendiente, aprobar, persona, completado))
        st.rerun()


def ejecutar(nombre: str, icono: str, crear: Callable[[], AsistenteReto]) -> None:
    st.set_page_config(page_title=f"{nombre} · Atlántica", page_icon=icono)
    if "asistente" not in st.session_state:
        st.session_state["asistente"] = crear()
        _empezar(st.session_state["asistente"])
    asistente: AsistenteReto = st.session_state["asistente"]
    st.title(nombre)
    st.caption("Asistente de IA de Atlántica Logística · datos ficticios del curso · comprueba las fuentes antes de actuar")

    with st.sidebar:
        st.subheader("Sesión")
        persona = st.text_input("Persona que decide", key="persona", help="Queda registrada con cada aprobación o rechazo.")
        if st.button("Nueva conversación"):
            _empezar(asistente)
        st.write(f"Mensajes en memoria: {len(asistente.historial)}")
        st.write("Herramientas del último turno: " + (", ".join(dict.fromkeys(st.session_state["ultimo"])) or "ninguna"))
        st.caption(f"Modelo: {llm.MODELO_CHAT}")
        st.caption(asistente.estado)

    for mensaje in st.session_state["mensajes"]:
        dibujar_mensaje(mensaje)
    pendiente = st.session_state.get("pendiente")
    if pendiente:
        dibujar_ficha(asistente, pendiente, persona)
    pregunta = st.chat_input("Decide antes sobre la acción pendiente" if pendiente else "Escribe tu pregunta", disabled=bool(pendiente))
    if pregunta:
        st.session_state["mensajes"].append({"rol": "user", "texto": pregunta})
        dibujar_mensaje(st.session_state["mensajes"][-1])
        with st.spinner("Consultando la documentación y las herramientas…"):
            respuesta = asistente.responder(pregunta)
        _anadir(respuesta)
        st.rerun()
