# Sesión 10. Soluciones del profesor

[Práctica 10 de los tres equipos](practica/INFORME_PRACTICA_10.md) · Flujos multiagente con LangGraph, servidores MCP de las 15 herramientas, trazas, comparativas, matrices ponderadas y ADR-010.

Consulta el análisis en [PDF](../../sesion_10_multiagente_frameworks/Analisis_sesion_10.pdf) o [Word](../../sesion_10_multiagente_frameworks/Analisis_sesion_10.docx), y el [informe de ejecución real con Ollama](../../sesion_10_multiagente_frameworks/INFORME_EJERCICIOS_SESION_10.md) (incluyendo los ejemplos de LangChain y LlamaIndex y la sensibilidad completa de la matriz).

1. El [servidor MCP](s10_ej1_servidor_mcp.py) expone tres herramientas y un índice (`atlantica://indice`).
2. Ejecuta el [cliente MCP](s10_ej2_cliente_mcp.py) para que arranque el servidor y consulte la documentación.
3. El [grafo de LangGraph](s10_ej3_multiagente.py) usa el buscador local. Comprueba si el revisor aprobó el borrador o se alcanzó el límite de revisiones.
4. En la [matriz de decisión](s10_ej4_matriz_decision.py), cambia un peso cada vez y compara la clasificación.

Los ejercicios 2 y 3 utilizan el modelo configurado en el curso. Para comprobar todas las pruebas con respuestas simuladas, ejecuta desde la raíz `python -m pytest sesion_10_multiagente_frameworks/tests soluciones_profesor/sesion_10/practica -v`.
