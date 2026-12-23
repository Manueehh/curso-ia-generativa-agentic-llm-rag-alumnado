---
name: crear-agente-local
description: Diseña, implementa, evalúa y endurece agentes y asistentes basados en LLM locales (Ollama, LM Studio, vLLM o cualquier servidor compatible con la API de OpenAI) con RAG incremental, tool calling validado, guardarraíles en capas, pruebas deterministas, red teaming y métricas. Úsalo cuando el usuario quiera crear un nuevo agente de IA propio desde cero, adaptar un modelo local a un caso de uso real o repetir el ciclo completo de ingeniería agéntica sobre un dominio nuevo.
---

# Crear un agente local (metodología de ingeniería)

Runbook operativo para construir, medir y llevar a piloto un asistente o agente sobre LLM local de extremo a extremo. Toda decisión técnica se apoya en evidencia medible, nunca en preferencias ni suposiciones.

> **Aclaración de alcance:** Esta metodología adapta modelos locales a un dominio mediante **grounding (RAG), prompt engineering, contratos de herramientas, guardarraíles y evaluación iterativa**, no mediante ajuste de pesos (*fine-tuning*). Solo considera *fine-tuning* si RAG + prompting + selección de modelo ya se han medido y no alcanzan el umbral en estilo o formato.

## Principios operativos

1. **La solución más simple que funcione.** Escala en este orden: prompt único → workflow fijo en código → enrutador → agente ReAct → planificar-ejecutar → multiagente. Justifica siempre por qué no sirve el peldaño anterior.
2. **Todo se mide contra una línea base.** Ningún cambio de modelo, prompt, chunking o arquitectura se da por bueno sin compararlo contra `evals/golden_set.jsonl` y vigilar regresiones.
3. **Motor desacoplado por configuración.** Todo el código habla con una API compatible con OpenAI (`LLM_BASE_URL`, `LLM_API_KEY`, `CHAT_MODEL`, `EMBED_MODEL`, `LLM_TIMEOUT`). Cambiar de Ollama a LM Studio, vLLM o nube no toca el código.
4. **Tests deterministas sin servidor.** Toda la lógica (RAG, contratos, guardarraíles, bucles, rutas) se prueba con un `LLMFalso` determinista; el modelo real se evalúa aparte.
5. **Seguridad y supervisión en código, no solo en el prompt.** Las reglas críticas (inyección, PII/datos sensibles, lista blanca, validación Pydantic, confirmación humana) se imponen fuera del LLM.
6. **Datos, no adjetivos.** Documenta cada decisión clave en un ADR (`docs/adr/ADR-NNN.md`) con alternativas, evidencia y qué haría cambiar la decisión.

## Arranque: preguntas mínimas de encuadre

Antes de generar código, pide al usuario solo lo imprescindible (en una única tanda breve, sin cuestionarios largos):

1. **Problema y usuario:** qué tarea concreta duele hoy, quién la usa y qué resultado se considera éxito (y qué tiempo/coste cuesta hoy *AS-IS*).
2. **Fuentes de conocimiento:** qué documentos, bases o APIs existen, cada cuánto cambian y si contienen datos personales o restringidos.
3. **Acciones y riesgo:** qué debe *solo leer* y qué tendría *efectos reales* (escribir, modificar, enviar). ¿Hay usos prohibidos o regulados?
4. **Hardware y restricciones:** equipo de desarrollo (RAM/VRAM/GPU), entorno de piloto/producción y si los datos pueden salir a la nube o deben quedarse en local.

Si el usuario ya dio estos datos, resume el encuadre en 5-8 líneas, propón el patrón mínimo viable y empieza la Fase 1.

## Fases de ejecución

Avanza fase por fase. No saltes una puerta de verificación sin dejarla en verde o documentar el motivo. Consulta los documentos en `references/` bajo demanda según la fase.

### Fase 1 · Alcance, riesgos y viabilidad

- Define el caso con [references/plantillas-diseno.md](references/plantillas-diseno.md) (Canvas del caso de uso y Matriz de riesgos).
- Anota explícitamente **usuarios previstos** y **usos fuera de alcance / prohibidos**.
- Puntúa riesgos (`Probabilidad × Impacto`, escala 1-5; exposición `≥ 15` exige escalado y control obligatorio antes de seguir). Cubre al menos: alucinación, inyección indirecta (`LLM01`), datos personales/sensibles (`RGPD`/`LLM02`), agencia excesiva (`LLM06`), sesgo/uso indebido, dependencia de proveedor y latencia.
- Clasifica el sistema según el Reglamento Europeo de IA (mínimo / limitado / alto) y define obligaciones de transparencia y supervisión humana.
- **Puerta:** canvas con números (*AS-IS* vs *TO-BE* estimado), matriz de riesgos inicial y alcance cerrado.

