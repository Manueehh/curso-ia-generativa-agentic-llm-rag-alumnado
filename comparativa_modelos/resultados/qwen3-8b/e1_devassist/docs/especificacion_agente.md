## 1. Objetivo  
Revisar la función `calc` contra la guía de estilo y proponer pruebas unitarias para garantizar su correcto funcionamiento.

## 2. Entradas y salidas  
| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre del fichero que contiene la función `calc` | texto libre | `tarifas/calculo.py` |
| Salida | Resultado de la revisión de estilo y propuestas de pruebas | texto con citas / JSON validado (Pydantic) | {"revisado": "OK", "errores_estilo": [], "pruebas_propuestas": [...]} |

## 3. Herramientas  
| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| leer_fichero | nombre del fichero | lectura | no |
| comprobar_estilo | código fuente | lectura | no |
| ejecutar_pruebas | nombre del fichero de pruebas | acción externa | sí |

## 4. Estado de trabajo  
El agente guarda el código fuente de la función `calc`, los resultados de la revisión de estilo y las pruebas propuestas entre pasos.

## 5. Patrón  
- [x] ReAct  
- Por qué: Para revisar el código contra la guía de estilo y proponer pruebas unitarias de forma estructurada.

## 6. Límites  
| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16384 |
| Temas fuera de alcance | No se permiten cálculos ni análisis fuera del alcance de la guía de estilo y la arquitectura de referencia. |

## 7. Guardarraíles  
| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección / datos personales | No se procesan datos personales ni inyección de código. |
| Herramientas | Lista blanca, validación de argumentos, mínimo privilegio | Solo se usan herramientas autorizadas y se validan los argumentos. |
| Salida | Formato, citas, abstención | Se respeta el formato de salida y se abstiene si no se cumple el criterio de éxito. |

## 8. Criterios de éxito  
| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |