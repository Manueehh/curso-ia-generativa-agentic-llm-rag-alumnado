# Plantilla de tarea acotada

## 1. Objetivo
Recoger los datos de una petición de entorno, validarlos contra la política y estimar el coste.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Petición de entorno en lenguaje natural | texto libre | "Necesito un entorno de pruebas con 2 VMs de 4 GB de RAM cada una, 100 GB de disco SSD, y acceso a base de datos MySQL." |
| Salida | Datos recogidos, validación y estimación de coste | texto con citas / JSON validado (Pydantic) | {"datos": {"entorno": "pruebas", "recursos": [{"tipo": "VM", "ram": "4 GB", "disco": "100 GB SSD"}]}, "validacion": "OK", "coste": "120 €/mes"} |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| buscar_documentacion | "política de infraestructura" | lectura | no |
| consultar_catalogo | - | lectura | no |
| validar_peticion | petición | lectura | no |
| estimar_coste | lista de recursos | lectura | no |

## 4. Estado de trabajo
- Plan de acciones
- Resultados intermedios de validación
- Memoria de conversación
- Datos pendientes de recoger

## 5. Patrón
- [x] ReAct
- Por qué: Permite una interacción dinámica entre razonamiento y ejecución de herramientas, ideal para tareas con múltiples pasos y validaciones.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Gestión de aprobaciones, implementación de infraestructura |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección / datos personales | Validación de entrada |
| Herramientas | Lista blanca, validación de argumentos, mínimo privilegio | Implementación de herramientas |
| Salida | Formato, citas, abstención | Salida estructurada |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |