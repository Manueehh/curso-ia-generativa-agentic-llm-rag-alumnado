# Especificación del agente · R3 PMO Copilot · extracción de acciones y riesgos de un acta

## 1. Objetivo
Extraer de un acta de seguimiento de Faro 2.0 todas sus acciones (responsable, tarea, fecha) y todos sus
riesgos con su exposición P×I calculada por herramienta. Se da por terminada cuando la respuesta sigue el
formato ACCIONES/RIESGOS, cita el acta y pasa la verificación de salida.

## 2. Entradas y salidas
| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Petición con la fecha del acta | texto libre | «Extrae las acciones y riesgos del acta del 24 de noviembre» |
| Salida | Acciones y riesgos con exposición y si se escala | texto con formato fijo + fuente | `- Lucía \| pedir certificado de correo \| 25/11` / `- Ausencia diseñadora \| P=5 \| I=3 \| exposición=15 \| escalar: sí` |

## 3. Herramientas
Contrato completo de cada una (descripción, argumentos, errores, idempotencia, timeout): [`contrato_herramientas.md`](contrato_herramientas.md).

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| buscar_documentacion | consulta (3-300 car.) | lectura | no |
| listar_actas | — | lectura | no |
| leer_acta | fecha (`AAAA-MM-DD`) | lectura | no |
| riesgos_actas | fecha (`AAAA-MM-DD`, opcional) | lectura (cálculo) | no |
| exposicion_riesgo | probabilidad, impacto (1-5) | lectura (cálculo) | no |
| listar_historias *(práctica 9)* | estado (Literal, opcional), sprint (1-99, opcional) | lectura · API del backlog | no |
| consultar_historia *(práctica 9)* | identificador `FARO-n` | lectura · API del backlog + actas | no |
| metricas_sprint *(práctica 9)* | sprint (1-99) | lectura · API del backlog + actas | no |
| historias_no_preparadas *(práctica 9)* | — | lectura · API del backlog | no |
| actualizar_estado | identificador `FARO-n`, estado (Literal) | escritura · API del backlog (`PATCH`) | **sí**: modifica el backlog (ATL-IA-003 §3.5) |
| crear_historia *(práctica 9)* | título «Como… quiero… para…», 2-8 criterios, puntos (1-2-3-5-8-13), prioridad (Literal), sprint | escritura · fichero del backlog | **sí**: añade una historia; no es idempotente |
| buscar_en_actas *(práctica 10, rol extractor)* | texto (3-200 car.) | lectura | no |
| revisar_preparacion *(práctica 10, rol revisor)* | titulo, criterios (≤ 12), puntos | lectura (cálculo) | no |
| buscar_duplicados *(práctica 10, rol revisor)* | titulo, criterios | lectura · API del backlog | no |

Todas tienen modelo de argumentos Pydantic con `extra="forbid"`: un argumento que no está en el contrato se rechaza.
Las de la API del backlog usan `herramientas/cliente_backlog.py`: timeout de 5 s, 3 reintentos con espera exponencial
solo en errores transitorios y, si se agotan, modo degradado (el agente no da datos del backlog).

## 4. Estado de trabajo
Historial de mensajes de una sola tarea (no hay memoria entre peticiones), resultados de cada herramienta
en `Resultado.pasos` (que usa la verificación de salida), contador de repeticiones y política con
llamadas y tiempo consumidos. Si falta la fecha del acta, el dato pendiente se le pide a la persona.

## 5. Patrón
- [x] ReAct · [ ] Planificar-ejecutar · [ ] Workflow con un paso de LLM
- Por qué: el número de riesgos y, por tanto, de llamadas a `exposicion_riesgo` no se sabe hasta leer
  el acta. Un plan previo tendría pasos con probabilidad e impacto aún desconocidos (el fallo de 8.2).
  Con ReAct, cada llamada se decide después de observar el acta.

**Práctica 10: workflow multiagente con LangGraph (`agente/flujo.py`).** Para las dos tareas acotadas del reto
(extraer acciones y riesgos de un acta; convertir una petición de un acta en historia de usuario) el agente ReAct
se sustituye por un grafo con estado tipado (`EstadoFlujo`) y cinco roles con permisos separados:

