# Plantilla de tarea

## 1. Objetivo
Extraer las acciones y riesgos de una acta específica y calcular la exposición de cada riesgo identificado.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre de la acta a procesar | texto libre | "Acta de Reunión 001 - Proyecto Implementación Sistema de Gestión" |
| Salida | Acciones extraídas, riesgos identificados y su exposición calculada | JSON validado (Pydantic) | {"acciones": [...], "riesgos": [{"nombre": "...", "exposicion": 15}]}

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| leer_acta | nombre_acta | lectura | no |
| buscar_documentacion | consulta | lectura | no |
| calcular | expresion | lectura | no |

## 4. Estado de trabajo
- Nombre de la acta procesada
- Lista de acciones extraídas
- Lista de riesgos identificados
- Cálculo de exposición de cada riesgo

## 5. Patrón
- [x] Planificar-ejecutar
- Por qué: Se requiere un flujo lógico de extracción de información seguido de cálculo de riesgos, lo cual se adapta mejor a un enfoque planificado.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16384 |
| Temas fuera de alcance | Cualquier contenido no relacionado con acciones o riesgos en actas de reunión |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Validación del nombre de la acta contra lista de actas disponibles | Función de entrada |
| Herramientas | Lista blanca de herramientas permitidas, validación de argumentos | Módulo de herramientas |
| Salida | Formato JSON, inclusión de citas de la acta, verificación de cálculo | Función de salida |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |