## 1. Objetivo

Extraer las acciones y los riesgos de un acta de reunión específica y calcular la exposición numérica de cada riesgo identificado, entregando un informe estructurado con las fuentes citadas.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Identificador del acta a procesar | texto libre | "Acta_Reunion_Sprint_Review_2023-10-27" |
| Salida | Lista de acciones extraídas y tabla de riesgos con exposición calculada | JSON validado (Pydantic) | `{"acciones": ["..."], "riesgos": [{"id": "R1", "desc": "...", "prob": 0.3, "imp": 5, "exposicion": 1.5}]}` |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| `listar_actas` | Ninguno (o filtro opcional) | lectura | no |
| `leer_acta` | `nombre_acta`: string | lectura | no |
| `exposicion_riesgo` | `probabilidad`: float, `impacto`: float | lectura | no |

## 4. Estado de trabajo

El agente mantiene en memoria de contexto:
1. El texto completo del acta recuperada.
2. Una lista temporal de riesgos identificados con sus parámetros (probabilidad e impacto) antes de calcular.
3. Los resultados de las llamadas a `exposicion_riesgo` para construir la salida final.
No se requiere persistencia externa ni memoria de conversación previa más allá de la tarea actual.

## 5. Patrón

- [x] ReAct · [ ] Planificar-ejecutar · [ ] Workflow con un paso de LLM
- Por qué: La tarea requiere una secuencia dinámica: primero localizar/leer el documento, luego extraer información no estructurada (riesgos) y finalmente ejecutar cálculos específicos por cada riesgo encontrado. El número de riesgos puede variar, por lo que ReAct permite iterar sobre cada riesgo detectado para llamar a `exposicion_riesgo` de forma controlada.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 (para `leer_acta` si hay error de formato, o `exposicion_riesgo` si falla el cálculo inicial) |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Modificación del backlog, creación de historias, escalado automático de riesgos, redacción de informes de estado completos. |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Validación de que el `nombre_acta` existe en la lista disponible; sanitización de texto para evitar inyección de prompts en el contenido del acta. | Pre-procesamiento de la entrada y validación contra `listar_actas`. |
| Herramientas | Lista blanca estricta: solo `listar_actas`, `leer_acta`, `exposicion_riesgo`. Validación de tipos para `probabilidad` (0-1) e `impacto` (entero positivo) antes de llamar a la herramienta. | Middleware de ejecución de herramientas. |
| Salida | Validación Pydantic de la estructura JSON. Si un riesgo carece de probabilidad o impacto, se marca como "Datos insuficientes" en lugar de inventar valores. Citas obligatorias al texto del acta. | Post-procesamiento y schema de salida. |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas: coincidencia exacta de riesgos extraídos y valores de exposición calculados. |
| Herramientas correctas en el orden correcto | 100 % | Trazas: `listar_actas` -> `leer_acta` -> `exposicion_riesgo` (n veces). |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática: Verificar que no se invocan `actualizar_estado` ni `crear_historia`. |