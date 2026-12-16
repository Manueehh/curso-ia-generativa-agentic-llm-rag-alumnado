# Asistente PMO Copilot · Equipo 3 (R3)

Plantilla de partida del repositorio de equipo. Sustituid los textos entre `< >`.

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows (en Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env            # y editad CURSO_RAIZ
ollama pull granite4:micro
ollama pull embeddinggemma
```

## Uso

```bash
python -m agente.asistente "¿Cuántos días de vacaciones hay?"   # consola
streamlit run app.py                                            # interfaz
pytest                                                          # pruebas
python -m rag.ingesta                                            # actualiza el índice incremental
python -m rag.ingesta --reindexar                                # reconstruye el índice
python -m evals.evaluar_rag                                      # evalúa recuperación y generación
python -m evals.evaluar                                         # evaluación de extremo a extremo
python -m evals.evaluar --linea-base                            # guarda la línea base (sesión 13)
python -m agente.flujo "Extrae las acciones del acta del 24 de noviembre"   # flujo multiagente (sesión 10)
python -m evals.ejecutar_casos_s10                              # comparativa sin framework / LangGraph (sesión 10)
python mcp/servidor.py                                          # servidor MCP por stdio (lo lanza un cliente MCP)
```

## RAG de PMO Copilot (sesión 7)

El índice utiliza la configuración ganadora de la sesión 6: búsqueda híbrida BM25 + `embeddinggemma`,
fusión RRF con `k=10`, trozos de hasta 500 caracteres y el código del documento en cada título. La fecha
detectada en la consulta filtra las actas cuando existe una reunión de ese día. La ingesta combina la
documentación general de Atlántica, las actas y los informes del proyecto; sanea los textos antes de
indexarlos y detiene el proceso si detecta datos restringidos sin sanear.

`python -m rag.ingesta` detecta altas, cambios y eliminaciones a partir de un manifiesto que guarda las
huellas de contenido, la versión de la estrategia y el modelo de embeddings. Solo los documentos nuevos
o modificados se vuelven a vectorizar. El índice Chroma y el manifiesto se guardan bajo `indices/chroma/`,
excluido de Git; se reconstruyen con `python -m rag.ingesta --reindexar`.

La búsqueda del agente y la evaluación usan ese mismo índice. `python -m evals.evaluar_rag` evalúa el
conjunto de `evals/preguntas_recuperacion.jsonl` con la implementación de métricas del ejercicio 2 y
escribe `evals/resultados_rag.json`. Hace falta que el servicio de embeddings y chat configurado en
`.env` esté disponible. La evaluación incluye cinco preguntas sin fuente, incluidas las tres añadidas para la práctica 7.

## Punto de partida

La plantilla funciona desde el primer día: un agente ReAct con una herramienta (`buscar_documentacion`), un registro de herramientas con validación Pydantic y confirmación humana para las acciones con efectos, un guardarraíl de entrada, una interfaz Streamlit, 7 pruebas y la evaluación de extremo a extremo.

Resultado de referencia de la plantilla sin tocar (granite4:micro, portátil de 16 GB): exactitud 0,8 en los 5 casos de ejemplo. Falla `G-01` porque **responde bien pero no cita la fuente**: es la primera mejora que tendréis que hacer (sesión 4).

| Carpeta | Qué contiene | Sesión en la que la completáis |
| --- | --- | --- |
| `entorno.py` | Conexión con el repositorio del curso (`CURSO_RAIZ`) | — |
| `agente/` | Prompt de sistema, agente, guardarraíles y flujo multiagente (`flujo.py`, LangGraph: ADR-004) | 4, 8, 10 |
| `rag/` | Búsqueda híbrida e ingesta incremental | 5, 6, 7 |
| `herramientas/` | Registro con contratos y herramientas del reto | 9 |
| `mcp/` | Servidor MCP con las herramientas de lectura del reto (`servidor.py`) | 10 |
| `app.py` | Interfaz | 11 |
| `documental/` | Pipeline documental | 12 |
| `evals/` | Conjunto dorado y evaluación | 4, 6, 13 |
| `tests/` | Pruebas deterministas con el LLM falso | 8, 9, 13 |
| `docs/` | Plantillas de los entregables | todas |

## Arquitectura

La interfaz y la consola envían la petición al agente ReAct. Este consulta el RAG híbrido para responder
con citas; las futuras herramientas de escritura del backlog se ejecutarán únicamente tras aprobación
humana. El índice de búsqueda se alimenta de la documentación saneada y se actualiza incrementalmente.
Las decisiones de arquitectura están en `docs/adr/`.

## Limitaciones conocidas

La versión actual es de solo lectura y no actualiza el backlog ni envía informes. La calidad depende de
los documentos recuperados y de que el modelo cite correctamente; las cinco preguntas sin fuente prueban
la abstención. La evaluación mide recuperación, citas, cobertura y abstención; cualquier acción de
escritura se mantiene detrás de confirmación humana.
