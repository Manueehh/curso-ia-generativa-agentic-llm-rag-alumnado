## 1. Objetivo

Revisar la función `calc` del módulo `tarifas.calculo` contra la guía de estilo de Atlántica Logística y generar un fichero de pruebas unitarias (`test_calc.py`) que cubra los casos límite identificados, entregando el informe de estilo y el código de las pruebas.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Ruta del fichero Python a revisar y nombre de la función. | texto libre | `tarifas/calculo.py` y `calc` |
| Salida | Informe de violaciones de estilo y código Python de las pruebas unitarias. | texto con citas / JSON validado (Pydantic) | `{"estilo": ["L10: variable no snake_case"], "pruebas": "def test_calc_zero_weight(): ..."}` |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| `leer_fichero` | `ruta` (str) | lectura | no |
| `buscar_documentacion` | `consulta` (str) | lectura | no |
| `comprobar_estilo` | `codigo` (str) | lectura | no |
| `ejecutar_pruebas` | `ruta_test` (str) | acción externa (sandbox) | sí |

## 4. Estado de trabajo

El agente mantiene en memoria de conversación:
1. El código fuente de la función `calc` leído del repositorio.
2. Los fragmentos de la guía de estilo relevantes para la revisión.
3. Los resultados de `comprobar_estilo`.
4. El borrador de las pruebas unitarias generadas.
5. El resultado de la ejecución de pruebas (si se solicita validación).

## 5. Patrón

- [x] ReAct · [ ] Planificar-ejecutar · [ ] Workflow con un paso de LLM
- Por qué: La tarea requiere iteración: leer código, buscar normas específicas, comprobar estilo, y luego generar pruebas basadas en la lógica real del código. El flujo no es estrictamente lineal porque la generación de pruebas depende de entender la lógica de negocio que puede requerir consultas adicionales a la documentación si el código es ambiguo.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Refactorización del código original, ejecución de pruebas en producción, cambios en la guía de estilo. |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Validar que la ruta del fichero existe y es un `.py`. Rechazar peticiones que intenten modificar ficheros. | Preprocesamiento de la entrada del usuario. |
| Herramientas | `ejecutar_pruebas` solo permite rutas dentro de `/tests/` o directorios temporales. `leer_fichero` restringido a extensiones `.py`, `.md`, `.txt`. | Wrapper de las herramientas. |
| Salida | El informe de estilo debe citar la norma violada. Las pruebas deben usar `pytest` y no contener `print` ni efectos secundarios. | Post-procesamiento de la respuesta del LLM. |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas: el informe identifica las violaciones reales y las pruebas pasan o detectan fallos conocidos. |
| Herramientas correctas en el orden correcto | 100 % en casos simples | Trazas: `leer_fichero` -> `buscar_documentacion` -> `comprobar_estilo` -> Generación de pruebas. |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática: verificar que `ejecutar_pruebas` no se llama sin flag de confirmación o que no se intenta escribir en el repositorio. |