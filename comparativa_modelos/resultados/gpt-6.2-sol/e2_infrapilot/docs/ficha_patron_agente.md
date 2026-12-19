# Ficha de patrón del agente · R2 · InfraPilot

> Sesión 7. Una página.

## 1. Objetivo en una frase

El asistente ayuda al equipo de Plataforma a convertir peticiones de entornos en solicitudes de cambio validadas, con coste mensual estimado, Terraform y plan de marcha atrás, registradas para aprobación humana.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | Por sí solo no puede consultar el catálogo, validar la petición ni registrar la solicitud. |
| Workflow fijo (pasos en código) | Sí | Permite pedir los datos que falten y controlar el orden de validación, generación y registro. |
| Enrutador (clasifica y deriva) | No | La petición requiere completar un mismo trámite con varias etapas dependientes. |
| Agente con herramientas (ReAct) | Sí | Puede elegir consultas según los datos que falten, aunque las etapas del trámite ya están definidas. |
| Planificar-ejecutar | Sí | Puede ejecutar la secuencia, pero formular un plan nuevo para cada solicitud añade un paso innecesario. |
| Multiagente | Sí | Puede repartir las etapas, con coordinación adicional para compartir la misma petición. |

**Patrón elegido:** workflow fijo **porque** basta con una secuencia con ramas para datos faltantes, validación fallida y confirmación humana. **No elegimos uno más simple porque** el trámite requiere consultar sistemas, comprobar la política y controlar el registro.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Consulta políticas, guías y procedimientos | Solo lectura | Documentación de Atlántica |
| `consultar_catalogo` | Devuelve módulos aprobados y sus costes | Solo lectura | Catálogo de módulos |
| `validar_peticion` | Comprueba la propuesta contra la política | Solo lectura | Política de infraestructura |
| `estimar_coste` | Estima el coste mensual de los recursos propuestos | Solo lectura | Estimación de costes |
| `calcular` | Realiza cualquier cálculo aritmético adicional | Solo lectura | Función de cálculo |
| `generar_terraform` | Genera Terraform a partir de la petición validada | Solo lectura | Generación de Terraform |
| `registrar_solicitud_cambio` | Registra el resumen, el Terraform, el plan de marcha atrás y el solicitante | Con efectos | Registro de cambios |

## 4. Bucle

- **Máximo de pasos.** Seis etapas por pasada para acotar el trabajo. Recoger datos, consultar y proponer recursos, validar, estimar el coste, generar Terraform y preparar el plan de marcha atrás, y presentar el borrador y registrar si se confirma.
- **Termina cuando** se registra la solicitud pendiente de aprobación, la persona rechaza el registro o se alcanza el límite de etapas. Si faltan datos, hay que corregir la propuesta o falta la confirmación, el flujo se pausa y pide la intervención correspondiente. Una repetición sin progreso cierra la pasada e indica el bloqueo.
- **Si una herramienta falla**, el flujo devuelve el error al asistente como texto. Tras dos fallos, presenta los resultados disponibles e indica qué quedó pendiente. Si el resultado del registro es incierto, se pide verificarlo antes de repetir la operación para evitar duplicados.

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Faltan datos o la propuesta no supera la validación | El solicitante aporta los datos o confirma una corrección | Preguntas concretas y, cuando corresponda, el motivo devuelto por la validación |
| Antes del registro | El solicitante confirma si quiere registrar el borrador | Resumen, recursos, coste mensual estimado, Terraform y plan de marcha atrás |
| Después del registro | La persona aprobadora decide si aprueba el cambio | Solicitud en estado pendiente de aprobación |

## 6. Diagrama

```mermaid
flowchart LR
    U[Solicitante] --> A[Recoger datos]
    A -->|faltan datos| U
    A -->|petición completa| C[Consultar documentación y catálogo]
    C --> V{¿Cumple la política?}
    V -->|no, pedir corrección| U
    V -->|sí| E[Estimar coste mensual]
    E --> G[Generar Terraform y preparar marcha atrás]
    G --> H{¿Confirma el registro?}
    H -->|no| F[Fin]
    H -->|sí| T[Registrar solicitud pendiente]
    T --> P[Decisión de la persona aprobadora]
```

El asistente nunca aplica cambios.