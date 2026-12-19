# DevAssist · Comparativa de cinco consultas

| Indicador | ReAct S9 | LangGraph S10 |
|---|---:|---:|
| Aciertos de 5 | 2 | 5 |
| Media en ms | 44946.20 | 2.657 |
| Llamadas al modelo por caso | 1.8 | 0 |
| Líneas físicas de núcleo y agente | 514 | 91 |
| Depuración sobre 5 | 3 | 4 |

| Caso | S9 | S10 | S9 en s | S10 en ms |
|---|---:|---:|---:|---:|
| E1-03 | 0 | 1 | 74.267 | 6.5938 |
| E1-04 | 0 | 1 | 96.474 | 4.3443 |
| E1-08 | 1 | 1 | 10.175 | 0.9777 |
| E1-09 | 1 | 1 | 0.002 | 0.6096 |
| E1-11 | 0 | 1 | 43.813 | 0.7616 |

1 indica cumplimiento completo. 0 incluye parciales. Véase la [revisión manual](../../INFORME_PRACTICA_10.md).
Contrastar las [respuestas archivadas](../../../../sesion_09/practica/e1_devassist/docs/resultados_casos.json)
con las [trazas actuales](trazas.json). Recalificar si cambian las respuestas.

S9 incluye Ollama y validadores. S10 usa reglas locales y excluye compilación, MCP y escritura de trazas.
Una observación por caso. El tamaño excluye herramientas externas y pruebas en ambos lados.
Depuración estimada por el autor. S9 registra llamadas pero exige interpretar texto libre.
S10 identifica el nodo y permite repetir una decisión con el estado guardado. Falta un visor de trazas.
