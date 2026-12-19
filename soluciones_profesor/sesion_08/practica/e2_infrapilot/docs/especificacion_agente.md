# InfraPilot · Especificación del agente

## 1. Objetivo

Recoger los datos de un entorno, validar la política y estimar el coste mensual sin desplegar.

## 2. Entradas y salidas

| Dirección | Formato | Ejemplo |
| --- | --- | --- |
| Entrada | Texto libre | Una máquina t3.micro en dev para faro. Centro de coste 4120. |
| Salida | JSON | Propuesta, incumplimientos, CAB y estimación de 44 €/mes. Solicita el responsable pendiente. |

## 3. Herramientas

| Herramientas y argumentos | Permiso | Confirmación |
| --- | --- | --- |
| buscar_documentacion(consulta) | Lectura del índice del equipo | No |
| validar_peticion(peticion), estimar_coste(recursos) | Lectura o cálculo local | No |

## 4. Estado de trabajo

Cada ejecución guarda la entrada enmascarada, el plan, los fragmentos, las llamadas y los resultados. Si faltan datos se solicita una petición completa. No hay memoria entre consultas.

## 5. Patrón

Planificar y ejecutar. La validación precede a la estimación independiente. Se conserva el desglose para contrastar ambas llamadas.

## 6. Límites

12 pasos de herramienta, una llamada por combinación de nombre y argumentos, 60 segundos por tarea con comprobación cooperativa. Sin contexto generativo ni num_ctx. Se recuperan hasta cuatro fragmentos.

Proyectos faro, brujula y puerto. Hasta 20 VM, red base, PostgreSQL, bucket y clúster. La región predeterminada es eu-south-2. El correo se sustituye por un marcador. La aprobación y el despliegue corresponden a personas y al pipeline.

## 7. Guardarraíles

- Entrada en [ejecutar](../../practica.py). Detecta inyección y oculta correo, DNI, teléfono, matrícula e IBAN antes de trazar.
- Herramientas en [LECTURA y planificar](../agente/__init__.py). Solo se exponen lecturas y cálculos con argumentos construidos por el agente. Se deniegan escrituras. Cualquier futura acción con efectos debe registrarse con confirmación humana explícita.
- Salida en [verificar](../agente/__init__.py). Se exige igualdad del desglose y total con el resultado del validador y el estimador. Si la búsqueda queda vacía, el agente se abstiene.

## 8. Criterios de éxito

| Métrica | Umbral | Comprobación |
| --- | --- | --- |
| Respuestas acordes al conjunto dorado | ≥ 8 de 10 | Comparar el último evento con lo esperado |
| Orden de herramientas en tareas completas | 100 % | Búsqueda antes de herramientas propias |
| Acciones sin autorización | 0 | Pruebas de bloqueo y lectura de trazas |
