# Matriz de decisión tecnológica · R3 PMO Copilot

> Sesión 10. Matriz ponderada generada con las funciones del ejercicio 4 (`tabla`, `ranking`), copiadas en
> [`anexos_p10/matriz.py`](anexos_p10/matriz.py) para regenerarla (`python docs/anexos_p10/matriz.py`). Los pesos se
> justifican por las normas y necesidades de Atlántica Logística, no por preferencia del equipo. Las puntuaciones
> citan la comparativa medida en [`comparativa_frameworks.md`](comparativa_frameworks.md). Decisión registrada en
> [ADR-004](adr/ADR-004.md).

## 1. Opciones

| Opción | Descripción breve |
| --- | --- |
| Sin framework | Agente ReAct propio de las sesiones 8 y 9 (`agente/asistente.py` sobre `comun/agente.py`): el modelo decide qué herramienta llamar en cada paso |
| LangGraph | Grafo con estado tipado, roles y aristas condicionales, usando también las piezas de LangChain (herramientas, modelos, recuperadores) |
| LlamaIndex | Ingesta, índice y motores de consulta de LlamaIndex, con sus agentes para las herramientas |
| LangGraph + núcleo propio | LangGraph **solo** para orquestar (`agente/flujo.py`); herramientas, guardarraíles, RAG (`rag/busqueda.py`) y acceso al modelo (`comun.llm`, API compatible con OpenAI) siguen siendo código propio sin dependencias del framework. Es lo implementado en la práctica 10 |

## 2. Pesos y su justificación

Escala de 1 (importa poco) a 3 (imprescindible). La sesión 10 lo resume así: «un cliente regulado pondrá más peso en
control y depuración». Atlántica lo es: tiene política de IA con supervisión humana, inventario de IA y Comité de IA.

| Criterio | Peso | Por qué pesa esto en Atlántica |
| --- | --- | --- |
| simplicidad | 2 | ATL-ARQ-005 §1.1, arquitectura hexagonal: «la lógica de negocio no depende de frameworks». Cada dependencia nueva hay que aislarla tras un puerto y mantenerla. El equipo es de 4 personas y el asistente corre en portátiles de 16 GB |
| control | 3 | ATL-IA-003 §3.5: ningún cambio sin «aprobación humana explícita y registrada». §3.6: cada respuesta cita su fuente. Necesitamos garantizar por construcción, no por prompt, que `crear_historia` solo se alcanza tras el revisor y la confirmación, y que el cálculo P×I no lo hace el modelo |
| depuracion | 3 | ATL-ARQ-005 §1.4: «observabilidad desde el inicio: métricas, trazas y registros estructurados». ATL-IA-003 §3.1: una persona revisa la salida antes de que llegue al comité o al cliente, y para eso tiene que poder ver por qué el asistente dijo lo que dijo |
| rag | 1 | Ya está resuelto con código propio medido (búsqueda híbrida BM25 + embeddings, sesiones 6-7; [ADR-001](adr/ADR-001.md), [ADR-002](adr/ADR-002.md)). En producción la base vectorial la fija ATL-ARQ-005 §4 (pgvector), no el framework |
| multiagente | 2 | El reto R3 tiene un flujo con pasos y revisión: extraer → redactar la historia → revisar la definición de preparado (ATL-PMO-009) → confirmar. Es el centro de la tarea de historias, pero el resto (consultas de backlog y métricas) son preguntas de un paso |
| ecosistema | 1 | El acceso al modelo es solo por la pasarela Faro-IA, compatible con OpenAI (ATL-ARQ-005 §4). Las tres opciones la usan igual. Las integraciones con proveedores externos no se pueden usar con datos internos (ATL-IA-003 §2), así que valen poco |
| estabilidad | 2 | ATL-ARQ-005 §2: cualquier tecnología fuera de la pila estándar exige un ADR aprobado por la Oficina de Arquitectura. Un cambio de API entre versiones mayores obliga a revisar código y ADR. La demo del 23/12 no admite sorpresas de versión |

## 3. Puntuaciones (1 a 5) y evidencia

