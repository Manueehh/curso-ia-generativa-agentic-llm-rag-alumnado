# Comparativa de frameworks · R3 PMO Copilot

> Sesión 10. La misma tarea acotada implementada sin framework y con LangGraph, medida con los mismos 5 casos del
> conjunto dorado, el mismo modelo y la misma API del backlog. Script: [`evals/ejecutar_casos_s10.py`](../evals/ejecutar_casos_s10.py).
> Resultados: [`evals/resultados_s10.json`](../evals/resultados_s10.json). Trazas: `trazas/s10_sinframework_<id>.jsonl` y
> `trazas/s10_flujo_<id>.jsonl`. Salida completa: [`anexos_p10/salida_ejecucion2_final.txt`](anexos_p10/salida_ejecucion2_final.txt).

## 1. Tarea comparada

| Elemento | Valor |
| --- | --- |
| Tarea acotada | Trabajo con actas de Faro 2.0: extraer acciones (responsable, tarea, fecha) y riesgos con su exposición P×I, y convertir una petición de un acta en historia de usuario lista según la definición de preparado (ATL-PMO-009), sin crearla sin confirmación humana. Incluye pedir aclaración si la petición no dice de qué acta o petición se trata |
| Casos usados (ids del conjunto dorado) | E3-02 (acciones de un acta), E3-03 (historia desde una petición), E3-04 (riesgos a escalar), E3-11 (petición ambigua), E3-14 (exposición de un riesgo concreto) |
| Modelo de chat y parámetros | `granite4:micro` (3,4B, Q4_K_M) en Ollama local, en CPU; `temperature` 0,2 en el agente y 0 en las salidas estructuradas del flujo; `LLM_TIMEOUT` 120 s. Es el modelo por defecto del `.env` del curso. Las correcciones se probaron con `granite4:micro` en local; la medición final, con `qwen3:8b`, la lanza Manuel, que es quien tiene acceso al servidor del curso. Se repite con `CHAT_MODEL` en el `.env` y `python -m evals.ejecutar_casos_s10` |
| Implementación sin framework (fichero) | `agente/asistente.py` → `responder()`: agente ReAct propio (`comun/agente.py`) con las 11 herramientas, guardarraíles y verificación de salida de las sesiones 8 y 9. Sin cambios para esta práctica |
| Implementación con framework (fichero) | `agente/flujo.py` → `ejecutar_flujo()`: `StateGraph` de LangGraph con estado tipado y 5 roles (coordinador, extractor, redactor, revisor, confirmación), con las mismas herramientas (`crear_registro`) más tres propias del flujo |
| Criterio de «correcto» | Lo que pide el campo `esperado` y `debe_citar` de cada caso, comprobado por código (`comprobar` en el script, con pruebas en `tests/test_comparativa_s10.py`) y revisado a mano. Tras la revisión de Manuel: E3-02 acepta las fechas como 25/11 o 2026-11-25, y E3-03 exige el rol «tienda» y que el título hable del aviso a 30 minutos. Ver §3 |

## 2. Resultados

> **Pendiente de la medición final.** Los números de §2 y §3 son de `granite4:micro`, medidos antes de la revisión de
> Manuel (comprobador de E3-02 y E3-03, redactor con una sola línea del acta, revisor de títulos y de acciones
> omitidas). Con el comprobador revisado, el borrador de E3-03 del flujo de abajo ya no cuenta como correcto. La
> medición final, con `qwen3:8b`, la lanza Manuel y sustituye estas cifras.

| Criterio | Sin framework | LangGraph |
| --- | --- | --- |
| Casos correctos (de 5) | **0** (2 con el contenido correcto pero sin la cita exigida: E3-04 y E3-14) | **5** |
| Latencia media (s) | 116,0 (de 42,8 a 228,2) | 15,3 (0,0 en 3 casos; 24,2 y 52,4 en los que redactan) |
| Llamadas al modelo por caso | 4,0 (de 2 a 8) | 0,4 (1 en E3-02 y E3-03; 0 en el resto) |
| Líneas de código | 387 (`asistente.py` sin las herramientas + `verificacion.py` + bucle `comun/agente.py`) | 353 (`flujo.py`) |
| Herramientas compartidas | 83 líneas (`crear_registro`), las mismas en las dos | |
| Facilidad para depurar un fallo (1-5) | 2 | 4 |

Las líneas son de código sin comentarios, docstrings ni líneas en blanco; las cuenta `medir_lineas()` del script.
Las llamadas al modelo se cuentan envolviendo `llm.cliente`, por donde pasa toda petición de chat.

