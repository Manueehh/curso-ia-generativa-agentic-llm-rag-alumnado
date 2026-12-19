# Ficha de patrón · InfraPilot

## 1. Objetivo

Ayudar a plataforma a convertir una petición de entorno completa en Terraform validado y un expediente de cambio listo para aprobar.

## 2. Patrón elegido

**Workflow con enrutador.** La política define las transiciones para peticiones incompletas, incumplimientos y revisión por el CAB. Las ramas se codifican y auditan. Un prompt único cubre una tarea aislada. El reto también exige contrastar datos y controlar las escrituras.

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | Parcial | Cubre el borrador de una sola tarea. |
| Workflow fijo | Sí, con ramas codificadas | Las comprobaciones y la revisión se pueden programar. |
| Enrutador | Sí | Selecciona la ruta cuando la entrada cambia el proceso. |
| Agente con herramientas (ReAct) | Opcional | Las rutas previstas son suficientes para el alcance actual. |
| Planificar-ejecutar | No | El código fija el orden de las operaciones. |
| Multiagente | No | Un solo flujo puede coordinar las operaciones. |

## 3. Herramientas previstas

| Herramienta | Función | Acceso | Sistema |
| --- | --- | --- | --- |
| `buscar_catalogo` | Recuperar módulos aprobados y reglas aplicables | Solo lectura | Chroma |
| `validar_terraform` | Validar sintaxis y política en entorno aislado | Solo lectura del proyecto | Validador local |
| `estimar_coste` | Calcular coste con tarifas del catálogo | Solo lectura | Catálogo interno |
| `registrar_solicitud` | Crear el expediente aprobado con clave idempotente | Con efectos | Registro de cambios |

## 4. Ejecución

Hasta seis pasos por ejecución: validar campos, consultar política y catálogo, elaborar Terraform, validar, estimar y preparar expediente. Se detiene al entregar el resultado, pedir datos, llegar al límite o quedar pendiente de revisión. Ante un fallo transitorio de lectura, reintenta una vez dentro del límite. Si persiste, muestra el paso que falló y entrega lo verificable. Ante un fallo de escritura, comprueba el estado antes de reintentar.

## 5. Intervención humana

El solicitante completa datos. Plataforma revisa el plan y autoriza el registro. Si corresponde, el CAB aprueba el cambio. La aplicación queda en manos de plataforma. La revisión muestra las fuentes, las validaciones y el detalle exacto de los cambios propuestos.

## 6. Flujo

```mermaid
flowchart TD
    Solicitud --> Datos{¿Datos completos?}
    Datos -->|No| Aclarar[Pedir datos]
    Datos -->|Sí| Validar[Consultar catálogo y validar política y Terraform]
    Validar -->|Incumple| Corregir[Indicar requisitos pendientes]
    Validar -->|Cumple| Coste[Estimar y preparar expediente]
    Coste --> H{¿Plataforma autoriza el registro?}
    H -->|Sí| Registro[Registrar y derivar al CAB si aplica]
    H -->|No| Borrador[Entregar borrador]
```
