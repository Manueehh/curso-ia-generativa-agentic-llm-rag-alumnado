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

from datetime import datetime

import streamlit as st

import entorno  # noqa: F401  (configura sys.path)
from agente.interfaz import BIENVENIDA, NOMBRE, como_markdown, consultar, contexto_de_decision, decidir
from comun import llm

# ---------- Estilo Soft UI ----------
# Colores pastel vivos, tarjetas blancas con sombra suave y bordes muy redondeados. El tema base (colores y
# radios de los controles) está en .streamlit/config.toml; aquí solo va lo que el tema no cubre.

ESTILO = """
<style>
.stApp {
    background:
        radial-gradient(circle at 12% 8%, rgba(196, 181, 253, .55) 0, transparent 38%),
        radial-gradient(circle at 88% 4%, rgba(249, 168, 212, .45) 0, transparent 34%),
        radial-gradient(circle at 80% 92%, rgba(125, 211, 252, .40) 0, transparent 40%),
        linear-gradient(160deg, #f7f4ff 0%, #fdf2fb 55%, #eef7ff 100%);
}
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 880px; padding-top: 2.2rem; }

/* Panel lateral de cristal */
[data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child {
    background: linear-gradient(180deg, rgba(237, 233, 254, .92) 0%, rgba(252, 231, 243, .85) 100%) !important;
    backdrop-filter: blur(18px);
}
[data-testid="stSidebar"] { border-right: 1px solid rgba(124, 92, 255, .15); }
[data-testid="stSidebar"] h3 { color: #5b3fd9; }

/* Cabecera: orbe y saludo */
.pmo-hero { text-align: center; margin: .4rem 0 1.4rem; }
.pmo-marca { font-weight: 700; letter-spacing: .02em; color: #5b3fd9; font-size: .95rem; }
.pmo-orbe {
    width: 74px; height: 74px; margin: 1.1rem auto 1rem; border-radius: 50%;
    background: radial-gradient(circle at 32% 28%, #ffffff 0, #f0abfc 22%, #a78bfa 52%, #6d28d9 100%);
    box-shadow: 0 0 0 8px rgba(167, 139, 250, .16), 0 12px 38px rgba(139, 92, 246, .55);
    animation: pmo-latido 3.2s ease-in-out infinite;
}
@keyframes pmo-latido {
    0%, 100% { transform: scale(1); box-shadow: 0 0 0 8px rgba(167,139,250,.16), 0 12px 38px rgba(139,92,246,.55); }
    50% { transform: scale(1.06); box-shadow: 0 0 0 14px rgba(240,171,252,.18), 0 16px 46px rgba(236,72,153,.45); }
}
.pmo-hero p.pmo-saludo {
    font-size: 2.1rem !important; font-weight: 700; margin: 0; line-height: 1.2;
    background: linear-gradient(90deg, #4c1d95 0%, #7c3aed 50%, #db2777 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.pmo-hero p.pmo-sub { color: #6b6496; margin: .45rem 0 0; font-size: 1.02rem !important; }
.pmo-etiquetas { margin-top: .8rem; }
.pmo-etiqueta {
    display: inline-block; margin: .2rem; padding: .22rem .75rem; border-radius: 999px; font-size: .78rem;
    background: rgba(255, 255, 255, .75); border: 1px solid rgba(124, 92, 255, .18); color: #5b3fd9;
}
.pmo-titulo-acciones { font-weight: 650; color: #2b2550; margin: .6rem 0 .3rem; }

/* Mensajes como tarjetas */
[data-testid="stChatMessage"] {
    background: rgba(255, 255, 255, .86);
    border: 1px solid rgba(124, 92, 255, .10);
    border-radius: 22px;
    padding: 1rem 1.15rem;
    box-shadow: 0 8px 28px rgba(91, 63, 217, .08);
    margin-bottom: .8rem;
}

/* Caja de chat flotante */
[data-testid="stBottom"] > div { background: transparent; }
[data-testid="stChatInput"] {
    border-radius: 22px;
    border: 1px solid rgba(124, 92, 255, .28);
    box-shadow: 0 10px 34px rgba(124, 92, 255, .18);
    background: #ffffff;
}

/* Botones: pastillas; el principal con degradado violeta-rosa */
.stButton > button { border-radius: 999px; transition: transform .15s ease, box-shadow .15s ease; }
.stButton > button:hover { transform: translateY(-1px); box-shadow: 0 6px 18px rgba(124, 92, 255, .22); }
[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #7c5cff 0%, #c026d3 100%); border: none;
}
[data-testid="stBaseButton-secondary"] { background: rgba(255, 255, 255, .85); }

/* Desplegables, avisos y métricas redondeados */
[data-testid="stExpander"] details { border-radius: 16px; background: rgba(250, 248, 255, .9); }
[data-testid="stAlert"] { border-radius: 16px; }
[data-testid="stMetric"] {
    background: rgba(255, 255, 255, .8); border-radius: 16px; padding: .6rem .9rem;
    border: 1px solid rgba(124, 92, 255, .12);
}
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 20px; }
</style>
"""

ACCIONES_RAPIDAS = [
    ("📝 Acciones del acta", "Extrae las acciones del acta del 24 de noviembre con responsable y fecha."),
    ("⚠️ Riesgos a escalar", "¿Qué riesgos hay que escalar a dirección?"),
    ("📊 Puntos del sprint 22", "¿Cuántos puntos se completaron en el sprint 22?"),
    ("✅ Definición de hecho", "¿Cuándo se considera hecha una historia de usuario?"),
]


def saludo(persona: str) -> str:
    hora = datetime.now().hour
    texto = "Buenos días" if 6 <= hora < 14 else "Buenas tardes" if hora < 21 else "Buenas noches"
    return f"{texto}, {persona.split()[0]}" if persona else texto


def dibujar_cabecera(persona: str) -> None:
    st.markdown(
        f"""<div class="pmo-hero">
<div class="pmo-orbe"></div>
<p class="pmo-saludo">{saludo(persona)}</p>
<p class="pmo-sub">Actas, riesgos y backlog de Faro 2.0, con las fuentes a la vista.</p>
<div class="pmo-etiquetas"><span class="pmo-etiqueta">Atlántica Logística · Oficina de Proyectos</span>
<span class="pmo-etiqueta">IA con modelos locales: revisa las fuentes</span></div>
</div>""",
        unsafe_allow_html=True,
    )


def dibujar_acciones_rapidas() -> str | None:
    """Botones de preguntas frecuentes; devuelve la pregunta pulsada."""
    st.markdown('<div class="pmo-titulo-acciones">Acciones rápidas</div>', unsafe_allow_html=True)
    elegida = None
    for columna, (etiqueta, pregunta) in zip(st.columns(len(ACCIONES_RAPIDAS)), ACCIONES_RAPIDAS):
        if columna.button(etiqueta, key=f"rapida_{etiqueta}", use_container_width=True,
                          disabled=bool(st.session_state.pendiente)):
            elegida = pregunta
    return elegida


# ---------- Interfaz ----------

def mensaje_inicial() -> list[dict]:
    return [{"rol": "assistant", "texto": BIENVENIDA, "fuentes": [], "pasos": [], "segundos": 0.0}]


def dibujar(mensaje: dict) -> None:
    with st.chat_message(mensaje["rol"], avatar="✨" if mensaje["rol"] == "assistant" else "🧑‍💼"):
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


st.set_page_config(page_title=NOMBRE, page_icon="📋", layout="centered")
st.html(ESTILO)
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

dibujar_cabecera(persona)
rapida = dibujar_acciones_rapidas() if len(st.session_state.mensajes) == 1 else None

for mensaje in st.session_state.mensajes:
    dibujar(mensaje)

if st.session_state.pendiente:
    dibujar_pendiente(st.session_state.pendiente, persona)

pregunta = st.chat_input("Pregunta por las actas, los riesgos o el backlog de Faro 2.0",
                         disabled=bool(st.session_state.pendiente)) or rapida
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
