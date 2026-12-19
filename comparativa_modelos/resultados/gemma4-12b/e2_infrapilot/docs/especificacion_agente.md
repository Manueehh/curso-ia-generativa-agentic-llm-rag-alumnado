## 1. Objetivo

Recoger los datos de una petición de entorno, validarlos contra la política de infraestructura y estimar el coste mensual de los recursos propuestos.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Petición de entorno en lenguaje natural | texto libre | "Necesito un entorno de pruebas con una base de datos SQL y dos servidores web." |
| Salida | Resumen de datos recogidos, validación de política y coste estimado | JSON validado (Pydantic) | `{"datos_recogidos": {...}, "validacion": "Aprobado/Rechazado", "coste_estimado": 150.00}` |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| buscar_documentacion | consulta (string) | lectura | no |
| consultar_catalogo | ninguno | lectura | no |
| validar_peticion | peticion (JSON) | lectura | no |
| estimar_coste | lista_recursos (list) | lectura | no |

## 4. Estado de trabajo

Plan de pasos, lista de datos faltantes por solicitar al usuario, fragmentos de política extraídos, lista de recursos del catálogo seleccionados y coste acumulado.

## 5. Patrón

- [ ] ReAct · [x] Planificar-ejecutar · [ ] Workflow con un paso de LLM
- Por qué: El agente debe decidir dinámicamente qué datos faltan, consultar el catálogo y validar paso a paso antes de proceder a la estimación.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Modificación de infraestructura, generación de Terraform, registro de cambios, acciones con efectos. |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección / datos personales | Pre-procesamiento de prompt |
| Herramientas | Lista blanca, validación de argumentos, mínimo privilegio | Definición de funciones (Tool definitions) |
| Salida | Formato, citas, abstención | Post-procesamiento / Pydantic |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |