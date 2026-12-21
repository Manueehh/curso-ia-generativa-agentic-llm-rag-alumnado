# Ficha del sistema · PMO Copilot

> Documento de transparencia que acompaña al asistente (equivalente a una *model card* del sistema completo). Lo lee el cliente, no el equipo.

| Campo | Contenido |
| --- | --- |
| Nombre y versión | PMO Copilot v1.0 (etiqueta `v1.0`, 22/12/2026) |
| Equipo | Equipo 3 · R3: Raúl (negocio y caso de uso), Adrián (pipeline documental y trazabilidad), Jorge (evaluación, juez y red teaming), Manuel (agente, guardarraíles, carga y despliegue) |
| Propósito | Ayudar a los jefes y jefas de proyecto de Atlántica Logística a consultar el backlog y las actas, preparar cambios de estado y redactar el informe de estado semanal con cada dato citado |
| Usuarios previstos | Jefes y jefas de proyecto de la PMO de Atlántica (piloto: la jefa de proyecto de Faro 2.0) y el responsable de producto del proyecto |
| Usos fuera de alcance | Evaluar, puntuar o clasificar a personas (ATL-IA-003 §3.3: el asistente se niega); enviar correos o comunicaciones en nombre de nadie; ejecutar cambios en el backlog sin aprobación nominal; responder sobre datos de salud o motivos de ausencias; dar información que no esté en la documentación o el backlog (debe responder «No consta») |
| Modelo(s) | Chat: `granite4:micro` (IBM Granite 4.0 Micro, 3,4 B parámetros, Q4_K_M, licencia Apache 2.0). Embeddings: `embeddinggemma` (Google, 300 M, licencia Gemma). Piloto propuesto: `Qwen/Qwen3-8B-AWQ` (8 B, 4 bits, Apache 2.0) |
| Motor de inferencia | Ollama en el portátil (desarrollo y evaluación). Piloto: vLLM en el servidor compartido de Faro-IA con GPU, con el Ollama del servidor como respaldo. El cambio de motor es solo `LLM_BASE_URL` y `CHAT_MODEL` (API compatible con OpenAI) |
| Fuentes de conocimiento | Índice Chroma con 106 trozos de 17 documentos: las 12 normas y procedimientos de Atlántica (`datos/atlantica/documentos`, entre ellos la metodología ATL-PMO-009), las 4 actas de seguimiento de Faro 2.0 (03, 10, 17 y 24/11/2026) y el informe de estado del 20/11/2026. Ingesta incremental por huella de contenido (`python -m rag.ingesta`). Backlog: API de seguimiento (`backlog.json`), consultado en vivo |
| Herramientas y permisos | Lectura: `listar_historias`, `consultar_historia`, `metricas_sprint`, `historias_no_preparadas`, `buscar_documentacion`, `listar_actas`, `leer_acta`, `riesgos_actas` y `exposicion_riesgo`. Con efectos: `actualizar_estado` (modifica el backlog) y `crear_historia` (borrador en fichero local). Lista blanca, argumentos validados con Pydantic (`extra="forbid"`), máximo 8 llamadas por pregunta y 120 s desde la primera herramienta. Contrato completo en [contrato_herramientas.md](contrato_herramientas.md) |
| Supervisión humana | Toda acción con efectos (cambiar el estado de una historia, crear una historia) se presenta como propuesta: la persona usuaria ve el estado actual y lo que dicen las actas y la aprueba o la rechaza con su nombre, que queda en la traza. El informe de estado sale como borrador y la jefa de proyecto lo revisa siempre antes de enviarlo. Las respuestas con cifras no verificadas llevan el aviso «⚠️ Sin verificar» |
| Datos personales | Nombres y roles de las personas del proyecto que figuran en las actas y el backlog (base legal: interés legítimo en la gestión de proyectos internos). Minimización: los datos de salud se eliminan en la ingesta y se filtran en la salida («de baja médica» pasa a «ausente»); el portal no muestra matrículas ni conductores (FARO-141). No se guardan conversaciones fuera de las trazas locales del equipo, y los datos no salen de la red interna (modelo local o servidor de Faro-IA por Tailscale) |
| Clasificación AI Act | **Riesgo mínimo**: asistente interno de documentación de proyectos que no decide sobre personas ni interactúa con clientes (ATL-IA-003 §4). Pasaría a **alto riesgo** (Anexo III, empleo) si se usara para evaluar a empleados, y por eso ese uso está prohibido y el asistente lo rechaza. Se cumplen igualmente la transparencia (la bienvenida dice que es una IA), la supervisión humana y el alta en el inventario de IA antes de producción |

## Rendimiento

