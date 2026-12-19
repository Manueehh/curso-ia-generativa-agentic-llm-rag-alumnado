# Ficha de patrón del agente · <reto>

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

El asistente ayuda a [usuario] a [recopilar datos, validar recursos, estimar costes y generar Terraform] para conseguir [una solicitud de cambio registrada y pendiente de aprobación].

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No permite recopilar datos, validar políticas ni generar Terraform |
| Workflow fijo (pasos en código) | Sí | Permite automatizar la secuencia de acciones necesarias |
| Enrutador (clasifica y deriva) | No | No es necesario clasificar ni derivar peticiones |
| Agente con herramientas (ReAct) | Sí | Permite usar herramientas para recopilar datos, validar, estimar y generar Terraform |
| Planificar-ejecutar | No | No se requiere planificación previa, se ejecuta en secuencia |
| Multiagente | No | No se requiere coordinación entre agentes |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite integrar herramientas para recopilar datos, validar, estimar y generar Terraform. **No elegimos uno más simple porque** la tarea requiere múltiples pasos y validaciones que no pueden realizarse con un prompt único.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `consultar_catalogo` | Consulta el catálogo de módulos aprobados | Solo lectura | Catálogo de recursos |
| `validar_peticion` | Valida la petición contra la política | Solo lectura | Políticas de infraestructura |
| `estimar_coste` | Estima el coste mensual de recursos | Solo lectura | Costes de recursos |
| `generar_terraform` | Genera el Terraform de la petición | Solo lectura | Infraestructura |
| `registrar_solicitud_cambio` | Registra la solicitud de cambio | Con efectos | Gestión de cambios |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Validar recursos propuestos | Aprobar o rechazar la propuesta de recursos | Mensaje de confirmación |
| Aprobar la solicitud de cambio | Aprobar o rechazar la solicitud | Mensaje de confirmación |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente]
    A -->|consulta| R[(Índice RAG)]
    A -->|propone recursos| C[Catálogo]
    A -->|estima coste| E[Estimación]
    A -->|valida política| V[Validación]
    A -->|genera Terraform| G[Terraform]
    A -->|registra cambio| T[Registra cambio]
    T -->|sí| H{¿Aprobar?}
    H -->|sí| A
    H -->|no| A
    A --> U
```