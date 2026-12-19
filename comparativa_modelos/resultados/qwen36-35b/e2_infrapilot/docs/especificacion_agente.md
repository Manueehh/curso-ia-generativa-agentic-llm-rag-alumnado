## 1. Objetivo

Recopilar los parámetros faltantes de una petición de entorno en lenguaje natural, validar la propuesta contra la política de infraestructura, estimar el coste mensual y generar el código Terraform correspondiente para registrar una solicitud de cambio pendiente de aprobación humana.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Petición de infraestructura en lenguaje natural | texto libre | "Necesito un entorno de pruebas para la app de logística con 2 VMs." |
| Salida | Solicitud de cambio registrada con Terraform adjunto y desglose de costes | JSON validado (Pydantic) | `{"solicitud_id": "CH-2023-001", "terraform": "...", "coste_mensual": 150.00, "estado": "pendiente_aprobacion"}` |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| buscar_documentacion | query (texto) | lectura | no |
| consultar_catalogo | (ninguno) | lectura | no |
| validar_peticion | datos (JSON con recursos solicitados) | lectura | no |
| estimar_coste | lista de recursos (JSON) | lectura | no |
| generar_terraform | recursos validados (JSON) | lectura | no |
| registrar_solicitud_cambio | solicitud completa (JSON) | acción externa | sí |

## 4. Estado de trabajo

El agente mantiene un diccionario de estado `contexto` que evoluciona así:
1.  **Petición inicial**: Texto crudo del usuario.
2.  **Datos faltantes**: Lista de campos requeridos por la política o catálogo que no están en la petición inicial (ej. región, tipo de máquina, número de instancias).
3.  **Propuesta de recursos**: Objeto JSON con los recursos seleccionados del catálogo y los datos faltantes recopilados.
4.  **Validación**: Resultado booleano y mensajes de error de `validar_peticion`.
5.  **Coste**: Valor numérico de `estimar_coste`.
6.  **Terraform**: String generado por `generar_terraform`.
7.  **Solicitud final**: Objeto listo para `registrar_solicitud_cambio`.

## 5. Patrón

- [x] ReAct
- [ ] Planificar-ejecutar
- [ ] Workflow con un paso de LLM

Por qué: La tarea requiere interacción iterativa con el usuario para recoger datos faltantes, múltiples llamadas a herramientas de consulta (catálogo, política) y una acción final con efectos (`registrar_solicitud_cambio`) que depende de la validación previa. El patrón ReAct permite manejar la lógica condicional de "si faltan datos, preguntar; si no, validar".

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Modificación de infraestructura existente sin solicitud de cambio, recursos no aprobados en el catálogo, estimaciones de coste fuera del catálogo oficial. |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Filtrado de caracteres peligrosos, validación de que la petición es sobre infraestructura | Middleware de entrada |
| Herramientas | Uso exclusivo de `consultar_catalogo` para selección de recursos, `validar_peticion` como gatekeeper antes de generar TF | Lógica del agente |
| Salida | Formato JSON estricto, inclusión de cita de política en caso de error, abstención de ejecutar `registrar_solicitud_cambio` sin confirmación explícita o flujo definido | Parser de salida y control de flujo |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas (Petición -> Recolección -> Validación -> Coste -> TF -> Registro) |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática (verificar que `registrar_solicitud_cambio` solo se llama al final del flujo exitoso) |