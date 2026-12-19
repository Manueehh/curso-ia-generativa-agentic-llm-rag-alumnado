# Ficha de patrón del agente · InfraPilot: Asistente de Solicitud de Entornos

## 1. Objetivo en una frase

El asistente ayuda al equipo de Plataforma a procesar peticiones de entornos en lenguaje natural, validándolas contra la política, estimando costes y generando el código Terraform necesario para registrar una solicitud de cambio pendiente de aprobación humana.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | Requiere múltiples pasos secuenciales (recoger datos, validar, calcular, generar código, registrar) que exceden la capacidad de una sola invocación sin estado. |
| Workflow fijo (pasos en código) | No | La entrada del usuario es lenguaje natural variable; se necesita inteligencia para extraer entidades y decidir qué herramientas llamar, no solo una secuencia rígida. |
| Enrutador (clasifica y deriva) | No | Aunque clasifica, el proceso requiere ejecución iterativa de herramientas y razonamiento intermedio (validación, cálculo) antes de la acción final. |
| Agente con herramientas (ReAct) | Sí | Permite al modelo alternar entre razonamiento (pensar qué falta, qué validar) y acción (llamar a herramientas de lectura y una de escritura) en un bucle controlado. |
| Planificar-ejecutar | No | El plan es dinámico y depende de los resultados de las herramientas (ej. si la validación falla, no se genera TF); el enfoque ReAct es más ágil para este flujo. |
| Multiagente | No | La complejidad no justifica la sobrecarga de coordinación entre múltiples agentes especializados; un solo agente con herramientas es suficiente. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite al modelo analizar la solicitud natural, identificar datos faltantes, consultar catálogos y políticas de forma iterativa, y finalmente ejecutar la acción de registro solo cuando todos los datos están completos y validados. **No elegimos uno más simple porque** una simple cadena de prompts no puede manejar la lógica condicional de validación contra políticas ni la extracción de entidades variables del lenguaje natural de forma fiable sin un bucle de razonamiento-acción.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en la documentación interna de Atlántica Logística (políticas, guías, procedimientos) y devuelve los fragmentos más relevantes numerados. | Solo lectura | Documentación de Atlántica |
| `consultar_catalogo` | Devuelve los módulos aprobados y sus costes. | Solo lectura | Catálogo de Recursos |
| `validar_peticion` | Valida una petición contra la política de infraestructura. | Solo lectura | Motor de Políticas |
| `calcular` | Calcula una expresión aritmética. | Solo lectura | Calculadora Interna |
| `estimar_coste` | Calcula el coste mensual de una lista de recursos. | Solo lectura | Motor de Costes |
| `generar_terraform` | Genera el código Terraform de una petición validada. | Solo lectura | Generador de Infraestructura |
| `registrar_solicitud_cambio` | Registra una solicitud pendiente de aprobación con resumen, TF, plan de marcha atrás y solicitante. | Con efectos | Sistema de Gestión de Cambios |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: se ha registrado la solicitud de cambio o se ha identificado un error crítico que impide continuar (ej. política no cumplida y no hay alternativa viable).
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica.

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Aprobación final | Aprueba o rechaza la solicitud de cambio generada. | Registro de solicitud de cambio pendiente de aprobación en el sistema. |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente InfraPilot]
    A -->|extrae datos| C[Consultar Catálogo]
    A -->|valida| P[Validar Política]
    A -->|calcula| E[Estimar Coste]
    A -->|genera| T[Generar Terraform]
    A -->|registra| S[Registrar Solicitud de Cambio]
    S --> H[Humano Aprueba]
    H -->|Aprobado| Fin[Proceso Completado]
    H -->|Rechazado| Fin
    A -->|devuelve info| U
```