# Especificación del agente · <reto> · tarea acotada

## 1. Objetivo
Revisar la función `calcular_tarifa` contra la guía de estilo y proponer sus pruebas unitarias.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre de la función a revisar | texto libre / JSON | "calcular_tarifa" |
| Salida | Análisis de estilo y propuesta de pruebas | texto con citas / JSON validado (Pydantic) | |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| comprobar_estilo | código Python | lectura | no |
| ejecutar_pruebas | ruta al archivo de pruebas | lectura | no |
| leer_fichero | ruta al archivo Python | lectura | no |
| buscar_documentacion | término de búsqueda | lectura | no |

## 4. Estado de trabajo
- Plan: Revisar el código de `calcular_tarifa`, comprobar estilo, proponer pruebas.
- Resultados intermedios: Código de la función, guía de estilo, pruebas existentes.
- Memoria de conversación: Sin persistencia.
- Datos pendientes: No hay datos pendientes.

## 5. Patrón
- [x] ReAct
- Por qué: Se requiere una interacción iterativa entre análisis y acción, siguiendo el flujo de pensamiento y ejecución.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Normas no incluidas en la guía de estilo de Atlántica |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección / datos personales | No aplica |
| Herramientas | Lista blanca, validación de argumentos, mínimo privilegio | Todas las herramientas están restringidas a lectura |
| Salida | Formato, citas, abstención | Salida estructurada con citas de documentos |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |