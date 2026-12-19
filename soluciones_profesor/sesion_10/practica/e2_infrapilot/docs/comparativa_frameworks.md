# InfraPilot · Comparativa de cinco consultas

| Indicador | ReAct S9 | LangGraph S10 |
|---|---:|---:|
| Aciertos de 5 | 2 | 4 |
| Media en ms | 85532.20 | 0.863 |
| Llamadas al modelo por caso | 3.4 | 0 |
| Líneas físicas de núcleo y agente | 687 | 93 |
| Depuración sobre 5 | 3 | 4 |

| Caso | S9 | S10 | S9 en s | S10 en ms |
|---|---:|---:|---:|---:|
| E2-01 | 0 | 0 | 246.709 | 1.6562 |
| E2-02 | 0 | 1 | 74.564 | 0.7052 |
| E2-03 | 1 | 1 | 36.805 | 0.6689 |
| E2-06 | 0 | 1 | 69.583 | 0.6401 |
| E2-08 | 1 | 1 | 0.000 | 0.646 |

1 indica cumplimiento completo. 0 incluye parciales. Véase la [revisión manual](../../INFORME_PRACTICA_10.md).
Contrastar las [respuestas archivadas](../../../../sesion_09/practica/e2_infrapilot/docs/resultados_casos.json)
con las [trazas actuales](trazas.json). Recalificar si cambian las respuestas.

S9 incluye Ollama y validadores. S10 usa reglas locales y excluye compilación, MCP y escritura de trazas.
Una observación por caso. El tamaño excluye herramientas externas y pruebas en ambos lados.
Depuración estimada por el autor. S9 registra llamadas pero exige interpretar texto libre.
S10 identifica el nodo y permite repetir una decisión con el estado guardado. Falta un visor de trazas.
