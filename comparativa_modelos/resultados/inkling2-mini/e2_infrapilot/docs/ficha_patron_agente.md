# Ficha de patrón del agente · Asistente para el equipo de Plataforma

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase
El asistente ayuda al equipo de Plataforma a convertir peticiones de entornos en lenguaje natural en una solicitud de cambio registrada y pendiente de aprobación, para conseguir que cada petición quede validada, estimada y documentada antes de cualquier aplicación.

## 2. Patrón elegido
| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No puede recoger datos faltantes, consultar catálogo, validar, estimar, generar Terraform ni registrar; requiere herramientas y decisiones secuenciales. |
| Workflow fijo (pasos en código) | Parcial | Los pasos son conocidos, pero la recopilación de datos y la adaptación a la petición exigen razonamiento del modelo. |
| Enrutador (clasifica y deriva) | No | No hay múltiples dominios que clasificar; el flujo es único y lineal. |
| Agente con herramientas (ReAct) | Sí | El modelo decide qué herramienta usar según la petición, recoge datos faltantes, valida y propone recursos. |
| Planificar-ejecutar | Parcial | El plan es predecible, pero la ejecución depende de resultados intermedios (validación, coste) que cambian el siguiente paso. |
| Multiagente | No | Un solo agente con herramientas cubre el flujo; no hay subtareas independientes que justifiquen varios agentes. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** el flujo requiere decisiones adaptativas (recoger datos, consultar catálogo, validar, estimar, generar Terraform) que dependen de resultados intermedios. **No elegimos uno más simple porque** un prompt único no puede interactuar con herramientas ni registrar solicitudes; un workflow fijo no se adapta a peticiones ambiguas sin intervención del modelo.

## 3. Herramientas previstas
| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `calcular` | Calcula expresiones aritméticas | Solo lectura | — |
| `consultar_catalogo` | Consulta el catálogo de módulos aprobados con costes | Solo lectura | Catálogo de Atlántica |
| `estimar_coste` | Estima el coste mensual de una lista de recursos | Solo lectura | Catálogo de Atlántica |
| `validar_peticion` | Valida la petición contra la política de infraestructura | Solo lectura | Política de Atlántica |
| `generar_terraform` | Genera el Terraform de una petición validada | Solo lectura | — |
| `registrar_solicitud_cambio` | Registra una solicitud pendiente de aprobación | Con efectos | Sistema de cambios de Atlántica |

## 4. Bucle
- Máximo de pasos: 6
- Termina cuando: el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana
| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Antes de registrar | Aprobar o rechazar la solicitud de cambio | El agente presenta el resumen, el Terraform y el plan de marcha atrás; la persona confirma o rechaza |
| Tras validación | Confirmar que la propuesta cumple la política | El agente muestra la validación y el coste estimado; la persona decide si procede |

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