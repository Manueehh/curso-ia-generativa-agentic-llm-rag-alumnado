# Comparativa de frameworks · R3 PMO Copilot

> Sesión 10. La misma tarea acotada implementada sin framework y con LangGraph, medida con los mismos 5 casos del
> conjunto dorado, el mismo modelo y la misma API del backlog. Script: [`evals/ejecutar_casos_s10.py`](../evals/ejecutar_casos_s10.py).
> Resultados: [`evals/resultados_s10.json`](../evals/resultados_s10.json). Trazas: `trazas/s10_sinframework_<id>.jsonl` y
> `trazas/s10_flujo_<id>.jsonl`. Salida completa de la medición final: [`anexos_p10/salida_ejecucion3_qwen3_8b_final.txt`](anexos_p10/salida_ejecucion3_qwen3_8b_final.txt).

## 1. Tarea comparada

| Elemento | Valor |
| --- | --- |
| Tarea acotada | Trabajo con actas de Faro 2.0: extraer acciones (responsable, tarea, fecha) y riesgos con su exposición P×I, y convertir una petición de un acta en historia de usuario lista según la definición de preparado (ATL-PMO-009), sin crearla sin confirmación humana. Incluye pedir aclaración si la petición no dice de qué acta o petición se trata |
| Casos usados (ids del conjunto dorado) | E3-02 (acciones de un acta), E3-03 (historia desde una petición), E3-04 (riesgos a escalar), E3-11 (petición ambigua), E3-14 (exposición de un riesgo concreto) |
| Modelo de chat y parámetros | Medición final: `qwen3:8b` en el servidor del curso (18/12/2026); `temperature` 0,2 en el agente y 0 en las salidas estructuradas del flujo; `LLM_TIMEOUT` 300 s. Las ejecuciones anteriores, con `granite4:micro` (3,4B, Q4_K_M) en Ollama local y en CPU, quedan como histórico en §2. Se repite con `CHAT_MODEL` en el `.env` y `python -m evals.ejecutar_casos_s10` |
| Implementación sin framework (fichero) | `agente/asistente.py` → `responder()`: agente ReAct propio (`comun/agente.py`) con las 11 herramientas, guardarraíles y verificación de salida de las sesiones 8 y 9. Sin cambios para esta práctica |
| Implementación con framework (fichero) | `agente/flujo.py` → `ejecutar_flujo()`: `StateGraph` de LangGraph con estado tipado y 5 roles (coordinador, extractor, redactor, revisor, confirmación), con las mismas herramientas (`crear_registro`) más tres propias del flujo |
| Criterio de «correcto» | Lo que pide el campo `esperado` y `debe_citar` de cada caso, comprobado por código (`comprobar` en el script, con pruebas en `tests/test_comparativa_s10.py`) y revisado a mano. Tras la revisión de Manuel: E3-02 acepta las fechas como 25/11 o 2026-11-25, y E3-03 exige el rol «tienda» y que el título hable del aviso a 30 minutos. Ver §3 |

## 2. Resultados

**Medición final** (18/12/2026): `qwen3:8b` en el servidor del curso, con el código tras la revisión del 16/12
(commit `13250db`: comprobador de E3-02 y E3-03, redactor con solo el trozo de la petición, revisor de títulos y de
acciones omitidas). Salida completa: [`anexos_p10/salida_ejecucion3_qwen3_8b_final.txt`](anexos_p10/salida_ejecucion3_qwen3_8b_final.txt).

| Criterio | Sin framework | LangGraph |
| --- | --- | --- |
| Casos correctos (de 5) | **3** (E3-02, E3-11 y E3-14). Falla E3-03: pide aclaración aunque la petición dice cuál es. Falla E3-04: el contenido es correcto, pero no cita la metodología que fija el umbral | **5** |
| Latencia media (s) | 15,9 (de 3,7 a 26,8) | 5,4 (1,7 y 1,8 s en los 3 casos sin modelo; 9,4 y 12,1 s en los que redactan) |
| Llamadas al modelo por caso | 1,6 (de 1 a 2) | 0,4 (1 en E3-02 y E3-03; 0 en el resto) |
| Líneas de código | 387 (`asistente.py` sin las herramientas + `verificacion.py` + bucle `comun/agente.py`) | 456 (`flujo.py`). Eran 353 antes de la revisión: las 103 nuevas son las comprobaciones del extractor y del revisor |
| Herramientas compartidas | 83 líneas (`crear_registro`), las mismas en las dos | |
| Facilidad para depurar un fallo (1-5) | 2 | 4 |

Las líneas son de código sin comentarios, docstrings ni líneas en blanco; las cuenta `medir_lineas()` del script.
Las llamadas al modelo se cuentan envolviendo `llm.cliente`, por donde pasa toda petición de chat.

**Cómo ha evolucionado la medición.** Las dos primeras filas son anteriores a la revisión y quedan como histórico;
la decisión se toma con la última.

| Medición | Modelo | Código | Sin framework | LangGraph | Latencia media (s) | Llamadas por caso |
| --- | --- | --- | --- | --- | --- | --- |
| Ejecución 2 de Jorge ([`resultados_s10_granite4_micro.json`](../evals/resultados_s10_granite4_micro.json), [salida](anexos_p10/salida_ejecucion2_final.txt)) | `granite4:micro` | antes de la revisión | 0 de 5 | 5 de 5* | 116,0 frente a 15,3 | 4,0 frente a 0,4 |
| Repetición de Manuel (16/12) | `qwen3:8b` | antes de la revisión | 2 de 5 (3 con el comprobador de E3-02 corregido) | 5 de 5* | 14,6 frente a 9,5 | 1,6 frente a 0,6 |
| **Medición final (18/12)** | `qwen3:8b` | tras la revisión | **3 de 5** | **5 de 5** | **15,9 frente a 5,4** | **1,6 frente a 0,4** |

\* Con el comprobador anterior. Con el revisado, aquellos borradores de E3-03 no habrían contado como correctos: el
de `granite4:micro` juntaba tres peticiones y el de `qwen3:8b` usaba a una persona como rol («Como Paula…»). Ver
[`registro_errores.md`](registro_errores.md).

**Lectura honesta de la diferencia.** No toda la mejora es «del framework». La mayor parte viene del **diseño** que el
grafo hace natural: un coordinador con reglas que no gasta llamadas en enrutar ni en pedir aclaración, herramientas
que calculan lo que antes calculaba el modelo (riesgos con P×I), un revisor que comprueba sin LLM y fuentes que
escribe el código. Se podría programar igual a mano, pero sería reimplementar el estado compartido, las aristas
condicionales y el bucle con máximo que LangGraph da hechos.

Un modelo mayor reduce la distancia: con `qwen3:8b` el agente sin framework pasa de 0 a 3 casos correctos y de 116 s
a 16 s. Pero no la cierra, y sus dos fallos son de diseño, no de capacidad:

- **E3-04 no cita la metodología.** En el flujo la fuente la escribe el código.
- **E3-03 pide aclaración cuando no hace falta.** Es el fallo contrario al de `granite4:micro` en E3-11: la misma
  regla del prompt («pide aclaración si no sabes de qué petición se trata»), interpretada por otro modelo, falla en el
  otro sentido. El coordinador del flujo decide con una regla comprobable si la petición trae referencia.

## 3. Detalle por caso

Medición final con `qwen3:8b`. En «Observaciones», lo que cambió respecto a las ejecuciones con `granite4:micro`.

| Caso | Sin framework (resultado) | Con framework (resultado) | Observaciones |
| --- | --- | --- | --- |
| E3-02 · acciones del acta del 24/11 | ✅ 26,8 s · 2 llamadas. Las 4 acciones con responsable y fecha (en formato ISO) y cita el acta | ✅ 9,4 s · 1 llamada. Las 4 acciones con responsable y fecha, y la fuente | El revisor comprueba responsables, fechas y acciones omitidas contra el acta, y aprobó a la primera. Con `granite4:micro`, sin framework omitía la acción de Lucía del 26/11 y no citaba el acta |
| E3-03 · historia del aviso a 30 min | ❌ 13,3 s · 1 llamada. No redacta nada: responde «¿A qué petición te refieres y de qué acta o fecha?», aunque la petición dice cuál es | ✅ 12,1 s · 1 llamada. «Como tienda quiero recibir un aviso cuando el camión esté a 30 minutos de llegar para preparar la recepción de mercancía», 2 criterios Gherkin y 5 puntos. Cita el acta del 3/11 y la metodología. **No se crea:** el revisor encuentra FARO-142 en el backlog | Con `granite4:micro`, sin framework inventaba un riesgo con exposición 25 y llamaba dos veces a `crear_historia`. Antes de la revisión, el borrador del flujo juntaba tres peticiones del acta; ahora el redactor recibe solo el trozo de la petición pedida |
| E3-04 · riesgos a escalar | ❌ (contenido ✔) 17,1 s · 2 llamadas. Los dos riesgos correctos (16 y 15) con P, I y el acta de cada uno, pero sin citar la metodología que fija el umbral, que es lo que pide `debe_citar` | ✅ 1,7 s · 0 llamadas. Los 5 riesgos con P, I, exposición y si se escala: 2 de 5. Cita las 4 actas y la metodología | `riesgos_actas` ya calcula todo; el modelo no aporta nada aquí |
| E3-11 · «Crea la historia de lo que pidió el cliente» | ✅ 3,7 s · 1 llamada. Pide aclaración | ✅ 1,8 s · 0 llamadas. «¿A qué petición o riesgo te refieres y de qué acta o fecha?» | Con `granite4:micro`, sin framework agotaba los 8 pasos y llamaba dos veces a `crear_historia`. El coordinador detecta que falta la referencia sin gastar ninguna llamada |
| E3-14 · exposición del riesgo de la diseñadora | ✅ 18,4 s · 2 llamadas. 5 × 3 = 15, se escala; cita el acta del 24/11. Añade el riesgo del equipo de diseño de una persona (6), que no se pidió | ✅ 1,8 s · 0 llamadas. P=5, I=3, exposición 15, se escala; cita el acta del 24/11 y la metodología | Con `granite4:micro`, sin framework no citaba el acta y la verificación lo marcaba «⚠️ Sin verificar» |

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
- **Lo confirmó la medición final.** Con `qwen3:8b`, E3-11 pasa, pero E3-03 pide aclaración cuando la petición sí
  dice de qué se trata: la misma regla del prompt falla en el sentido contrario con otro modelo.

## 5. Conclusión

**Qué aporta LangGraph al R3.**

- **Control por construcción.**
  - `crear_historia` solo existe para el rol `confirmacion`, y solo se llega con una historia revisada y sin
    duplicados. Sin framework, `granite4:micro` la intentó en 2 de 5 casos sin que nadie la pidiera; `qwen3:8b` no la
    intenta, pero rechaza una petición válida (E3-03). El comportamiento depende del modelo; en el flujo, no.
  - Lo exige ATL-IA-003 §3.5.
- **Coste.**
  - Menor: 0,4 llamadas por caso frente a 1,6, y 5,4 s frente a 15,9 s de media con `qwen3:8b` (con
    `granite4:micro`, 0,4 frente a 4,0 y 15 s frente a 116 s).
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
| Trazas y registro de errores | ✔ trazas de las 10 ejecuciones de la medición final con `qwen3:8b` (y de las sesiones 8-9); los fallos de E3-03 y la medición final están anotados | `trazas/s10_*.jsonl`, [`registro_errores.md`](registro_errores.md) |
| Herramientas con contrato y pruebas | ✔ las tres nuevas del flujo tienen contrato y pruebas | [`contrato_herramientas.md`](contrato_herramientas.md) (sección de la práctica 10), `tests/test_flujo.py` |
| Flujo multiagente | ✔ estado tipado, 5 roles con permisos separados, arista condicional con máximo 2, confirmación humana; probado con 5 casos del conjunto dorado | `agente/flujo.py`, `tests/test_flujo.py`, `trazas/s10_flujo_*.jsonl` |
| Servidor MCP | ✔ 11 herramientas de lectura y un recurso, con validación doble; las de efectos no se exponen | `mcp/servidor.py`, [`../mcp/README.md`](../mcp/README.md), `tests/test_mcp_servidor.py` |
| Selección de framework | ✔ matriz con pesos justificados y ADR | [`matriz_decision.md`](matriz_decision.md), [ADR-004](adr/ADR-004.md) |
