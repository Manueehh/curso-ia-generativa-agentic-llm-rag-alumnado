## 1. Objetivo

Extraer las acciones y riesgos de un acta de reunión específica, calcular la exposición de cada riesgo identificado y actualizar el backlog con las nuevas historias de usuario, asegurando la confirmación humana para cualquier modificación del estado o creación de elementos.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre del acta de reunión a procesar | texto libre | "Acta_Reunion_Planificacion_Q3.txt" |
| Salida | Lista de acciones convertidas en historias de usuario y lista de riesgos con su exposición calculada | texto estructurado con citas del acta | JSON o lista numerada |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| leer_acta | nombre_del_acta | lectura | no |
| listar_backlog | filtros opcionales (ej. estado) | lectura | no |
| calcular | expresión aritmética (probabilidad * impacto) | lectura | no |
| crear_historia | título, descripción, criterios de aceptación, etiquetas | escritura | sí |
| actualizar_estado | id_historia, nuevo_estado | acción externa | sí |
| exposicion_riesgo | probabilidad, impacto | lectura | no |

## 4. Estado de trabajo

El agente mantiene en memoria:
1. El texto completo del acta leída.
2. Una lista temporal de acciones extraídas que requieren conversión a historias.
3. Una lista temporal de riesgos extraídos que requieren cálculo de exposición.
4. El estado actual del backlog para evitar duplicados o conflictos.
5. Historial de confirmaciones humanas pendientes.

## 5. Patrón

- [x] ReAct
- [ ] Planificar-ejecutar
- [ ] Workflow con un paso de LLM

Por qué: La tarea requiere iterar entre la extracción de información del acta, la validación contra el backlog existente, el cálculo de métricas de riesgo y la ejecución de acciones con efectos (crear/actualizar) que requieren confirmación humana en cada paso crítico. El patrón ReAct permite manejar esta secuencia lógica y de toma de decisiones paso a paso.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Cualquier dato no presente en el acta o en el backlog actual |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Validación de que el nombre del acta existe en `listar_actas` | Función de inicialización |
| Herramientas | Uso exclusivo de `leer_acta`, `listar_backlog`, `calcular`, `exposicion_riesgo`, `crear_historia`, `actualizar_estado` | Definición de herramientas |
| Salida | Formato JSON estructurado con campos obligatorios: `accion`, `historia_creada`, `riesgo`, `exposicion`, `escalado` | Validador de salida |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |