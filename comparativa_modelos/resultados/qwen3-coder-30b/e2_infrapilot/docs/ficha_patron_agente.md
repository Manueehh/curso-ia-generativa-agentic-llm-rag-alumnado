# Ficha de patrón del agente · Asistente para el equipo de Plataforma

## 1. Objetivo en una frase

El asistente ayuda a los miembros del equipo de Plataforma a crear entornos en lenguaje natural, recogiendo los datos necesarios, proponiendo recursos aprobados, validando la propuesta, estimando el coste, generando Terraform y registrando la solicitud de cambio para aprobación.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No permite estructurar el proceso ni manejar interacciones complejas |
| Workflow fijo (pasos en código) | No | No permite adaptación a peticiones variables ni retroalimentación |
| Enrutador (clasifica y deriva) | No | No cubre la necesidad de procesamiento secuencial de una petición completa |
| Agente con herramientas (ReAct) | Sí | Permite interacción con herramientas y toma de decisiones basada en resultados |
| Planificar-ejecutar | Sí | Permite planificar acciones y ejecutarlas paso a paso, ideal para este flujo |
| Multiagente | No | No es necesario para este flujo de trabajo único |

**Patrón elegido:** *Agente con herramientas (ReAct)* **porque** permite al agente interactuar con las herramientas disponibles para resolver una petición compleja y dinámica, siguiendo un flujo de pensamiento y acción. **No elegimos uno más simple porque** el flujo requiere múltiples pasos de validación, cálculo y generación, que no se pueden resolver con un prompt único ni con un workflow fijo.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `consultar_catalogo` | Devuelve módulos aprobados con costes | Solo lectura | Catálogo de módulos |
| `estimar_coste` | Calcula el coste mensual de recursos | Solo lectura | Catálogo de módulos |
| `validar_peticion` | Valida una petición contra la política | Solo lectura | Política de infraestructura |
| `generar_terraform` | Genera el código Terraform de una petición validada | Solo lectura | Catálogo de módulos |
| `registrar_solicitud_cambio` | Registra una solicitud pendiente de aprobación | Con efectos | Sistema de gestión de cambios |

## 4. Bucle

- Máximo de pasos: **6**
- Termina cuando: **el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle**
- Si una herramienta falla: **el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica**

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Al final del proceso | Confirmar o rechazar la generación de la solicitud de cambio | Mensaje de confirmación al final del flujo |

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