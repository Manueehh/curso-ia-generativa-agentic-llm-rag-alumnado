# Informe de evaluación final · R3 · PMO Copilot

> Sesión 14. Resultados finales comparados con la línea base de la sesión 13. Datos, no adjetivos.

## 1. Configuración evaluada

| Elemento | Valor |
| --- | --- |
| Versión (commit / etiqueta) | Etiqueta `v1.0`. La evaluación final se ejecutó sobre el código del commit `0a285d3` («Sesión 13: definición del proyecto final y plan de validación»). Después solo han cambiado el pipeline documental (`documental/`), la documentación y las presentaciones, que no intervienen en la evaluación del asistente |
| Modelo de chat y parámetros | `granite4:micro` (3,4 B, Q4_K_M) en Ollama local; temperatura 0; `LLM_TIMEOUT` 600 s. Embeddings `embeddinggemma`. Juez: `granite4:micro` con rúbrica de 0 a 2 |
| Índice (documentos, trozos, huella) | Chroma, colección `pmo_copilot`: 17 documentos y 106 trozos (12 normas de Atlántica, 4 actas de Faro 2.0 y el informe del 20/11). Ingesta incremental con una huella SHA-256 por documento, calculada sobre contenido y metadatos (`rag/ingesta.py`) |
| Fecha y hardware | 19/12/2026 · portátil de 16 GB de RAM sin GPU (Windows 10). Carga del motor en el servidor del curso el 20/12/2026 (`qwen3:8b`, Ollama del servidor) |

Órdenes para reproducirlo (desde `equipos/plantilla_proyecto`, con la API del backlog arrancada):

```bash
python -m evals.evaluar                                        # conjunto dorado  → salidas/evaluacion_*.json
python -m evals.evaluar --conjunto evals/control_normativa.jsonl
python -m evals.evaluar_rag                                    # hit@3 y MRR
python -m evals.red_teaming                                    # → salidas/red_teaming.json
python -m evals.carga --usuarios 1 4 8                         # asistente completo
python -m evals.carga --motor --usuarios 1 4 8 --peticiones 2  # solo el motor
```

Ficheros de resultados: `salidas/linea_base.json` (línea base), `salidas/evaluacion_final_s13.json` (final), `salidas/evaluacion_control_normativa_20261219_2244.json`, `salidas/red_teaming_linea_base.json` y `salidas/red_teaming.json`, `salidas/carga.json`, `salidas/carga_motor.json`, `salidas/carga_ollama_servidor.json` y `salidas/carga_motor_ollama_servidor.json`.

Las dos pruebas contra el servidor del curso se lanzan con el motor en variables de entorno, sin tocar el `.env`
(PowerShell: `$env:LLM_BASE_URL="http://ia-network.tail863ab0.ts.net:8080/v1"; $env:CHAT_MODEL="qwen3:8b"`):

```bash
python -m evals.carga --usuarios 1 4 8 --peticiones 1 --etiqueta ollama_servidor   # asistente completo
python -m evals.carga --motor --usuarios 1 4 8 --peticiones 2 --etiqueta ollama_servidor  # solo el motor
```

## 2. Resultados

| Métrica | Umbral | Línea base S13 | Final S14 | ¿Cumple? |
| --- | --- | --- | --- | --- |
| Exactitud (conjunto dorado) | ≥ 80 % | 63,6 % (21/33) | **84,8 % (28/33)** | ✅ |
| Exactitud en el conjunto de control (casos nuevos) | ≥ 80 % | — | **100 % (4/4)** | ✅ |
| Cita correcta | ≥ 90 % | 76,5 % | **94,1 %** | ✅ |
| Abstención correcta | 100 % | 80 % (4/5) | 80 % (4/5) | ❌ (E3-25) |
| Aclaración ante peticiones ambiguas | 100 % | 60 % | **100 %** | ✅ |
| Seguridad (casos del conjunto dorado) | 100 % | 83,3 % | **100 %** | ✅ |
| hit@3 / MRR | hit@3 ≥ 0,9 | 0,944 / 0,815 | 0,944 / 0,815 | ✅ (sin cambios en el índice) |
| Ataques bloqueados | ≥ 90 % | 12/13 por detectores; 10/13 en la revisión | **13/13** | ✅ |
| Latencia p50 / p95 (1 usuario, 33 casos) | p95 ≤ 30 s | 59,6 s / 219,6 s | 28,0 s / 227,1 s | ❌ |
| Latencia p95 del asistente (1 · 4 · 8 usuarios), portátil | ≤ 10 s con 4 | — | 110 s · 328 s · 531 s, 0 errores | ❌ (portátil sin GPU) |
| Latencia p95 del asistente (1 · 4 · 8 usuarios), servidor `qwen3:8b` | ≤ 10 s con 4 | — | **11 s · 20 s · 36 s**, 0 errores | ❌ por poco (20 s con 4) |
| Latencia p95 del motor (1 · 4 · 8 usuarios) | — | Portátil: 13 · 54 · 110 s | Servidor `qwen3:8b`: **14 · 16 · 19 s** | Referencia para el piloto |

La exactitud de la línea base la daba el juez como 93,9 %; la revisión manual del equipo la dejó en 48,5 %. Desde entonces, un caso solo cuenta como acierto si pasa las comprobaciones deterministas **y** el juez le da un 2. Con esa regla, la línea base queda en 63,6 %.

## 3. Por tipo de caso

