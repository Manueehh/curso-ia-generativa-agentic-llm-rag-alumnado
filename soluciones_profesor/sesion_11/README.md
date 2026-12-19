# Sesión 11. Soluciones del profesor

[Práctica 11 de los tres equipos](practica/INFORME_PRACTICA_11.md) · Procesos AS-IS / TO-BE, backlogs priorizados, aplicaciones Streamlit con RAG, herramientas, fuentes y confirmación humana, y 42 pruebas deterministas.

Consulta el [análisis de los ejercicios resueltos](../../sesion_11_automatizacion_asistentes/Analisis_sesion_11.md) y el [diagrama AS-IS / TO-BE de ejemplo](ejemplo_as_is_to_be.md).

1. **Proceso AS-IS / TO-BE** (`s11_ej1_proceso.py`). Tiempos, porcentaje automatizado, avisos de diseño y diagrama Mermaid.
2. **Núcleo del asistente** (`s11_ej2_asistente.py`). Bienvenida transparente, escalado a persona, memoria de ventana y RAG con fuentes citadas.
3. **Interfaz Streamlit** (`s11_ej3_app.py`). Chat web sobre el ejercicio 2 (`python -m streamlit run soluciones_profesor/sesion_11/s11_ej3_app.py`).
4. **Backlog priorizado** (`s11_ej4_backlog.py`). MoSCoW, valor/esfuerzo, planificación de sprints y tabla Markdown.

Desde la raíz del curso, ejecuta las 57 pruebas deterministas con `python -m pytest sesion_11_automatizacion_asistentes/tests soluciones_profesor/sesion_11/practica -v`.
