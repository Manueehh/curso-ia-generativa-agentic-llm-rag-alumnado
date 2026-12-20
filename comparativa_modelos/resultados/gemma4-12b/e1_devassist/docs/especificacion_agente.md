# Especificación del agente · <reto> · tarea acotada

## 1. Objetivo

Revisar una función de Python contra la guía de estilo de Atlántica Logística y proponer sus pruebas unitarias correspondientes.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Código fuente de la función a revisar | texto libre | `def calcular_envio(peso, dist): ...` |
| Salida | Informe de cumplimiento de estilo y bloque de código con pruebas unitarias | texto con citas | "Falta docstring (Guía 2.1). Pruebas: `test_peso_negativo()`..." |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| buscar_documentacion | `query` | lectura | no |
| leer_fichero | `path` | lectura | no |
| comprobar_estilo | `code` | lectura | no |
| ejecutar_pruebas | `file_path` | acción externa | sí |

## 4. Estado de trabajo

El agente guarda el plan de revisión, los fragmentos de la guía de estilo recuperados, la lista de errores detectados por `comprobar_estilo` y el borrador de las pruebas unitarias antes de la ejecución final.

## 5. Patrón

- [x] ReAct · [ ] Planificar-ejecutar · [ ] Workflow con un paso de LLM
- Por qué: El agente debe razonar sobre los errores detectados, buscar la norma específica en la documentación y decidir qué pruebas cubrir los casos de borde.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Modificación de archivos, cálculo de tarifas sin código proporcionado, temas no relacionados con Atlántica Logística. |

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