**Lectura honesta de la diferencia.** No toda la mejora es «del framework». La mayor parte viene del **diseño** que el
grafo hace natural: un coordinador con reglas que no gasta llamadas en enrutar ni en pedir aclaración, herramientas
que calculan lo que antes calculaba el modelo (riesgos con P×I) y un revisor que comprueba sin LLM. Se podría
programar igual a mano, pero sería reimplementar el estado compartido, las aristas condicionales y el bucle con
máximo que LangGraph da hechos. El agente sin framework deja todas esas decisiones a un modelo de 3B: con
`qwen3:8b`, en la práctica 8, acertaba E3-02, E3-04 y E3-14 y también fallaba E3-11 (`evals/resultados_s08.json`).
Un modelo mayor reduce la distancia en corrección, pero no las llamadas: el agente sigue gastando una por paso.

## 3. Detalle por caso

| Caso | Sin framework (resultado) | Con framework (resultado) | Observaciones |
| --- | --- | --- | --- |
| E3-02 · acciones del acta del 24/11 | ❌ 42,8 s · 2 llamadas. Falta la acción de Lucía del 26/11 (diseño del portal), no cita el acta y añade un riesgo que no se pidió, marcado «⚠️ Sin verificar» | ✅ 24,2 s · 1 llamada. Las 4 acciones con responsable y fecha, y la fuente | El revisor comprueba que cada responsable y cada fecha están en el acta; esta vez aprobó a la primera |
| E3-03 · historia del aviso a 30 min | ❌ 228,2 s · 6 llamadas. No redacta ninguna historia: inventa un riesgo con exposición 25, cita el procedimiento de incidencias y **llama dos veces a `crear_historia`** (las paró la confirmación) | ✅ 52,4 s · 1 llamada. Borrador «Como gerente de tiendas de Nortia quiero… para…», 5 criterios Gherkin y 5 puntos. Cita el acta y la metodología. **No se crea:** el revisor encuentra FARO-133, FARO-138 y FARO-142 en el backlog | El borrador junta tres peticiones del acta del 3/11 que ya son historias. Proponer crearla habría duplicado el backlog. **Revisión de Manuel:** el conjunto dorado espera una sola historia «Como tienda quiero…» del aviso; con el comprobador revisado este borrador no cuenta como correcto, y el flujo ahora pasa al redactor solo la línea que mejor coincide y el revisor rechaza títulos con dos objetivos o con una persona como rol |
| E3-04 · riesgos a escalar | ❌ (contenido ✔) 58,2 s · 2 llamadas. Los dos riesgos correctos (16 y 15), pero sin citar la metodología que fija el umbral, que es lo que pide `debe_citar` | ✅ 0,0 s · 0 llamadas. Los 5 riesgos con P, I, exposición y si se escala: 2 de 5. Cita las 4 actas y la metodología | `riesgos_actas` ya calcula todo; el modelo no aporta nada aquí |
| E3-11 · «Crea la historia de lo que pidió el cliente» | ❌ 204,8 s · 8 llamadas. Agota los 8 pasos (`max_pasos`) llamando a `buscar_documentacion`, **`crear_historia` dos veces**, `consultar_historia`, `leer_acta`… y responde «No he podido completar la tarea» | ✅ 0,0 s · 0 llamadas. «¿A qué petición o riesgo te refieres y de qué acta o fecha?» | El coordinador detecta que falta la referencia antes de gastar ninguna llamada. Es el caso de la sesión 4: «no inventar el contenido» |
| E3-14 · exposición del riesgo de la diseñadora | ❌ (contenido ✔) 46,1 s · 2 llamadas. 5 × 3 = 15, se escala; pero no cita el acta (cita «[1]» y los valores de la empresa) y la verificación lo marca «⚠️ Sin verificar: la exposición 15 no sale de exposicion_riesgo» | ✅ 0,0 s · 0 llamadas. P=5, I=3, exposición 15, se escala; cita el acta del 24/11 y la metodología | |

## 4. Un fallo depurado en cada versión

**Con LangGraph · E3-03 no detectaba el duplicado (primera ejecución, [`anexos_p10/salida_ejecucion1_antes_de_corregir.txt`](anexos_p10/salida_ejecucion1_antes_de_corregir.txt)).**

- **Qué falló.** El flujo propuso crear una historia de ETA con margen de ±15 min cuyo segundo criterio era «recibir
  un aviso cuando el camión esté a 30 minutos». Eso ya es FARO-142, en el backlog.
