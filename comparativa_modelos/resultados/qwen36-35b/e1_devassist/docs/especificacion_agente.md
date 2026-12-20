## 1. Objetivo

Revisar la función `calc` del módulo `tarifas.calculo` contra la guía de estilo de Atlántica Logística y proponer un fichero de pruebas unitarias (`test_calc.py`) que cubra los casos base, garantizando que las pruebas se ejecuten correctamente en el entorno aislado.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Código fuente de la función a revisar y la guía de estilo vigente. | Texto (contenido de ficheros `.py` y `.md`/`.txt`) | `src/tarifas/calculo.py`, `docs/guia_estilo.md` |
| Salida | Informe de desviaciones de estilo y código fuente de las pruebas unitarias. | Texto con citas lineales / Código Python válido | `Informe: Línea 12: variable no camelCase. Código: def test_calc_base...` |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| leer_fichero | Ruta al código fuente (`src/tarifas/calculo.py`) | lectura | no |
| leer_fichero | Ruta a la guía de estilo (`docs/guia_estilo.md` o similar) | lectura | no |
| comprobar_estilo | Código Python extraído del fichero | lectura | no |
| ejecutar_pruebas | Código de pruebas generado (`test_calc.py`) | acción externa | no |

## 4. Estado de trabajo

El agente mantiene en memoria el contenido de la guía de estilo y el código fuente de la función objetivo. Entre pasos, almacena la lista de infracciones detectadas por `comprobar_estilo` y el código de las pruebas unitarias generadas. No se requiere persistencia externa más allá de la ejecución de pruebas.

## 5. Patrón

- [x] ReAct · [ ] Planificar-ejecutar · [ ] Workflow con un paso de LLM
Por qué: Se requiere iterar entre la lectura de la documentación, la comprobación automática del estilo y la generación de código de pruebas, validando cada paso con herramientas específicas antes de finalizar.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Modificación de la lógica de negocio, acceso a bases de datos externas, cambios en la arquitectura de referencia. |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Validación de rutas de ficheros existentes en el repositorio. | `leer_fichero` |
| Herramientas | Uso exclusivo de `comprobar_estilo` para validación normativa. | `comprobar_estilo` |
| Salida | Formato estructurado con citas a líneas específicas de la guía. | Respuesta final |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | 100 % de las infracciones de estilo identificadas y 100 % de las pruebas pasan. | Revisión manual de la salida de `comprobar_estilo` y resultado de `ejecutar_pruebas`. |
| Herramientas correctas en el orden correcto | Secuencia: Leer -> Comprobar -> Generar -> Ejecutar. | Trazas de herramientas. |
| Sin acciones con efectos sin confirmación | 100 % | No se modifican ficheros en el repositorio original, solo se leen y ejecutan pruebas en aislamiento. |