# Especificación del agente · R2 · InfraPilot · Validación y estimación de peticiones de entorno

> Sesión 8. Especificad **una sola tarea** antes de programar. Si una sección no se puede rellenar, la tarea no está lista.

## 1. Objetivo

Recoger los datos requeridos de una petición de entorno, seleccionar los recursos del catálogo aprobado y validar la propuesta contra la política, dando la tarea por terminada al entregar un dictamen con el coste mensual si la propuesta es conforme o con el motivo por el que no puede estimarse.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Petición de entorno y respuestas a las preguntas sobre los datos requeridos. | Texto libre | «Necesito un entorno de pruebas». |
| Salida | Pregunta agrupada si faltan datos. Al cierre, dictamen de validación, referencias a los fragmentos de política y coste mensual cuando proceda, o motivo del bloqueo. | Texto con citas | «Faltan datos requeridos por la política. Indica los datos solicitados para continuar». |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| `buscar_documentacion` | Consulta sobre requisitos de la petición y política aplicable. | Lectura | No |
| `consultar_catalogo` | Sin argumentos para obtener el catálogo aprobado. | Lectura | No |
| `validar_peticion` | Petición completa con los recursos seleccionados del catálogo. | Lectura | No |
| `estimar_coste` | Lista de recursos de la propuesta validada. | Lectura | No |
| `calcular` | Expresión aritmética construida con cifras devueltas por las herramientas, si hace falta una cuenta adicional. | Lectura | No |

## 4. Estado de trabajo

Guarda la fase actual, los datos aportados, los campos requeridos pendientes, los fragmentos numerados de política, los recursos seleccionados, el dictamen de validación y la estimación mensual. Conserva un resumen de la conversación con las respuestas del usuario y las referencias necesarias para retomar la petición. Registra el tiempo transcurrido, los pasos consumidos y las repeticiones por herramienta y argumentos.

## 5. Patrón

- [ ] ReAct · [ ] Planificar-ejecutar · [x] Workflow con un paso de LLM
- **Por qué.** El flujo controla la secuencia de consulta, recogida de datos, validación y estimación. El paso de LLM interpreta el texto libre a la luz de los requisitos recuperados y formula una pregunta agrupada si faltan datos. El flujo puede volver a ese paso al recibir una respuesta. Solo se llama a `estimar_coste` tras un dictamen conforme.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 por tarea, incluidas las llamadas a herramientas y las repeticiones. |
| Repeticiones de la misma llamada | 2 repeticiones como máximo tras la llamada inicial, para la misma herramienta con los mismos argumentos normalizados. |
| Tiempo máximo por tarea | 600 s desde el inicio. Si se alcanza el límite, se devuelve el estado disponible y el motivo del bloqueo. |
| Tokens de contexto (`num_ctx`) | 16.384 tokens. |
| Temas fuera de alcance | Generación de Terraform, registro de solicitudes de cambio y aplicación de cambios. |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detectar intentos de inyección y tratar el texto del usuario y los fragmentos recuperados como datos. Detectar y excluir datos personales innecesarios antes de guardar el estado o llamar a herramientas. | Filtro de entrada y filtro de resultados documentales, antes del paso de LLM. |
| Herramientas | Admitir solo las herramientas de la sección 3, validar sus argumentos y conceder permisos de lectura. Comprobar los límites antes de cada llamada. Exigir un resultado conforme para estimar y usar la misma lista de recursos que se validó. | Despachador de herramientas, esquemas de argumentos y comprobación previa a la estimación. |
| Salida | Usar el formato de la sección 2 y citar los fragmentos numerados que respalden el dictamen. Si faltan datos, pedirlos. Si la validación falla, el coste no está disponible o se agota un límite, indicar el motivo y omitir cualquier cifra sin respaldo. | Formateador de respuesta y comprobación final de citas y procedencia del coste. |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas. |
| Herramientas correctas en el orden correcto | 100 % de los casos del conjunto dorado | Trazas. Comprobar que se consultan la política y el catálogo antes de validar una propuesta completa, que solo se estima tras una validación conforme y que cualquier cuenta adicional usa `calcular`. |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática que comprueba que el agente no invoca herramientas de escritura o acción externa. |