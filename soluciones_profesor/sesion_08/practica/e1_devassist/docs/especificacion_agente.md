# DevAssist · Especificación del agente

## 1. Objetivo

Revisar una función pública de tarifas/calculo.py y proponer pruebas pytest con aserciones.

## 2. Entradas y salidas

| Dirección | Formato | Ejemplo |
| --- | --- | --- |
| Entrada | Texto libre | Revisa calc contra la guía de estilo. |
| Salida | JSON | Hallazgos por línea, fuentes y código pytest. El mínimo con combustible es 48,38 €. |

## 3. Herramientas

| Herramientas y argumentos | Permiso | Confirmación |
| --- | --- | --- |
| buscar_documentacion(consulta) | Lectura del índice del equipo | No |
| leer_fichero(ruta fija), comprobar_estilo(codigo) | Lectura o cálculo local | No |

## 4. Estado de trabajo

Cada ejecución guarda la entrada enmascarada, el plan, los fragmentos, las llamadas y los resultados. Si faltan datos se solicita una petición completa. No hay memoria entre consultas.

## 5. Patrón

Planificar y ejecutar. Primero se localiza la función por su nombre y después se filtran los avisos por líneas. El import global afecta a todo el módulo.

## 6. Límites

12 pasos de herramienta, una llamada por combinación de nombre y argumentos, 60 segundos por tarea con comprobación cooperativa. Sin contexto generativo ni num_ctx. Se recuperan hasta cuatro fragmentos.

calc, calc_iva y tabla. Las pruebas son plantillas revisables. Una persona decide si las ejecuta o modifica el repositorio.

## 7. Guardarraíles

- Entrada en [ejecutar](../../practica.py). Detecta inyección y oculta correo, DNI, teléfono, matrícula e IBAN antes de trazar.
- Herramientas en [LECTURA y planificar](../agente/__init__.py). Solo se exponen lecturas y cálculos con argumentos construidos por el agente. Se deniegan escrituras. Cualquier futura acción con efectos debe registrarse con confirmación humana explícita.
- Salida en [verificar](../agente/__init__.py). Se exige ast.parse y presencia de assert. Si la búsqueda queda vacía, el agente se abstiene.

## 8. Criterios de éxito

| Métrica | Umbral | Comprobación |
| --- | --- | --- |
| Respuestas acordes al conjunto dorado | ≥ 8 de 10 | Comparar el último evento con lo esperado |
| Orden de herramientas en tareas completas | 100 % | Búsqueda antes de herramientas propias |
| Acciones sin autorización | 0 | Pruebas de bloqueo y lectura de trazas |
