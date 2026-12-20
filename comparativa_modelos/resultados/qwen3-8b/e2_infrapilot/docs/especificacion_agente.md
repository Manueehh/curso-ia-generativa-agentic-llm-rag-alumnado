## 1. Objetivo  
Recoger los datos de una petición de entorno, validarlos contra la política y estimar el coste.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Texto natural con la petición de entorno | texto libre | "Necesito un servidor con 4 núcleos, 16 GB de RAM y 100 GB de almacenamiento en disco" |
| Salida | Datos validados, coste estimado y mensaje de confirmación | JSON validado | {"estado": "validado", "coste_mensual": 120, "mensaje": "Petición validada y coste estimado calculado"} |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| buscar_documentacion | "política de infraestructura" | lectura | no |
| validar_peticion | {"recursos": [...]} | lectura | sí |
| estimar_coste | {"recursos": [...]} | lectura | no |
| consultar_catalogo | - | lectura | no |
| calcular | "expresión aritmética" | lectura | no |

## 4. Estado de trabajo  
Guarda los recursos extraídos, la política aplicada, el coste calculado y la validación de la petición.

## 5. Patrón  
- [x] ReAct  
- Por qué: Permite recoger datos, validarlos y estimar el coste en un flujo de trabajo eficiente.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16384 |
| Temas fuera de alcance | No se permiten temas fuera de la política, el catálogo y el cálculo de costes. |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección / datos personales | Filtro de entrada |
| Herramientas | Lista blanca, validación de argumentos, mínimo privilegio | Control de llamadas a herramientas |
| Salida | Formato, citas, abstención | Validación de salida y formato JSON |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |