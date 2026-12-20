## 1. Objetivo
Recoger los datos de una petición de entorno en lenguaje natural, validarla contra la política de infraestructura y estimar su coste mensual, devolviendo una propuesta estructurada y citada, sin aplicar cambios ni registrar solicitudes.

## 2. Entradas y salidas
| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Texto libre del usuario con la petición de entorno (p. ej. «entorno de staging para el equipo de pagos, 2 nodos, base de datos PostgreSQL») | texto libre | «Necesito un entorno de staging con 2 nodos y una base de datos PostgreSQL para el equipo de pagos» |
| Salida | Propuesta validada con datos recopilados, resultado de validación y coste estimado | texto con citas / JSON validado (Pydantic) | `{"entorno": "staging", "recursos": [...], "validacion": "...", "coste_mensual": ...}` |

## 3. Herramientas
| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| buscar_documentacion | consulta de política/guía | lectura | no |
| consultar_catalogo | (sin argumentos o con filtro) | lectura | no |
| calcular | expresión aritmética | lectura | no |
| estimar_coste | lista de recursos | lectura | no |
| validar_peticion | petición estructurada | lectura | no |

## 4. Estado de trabajo
El agente guarda entre pasos: (a) los datos ya recopilados y los pendientes de pedir al usuario (entorno, recursos, tamaño, equipo, finalidad); (b) los resultados intermedios de validación y estimación; (c) la memoria de conversación en ventana o resumen, sin persistir datos personales más allá de la tarea; (d) la lista de recursos propuesta y su coste. No ejecuta acciones con efectos.

## 5. Patrón
- [x] Planificar-ejecutar · [ ] ReAct · [ ] Workflow con un paso de LLM
Por qué: la tarea tiene una secuencia fija y acotada (recoger → validar → estimar), con puntos de decisión claros y sin necesidad de bucle abierto; el plan se fija antes de ejecutar y cada paso tiene salida verificable.

## 6. Límites
| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Aplicar cambios, registrar solicitudes de cambio, generar Terraform, modificar infraestructura, datos personales no necesarios para la tarea |

## 7. Guardarraíles
| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección / datos personales | Validación de la entrada antes de procesar; rechazo o abstención si contiene instrucciones ajenas a la tarea o datos personales innecesarios |
| Herramientas | Lista blanca, validación de argumentos, mínimo privilegio | Solo se invocan las herramientas de lectura permitidas; argumentos validados contra el esquema esperado; sin herramientas de escritura ni acciones externas |
| Salida | Formato, citas, abstención | Salida estructurada con citas a la documentación y al catálogo; abstención explícita si la petición no se puede validar o falta información |

## 8. Criterios de éxito
| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % de casos | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |