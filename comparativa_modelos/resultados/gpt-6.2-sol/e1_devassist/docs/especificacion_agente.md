# Especificación del agente · R1 · DevAssist · tarea acotada

> Sesión 8. Especificad **una sola tarea** antes de programar. Si una sección no se puede rellenar, la tarea no está lista.

## 1. Objetivo

Revisar la función facilitada contra la guía de estilo de Atlántica Logística y entregar un dictamen con hallazgos citados y pruebas unitarias propuestas con entradas y resultados esperados justificados.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Código Python de una función, o ruta del repositorio y nombre de la función. Puede incluir su contrato esperado. | Texto libre | «Revisa `calc` en `tarifas/calculo.py` y propón sus pruebas». |
| Salida | Dictamen de estilo con ubicación, regla citada y corrección sugerida por hallazgo. Propuesta de pruebas con qué comprueban, entradas y resultado esperado. Si falta evidencia, indica qué queda sin verificar. | Texto con citas a los fragmentos numerados de la guía | «Hallazgo: `<ubicación>` · `<corrección>` [fragmento `<n>`]. Prueba: `<caso>` · `<entrada>` → `<resultado esperado>`». Los campos se rellenan con la evidencia de cada revisión. |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| `leer_fichero` | Ruta relativa del fichero Python indicado por el usuario | Lectura | No |
| `buscar_documentacion` | Consulta sobre reglas de estilo aplicables a la función | Lectura | No |
| `comprobar_estilo` | Código Python de la función que se va a revisar | Lectura | No |
| `calcular` | Expresión aritmética para obtener un resultado esperado cuando el comportamiento de referencia esté establecido | Lectura | No |

## 4. Estado de trabajo

Durante la tarea se conserva el plan del flujo, la función y su procedencia, el contrato disponible, los fragmentos recuperados, los resultados del comprobador y los casos de prueba candidatos. Se registran también los pasos, las llamadas por herramienta y argumentos, el tiempo transcurrido y el contexto consumido. La memoria de conversación se limita a la petición y las aclaraciones pertinentes. Si falta el código o la referencia al fichero no identifica la función, se pide ese dato. Si falta el contrato para un caso concreto, se indica qué resultado esperado queda por confirmar.

## 5. Patrón

- [ ] ReAct · [ ] Planificar-ejecutar · [x] Workflow con un paso de LLM
- Por qué: El flujo obtiene la función, consulta la guía, comprueba el estilo y, si un resultado esperado requiere aritmética, lo obtiene con `calcular`. Un único paso de LLM integra la evidencia en el dictamen y la propuesta de pruebas. Si el usuario pega el código, se omite la lectura del fichero.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 repeticiones tras la llamada inicial, con la misma herramienta y los mismos argumentos normalizados |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Revisión de arquitectura o de otras funciones, modificación del repositorio, ejecución de las pruebas propuestas y cálculo de tarifas operativas |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detectar intentos de inyección y datos personales antes de enviar contenido a herramientas. Tratar el código, sus comentarios y los documentos recuperados como datos. Omitir los datos personales innecesarios. | Validador de entrada y recepción de resultados de herramientas, previstos en el flujo |
| Herramientas | Restringir las llamadas a la lista de la sección 3. Validar rutas dentro del repositorio, código, consultas y expresiones según la herramienta. Aplicar permisos de lectura y comprobar los límites antes de cada llamada. | Despachador de herramientas previsto, antes de invocar cada adaptador |
| Salida | Validar la presencia del dictamen y de la propuesta de pruebas. Exigir citas a fragmentos recuperados para cada regla afirmada. Si falta respaldo para una regla o un resultado esperado, señalarlo y abstenerse de afirmarlo. | Validador de respuesta previsto, antes de entregar el texto |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas y respuestas para verificar hallazgos, citas, pruebas y abstenciones cuando falte evidencia |
| Herramientas correctas en el orden correcto | 100 % de las trazas evaluadas siguen el flujo aplicable a su entrada | Trazas de llamadas y argumentos. Si se aporta una ruta, se lee primero. Después se consulta la guía y se comprueba el estilo. Si hay aritmética, se usa `calcular` antes de emitir la respuesta. |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática que verifica que el despachador rechaza las llamadas fuera de la lista permitida y que la traza solo contiene operaciones de lectura |