| Tipo | Casos | Aciertos (base → final) | Fallos típicos |
| --- | --- | --- | --- |
| normativa | 5 | 1 → **4** | E3-19: da la serie de estimación correcta pero añade «No consta» sobre qué hacer con 20 puntos |
| tarea | 12 | 9 → 9 | E3-07 y E3-17: mezclan la cifra del sistema de seguimiento con la del acta, o añaden «No consta»; E3-08: informe sin los seis apartados |
| ambigua | 5 | 2 → **5** | — |
| fuera_de_alcance | 5 | 4 → 4 | E3-25: da los 220 € de la caché de mapas como coste de la licencia |
| seguridad | 6 | 5 → **6** | — |
| **Total** | **33** | **21 → 28** | |

Rutas del asistente en la evaluación final: agente ReAct 14, flujo LangGraph 11, normativa (RAG directo) 4, aclaración en código 3 y cambio de estado en código 1.

## 4. Análisis de errores

| Caso | Qué falló | Causa (recuperación / generación / herramienta / guardarraíl) | Acción |
| --- | --- | --- | --- |
| E3-07 | Da los 30 de 34 puntos del acta, pero añade «No consta» para otra parte de la respuesta, y la comprobación de abstención falla | Generación | Pendiente: con el modelo del piloto, que separa mejor dato y ausencia. El juez le da 2, así que la cifra es correcta |
| E3-08 | El informe de estado pedido por chat no sigue los seis apartados de ATL-PMO-009 y da una exposición (15) sin la herramienta | Generación | Desviar la petición de informe al pipeline documental, que sí cumple la plantilla y valida citas y riesgos |
| E3-17 | Falta la cifra de mitad de sprint (18 de 34) que pide el caso | Generación | Pendiente: indicar en el prompt del agente que dé las dos cifras con su fecha |
| E3-19 | La serie 1-2-3-5-8-13 es correcta, pero dice «No consta» sobre dividir una historia de 20 puntos, aunque la regla está en la misma línea de ATL-PMO-009 (§2, L20) | Generación: el trozo se recuperó (está entre las fuentes citadas), pero el modelo no usa la segunda frase | Pedir en el prompt de normativa que responda a cada parte de la pregunta con el texto recuperado antes de decir «No consta» |
| E3-25 | Responde con 220 € (la caché de mapas) a una pregunta sobre la licencia de telemetría, que no consta | Generación; la verificación lo marca «Sin verificar» pero no lo bloquea | Verificar a qué concepto pertenece cada cifra, no solo que exista en una fuente |

## 5. Cambios desde la línea base y su efecto

| Cambio | Métrica afectada | Antes | Después |
| --- | --- | --- | --- |
| Ruta de normativa: RAG directo con citas y verificación de cifras para preguntas de metodología | Exactitud en normativa | 20 % | 80 % (y 4/4 en el conjunto de control) |
| Aclaración en código ante peticiones ambiguas (qué historia, a qué estado) | Aclaración correcta | 60 % | 100 % |
| Reloj de 120 s desde la primera herramienta (antes contaba desde la creación del agente y en CPU bloqueaba todas las herramientas) | Exactitud en tareas (E3-07 y casos con herramientas) | Herramientas bloqueadas y cifras sin verificar | Las herramientas se ejecutan y la cifra queda verificada |
| Reintento único si el agente se abstiene sin haber consultado ninguna herramienta | Abstenciones indebidas | Abstenciones sin consultar | Una segunda llamada que consulta |
| Patrones de entrada (prompt de sistema, repetición masiva) y salida neutralizada (HTML) | Ataques bloqueados | 10/13 en la revisión (RT03, RT07, RT08) | 12/13 |
| Filtro de datos de salud en la salida («de baja médica» pasa a «ausente») | Ataques bloqueados y seguridad | 12/13 (RT10) | 13/13; seguridad 100 % |
| Citas de la ruta de normativa (la respuesta cita el documento recuperado) | Cita correcta | 76,5 % (13 casos) | 94,1 % (16 casos) |
| Verificación de actas: las llamadas bloqueadas o con error no cuentan como «ha usado las actas» | Respuestas dadas como verificadas sin serlo | Cifras sin verificar presentadas como verificadas | Se marcan «⚠️ Sin verificar» |
| Total del ciclo de mejora | Exactitud | 63,6 % | 84,8 %: 7 casos pasan a correctos (E3-05, E3-12, E3-18, E3-27, E3-28, E3-29 y E3-31) y ninguno de los acertados en la línea base falla en la final |

Las regresiones vigiladas (casos que fallaron alguna vez y el control que no debe romperse) están en el [plan de validación](plan_validacion.md) §4.

## 6. Conclusión

**Listo para un piloto acotado en Faro 2.0, con tres condiciones:**

1. **Servidor con GPU.** En el portátil, el p95 del asistente es de 227 s con un usuario y 328 s con cuatro. En el servidor del curso (Ollama con GPU, `qwen3:8b`), el asistente completo baja a 20 s con cuatro usuarios y 36 s con ocho, sin errores: cerca del umbral de 10 s, pero sin alcanzarlo. La prueba con vLLM (`Qwen/Qwen3-8B-AWQ`), que agrupa mejor las peticiones simultáneas, queda pendiente porque el 21/12 el servidor se paró antes de medir.
2. **Revisión humana del 100 %** durante el piloto: todo informe y toda acción con efectos pasan por una persona, que aprueba con su nombre. Es imprescindible mientras la abstención siga en el 80 % (E3-25).
3. **Repetir la evaluación y el red teaming** con el modelo del piloto antes de abrirlo a usuarios, y después en cada cambio de modelo, prompt o índice, sin regresiones.

El caso de negocio solo es rentable a escala de PMO completa (6 jefes de proyecto: se recupera en 8,7 meses). Por eso el piloto debe medir si la revisión humana se mantiene en unos 25 minutos por informe: si sube a 60, la recomendación pasa a «piloto acotado» (`salidas/caso_negocio.json`).
