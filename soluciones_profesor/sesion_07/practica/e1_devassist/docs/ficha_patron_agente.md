# Ficha de patrón · DevAssist

## 1. Objetivo

Ayudar a desarrollo a resolver dudas con fuentes y preparar cambios para revisión con pruebas y hallazgos reproducibles.

## 2. Patrón elegido

**Enrutador.** Las consultas de normativa y las revisiones de cambios tienen entradas y resultados distintos. La ruta de revisión tiene comprobaciones conocidas. Un prompt único cubre una tarea aislada. El reto también exige contrastar datos y controlar las escrituras.

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | Parcial | Cubre el borrador de una sola tarea. |
| Workflow fijo | Sí, en cada ruta | Las comprobaciones y la revisión se pueden programar. |
| Enrutador | Sí | Selecciona la ruta cuando la entrada cambia el proceso. |
| Agente con herramientas (ReAct) | Opcional | Las rutas previstas son suficientes para el alcance actual. |
| Planificar-ejecutar | No | El código fija el orden de las operaciones. |
| Multiagente | No | Un solo flujo puede coordinar las operaciones. |

## 3. Herramientas previstas

| Herramienta | Función | Acceso | Sistema |
| --- | --- | --- | --- |
| `buscar_documentacion` | Leer guía y arquitectura con citas | Solo lectura | Chroma |
| `leer_diff` | Obtener el cambio seleccionado | Solo lectura | Repositorio Git |
| `comprobar_estilo` | Ejecutar ruff configurado | Solo lectura | Entorno aislado |
| `probar_cambio` | Ejecutar pytest en una copia descartable | Solo lectura del proyecto | Entorno aislado |
| `crear_borrador_pruebas` | Guardar las pruebas aprobadas | Con efectos | Copia de trabajo |

## 4. Ejecución

Hasta seis pasos por ejecución: clasificar, recuperar o leer el diff, ejecutar comprobaciones, redactar, verificar y entregar. Se detiene al entregar el resultado, pedir datos, llegar al límite o quedar pendiente de revisión. Ante un fallo transitorio de lectura, reintenta una vez dentro del límite. Si persiste, muestra el paso que falló y entrega lo verificable. Ante un fallo de escritura, comprueba el estado antes de reintentar.

## 5. Intervención humana

Desarrollo elige el diff cuando falta contexto y confirma el parche antes de escribir en la copia de trabajo. La revisión muestra las fuentes, las validaciones y el detalle exacto de los cambios propuestos.

## 6. Flujo

```mermaid
flowchart TD
    Solicitante --> Clasificar
    Clasificar -->|Duda| RAG[Buscar y responder con citas]
    Clasificar -->|Cambio| Comprobar[Leer diff y ejecutar comprobaciones]
    Comprobar --> Informe[Entregar hallazgos y borrador]
    Informe --> H{¿Autoriza guardar pruebas?}
    H -->|Sí| Guardar[Guardar en copia de trabajo]
    H -->|No| Fin[Entregar borrador]
```