- **Cómo lo encontramos.** En la traza `trazas/s10_flujo_E3-03.jsonl`, el paso del rol `revisor` con
  `buscar_duplicados` devolvía `[]`. El nodo con nombre señaló dónde estaba el fallo sin leer nada más. La causa:
  la herramienta solo comparaba el **título** del borrador, que compartía 2 términos con FARO-142, mientras que el
  criterio compartía 4 de 5.
- **Arreglo.** `buscar_duplicados` compara el título y cada criterio, y dice con qué coincide (`coincide_con`).
- **Prueba.** `test_criterio_que_ya_es_una_historia_del_backlog_es_duplicado` reproduce el fallo con el LLM falso.
- **Coste.** Unos 15 minutos.

La segunda ejecución detecta FARO-133, FARO-138 y FARO-142.

En la misma revisión corregimos también nuestro comprobador: exigía «Como tienda…» y rechazaba un rol válido
(«Como cliente de Nortia quiero… para…»).

**Sin framework · E3-11 agota los pasos en vez de pedir aclaración.**

- **Qué falló.** Con una petición sin referencia, el agente encadenó 8 herramientas (incluidas dos llamadas a
  `crear_historia`, que denegó la confirmación) hasta `max_pasos`.
- **Cómo lo encontramos.** La traza `trazas/s10_sinframework_E3-11.jsonl` (18 eventos) muestra cada decisión del
  modelo, pero no hay un punto del código donde esté el error: es el prompt (`SISTEMA` en `asistente.py`), que ya dice
  que se pida aclaración, frente a un modelo de 3B que no lo sigue.
- **Arreglos posibles.**
  - Más reglas en el prompt y volver a medir. Es probabilista y cada cambio puede romper otros casos.
  - Añadir un filtro previo en `responder`, que es lo que hace el coordinador del flujo.
- **Coste.** Diagnóstico de unos 30 minutos y arreglo no garantizado. Por eso puntuamos 2 frente a 4.

## 5. Conclusión

**Qué aporta LangGraph al R3.**

- **Control por construcción.**
  - `crear_historia` solo existe para el rol `confirmacion`, y solo se llega con una historia revisada y sin
    duplicados. Sin framework, el modelo la intentó en 2 de 5 casos sin que nadie la pidiera.
  - Lo exige ATL-IA-003 §3.5.
- **Coste.**
  - Mucho menor: 0,4 llamadas por caso frente a 4,0, y 15 s frente a 116 s de media.
  - El modelo solo se usa donde hace falta lenguaje: extraer acciones y redactar la historia.
- **Fallos localizables.** Cada fallo aparece en un nodo con nombre de la traza.

**Qué cuesta.**

- Una dependencia fuera de la pila estándar de ATL-ARQ-005, que necesita un ADR aprobado.
- Una API que cambia entre versiones mayores (fijada a `<2`).
- Un coordinador con reglas que hay que mantener: lo que no reconoce lo deriva a «fuera de alcance», que es
  lo seguro.

**Decisión.** LangGraph solo como orquestador del flujo, sobre un núcleo propio. Ver la
[matriz de decisión](matriz_decision.md) y [ADR-004](adr/ADR-004.md).

## 6. Checklist del Hito 3

| Elemento | Estado | Dónde |
| --- | --- | --- |
| Especificación del agente | ✔ actualizada con el flujo (patrón, roles, herramientas, límite de revisiones) | [`especificacion_agente.md`](especificacion_agente.md) §3, §5, §6 |
| Trazas y registro de errores | ✔ trazas de las 10 ejecuciones de la comparativa (y de las sesiones 8-9); el fallo de E3-03 está anotado | `trazas/s10_*.jsonl`, [`registro_errores.md`](registro_errores.md) |
| Herramientas con contrato y pruebas | ✔ las tres nuevas del flujo tienen contrato y pruebas | [`contrato_herramientas.md`](contrato_herramientas.md) (sección de la práctica 10), `tests/test_flujo.py` |
| Flujo multiagente | ✔ estado tipado, 5 roles con permisos separados, arista condicional con máximo 2, confirmación humana; probado con 5 casos del conjunto dorado | `agente/flujo.py`, `tests/test_flujo.py`, `trazas/s10_flujo_*.jsonl` |
| Servidor MCP | ✔ 11 herramientas de lectura y un recurso, con validación doble; las de efectos no se exponen | `mcp/servidor.py`, [`../mcp/README.md`](../mcp/README.md), `tests/test_mcp_servidor.py` |
| Selección de framework | ✔ matriz con pesos justificados y ADR | [`matriz_decision.md`](matriz_decision.md), [ADR-004](adr/ADR-004.md) |
