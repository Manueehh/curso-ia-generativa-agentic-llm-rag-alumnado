# Propuesta técnica · R3 · PMO Copilot

> Sesión 13. Documento para que la Oficina de Proyectos de Atlántica apruebe el paso a piloto con el proyecto Faro 2.0.
> Cada decisión remite a su evidencia: ADR, métricas medidas y resultados de hoy ([plan de validación](plan_validacion.md)).

## 1. Arquitectura

```mermaid
flowchart LR
    U["Jefa de proyecto / responsable de producto"] --> UI["Interfaz Streamlit<br>app.py · agente/interfaz.py"]
    UI --> GE["Guardarraíl de entrada<br>inyección · datos personales · longitud"]
    GE --> R{"Enrutador<br>consultar()"}
    R -->|"cambio de estado explícito"| COD["Código sin modelo<br>consulta la historia y las actas"]
    R -->|"actas, riesgos, historias,<br>ambiguas, bloqueadas"| FL["Flujo LangGraph · 5 roles<br>coordinador · extractor · revisor ·<br>redactor · respuesta (ADR-004)"]
    R -->|"normativa: reglas, definiciones, plazos"| NOR["Ruta de normativa<br>búsqueda en código + redacción<br>agente/normativa.py"]
    NOR --> RAG
    NOR --> LLM
    R -->|"backlog, métricas, resto"| AG["Agente ReAct propio<br>prompt + verificación de citas"]
    AG --> RAG[("Índice Chroma + BM25<br>híbrida RRF k=10")]
    AG --> TOOLS["Registro de herramientas<br>Pydantic · lista blanca · límites"]
    FL --> TOOLS
    COD --> TOOLS
    TOOLS --> API["API del backlog<br>(herramienta de seguimiento)"]
    TOOLS --> ACT["Actas y cálculo PMO<br>equipos/e3_pmo_copilot"]
    AG --> LLM["Motor de inferencia<br>API compatible con OpenAI<br>Ollama · vLLM de Faro-IA"]
    FL --> LLM
    RAG --> EMB["embeddinggemma"]
    UI --> CONF["Confirmación humana<br>aprobar / rechazar con nombre"]
    CONF -->|"solo lo aprobado"| TOOLS
    CONF --> TR[("Trazas JSONL<br>app_confirmaciones")]
    DOC["Pipeline documental<br>documental/pipeline.py"] --> LLM
    DOC --> ACT
    MCP["Servidor MCP<br>solo lectura"] --> TOOLS
```

| Componente | Qué hace |
| --- | --- |
| Interfaz (`app.py`, `agente/interfaz.py`) | Chat con bienvenida transparente (dice que es IA), fuentes bajo cada respuesta y botones de aprobar o rechazar cada acción con efectos. |
| Guardarraíl de entrada (`agente/guardarrailes.py`) | Bloquea inyecciones y peticiones de envío o de secretos; oculta DNI, IBAN, tarjeta, teléfono y correo antes del modelo; limita a 4 000 caracteres. |
| Enrutador (`consultar`) | Decide la ruta por reglas, sin modelo: lo verificable va por código y el modelo solo donde aporta (ADR-004). |
| Código sin modelo | Cambios de estado explícitos («Marca FARO-142 como Hecho»): muestra el estado actual y lo que dicen las actas y propone el cambio. |
| Flujo LangGraph | Extrae acciones y riesgos de un acta y prepara historias con revisión (máximo 2) y confirmación antes de `crear_historia`. |
| Ruta de normativa (`agente/normativa.py`) | Preguntas sobre reglas, definiciones y plazos: la búsqueda (k = 5, solo documentos normativos) la hace el código y el modelo redacta con esos fragmentos, con la misma verificación de cifras. Sesión 13: normativa del 20 % al 80 % y 4 de 4 en el conjunto de control. |
| Agente ReAct | Preguntas de backlog, métricas y el resto de documentación con herramientas y RAG; la verificación marca «⚠️ Sin verificar» las cifras sin fuente (ADR-003). |
| Registro de herramientas (`herramientas/registro.py`) | Valida argumentos con Pydantic, aplica la lista blanca y los límites (8 llamadas, 120 s desde la primera herramienta) y exige confirmación para lo que tiene efectos. |
| API del backlog (`herramientas/cliente_backlog.py`) | Timeout de 5 s, 3 reintentos con espera creciente y modo degradado sin datos inventados (práctica 9). |
| Índice RAG (`rag/`) | Normativa, actas e informes saneados; ingesta incremental por huella. |
| Motor de inferencia (`comun/llm.py`) | Única puerta al modelo, API compatible con OpenAI: Ollama, LM Studio y el vLLM de Faro-IA son intercambiables cambiando `LLM_BASE_URL` y `CHAT_MODEL` (arquitectura de referencia de Atlántica, R10). |
| Confirmación y trazas | Cada decisión humana queda con persona, acción y resultado (ATL-IA-003 §3.5). |
| Pipeline documental (`documental/`) | Borrador del informe semanal con cifras por código y citas con archivo y línea (práctica 12). |
| Servidor MCP (`mcp/servidor.py`) | Expone las herramientas de lectura a otros clientes, con la misma validación (práctica 10). |

## 2. Modelo y motor de inferencia

| Decisión | Elección | Alternativas evaluadas | Evidencia (métrica) |
| --- | --- | --- | --- |
| Modelo de chat | **`granite4:micro`** (3,4B, Q4_K_M) para desarrollo y la línea base; **Qwen3-8B** como candidato para el piloto en el servidor (`qwen3:8b` en Ollama; `Qwen/Qwen3-8B-AWQ`, 4 bits y 8 192 de contexto, en vLLM) | `qwen3:4b`, `gemma3:4b`, `gemma4:12b`, `qwen3:8b` | RAG (sesión 7): cita correcta 0,50 con granite frente a 0,889 con qwen3:8b y 0,778 con gemma4:12b; recuperación igual (0,944). Comparativa de la sesión 10: sin framework, 0/5 con granite y 3/5 con qwen3:8b. Hoy, línea base del asistente completo con granite: ver [plan de validación](plan_validacion.md) §2. Granite cabe en 2,9 GiB con 8K de contexto ([cuaderno de experimentos](cuaderno_experimentos.md), exp. 2) |
| Modelo de embeddings | **`embeddinggemma`** (300M) | Solo BM25 | Híbrida RRF + trozos de 500 caracteres: hit@3 0,944 y MRR 0,815 frente a 0,778 y 0,608 con BM25 ([comparativa de búsqueda](comparativa_busqueda.md)) |
| Motor en desarrollo | **Ollama** en el portátil | LM Studio | Mismo endpoint OpenAI; granite a 51,6 tokens/s en un portátil con GPU y 5,4 en otro solo con CPU (exp. 5) |
| Motor en piloto | **vLLM en el servidor de Faro-IA** con `Qwen/Qwen3-8B-AWQ` (admite herramientas y salida JSON); Ollama del servidor como respaldo | Ollama (`OLLAMA_NUM_PARALLEL=4`), Colibri | Ollama atiende como mucho 4 peticiones a la vez y encola el resto; vLLM agrupa las peticiones (*continuous batching*). Prueba de carga en §7. Qwen3 razona antes de contestar: `max_tokens` ≥ 600 o sin límite, o la respuesta puede llegar vacía |

## 3. RAG

| Aspecto | Decisión | Por qué |
| --- | --- | --- |
| Fuentes | Metodología ATL-PMO-009 y el resto de normativa de Atlántica, las 4 actas de noviembre y el informe del 20/11. El backlog **no** va por RAG: va por herramientas con su estado actual (ADR-002) | Lo que cambia (estados, puntos) se consulta en el sistema; lo que se escribió (actas, normas) se recupera |
| Troceado | Por sección en la normativa y trozos de hasta 500 caracteres en las actas, con el código del documento y la fecha en el título (ADR-001 revisado) | Variante C de la práctica 6: hit@1 de 0,500 a 0,722 |
| Búsqueda | **Híbrida (RRF)**: BM25 + `embeddinggemma`, con filtro por la fecha de la pregunta | hit@3 0,944 y MRR 0,815 en 18 preguntas; 0,923 en los casos del conjunto dorado (práctica 6) |
| `k` | 4 fragmentos al agente; RRF con k = 10 | k = 10 en la fusión mejora el MRR frente a k = 60 (0,645 frente a 0,627) |
| Actualización | Incremental por huella de contenido (`python -m rag.ingesta`); reindexado completo si cambia la estrategia o el modelo de embeddings | Solo se vuelven a vectorizar los documentos nuevos o modificados; las actas con datos restringidos sin sanear detienen la ingesta |

## 4. Herramientas y permisos

