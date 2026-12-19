# Sesión 8. Planificación, memoria y guardarraíles

[Práctica 8 de los tres equipos](practica/README.md) · Prototipos, especificaciones, trazas y registros de errores.

El [informe de las sesiones 1 a 8](../../Informe_Atlantica_sesiones_01-08.pdf) explica con ejemplos cómo se resolvieron 24 de los 30 casos y qué pasó en los otros seis. El [archivo de resultados](../../Resultados_Atlantica.zip) contiene las nueve comparativas de búsqueda de la práctica 6 y las 30 trazas de la práctica 8.

Desde la raíz del curso, ejecuta las pruebas con `python -m pytest sesion_08_planificacion_memoria/tests`.

1. **ReAct** (`s08_ej1_react.py`). Revisa las llamadas en `trazas/s08_react.jsonl` y contrasta los precios con el catálogo.
2. **Planificar y ejecutar** (`s08_ej2_plan_ejecutar.py`). Comprueba si la calculadora puede evaluar los argumentos del plan antes de aceptar la síntesis.
3. **Memoria** (`s08_ej3_memoria.py`). El módulo define clases. Para ver ejemplos, consulta las pruebas de ventana, resumen y estado de la petición.
4. **Guardarraíles** (`s08_ej4_guardarrailes.py`). Ejecuta el ejemplo en una terminal y responde s o n a la solicitud de autorización.

Los dos primeros ejemplos necesitan el modelo configurado. Las respuestas pueden variar entre ejecuciones.
