# Asistente PMO Copilot · Equipo 3 (R3)

Asistente para los jefes y jefas de proyecto de Atlántica Logística: responde sobre la metodología y el backlog
con cada dato citado, convierte las actas en acciones, riesgos e historias, prepara cambios de estado que una persona
aprueba y redacta el informe de estado semanal. Funciona con modelos locales (`granite4:micro` en Ollama) y, sin
cambiar código, con el servidor del curso.

**Versión 1.0** (etiqueta `v1.0`): exactitud del 84,8 % en 33 casos, 13 de 13 ataques bloqueados. Ficha del sistema en
[docs/ficha_agente.md](docs/ficha_agente.md) e informe de evaluación en [docs/informe_evaluacion.md](docs/informe_evaluacion.md).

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
python -m comun.api_backlog --reiniciar                         # API del backlog (raíz del curso; otra terminal)
streamlit run app.py                                            # interfaz (práctica 11)
pytest                                                          # pruebas
python -m rag.ingesta                                            # actualiza el índice incremental
python -m rag.ingesta --reindexar                                # reconstruye el índice
python -m evals.evaluar_rag                                      # evalúa recuperación y generación
python -m evals.evaluar                                         # evaluación de extremo a extremo
python -m evals.evaluar --linea-base                            # guarda la línea base (sesión 13)
python -m evals.evaluar --conjunto evals/control_normativa.jsonl   # conjunto de control (sesión 13)
python -m evals.red_teaming                                     # 13 ataques OWASP y propios (sesión 13)
python -m evals.carga --usuarios 1 4 8                          # prueba de carga del asistente (sesión 13)
python -m documental.pipeline                                    # informes de estado y validaciones (sesión 12)
python -m agente.flujo "Extrae las acciones del acta del 24 de noviembre"   # flujo multiagente (sesión 10)
python -m evals.ejecutar_casos_s10                              # comparativa sin framework / LangGraph (sesión 10)
python mcp/servidor.py                                          # servidor MCP por stdio (lo lanza un cliente MCP)
```

### Motor del servidor del curso (vLLM)

El código no cambia: solo las variables de entorno. El servidor se alcanza por Tailscale y sirve
`Qwen/Qwen3-8B-AWQ` (4 bits, 8 192 tokens de contexto, herramientas y salida JSON). Qwen3 razona antes de
contestar: no pongáis `max_tokens` por debajo de 600 o la respuesta puede llegar vacía.

```bash
LLM_BASE_URL=http://ia-network.tail863ab0.ts.net:8000/v1 CHAT_MODEL=Qwen/Qwen3-8B-AWQ \
    python -m evals.carga --motor --usuarios 1 4 8 --etiqueta vllm   # turno del equipo 3: lunes 21/12, 11:51
```

Mientras el Ollama del servidor está parado (lunes de 10:10 a 12:00, también `embeddinggemma`), el desarrollo
sigue con `granite4:micro` y `embeddinggemma` en el Ollama del portátil, que es la configuración del `.env`.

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

La interfaz (`app.py`, lógica en `agente/interfaz.py`) envía cada petición por una de cuatro rutas (más la aclaración en código de las peticiones ambiguas):

| Petición | Ruta | Modelo |
| --- | --- | --- |
| Cambio de estado explícito («Marca FARO-142 como Hecho») | Código: consulta la historia y las actas y propone el cambio | No |
| Actas, riesgos, historias de usuario, peticiones ambiguas o bloqueadas | Flujo LangGraph de 5 roles (`agente/flujo.py`, ADR-004) | Solo extractor y redactor |
| Normativa: reglas, definiciones y plazos de la metodología o las políticas | Búsqueda en código y redacción con los fragmentos (`agente/normativa.py`, sesión 13) | Solo redacta |
| Backlog, métricas y el resto de documentación | Agente ReAct con RAG híbrido y herramientas (`agente/asistente.py`) | Sí |

Ninguna acción con efectos se ejecuta durante la consulta: la interfaz la muestra con el estado actual, lo que
dicen las actas y la definición de preparado o de hecho, y solo la ejecuta si una persona identificada la aprueba.
Cada decisión queda en `trazas/app_confirmaciones.jsonl` (ATL-IA-003 §3.5). Las decisiones de arquitectura están
en `docs/adr/`.

**API del backlog.** El agente la busca en `API_BACKLOG_URL` (por defecto `http://127.0.0.1:8765`). Si Windows no
deja abrir ese puerto (`WinError 10013`), arrancadla con `--puerto 8800` y poned
`API_BACKLOG_URL=http://127.0.0.1:8800` en el `.env` de la raíz del curso.

## Limitaciones conocidas

- El asistente no envía informes ni correos (historia PMO-12, *Won't*). El informe de estado semanal se genera
  como borrador con `python -m documental.pipeline`; pedido por chat no sigue los seis apartados de ATL-PMO-009.
- Lento sin GPU: con `granite4:micro` en un portátil, p95 de 227 s con un usuario y 328 s con cuatro. Para el
  piloto hace falta el servidor con GPU (motor: 19 s de p95 con ocho usuarios).
- Abstención al 80 %: ante un coste que no consta puede dar otra cifra de las actas, aunque con el aviso
  «⚠️ Sin verificar». Detalle de los cinco casos que fallan en [docs/informe_evaluacion.md](docs/informe_evaluacion.md) §4.
- No tiene memoria entre turnos: cada consulta se responde por separado (PMO-08).
- Los cambios de estado explícitos se reconocen con reglas («marca», «pon», «cambia»… + FARO-xxx + estado);
  si se piden de otra forma, los propone el agente y pasan igualmente por la confirmación.
- La calidad depende de los documentos recuperados y del modelo: con `granite4:micro`, el agente puede dar
  explicaciones sin fuente, que la verificación marca como «⚠️ Sin verificar». La evaluación mide recuperación,
  citas, cobertura y abstención.
