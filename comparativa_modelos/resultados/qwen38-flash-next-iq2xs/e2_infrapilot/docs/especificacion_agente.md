## 1. Objetivo

Recopilar los datos faltantes de una petición de entorno, validarlos contra la política interna y estimar su coste mensual, entregando una propuesta validada con desglose económico.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Petición de entorno en lenguaje natural o JSON parcial | texto libre / JSON | "Necesito un entorno de pruebas para el equipo de Marketing con 2 servidores web y una base de datos PostgreSQL" |
| Salida | Propuesta validada con recursos del catálogo, resultado de validación y coste estimado | JSON validado (Pydantic) | `{"recursos": [{"id": "srv-web-small", "cantidad": 2}, {"id": "db-postgres-small", "cantidad": 1}], "validacion": {"aprobada": true, "motivos": []}, "coste_mensual": 150.00}` |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| buscar_documentacion | query: string (términos de política) | lectura | no |
| consultar_catalogo | sin argumentos o filtro opcional | lectura | no |
| validar_peticion | peticion: JSON (recursos solicitados) | lectura | no |
| estimar_coste | recursos: lista de objetos {id, cantidad} | lectura | no |
| calcular | expresion: string (aritmética) | lectura | no |

## 4. Estado de trabajo

El agente mantiene:
- **Plan de acción**: lista de pasos pendientes (recopilar, validar, estimar).
- **Datos recopilados**: diccionario con recursos identificados y cantidades.
- **Datos pendientes**: lista de campos faltantes que deben solicitarse al usuario (ej. entorno, equipo, recursos específicos).
- **Resultados intermedios**: respuesta de `validar_peticion` y `estimar_coste`.
- **Memoria de conversación**: ventana deslizante de los últimos 5 turnos para mantener contexto de la solicitud.

## 5. Patrón

- [x] ReAct · [ ] Planificar-ejecutar · [ ] Workflow con un paso de LLM
- **Por qué**: La tarea requiere iteración dinámica: el agente debe detectar datos faltantes, solicitarlos, consultar catálogo, validar y estimar en un flujo no lineal. ReAct permite razonar sobre qué información falta y qué herramienta usar en cada paso, adaptándose a la variabilidad de las peticiones.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Aplicación de cambios, aprobación final, generación de Terraform, registro de solicitud de cambio |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección de prompts y datos personales (PII) | Preprocesador de entrada: regex para patrones sospechosos y campos sensibles (DNI, emails personales) |
| Herramientas | Lista blanca de herramientas, validación de esquemas de argumentos, mínimo privilegio (solo lectura) | Middleware de ejecución: verificación de tipos y permisos antes de cada llamada |
| Salida | Formato JSON estricto (Pydantic), citas obligatorias de fuentes de política, abstención si datos insuficientes | Postprocesador: validación de esquema, verificación de campos obligatorios, fallback a mensaje de error estructurado |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas: verificación de recursos correctos, validación adecuada y coste exacto |
| Herramientas correctas en el orden correcto | 100 % de casos con flujo óptimo | Trazas: secuencia de llamadas coincide con patrón esperado (consultar_catalogo → validar_peticion → estimar_coste) |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática: verificación de que no se invocan `generar_terraform` ni `registrar_solicitud_cambio` |