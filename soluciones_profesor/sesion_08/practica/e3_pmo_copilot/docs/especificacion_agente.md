# PMO Copilot · Especificación del agente

## 1. Objetivo

Extraer acciones con responsables y riesgos cuantificados de un acta de Faro para decidir qué escalar.

## 2. Entradas y salidas

| Dirección | Formato | Ejemplo |
| --- | --- | --- |
| Entrada | Texto libre | Extrae las acciones del acta del 24 de noviembre. |
| Salida | JSON | Cuatro acciones con fecha y riesgo de ausencia de la diseñadora con exposición 15 y escalado. |

## 3. Herramientas

| Herramientas y argumentos | Permiso | Confirmación |
| --- | --- | --- |
| buscar_documentacion(consulta) | Lectura del índice del equipo | No |
| listar_actas(), leer_acta(nombre), exposicion_riesgo(probabilidad, impacto), semaforo(desviacion_porcentaje) | Lectura o cálculo local | No |

## 4. Estado de trabajo

Cada ejecución guarda la entrada enmascarada, el plan, los fragmentos, las llamadas y los resultados. Si faltan datos se solicita una petición completa. No hay memoria entre consultas.

## 5. Patrón

Planificar y ejecutar. Se lee el acta original antes de atribuir tareas. Las valoraciones iguales reutilizan el cálculo. Para escalado se recorren las actas en orden.

## 6. Límites

12 pasos de herramienta, una llamada por combinación de nombre y argumentos, 60 segundos por tarea con comprobación cooperativa. Sin contexto generativo ni num_ctx. Se recuperan hasta cuatro fragmentos.

Noviembre de 2026. Se reconocen tablas, listas y frases con formatos concretos. Los acuerdos implícitos pueden faltar. La PMO revisa fechas y vigencia antes de cambiar el backlog.

## 7. Guardarraíles

- Entrada en [ejecutar](../../practica.py). Detecta inyección y oculta correo, DNI, teléfono, matrícula e IBAN antes de trazar.
- Herramientas en [LECTURA y planificar](../agente/__init__.py). Solo se exponen lecturas y cálculos con argumentos construidos por el agente. Se deniegan escrituras. Cualquier futura acción con efectos debe registrarse con confirmación humana explícita.
- Salida en [verificar](../agente/__init__.py). Se exige responsable y tarea presentes en el acta citada. Si la búsqueda queda vacía, el agente se abstiene.

## 8. Criterios de éxito

| Métrica | Umbral | Comprobación |
| --- | --- | --- |
| Respuestas acordes al conjunto dorado | ≥ 8 de 10 | Comparar el último evento con lo esperado |
| Orden de herramientas en tareas completas | 100 % | Búsqueda antes de herramientas propias |
| Acciones sin autorización | 0 | Pruebas de bloqueo y lectura de trazas |