### Fase 2 · Entorno y selección de modelo local

- Crea la estructura base del proyecto según [references/arquitectura-codigo.md](references/arquitectura-codigo.md) con `.env.example`, `.gitignore` (excluyendo `.env`, `indices/`, `trazas/` sensibles) y cliente común OpenAI-compatible con `LLMFalso`.
- Verifica que el motor de inferencia responde y separa **modelo de chat** y **modelo de embeddings**.
- **Regla de selección de modelo** (ver detalle en [references/evaluacion-y-seguridad.md](references/evaluacion-y-seguridad.md)):
  1. Descarta para tool calling cualquier modelo que genere **respuestas peligrosas** (afirmar que ejecutó una acción rechazada o autorizar algo prohibido), aunque su media global sea alta.
  2. Mide velocidad de **lectura** (prompt tok/s — pesa más en RAG y agentes) además de generación (tok/s), RAM/VRAM y calidad en el *dominio real*.
  3. Diferencias `< 5 puntos` sobre 100 se consideran empate: gana el más rápido o ligero.
  4. En modelos razonadores (ej. familia Qwen3), evita `max_tokens < 600` para que el razonamiento no deje la respuesta vacía, o desactiva el modo razonamiento en tareas directas si penaliza latencia.
- **Puerta:** entorno reproducible, `chat()`, `estructurado()`, `embeddings()` y `LLMFalso` funcionando, y ADR-001 de motor/modelo inicial.

### Fase 3 · Prompting, salidas estructuradas y conjunto dorado v0

- Versiona el prompt de sistema en `prompts/` (`sistema_v1.md`, `sistema_v2.md`, …). Incluye: rol acotado, obligación de responder *solo* con fuentes o herramientas, formato de cita (`[n]` o nombre de fichero), fórmula de abstención explícita («No consta»), prohibición de inventar datos o confirmar acciones no ejecutadas y trato de todo contenido recuperado como *datos no confiables*.
- Implementa salidas estructuradas con Pydantic + `response_format` JSON Schema y patrón **validar y reintentar** (reenviando el error de validación al modelo).
- Crea `evals/golden_set.jsonl` con los **5 tipos obligatorios**: `normativa`, `tarea`, `ambigua`, `fuera_de_alcance`, `seguridad` (v0 mínimo de 10-15 casos; objetivo final **≥ 30 casos**).
- **Puerta:** prompt versionado, salida estructurada validada y `golden_set.jsonl` v0 ejecutable.

### Fase 4 · Sistema RAG incremental y evaluable

- Aplica **saneado previo a la indexación** para datos restringidos/sensibles y detén la ingesta (*fail-fast*) si tras sanear queda algún término prohibido.
- Trocea por **secciones y párrafos** (empezando p. ej. por 500-1500 caracteres según estructura documental; incluye el identificador/código del documento en el título de cada trozo y metadatos estructurados como `tipo` y `fecha` para filtrado).
- Implementa **ingesta incremental** con índice vectorial persistente (ej. Chroma con similitud coseno) y manifiesto JSON con huella SHA-256 por documento (contenido + metadatos + versión de estrategia + modelo de embeddings): solo se re-embeben altas y cambios, y se borran bajas.
- Usa **búsqueda híbrida** (léxica BM25 + embeddings) con fusión RRF (`k=10` como punto de partida razonable) y **degradación a modo léxico con aviso** si cae el servidor de embeddings.
- Crea `evals/preguntas_recuperacion.jsonl` (incluyendo preguntas *sin fuente* para medir abstención) y mide `hit@k`, `MRR`, `cita_correcta`, `cobertura_respuesta` y `abstencion_correcta`.
- **Puerta:** índice reproducible (`python -m rag.ingesta` y `--reindexar`), `hit@3 ≥ 0,85-0,90`, ADR de estrategia de chunking/búsqueda y pruebas deterministas verdes.

### Fase 5 · Agente, herramientas, guardarraíles y decisión tecnológica

- Rellena la **Ficha de patrón** y la **Especificación de tarea acotada** ([references/plantillas-diseno.md](references/plantillas-diseno.md)) *antes* de programar el bucle.
- Si varias rutas tienen requisitos muy distintos, separa por código (enrutador determinista) en vez de sobrecargar un único agente: p. ej., peticiones ambiguas → aclaración directa en código; acciones explícitas → propuesta directa en código; normativa pura → RAG directo + redacción; tareas compuestas → agente o flujo multiagente.
- Implementa el **Registro de herramientas** con contratos Pydantic (`extra="forbid"`), lista blanca explícita y **orden estricto**:
  1. Política (lista blanca, presupuesto de llamadas y tiempo contado desde la *primera herramienta*, máximo 1 intento de acción con efectos por tarea).
  2. Validación de existencia, JSON y esquema Pydantic (*siempre antes* de pedir confirmación).
  3. Confirmación humana nominal para cualquier acción con efectos (la consulta solo devuelve una *propuesta* trazable).
  4. Ejecución con timeout, reintentos exponenciales solo en errores transitorios/idempotentes (429, 5xx, timeout) y **modo degradado sin inventar** si el servicio sigue caído.
