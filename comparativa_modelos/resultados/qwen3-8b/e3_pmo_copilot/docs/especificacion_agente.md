# Tarea acotada: Extrae las acciones y los riesgos de un acta y calcula la exposición de cada riesgo

## 1. Objetivo  
Extraer las acciones y los riesgos de un acta y calcular la exposición de cada riesgo, con citas de la acta.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre de la acta | texto libre | "Acta de Reunión de Inicio del Proyecto X" |
| Salida | Listado de acciones y riesgos con exposición calculada | texto con citas / JSON validado | {"acciones": [{"id": "ACT-001", "descripcion": "Implementar sistema de seguimiento de entregables", "cita": "Punto 3.1 de la acta"}, ...], "riesgos": [{"id": "RIS-001", "descripcion": "Falta de recursos técnicos", "cita": "Punto 4.2 de la acta", "exposición": {"probabilidad": 5, "impacto": 8, "escala": true}}, ...]} |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| leer_acta | nombre_acta | lectura | no |
| exposicion_riesgo | probabilidad, impacto | lectura | no |
| calcular | expresión | lectura | no |

## 4. Estado de trabajo  
El agente guarda el texto de la acta leído, las acciones extraídas, los riesgos identificados y sus parámetros (probabilidad e impacto) para calcular la exposición.

## 5. Patrón  
- [x] ReAct  
- Por qué: Permite leer la acta, identificar acciones y riesgos, calcular la exposición de cada riesgo y generar la salida con citas.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16384 |
| Temas fuera de alcance | No se permiten suposiciones ni datos no proporcionados |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección / datos personales | No se permiten datos no proporcionados |
| Herramientas | Lista blanca, validación de argumentos, mínimo privilegio | Solo se usan las herramientas permitidas |
| Salida | Formato, citas, abstención | La salida debe seguir el formato JSON validado y citar la acta |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |