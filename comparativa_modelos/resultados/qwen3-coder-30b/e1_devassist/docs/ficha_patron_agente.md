# Ficha de patrón del agente · R1 · DevAssist

## 1. Objetivo en una frase

El asistente ayuda a desarrolladores de Atlántica Logística a revisar código, aplicar guías de estilo, proponer pruebas unitarias y calcular tarifas de envío, para conseguir un desarrollo coherente y sin errores.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No permite interacción dinámica ni múltiples pasos. |
| Workflow fijo (pasos en código) | No | No permite adaptación a consultas variables ni uso de herramientas. |
| Enrutador (clasifica y deriva) | No | No soporta interacción compleja ni múltiples herramientas. |
| Agente con herramientas (ReAct) | Sí | Permite al modelo decidir qué herramientas usar y en qué orden. |
| Planificar-ejecutar | No | No es necesario para este tipo de tareas de asistencia. |
| Multiagente | No | No se requiere coordinación entre agentes para este reto. |

**Patrón elegido:** *Agente con herramientas (ReAct)* **porque** permite al modelo interactuar con múltiples herramientas de forma autónoma, adaptándose a las necesidades del usuario. **No elegimos uno más simple porque** necesitamos soportar múltiples tipos de consultas y acciones, como revisión de código, cálculo de tarifas y búsqueda de documentación.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `calcular` | Calcula expresiones aritméticas | Solo lectura | Sistema interno |
| `listar_ficheros` | Lista los ficheros Python del repositorio | Solo lectura | Repositorio |
| `leer_fichero` | Lee un fichero del repositorio | Solo lectura | Repositorio |
| `comprobar_estilo` | Revisa código Python contra guía de estilo | Solo lectura | Repositorio |
| `ejecutar_pruebas` | Ejecuta pruebas unitarias en un entorno aislado | Solo lectura | Repositorio |
| `calcular_tarifa` | Calcula el precio de un envío | Solo lectura | Código actual |

## 4. Bucle

- Máximo de pasos: **6**
- Termina cuando: **el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle**
- Si una herramienta falla: **el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica**

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Al ejecutar pruebas | Confirmar si se desea ejecutar las pruebas propuestas | Pregunta al modelo si desea continuar |
| Al proponer cambios de estilo | Aceptar o rechazar sugerencias de estilo | Mensaje de confirmación del modelo |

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