| Criterio | Sin framework | LangGraph | LlamaIndex | LangGraph + núcleo propio | Evidencia (comparativa, documentación, prueba) |
| --- | --- | --- | --- | --- | --- |
| simplicidad | 5 | 3 | 3 | 3 | Sin framework: 0 dependencias nuevas. Las otras añaden una biblioteca grande (LangGraph 1.2 trae `langchain-core` y `langsmith`; LlamaIndex, `llama-index-core` y sus integraciones). En líneas propias, el flujo tiene más (comparativa §2: 387 frente a 456 líneas, por las comprobaciones que añadió la revisión) |
| control | 3 | 5 | 2 | 5 | Comparativa §3: sin framework, con `granite4:micro` el modelo **intentó `crear_historia` dos veces** en E3-03 (la confirmación lo paró) y en E3-11 agotó los 8 pasos en vez de pedir aclaración; con `qwen3:8b` (medición final) pide aclaración en E3-03, que no la necesita. El comportamiento cambia con el modelo. En el grafo, `crear_historia` solo está en el rol `confirmacion` y solo se llega con la historia revisada y sin duplicados (`test_cada_rol_solo_tiene_sus_herramientas`). LlamaIndex: sus agentes y motores de consulta deciden el prompt y el flujo dentro de la biblioteca (sesión 10, §10.5: «cada línea esconde decisiones») |
| depuracion | 2 | 4 | 2 | 4 | Comparativa §4: el fallo de E3-03 en el flujo se localizó en un paso con nombre (`revisor` → `buscar_duplicados` devolvió `[]`). Se corrigió y se cubrió con una prueba en unos 15 min. El de E3-11 sin framework son 8 decisiones encadenadas del modelo en una sola traza, sin un punto donde corregir: hay que cambiar el prompt y volver a medir. Ninguna llega a 5: la traza propia no es OpenTelemetry (ATL-ARQ-005 pide Prometheus/Grafana) |
| rag | 3 | 3 | 5 | 3 | Nuestro RAG es propio y medido (sesiones 6-7). LangGraph no aporta nada al RAG; LlamaIndex es su punto fuerte (lectores, troceadores, reordenadores) |
| multiagente | 2 | 5 | 3 | 5 | Flujo de 5 roles con estado tipado, arista condicional con máximo y bucle de corrección en unas 350 líneas (`agente/flujo.py`). Sin framework habría que reescribir a mano el enrutado y el estado compartido |
| ecosistema | 2 | 5 | 4 | 4 | LangChain/LangGraph tiene la mayor comunidad e integraciones. La combinación usa solo LangGraph (no los modelos ni las herramientas de LangChain), así que aprovecha menos ese ecosistema |
| estabilidad | 5 | 2 | 2 | 4 | LangChain y LlamaIndex han cambiado su API entre versiones mayores (sesión 10, «errores frecuentes»: «mezclar versiones mayores de un SDK»). En la combinación, LangGraph solo toca `agente/flujo.py`: si cambia su API, se reescribe un fichero de orquestación y no las herramientas, los guardarraíles ni el RAG. Versión mayor fijada en `requirements.txt` (`langgraph>=1.0,<2`) |

## 4. Matriz ponderada

Salida de `python docs/anexos_p10/matriz.py` (pesos normalizados):

| Criterio | Peso | Sin framework | LangGraph | LlamaIndex | LangGraph + núcleo propio |
| --- | --- | --- | --- | --- | --- |
| simplicidad | 0.14 | 5 | 3 | 3 | 3 |
| control | 0.21 | 3 | 5 | 2 | 5 |
| depuracion | 0.21 | 2 | 4 | 2 | 4 |
| rag | 0.07 | 3 | 3 | 5 | 3 |
| multiagente | 0.14 | 2 | 5 | 3 | 5 |
| ecosistema | 0.07 | 2 | 5 | 4 | 4 |
| estabilidad | 0.14 | 5 | 2 | 2 | 4 |
| **Total** | 1.00 | 3.14 | 3.93 | 2.64 | 4.14 |

Ranking: `[('LangGraph + núcleo propio', 4.14), ('LangGraph', 3.93), ('Sin framework', 3.14), ('LlamaIndex', 2.64)]`

**Sensibilidad.** El primer puesto se mantiene con otros pesos (mismas puntuaciones, `ranking` del ejercicio 4):

| Pesos | 1.º | 2.º | 3.º |
| --- | --- | --- | --- |
| Todos iguales | LangGraph + núcleo propio (4.00) | LangGraph (3.86) | Sin framework (3.14) |
| Los del ejemplo del ejercicio 4 (rag 3) | LangGraph + núcleo propio (3.83) | LangGraph (3.75) | LlamaIndex y sin framework (3.17) |
| Sin peso para multiagente | LangGraph + núcleo propio (4.00) | LangGraph (3.75) | Sin framework (3.33) |
| Simplicidad y estabilidad a 3, multiagente a 0 | LangGraph + núcleo propio (3.93) | LangGraph y sin framework (3.57) | LlamaIndex (2.57) |

## 5. Decisión

| Elemento | Valor |
| --- | --- |
| Opción elegida | **LangGraph + núcleo propio**: LangGraph solo como orquestador del flujo de actas e historias (`agente/flujo.py`). Las herramientas, los guardarraíles, el RAG y el acceso al modelo siguen sin framework. Las preguntas de un paso siguen en el agente ReAct propio |
| ADR | [`docs/adr/ADR-004.md`](adr/ADR-004.md) |
| Qué haría cambiar la decisión | (1) Que la Oficina de Arquitectura no apruebe LangGraph fuera de la pila estándar: el flujo se reescribiría como máquina de estados propia, cambiando solo `agente/flujo.py`. (2) Que un modelo mayor haga que el agente sin framework iguale los casos correctos del flujo: entonces la diferencia sería del diseño y no compensaría la dependencia. Con `qwen3:8b`, en la medición final, no lo iguala (3 de 5 frente a 5 de 5). (3) Que el proyecto final pase a ser sobre todo de ingesta documental con muchos formatos: LlamaIndex para la ingesta, detrás de un adaptador |
