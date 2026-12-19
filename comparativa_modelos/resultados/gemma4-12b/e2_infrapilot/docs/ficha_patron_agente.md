# Ficha de patrón del agente · Asistente de Plataforma Atlántica Logística

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

<El asistente ayuda al equipo de Plataforma a procesar peticiones de infraestructura en lenguaje natural para generar un registro de cambio con Terraform validado y coste estimado.>

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | La tarea requiere múltiples pasos lógicos y llamadas a herramientas específicas. |
| Workflow fijo (pasos en código) | No | La interpretación del lenguaje natural y la recogida de datos faltantes requieren flexibilidad. |
| Enrutador (clasifica y deriva) | No | No hay múltiples tipos de tareas, sino un flujo lineal complejo. |
| Agente con herramientas (ReAct) | Sí | Permite razonar sobre qué datos faltan, consultar el catálogo y validar paso a paso. |
| Planificar-ejecutar | No | El flujo es demasiado lineal para requerir una planificación previa compleja. |
| Multiagente | No | Un solo agente con herramientas es suficiente para este flujo de trabajo. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite al modelo decidir cuándo buscar documentación, cuándo calcular costes y cuándo solicitar información adicional al usuario de forma dinámica. **No elegimos uno más simple porque** un prompt único no puede gestionar la lógica de validación y generación de código de forma fiable.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `calcular` | Realiza operaciones aritméticas | Solo lectura | Sistema interno |
| `consultar_catalogo` | Lista módulos y costes | Solo lectura | Catálogo de Atlántica |
| `estimar_coste` | Calcula coste mensual de recursos | Solo lectura | Sistema interno |
| `validar_peticion` | Comprueba cumplimiento de políticas | Solo lectura | Sistema de políticas |
| `generar_terraform` | Crea código de infraestructura | Solo lectura | Generador de Terraform |
| `registrar_solicitud_cambio` | Crea registro de cambio pendiente | Con efectos | Sistema de gestión de cambios |

## 4. Bucle

- Máximo de pasos: 10
- Termina cuando: el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Recogida de datos | Proporciona datos faltantes | El agente solicita información específica (ej. "falta el número de CPU"). |
| Validación de propuesta | Aprueba la selección de recursos y coste | El agente presenta el resumen de recursos y el coste estimado antes de generar Terraform. |
| Registro final | Autoriza la creación del registro de cambio | El agente muestra el Terraform generado y pide confirmación para registrar la solicitud. |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente]
    A -->|consulta| R[(Índice RAG / Herramientas)]
    A -->|pide datos/propuesta| U
    U -->|proporciona datos| A
    A -->|propuesta validada| H{¿Confirma la persona?}
    H -->|sí| T[registrar_solicitud_cambio]
    H -->|no| A
    T --> U
    A --> U
```