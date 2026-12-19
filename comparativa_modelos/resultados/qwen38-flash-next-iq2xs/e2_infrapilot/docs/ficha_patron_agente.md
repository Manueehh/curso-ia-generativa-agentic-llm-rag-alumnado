# Ficha de patrón del agente · Asistente de Plataforma

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

El asistente ayuda al equipo de Plataforma a gestionar peticiones de entornos en lenguaje natural para conseguir la generación segura de código Terraform y el registro de solicitudes de cambio pendientes de aprobación humana.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No permite interactuar con herramientas externas ni validar contra políticas dinámicas. |
| Workflow fijo (pasos en código) | No | La entrada es lenguaje natural variable; requiere interpretación y recogida de datos faltantes. |
| Enrutador (clasifica y deriva) | No | No resuelve la complejidad de la validación y generación de código en un solo paso. |
| Agente con herramientas (ReAct) | Sí | Permite razonar, consultar catálogo, validar política y generar código en pasos iterativos. |
| Planificar-ejecutar | No | El flujo es lineal y corto; la planificación explícita añade latencia innecesaria. |
| Multiagente | No | La tarea es secuencial y acotada; un solo agente es suficiente y más simple. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** la tarea requiere interpretar lenguaje natural, consultar datos externos (catálogo, política), calcular costes y generar código en un flujo iterativo donde el modelo decide qué herramienta usar en cada paso. **No elegimos uno más simple porque** un workflow fijo no puede manejar la variabilidad de las peticiones en lenguaje natural ni la necesidad de recoger datos faltantes dinámicamente.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `calcular` | Calcula expresiones aritméticas | Solo lectura | Motor de cálculo interno |
| `consultar_catalogo` | Obtiene módulos aprobados y costes | Solo lectura | Catálogo de recursos |
| `estimar_coste` | Calcula coste mensual de recursos | Solo lectura | Sistema de facturación |
| `validar_peticion` | Valida contra política de infraestructura | Solo lectura | Motor de políticas |
| `generar_terraform` | Genera código Terraform de petición validada | Solo lectura | Generador de IaC |
| `registrar_solicitud_cambio` | Registra solicitud pendiente de aprobación | Con efectos | Sistema de gestión de cambios |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Tras generar el Terraform y estimar el coste | Aprueba o rechaza la propuesta técnica y económica | Resumen de recursos, coste mensual y código Terraform generado |
| Antes de registrar la solicitud | Confirma que los datos de la solicitud de cambio son correctos | Formulario con resumen de la petición, solicitante y plan de marcha atrás |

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