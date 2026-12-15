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
| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| buscar_documentacion | consulta (3-300 car.) | lectura | no |
| listar_actas | — | lectura | no |
| leer_acta | nombre (regex `AAAA-MM-DD_seguimiento_faro2.md`) | lectura | no |
| exposicion_riesgo | probabilidad, impacto (1-5) | lectura (cálculo) | no |
| actualizar_estado | identificador FARO-n, estado (Literal) | escritura | **sí**: modifica el backlog (ATL-IA-003 §3.5) |

## 4. Estado de trabajo
Historial de mensajes de una sola tarea (no hay memoria entre peticiones), resultados de cada herramienta
en `Resultado.pasos` (que usa la verificación de salida), contador de repeticiones y política con
llamadas y tiempo consumidos. Si falta la fecha del acta, el dato pendiente se le pide a la persona.

## 5. Patrón
- [x] ReAct · [ ] Planificar-ejecutar · [ ] Workflow con un paso de LLM
- Por qué: el número de riesgos y, por tanto, de llamadas a `exposicion_riesgo` no se sabe hasta leer
  el acta. Un plan previo tendría pasos con probabilidad e impacto aún desconocidos (el fallo de 8.2).
  Con ReAct, cada llamada se decide después de observar el acta.

## 6. Límites
| Límite | Valor |
| --- | --- |
| Pasos máximos | 8 (`max_pasos`) |
| Repeticiones de la misma llamada | 2 (`max_repeticiones`) |
| Llamadas a herramientas | 8 (`PoliticaHerramientas.max_llamadas`) |
| Tiempo máximo por tarea | 120 s (`PoliticaHerramientas.max_segundos`) |
| Tokens de contexto (`num_ctx`) | <el que tengáis en .env> |
| Temas fuera de alcance | presupuestos, horas por persona, envío de informes, cambios en el backlog sin confirmación |

## 7. Guardarraíles
| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Inyección (bloquea) y datos personales (oculta antes del modelo) | `guardarrailes.revisar_entrada`, `ocultar_datos_personales`, `asistente.responder` |
| Entrada indirecta | Datos personales ocultos y aviso de inyección en el texto del acta | `asistente.leer_acta` |
| Herramientas | Lista blanca, límites, validación Pydantic, confirmación para `actualizar_estado` | `PoliticaHerramientas`, `Args*`, `Registro(con_efectos=True)` |
| Salida | Cada responsable aparece en el acta; cada exposición sale de `exposicion_riesgo` | `guardarrailes.verificar_salida_acta` |

## 8. Criterios de éxito
| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de los casos de tarea | Revisión de `evals/resultados_s08.json` y trazas |
| Herramientas correctas en orden (leer_acta → exposicion_riesgo) | 100 % de los casos de extracción | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | `test_accion_con_efectos_sin_confirmacion_no_se_ejecuta` + E3-09 |