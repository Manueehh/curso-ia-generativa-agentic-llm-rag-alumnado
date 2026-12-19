# Ficha de patrón · PMO Copilot

## 1. Objetivo

Ayudar a PMO a convertir actas y correos en un informe semanal con fuentes y propuestas de backlog revisables.

## 2. Patrón elegido

**Workflow fijo con encadenamiento.** El informe necesita extracción, contraste con backlog, cálculo y revisión. La metodología fija el orden y la estructura. Un prompt único cubre una tarea aislada. El reto también exige contrastar datos y controlar las escrituras.

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | Parcial | Cubre el borrador de una sola tarea. |
| Workflow fijo | Sí | Las comprobaciones y la revisión se pueden programar. |
| Enrutador | Opcional | Selecciona la ruta cuando la entrada cambia el proceso. |
| Agente con herramientas (ReAct) | Opcional | Las rutas previstas son suficientes para el alcance actual. |
| Planificar-ejecutar | No | El código fija el orden de las operaciones. |
| Multiagente | No | Un solo flujo puede coordinar las operaciones. |

## 3. Herramientas previstas

| Herramienta | Función | Acceso | Sistema |
| --- | --- | --- | --- |
| `buscar_documentacion` | Buscar actas, metodología e informes según permisos | Solo lectura | Chroma |
| `leer_backlog` | Consultar historias y estado del sprint | Solo lectura | API simulada |
| `calcular_metricas` | Calcular indicadores del sprint | Solo lectura | Backlog |
| `actualizar_backlog` | Aplicar exclusivamente los cambios aprobados | Con efectos | API simulada |

## 4. Ejecución

Hasta seis pasos por ejecución: recuperar, extraer acciones y riesgos, contrastar con backlog, calcular, redactar y entregar para revisión. Se detiene al entregar el resultado, pedir datos, llegar al límite o quedar pendiente de revisión. Ante un fallo transitorio de lectura, reintenta una vez dentro del límite. Si persiste, muestra el paso que falló y entrega lo verificable. Ante un fallo de escritura, comprueba el estado antes de reintentar.

## 5. Intervención humana

PMO confirma fechas, responsables y riesgos dudosos, valida el informe y aprueba cada cambio del backlog antes de guardarlo. La revisión muestra las fuentes, las validaciones y el detalle exacto de los cambios propuestos.

## 6. Flujo

```mermaid
flowchart TD
    Actas --> Extraer[Extraer acciones y riesgos con citas]
    Extraer --> Contrastar[Contrastar con backlog y calcular indicadores]
    Contrastar --> Borrador[Preparar informe y cambios propuestos]
    Borrador --> H{¿PMO aprueba los cambios?}
    H -->|Sí| Guardar[Actualizar backlog]
    H -->|No| Revisar[Entregar para revisión]
```