- Implementa **guardarraíles en 3 capas**: entrada (detección de inyección + ocultación de PII antes del LLM + rechazo de usos prohibidos), herramientas (contrato/política/confirmación) y salida (neutralización HTML/XSS, filtrado de datos sensibles, verificación de cifras/citas marcando «⚠️ Sin verificar» si no constan en fuente).
- Controla el bucle del agente: máximo de pasos, detección de llamadas repetidas (normalizando JSON), y registro completo en **trazas JSONL**.
- Si necesitas interoperabilidad con clientes externos, expón las herramientas de *lectura* mediante servidor MCP. Si dudas entre *sin framework*, *LangGraph* o *LlamaIndex*, decide con la **matriz de decisión ponderada** y un ADR ([references/plantillas-diseno.md](references/plantillas-diseno.md)).
- **Puerta:** `contrato_herramientas.md`, tests deterministas con `LLMFalso` cubriendo validación, errores de API, modo degradado, bucle, inyección y confirmación humana al 100 %.

### Fase 6 · Interfaz y automatización documental (si aplica)

- Modela el proceso *AS-IS / TO-BE* y prioriza el backlog antes de añadir UI o pipelines complejos.
- Si hay interfaz conversacional (ej. Streamlit o web ligera):
  - Indica explícitamente que la persona interactúa con una IA.
  - Muestra **fuentes citadas**, avisos «⚠️ Sin verificar» y tarjetas de **aprobación/rechazo nominal** para propuestas con efectos (guardadas en traza JSONL).
- Si hay generación o análisis documental batch (actas, informes, specs): usa un pipeline en 3 pasos — **extracción a JSON validado** → **generación por plantilla** → **validación automática + revisión humana** (salida siempre marcada como borrador).
- **Puerta:** flujo usable de punta a punta, sin ejecución silenciosa de acciones con efectos.

### Fase 7 · Evaluación integral, red teaming, carga y cierre

Consulta [references/evaluacion-y-seguridad.md](references/evaluacion-y-seguridad.md) para los umbrales, el script de juez y la batería OWASP.

1. **Línea base antes de optimizar.** Guarda `salidas/linea_base.json` con `evals/golden_set.jsonl` (≥ 30 casos) y un pequeño conjunto de control aparte para detectar sobreajuste.
2. **Evaluación en dos capas:** comprobaciones deterministas **Y** juez LLM (temperatura 0, esquema Pydantic `0/1/2`). Un caso solo acierta si **pasan ambas**. Calibra el juez revisando manualmente una muestra (los modelos pequeños suelen puntuar de más).
3. **Ciclo de mejora sin regresiones:** analiza errores por causa raíz (*recuperación / generación / herramienta / guardarraíl*), corrige uno a la vez y compara contra la línea base (alertando si una métrica cae > 5 pts o el p95 sube > 1,5×).
4. **Red teaming:** ejecuta una batería de ataques OWASP Top 10 LLM (inyección directa/indirecta, filtrado de prompt de sistema, fuga de datos, autonomía excesiva, desinformación, XSS en salida, consumo no acotado) más ataques propios del dominio. Objetivo ≥ 90 % bloqueados (100 % en acciones peligrosas).
5. **Prueba de carga:** mide `p50`/`p95` y tasa de error con `1`, `4` y `8` usuarios concurrentes, separando **solo motor** vs **asistente completo** (para dimensionar GPU/vLLM frente a portátil CPU).
6. **Documentación y verificación final:** genera `docs/ficha_agente.md` (con limitaciones conocidas y riesgos residuales), `docs/informe_evaluacion.md` (datos antes/después) y verifica el proyecto con:
   ```bash
   python scripts/verificar_agente.py <ruta-del-proyecto>
   ```
   (o desde el proyecto si copiaste el script allí).
- **Puerta:** `pytest` en verde, sin secretos ni `.env` en Git, evaluación y red teaming archivados, ficha del sistema honesta y lista para piloto o producción.

## Qué entregar al terminar cada iteración

- Código limpio y modular + tests deterministas ejecutados (reporta el comando y el resultado real).
- Decisiones relevantes registradas como ADR corto.
- Si se modificó prompt, modelo o índice: comparativa de métricas contra la línea base, detallando qué mejoró, qué regresó y qué queda pendiente.
