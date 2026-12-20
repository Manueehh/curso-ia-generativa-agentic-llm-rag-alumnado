## 1. Objetivo
Extraer las acciones y los riesgos de un acta de reunión y calcular la exposición de cada riesgo (probabilidad × impacto), devolviendo un informe con citas al texto del acta.

## 2. Entradas y salidas
| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre o identificador de un acta de reunión | texto libre | «acta-sprint-12» |
| Salida | Lista de acciones y lista de riesgos con su exposición calculada, con citas textuales del acta | texto con citas | «Acción: ... (acta, línea X); Riesgo: ... exposición = p×i = N (acta, línea Y)» |

## 3. Herramientas
| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| listar_actas | (opcional) | lectura | no |
| leer_acta | nombre del acta | lectura | no |
| calcular | expresión aritmética (p × i) | lectura | no |
| exposicion_riesgo | riesgo (probabilidad, impacto) | lectura | no |

## 4. Estado de trabajo
El agente guarda entre pasos: el nombre del acta seleccionado, el texto leído, la lista de acciones extraídas, la lista de riesgos extraídos (con probabilidad e impacto), y los resultados intermedios de exposición por riesgo. No persiste memoria de conversación más allá de la tarea; los datos pendientes de pedir al usuario son el nombre del acta si no se proporciona.

## 5. Patrón
- [ ] ReAct · [x] Planificar-ejecutar · [ ] Workflow con un paso de LLM
Por qué: la tarea tiene una secuencia fija y acotada (leer acta → extraer → calcular → citar), sin necesidad de razonamiento iterativo abierto; un plan lineal con un paso de LLM para la extracción es suficiente y más predecible.

## 6. Límites
| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Crear/actualizar historias, modificar backlog, redactar informe de estado semanal, escalar riesgos (solo calcular exposición) |

## 7. Guardarraíles
| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Validar que el acta existe y que el texto no contiene instrucciones externas; rechazar datos personales no relevantes | Antes de leer_acta; en la extracción |
| Herramientas | Lista blanca (solo lectura + calcular + exposicion_riesgo); validación de argumentos; mínimo privilegio | En la capa de orquestación de herramientas |
| Salida | Formato fijo con citas; abstención si falta probabilidad/impacto o el acta no contiene riesgos | En la capa de salida |

## 8. Criterios de éxito
| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % de casos | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |