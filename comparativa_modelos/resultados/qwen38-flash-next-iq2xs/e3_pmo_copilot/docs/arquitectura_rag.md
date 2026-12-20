# Arquitectura RAG · Asistente PMO Faro 2.0

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | Estrategia de acceso |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `09_metodologia_proyectos.md` | Markdown | ~641 | Baja (versionado) | Interno | **Contexto fijo** (Reglas de negocio y DoR/DoD) |
| `2026-11-03_seguimiento_faro2.md` | Markdown | N/D | Alta (nuevas actas) | Interno | **RAG** (Semántico) |
| `2026-11-10_seguimiento_faro2.md` | Markdown | N/D | Alta (nuevas actas) | Interno | **RAG** (Semántico) |
| `2026-11-17_seguimiento_faro2.md` | Markdown | N/D | Alta (nuevas actas) | Interno | **RAG** (Semántico) |
| `2026-11-24_seguimiento_faro2.md` | Markdown | N/D | Alta (nuevas actas) | Interno | **RAG** (Semántico) |
| `backlog.json` | JSON | N/D | Muy alta (diario) | Interno | **Herramienta** (Consulta estructurada) |
| `informe_estado_2026-11-20.md` | Markdown | N/D | Semanal | Interno | **RAG** (Semántico) |

## 2. Flujos de ingesta y consulta

```mermaid
graph TD
    subgraph Ingesta
        A[Actas .md] --> B[Chunking & Embedding]
        B --> C[(Vector Store)]
        D[Backlog .json] --> E[Base de Datos Estructurada]
        F[Metodología .md] --> G[Contexto Fijo / System Prompt]
    end

    subgraph Consulta
        H[Pregunta Usuario] --> I{Tipo de Query}
        I -->|Semántica| J[Retrieval Vector Store]
        I -->|Estructurada| K[Herramienta: Query Backlog]
        J --> L[LLM + Contexto Fijo]
        K --> L
        L --> M[Respuesta Generada]
    end

    subgraph Intervención Humana
        M --> N{¿Cambio en Backlog?}
        N -->|Sí| O[Propuesta de Cambio]
        O --> P[Revisión PMO]
        P -->|Aprobado| Q[Update Backlog]
        P -->|Rechazado| R[Descartar]
        N -->|No| S[Entrega Final]
    end

    Q --> E
```

## 3. Resultados de la prueba de concepto

| ID | Pregunta | Recuperación (Top-k) | Análisis de Fallo/Éxito |
| :--- | :--- | :--- | :--- |
| **E3-01** | Resume el acta del 17 de noviembre en tres líneas. | `2026-11-17...` (Acciones, Intro), `09_metodologia...` (Actas) | **Éxito parcial.** Recupera el documento correcto, pero la sección "Acciones" no contiene el resumen narrativo completo (decisiones/riesgos). El modelo debe inferir el resumen de la "Introducción" o "Resumen" si existe, o de todo el doc. |
| **E3-02** | Extrae las acciones del acta del 24 de noviembre con responsable y fecha. | `09_metodologia...` (Actas), `2026-11-17...` (Acciones), `2026-11-03...` (Acciones) | **Fallo.** No recupera `2026-11-24_seguimiento_faro2.md`. El chunking o el embedding no han capturado la fecha "24/11" o el título correctamente para esta query específica. |
| **E3-03** | Convierte en historia de usuario la petición de Nortia del aviso a 30 minutos. | `2026-11-03...` (Puntos tratados, Acciones), `2026-11-10...` (Intro) | **Éxito.** Recupera la fuente original de la petición (acta del 3) y el contexto de seguimiento. Permite generar la HU con los criterios de aceptación implícitos en el texto. |
| **E3-04** | ¿Qué riesgos hay que escalar a dirección? | `09_metodologia...` (Riesgos), `informe_estado...` (Riesgos, Decisiones) | **Éxito.** Combina la regla de negocio (exposición ≥ 15) con los datos del informe actual. El informe ya marca el riesgo de plazo (exposición 16) como escalado. |
| **E3-05** | ¿Qué color de semáforo corresponde a una desviación de plazo del 8 %? | `informe_estado...` (Semáforo), `09_metodologia...` (Informe), `informe_estado...` (Decisiones) | **Éxito.** Recupera la tabla de criterios de la metodología y el ejemplo aplicado en el informe. La respuesta es "Ámbar" (entre 5% y 15%). |