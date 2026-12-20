# Ficha de patrón del agente · R1 · DevAssist de Atlántica Logística

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

El asistente ayuda al equipo de Desarrollo de Atlántica Logística a resolver dudas sobre la guía de estilo y la arquitectura de referencia, revisar código y proponer pruebas unitarias, con resultados verificables mediante los fragmentos citados, las comprobaciones realizadas y el resultado de pytest cuando se ejecute.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | Por sí solo no puede consultar documentación ni verificar código o pruebas. |
| Workflow fijo (pasos en código) | Sí | Permite definir una secuencia por tarea, con ramas para gestionar la evidencia y los errores. |
| Enrutador (clasifica y deriva) | Sí | Puede dirigir cada petición a su flujo, aunque una petición puede combinar varias tareas. |
| Agente con herramientas (ReAct) | Sí | Elige la siguiente consulta o comprobación según la petición y los resultados obtenidos. |
| Planificar-ejecutar | Sí | Permite preparar un plan, aunque estas tareas se pueden resolver decidiendo un paso cada vez. |
| Multiagente | Sí | Permite repartir documentación, revisión y pruebas, con un coste adicional de coordinación. |

**Patrón elegido:** agente con herramientas (ReAct) **porque** un solo asistente puede reunir y verificar la información que requiere cada petición. **No elegimos uno más simple porque** las comprobaciones necesarias pueden depender de lo que devuelva una consulta o del resultado de una prueba.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Recupera fragmentos numerados sobre la guía y la arquitectura. | Solo lectura | Documentación de Atlántica |
| `calcular` | Resuelve toda operación aritmética que requiera la respuesta. | Solo lectura | Calculadora |
| `listar_ficheros` | Localiza los ficheros Python disponibles. | Solo lectura | Repositorio Python |
| `leer_fichero` | Consulta el código del fichero indicado. | Solo lectura | Repositorio Python |
| `comprobar_estilo` | Contrasta código Python con la guía de estilo. | Solo lectura | Comprobador de estilo |
| `ejecutar_pruebas` | Ejecuta pytest en una copia aislada con `from tarifas.calculo import calc`. | Solo lectura | Copia aislada del repositorio |
| `calcular_tarifa` | Obtiene el precio de un envío con el código vigente. | Solo lectura | Módulo de tarifas |

## 4. Bucle

- **Máximo de pasos.** Seis llamadas a herramientas por petición, para acotar la ejecución.
- **Termina cuando** el modelo responde sin pedir otra herramienta, alcanza el máximo o detecta que repite una llamada sin obtener información nueva.
- **Si una herramienta falla**, el error vuelve al modelo como texto para que pueda corregir la llamada. Tras dos fallos, el asistente responde con la evidencia disponible e indica qué quedó sin verificar.

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Falta un dato imprescindible para continuar. | Qué fichero, fragmento o dato de entrada debe usar el asistente. | Una pregunta concreta que identifica el dato necesario. |
| La revisión propone cambios o pruebas. | Qué cambios aplicar y qué pruebas incorporar al repositorio. | Hallazgos con su evidencia y pruebas propuestas con el resultado de pytest si se ejecutaron. |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente]
    A -->|consulta o comprueba| T[Herramientas de solo lectura]
    T -->|resultado o error| A
    A -->|pide un dato imprescindible| U
    A -->|responde con la evidencia disponible| U
```