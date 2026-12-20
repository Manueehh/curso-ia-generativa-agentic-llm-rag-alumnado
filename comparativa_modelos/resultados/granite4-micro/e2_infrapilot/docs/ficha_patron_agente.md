# Ficha de patrón del agente · <reto>

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

<El asistente ayuda al equipo de Plataforma a recibir peticiones de entornos en lenguaje natural, recoger los datos que faltan, propone los recursos del catálogo aprobado, valida la propuesta contra la política, estima el coste, genera el Terraform y registra la solicitud de cambio para que una persona la apruebe.>

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | Requiere interacción y validación múltiple. |
| Workflow fijo (pasos en código) | No | No permite flexibilidad ni uso de herramientas externas. |
| Enrutador (clasifica y deriva) | No | No es necesario si el enfoque es directo. |
| Agente con herramientas (ReAct) | Sí | Permite usar herramientas para búsqueda y generación de código. |
| Planificar-ejecutar | No | No captura la necesidad de validación y registro. |
| Multiagente | No | No es necesario para una sola tarea. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite usar herramientas para búsqueda y generación de código, y es suficiente para la tarea. **No elegimos uno más simple porque** necesitamos la capacidad de buscar documentación y generar código.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG la documentación de Atlántica Logística. | Solo lectura | Documentación de Atlántica |
| `estimar_coste` | Estima el coste mensual de una lista de recursos. | Solo lectura | No |
| `validar_peticion` | Valida una petición contra la política de infraestructura. | Solo lectura | No |
| `consultar_catalogo` | Catálogo de módulos aprobados, con costes. | Solo lectura | No |
| `generar_terraform` | Genera el Terraform de una petición validada. | Con efectos | No |
| `registrar_solicitud_cambio` | Registra una solicitud pendiente de aprobación. | Con efectos | No |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: el modelo responde sin pedir herramientas o se alcanza el máximo de pasos.
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica.

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Validación de la propuesta | La persona aprueba o rechaza la propuesta de recursos. | El asistente solicita la aprobación o rechazo. |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente]
    A -->|consulta| R[(Índice RAG)]
    A -->|propone acción| H{¿Confirma la persona?}
    H -->|sí| T[Herramienta con efectos]
    H -->|no| A
    A --> U
```