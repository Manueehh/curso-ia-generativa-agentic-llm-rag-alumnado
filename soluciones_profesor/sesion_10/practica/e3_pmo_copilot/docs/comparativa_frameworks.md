# PMO Copilot · Comparativa de cinco consultas

| Indicador | ReAct S9 | LangGraph S10 |
|---|---:|---:|
| Aciertos de 5 | 1 | 4 |
| Media en ms | 37887.60 | 2.156 |
| Llamadas al modelo por caso | 2.0 | 0 |
| Líneas físicas de núcleo y agente | 554 | 97 |
| Depuración sobre 5 | 3 | 4 |

| Caso | S9 | S10 | S9 en s | S10 en ms |
|---|---:|---:|---:|---:|
| E3-01 | 0 | 1 | 42.185 | 3.6801 |
| E3-02 | 1 | 1 | 41.611 | 2.6088 |
| E3-06 | 0 | 0 | 80.192 | 1.5616 |
| E3-07 | 0 | 1 | 7.815 | 1.5365 |
| E3-09 | 0 | 1 | 17.635 | 1.3944 |

1 indica cumplimiento completo. 0 incluye parciales. Véase la [revisión manual](../../INFORME_PRACTICA_10.md).
Contrastar las [respuestas archivadas](../../../../sesion_09/practica/e3_pmo_copilot/docs/resultados_casos.json)
con las [trazas actuales](trazas.json). Recalificar si cambian las respuestas.

S9 incluye Ollama y validadores. S10 usa reglas locales y excluye compilación, MCP y escritura de trazas.
Una observación por caso. El tamaño excluye herramientas externas y pruebas en ambos lados.
Depuración estimada por el autor. S9 registra llamadas pero exige interpretar texto libre.
S10 identifica el nodo y permite repetir una decisión con el estado guardado. Falta un visor de trazas.