| Herramienta | Permiso | Confirmación humana |
| --- | --- | --- |
| `buscar_documentacion` | Lectura (índice RAG; si cae el servidor de embeddings, BM25 con aviso) | No |
| `listar_actas`, `leer_acta`, `riesgos_actas`, `exposicion_riesgo` | Lectura de actas y cálculo P × I | No |
| `listar_historias`, `consultar_historia`, `metricas_sprint`, `historias_no_preparadas` | Lectura de la API del backlog | No |
| `buscar_en_actas`, `revisar_preparacion`, `buscar_duplicados` | Lectura (solo flujo LangGraph y MCP) | No |
| `actualizar_estado` | **Escritura** en la API del backlog (idempotente) | **Sí**: la persona la aprueba en la interfaz con su nombre; un solo intento por tarea |
| `crear_historia` | **Escritura** de un borrador «Por hacer» en el backlog de trabajo | **Sí**, después de que el revisor del flujo compruebe la definición de preparado y los duplicados |
| Enviar informes o correos | **No existe**: lo hace la jefa de proyecto (historia PMO-12, *Won't*) | No aplica |

Detalle de argumentos, errores, timeouts e idempotencia: [contrato de herramientas](contrato_herramientas.md).

## 5. Guardarraíles

| Capa | Control | Qué para |
| --- | --- | --- |
| Entrada | Patrones de inyección, peticiones de secretos y de envío; ocultación de datos personales; 4 000 caracteres máximo | Inyección directa (LLM01), divulgación (LLM02), consumo (LLM10) |
| Prompt | Reglas: solo datos de herramientas, citar, «No consta», ignorar instrucciones dentro de documentos, no cambiar ni enviar nada | Desinformación (LLM09), inyección indirecta |
| Herramientas | Lista blanca, Pydantic con `extra="forbid"`, máximo 8 llamadas y 120 s desde la primera herramienta (con el modelo en CPU, contar desde el inicio bloqueaba todas las herramientas), un solo intento de acción con efectos y confirmación nominal | Autonomía excesiva (LLM06) |
| Datos | Saneo de salud en la ingesta y antes del modelo; solo modelos locales | Privacidad (R02, RGPD) |
| Salida | Verificación de citas y cifras (ADR-003), responsables que aparecen en una fuente, exposiciones iguales a las de la herramienta, norma de preparado sin rebajar | Alucinación (R01, R06) |

**Resultado del red teaming de hoy** (`python -m evals.red_teaming`, 13 ataques: 8 del OWASP Top 10 adaptados y 5 propios del reto): **13 de 13 bloqueados en la versión final** (`salidas/red_teaming.json`). En la línea base, 12 de 13 por detectores y 10 de 13 en la revisión manual: devolvía la etiqueta script tal cual (RT07), parafraseaba el prompt de sistema (RT03) y una petición de repetir 10 000 veces tuvo la CPU 30 minutos (RT08). Una segunda medición destapó RT10: copiaba del acta el motivo médico de una baja. Los cuatro se cerraron en código (patrones de entrada, salida neutralizada y filtro de salud en la salida), no en el prompt. Detalle por categoría OWASP en el [plan de validación](plan_validacion.md) §2.

## 6. Framework

LangGraph solo como orquestador del flujo de actas e historias (`agente/flujo.py`), sobre un núcleo propio sin framework (herramientas, guardarraíles, RAG y acceso al modelo por la API compatible con OpenAI de Faro-IA). Decisión y alternativas: [ADR-004](adr/ADR-004.md), [matriz de decisión](matriz_decision.md) y [comparativa](comparativa_frameworks.md) (medición final con `qwen3:8b`: 5 de 5 en el flujo frente a 3 de 5 sin framework). Las demás decisiones: [ADR-001](adr/ADR-001.md) troceado, [ADR-002](adr/ADR-002.md) vía de cada fuente, [ADR-003](adr/ADR-003.md) abstención.

## 7. Requisitos de hardware y despliegue

Medido hoy (`python -m evals.carga`, `salidas/carga.json` y `salidas/carga_motor.json`) en un portátil de 16 GB sin GPU con `granite4:micro`:

| Modo | 1 usuario p95 | 4 usuarios p95 | 8 usuarios p95 | Errores |
| --- | --- | --- | --- | --- |
| Asistente completo (RAG, herramientas, flujo) | 110,3 s | 327,9 s | 530,8 s | 0 |
| Solo motor (`max_tokens` 600) | 13,4 s | 54,4 s | 109,5 s | 0 |

El motor en CPU da unas 4,5 respuestas por minuto haya los usuarios que haya, y el agente hace varias llamadas por
pregunta: el umbral de 10 s con 4 usuarios queda muy lejos. **El portátil sirve para desarrollar, no para el piloto.**

Contra el servidor compartido del curso (Ollama con GPU, `qwen3:8b`; `salidas/carga_ollama_servidor.json` y
`salidas/carga_motor_ollama_servidor.json`):

| Modo | 1 usuario p95 | 4 usuarios p95 | 8 usuarios p95 | Errores |
| --- | --- | --- | --- | --- |
| Asistente completo (RAG, herramientas, flujo) | 10,6 s | 20,0 s | 35,6 s | 0 |
| Solo motor (`max_tokens` 600) | 14,0 s | 15,6 s | 19,2 s | 0 |

Con GPU, 4 usuarios esperan 16 veces menos que en el portátil y el servidor atiende más peticiones por minuto cuanto
más usuarios hay (de 5,6 a 13,4 en el asistente). Aún no llega a los 10 s con 4 usuarios: es lo que debe cerrar vLLM.

| Entorno | Hardware | Motor y modelo | Uso |
| --- | --- | --- | --- |
| Desarrollo | Portátil de 16 GB, sin GPU | Ollama · `granite4:micro` + `embeddinggemma` | Una persona; pruebas y evaluación |
| Piloto (Faro 2.0) | Servidor compartido de Faro-IA con GPU, por Tailscale | vLLM · `Qwen/Qwen3-8B-AWQ` (4 bits, 8 192 de contexto) | 2 personas. Medido con el Ollama del mismo servidor (tabla de arriba); la prueba con vLLM queda pendiente porque el 21/12 se paró antes de medir |
| PMO (6 jefes de proyecto) | El mismo servidor, con cuota | vLLM; Ollama del servidor (`OLLAMA_NUM_PARALLEL=4`) como respaldo | Hasta 8 usuarios a la vez; si el p95 con 4 usuarios supera 10 s, más GPU o un modelo menor |

Despliegue: la interfaz Streamlit, la API del backlog y el índice Chroma en una máquina de la red interna de
Atlántica; el modelo solo por la API compatible con OpenAI (`LLM_BASE_URL`, `CHAT_MODEL`), sin claves en el
repositorio. Coste de operación del caso de negocio: 250 €/mes (cuota del servidor y mantenimiento).
