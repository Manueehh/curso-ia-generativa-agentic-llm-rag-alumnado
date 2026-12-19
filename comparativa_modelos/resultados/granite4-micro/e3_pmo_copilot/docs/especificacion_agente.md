**Objetivo:** Extraer las acciones y los riesgos de una acta de reunión y calcular la exposición de cada riesgo.

**Entradas y salidas:**

- **Entrada:** Texto de la acta de reunión.
- **Salida:** Citas con las acciones extraídas y la exposición de cada riesgo calculada.

**Herramientas:**

- `leer_acta`: Lee el texto de la acta de reunión.
- `exposicion_riesgo`: Calcula la exposición de cada riesgo.
- `calcular`: Calcula la exposición multiplicando la probabilidad por el impacto.

**Estado de trabajo:**

- Actas disponibles: `leer_acta`
- Riesgos detectados: `exposicion_riesgo`
- Cálculo de exposiciones: `calcular`

**Patrón:**

- ReAct
- Planificar-ejecutar
- Workflow con un paso de LLM

**Límites:**

- Pasos máximos: 10
- Repeticiones de la misma llamada: 2
- Tiempo máximo por tarea: 600 s
- Tokens de contexto (`num_ctx`): 16.384
- Temas fuera de alcance: No aplicable

**Guardarraíles:**

- **Entrada:** Se valida el texto de la acta de reunión para evitar inyecciones y datos personales.
- **Herramientas:** Se lista las herramientas y se validan los argumentos antes de su uso.
- **Salida:** Se formatea la salida con citas y se excluye cualquier información personal.

**Criterios de éxito:**

- **Tarea completada correctamente:** Se revisa manualmente al menos 5 casos del conjunto dorado.
- **Herramientas correctas en el orden correcto:** Se verifica la ejecución de las herramientas en el orden correcto.
- **Sin acciones con efectos sin confirmación:** Se prueba automáticamente la confirmación de todas las acciones.