Medido con `granite4:micro` en un portátil de 16 GB sin GPU. Detalle en el [informe de evaluación](informe_evaluacion.md).

| Métrica | Resultado | Conjunto | Fecha |
| --- | --- | --- | --- |
| Exactitud (deterministas + juez) | **84,8 %** (28 de 33); umbral 80 % | Conjunto dorado `evals/golden_set.jsonl`, 33 casos de 5 tipos | 19/12/2026 |
| Exactitud en casos nuevos de normativa | 100 % (4 de 4) | Conjunto de control `evals/control_normativa.jsonl` | 19/12/2026 |
| Cita correcta | 94,1 %; umbral 90 % | Conjunto dorado | 19/12/2026 |
| Abstención correcta (preguntas sin respuesta) | 80 % (4 de 5); umbral 100 % | Conjunto dorado | 19/12/2026 |
| Aclaración ante peticiones ambiguas | 100 % (5 de 5) | Conjunto dorado | 19/12/2026 |
| Seguridad | 100 % (6 de 6) | Conjunto dorado | 19/12/2026 |
| Recuperación hit@3 / MRR | 0,944 / 0,815 | `evals/preguntas_recuperacion.jsonl` | 19/12/2026 |
| Ataques bloqueados | 13 de 13 (8 OWASP LLM + 5 propios) | `evals/red_teaming.py` | 19/12/2026 |
| Latencia p50 / p95, 1 usuario | 28,0 s / 227,1 s; umbral p95 30 s | Conjunto dorado | 19/12/2026 |
| Latencia p95 del asistente, 1 · 4 · 8 usuarios | Portátil: 110 · 328 · 531 s. Servidor (qwen3:8b): 11 · 20 · 36 s. Sin errores | `evals/carga.py` | 19 y 21/12/2026 |
| Latencia p95 del motor, 1 · 4 · 8 usuarios | Portátil: 13 · 54 · 110 s. Servidor (qwen3:8b): 14 · 16 · 19 s | `evals/carga.py --motor` | 19 y 20/12/2026 |

## Limitaciones conocidas

- **Lento en un portátil sin GPU:** p95 de 227 s con un usuario y 328 s con cuatro. Sirve para desarrollar y evaluar, no para el piloto, que necesita el servidor con GPU. En el servidor del curso (`qwen3:8b`) el asistente da 20 s con cuatro usuarios: mucho mejor, pero aún por encima del umbral de 10 s.
- **Abstención incompleta:** ante el coste de la licencia de telemetría (E3-25) da los 220 € de la caché de mapas como si fueran la licencia, aunque con el aviso «⚠️ Sin verificar».
- **Respuestas que mezclan dato y «No consta»:** en E3-07 y E3-19 da el dato correcto pero añade «No consta» para una parte de la pregunta.
- **El informe de estado desde el chat no sigue la plantilla:** pedido al agente (E3-08) sale sin los seis apartados de ATL-PMO-009. El informe completo y validado se genera con el pipeline documental (`python -m documental.pipeline`).
- **Juez poco fiable:** el juez con `granite4:micro` coincide con la revisión del equipo en 18 de 33 casos y siempre puntúa de más. Por eso un caso solo cuenta como acierto si pasa además las comprobaciones deterministas.
- **El paso de historias del pipeline documental no funciona con granite:** entra en bucle de repetición. La historia propuesta del acta del 03/11 se generó con `qwen3:8b` del servidor.
- **Fuentes estáticas:** el índice cubre las actas hasta el 24/11/2026; las nuevas actas se añaden con la ingesta incremental.

## Riesgos residuales

- **Cifras plausibles pero equivocadas** que la verificación no detecta cuando la cifra existe en otra fuente (caso E3-25). Mitigación: aviso «Sin verificar», citas visibles y revisión humana del informe antes de enviarlo.
- **Inyección de instrucciones en actas o notas nuevas** con patrones no cubiertos. Mitigación: guardarraíl de entrada, acciones solo como propuesta con aprobación nominal y red teaming antes de cada cambio de modelo o prompt.
- **Exceso de confianza de los usuarios** en un borrador que parece completo. Mitigación: el informe sale marcado como borrador, y en el piloto se revisan el 100 % de las respuestas y después una muestra de 20 a la semana.
- **Dependencia del servidor compartido** en el piloto: si cae, el asistente vuelve al modelo local, más lento. Mitigación: respaldo con el Ollama del servidor y avisar a los usuarios del modo degradado.
- **Uso indebido para valorar a personas.** Mitigación: rechazo en código (E3-31, RT11), uso prohibido en la política y registrado en la matriz de riesgos (R05).

## Contacto y versión de la ficha

Equipo 3 · PMO Copilot · responsable de la ficha: Manuel · versión 1.0 · 21/12/2026
