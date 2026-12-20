## 1. Objetivo

Extraer acciones y riesgos de un acta de reunión específica y calcular la exposición de cada riesgo detectado.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre del acta de reunión | texto libre | "Acta_Logistica_Sincro_0510" |
| Salida | Lista de acciones y riesgos con su exposición calculada | JSON validado (Pydantic) | {"acciones": [{"tarea": "...", "responsable": "..."}], "riesgos": [{"descripcion": "...", "exposicion": 12, "escalar": true}]} |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| listar_actas | (opcional) filtros | lectura | no |
| leer_acta | nombre_acta | lectura | no |
| exposicion_riesgo | probabilidad, impacto | lectura | no |
| calcular | expresión | lectura | no |

## 4. Estado de trabajo

Plan de ejecución, nombre del acta validado, texto extraído del acta, lista de riesgos identificados, resultados de cálculos de exposición y lista final de acciones.

## 5. Patrón

- [x] ReAct · [ ] Planificar-ejecutar · [ ] Workflow con un paso de LLM
- Por qué: El agente debe razonar sobre el texto del acta para identificar qué elementos son acciones y cuáles riesgos, y decidir cuándo llamar a la herramienta de cálculo para cada riesgo detectado.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Modificar el backlog, actualizar estados de historias, crear nuevas historias o cualquier acción con efectos. |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección / datos personales | Pre-procesamiento de prompt |
| Herramientas | Lista blanca, validación de argumentos, mínimo privilegio | Definición de funciones |
| Salida | Formato, citas, abstención | Post-procesamiento de respuesta |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |