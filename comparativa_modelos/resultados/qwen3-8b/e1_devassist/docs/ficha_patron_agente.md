# Ficha de patrón del agente · <reto>

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

El asistente ayuda a los desarrolladores de Atlántica Logística a revisar código, comprobar estilo, ejecutar pruebas y calcular tarifas para conseguir una mayor calidad y consistencia en el desarrollo.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No permite manejar múltiples tareas ni integrar herramientas |
| Workflow fijo (pasos en código) | No | No es flexible para diferentes consultas |
| Enrutador (clasifica y deriva) | No | No se requiere clasificación compleja |
| Agente con herramientas (ReAct) | Sí | Permite integrar herramientas y manejar múltiples tareas |
| Planificar-ejecutar | No | No se requiere planificación detallada |
| Multiagente | No | No se necesita coordinación entre agentes |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite integrar herramientas y manejar múltiples tareas. **No elegimos uno más simple porque** la complejidad de las tareas requiere un enfoque estructurado y flexible.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `comprobar_estilo` | Comprueba código contra la guía de estilo | Solo lectura | Código de Atlántica |
| `ejecutar_pruebas` | Ejecuta pruebas unitarias | Solo lectura | Repositorio de Atlántica |
| `calcular_tarifa` | Calcula tarifas de envío | Solo lectura | Sistema de cálculo de Atlántica |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Confirmación de la acción | ¿Ejecutar la herramienta? | Respuesta binaria: sí / no |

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