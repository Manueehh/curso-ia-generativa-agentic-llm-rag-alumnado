# Sesión 9. Herramientas y APIs

[Práctica 9 de los tres equipos](practica/README.md) · Agentes con herramientas validadas, contratos, 43 pruebas (37 deterministas y 6 con modelo real) y 15 trazas de referencia.

El [informe de la práctica 9](practica/INFORME_PRACTICA_09.md) detalla la arquitectura, las dos iteraciones de evaluación con `granite4:micro` y la API con un 30 % de fallos, y el balance de avances de los tres proyectos desde la sesión 1.

Desde la raíz del curso, ejecuta las pruebas con `python -m pytest sesion_09_herramientas_apis/tests tests/test_api_backlog.py -v` y las de la práctica de equipo con `python -m pytest soluciones_profesor/sesion_09/practica -v`.

1. **Herramientas con contrato validado** (`s09_ej1_herramientas.py`). Biblioteca con `ResultadoHerramienta`, `describir_errores` y `Registro` (esquemas Pydantic y ejecución sin excepciones).
2. **Cliente de API robusto** (`s09_ej2_cliente_api.py`). `ClienteBacklog` con timeout, espera exponencial en códigos `429/5xx` y errores de transporte, y fallo inmediato en `4xx`. Arranca antes la API en otra terminal con `python -m comun.api_backlog --reiniciar --fallos 0.3`.
3. **Agente con dos herramientas y modo degradado** (`s09_ej3_agente_backlog.py`). Comprueba `GET /salud` antes de llamar al modelo y devuelve un mensaje fijo sin inventar datos si la API no responde.