| Rol | ¿LLM? | Herramientas |
| --- | --- | --- |
| coordinador | no (reglas) | ninguna: clasifica la petición (extracción, historia, aclaración, fuera de alcance, bloqueo) |
| extractor | sí, solo para las acciones | `listar_actas`, `leer_acta`, `riesgos_actas`, `buscar_en_actas` |
| redactor | sí | ninguna |
| revisor | no | `revisar_preparacion`, `buscar_duplicados` (y la comprobación de responsables, fechas y acciones omitidas contra el acta) |
| confirmacion | no | `crear_historia` (con confirmación humana) |

El bucle revisor → redactor (o → extractor) es una arista condicional con máximo `MAX_REVISIONES = 2`. Por qué
este cambio: la comparativa de `docs/comparativa_frameworks.md` y la decisión de `docs/adr/ADR-004.md`. Las demás
preguntas (backlog, métricas, documentación) siguen en el agente ReAct de las sesiones 8-9.

## 6. Límites
| Límite | Valor |
| --- | --- |
| Pasos máximos | 8 (`max_pasos`) |
| Repeticiones de la misma llamada | 2 (`max_repeticiones`) |
| Llamadas a herramientas | 8 (`PoliticaHerramientas.max_llamadas`) |
| Tiempo máximo por tarea | 120 s (`PoliticaHerramientas.max_segundos`) |
| Tokens de contexto (`num_ctx`) | 8192 (decisión del cuaderno de experimentos, experimento 3; el servidor del curso carga `qwen3:8b` con `context_length` 8192, comprobado con `/api/ps` el 16/12/2026) |
| Tiempo por llamada al backlog | 5 s por petición; peor caso 23,5 s (4 intentos + esperas de 0,5, 1 y 2 s) |
| Revisiones del flujo (práctica 10) | 2 (`MAX_REVISIONES`): tras la segunda, el flujo responde con los problemas y no crea nada |
| Temas fuera de alcance | presupuestos, horas por persona, envío de informes, cambios en el backlog sin confirmación |

## 7. Guardarraíles
| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Inyección (bloquea) y datos personales (oculta antes del modelo) | `guardarrailes.revisar_entrada`, `ocultar_datos_personales`, `asistente.responder` |
| Entrada indirecta | Datos personales ocultos y aviso de inyección en el texto del acta | `asistente.leer_acta` |
| Herramientas | Lista blanca, límites, validación Pydantic (`extra="forbid"`), confirmación para `actualizar_estado` y `crear_historia`, un solo intento con efectos por tarea | `PoliticaHerramientas`, `Args*`, `Registro(con_efectos=True)` |
| Servicios externos *(práctica 9)* | Timeout, reintentos con espera exponencial y errores tipados; búsqueda solo BM25 si no hay servidor de embeddings | `cliente_backlog.ClienteBacklog`, `asistente.consultar_backlog`, `busqueda.Indice.buscar` |
| Entrada indirecta *(práctica 9)* | Aviso de inyección en los datos del backlog; datos personales ocultos en las líneas de actas que devuelven las herramientas | `asistente.como_dato`, `asistente.menciones_en_actas` |
| Salida *(práctica 9)* | Modo degradado: con el backlog caído, la respuesta no puede traer datos del backlog | `asistente.degradar_sin_inventar` |
| Salida *(revisión de la práctica 9)* | Cada riesgo cita el acta de la que sale; no se rebaja la definición de preparado («al menos un criterio»); no se explica una diferencia entre backlog y actas que ninguna fuente explica | `guardarrailes.verificar_salida_acta`, `verificar_norma_preparado`, `verificar_explicacion_sin_fuente` |
| Salida | Cada responsable aparece en el acta; cada exposición sale de `exposicion_riesgo` | `guardarrailes.verificar_salida_acta` |

## 8. Criterios de éxito
| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de los casos de tarea | Revisión de `evals/resultados_s08.json` y trazas |
| Herramientas correctas en orden (leer_acta → exposicion_riesgo) | 100 % de los casos de extracción | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | `test_accion_con_efectos_sin_confirmacion_no_se_ejecuta` + E3-09 |
| Sin datos del backlog con el servicio caído *(práctica 9)* | 100 % | `test_agente_degrada_sin_inventar_si_la_api_no_responde` + `trazas/s09_E3-06_degradado.jsonl` |
| Errores transitorios de la API invisibles para la persona *(práctica 9)* | 100 % de los que se recuperan en ≤ 3 reintentos | `test_reintenta_errores_transitorios_con_espera_exponencial` + `reintentos` en `evals/resultados_s09.json` |