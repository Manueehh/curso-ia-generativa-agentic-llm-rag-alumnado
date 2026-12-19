# docs/arquitectura_rag.md

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| 09_metodologia_proyectos.md | Markdown | ~641 | Baja (documentación corporativa) | Interno | Contexto fijo |
| Actas de seguimiento (2026-11-03 a 2026-11-24) | Markdown | Variable | Alta (semanal) | Interno | RAG |
| informe_estado_2026-11-20.md | Markdown | Variable | Baja (semanal) | Interno | RAG |
| backlog.json | JSON | Variable | Alta (diaria) | Interno | Herramienta |

## 2. Diagrama de flujos

```mermaid
graph TD
    subgraph "Ingesta y Almacenamiento"
        A[Actas de reunión] --> B[Vector Store]
        C[Informe de estado] --> B
        D[Metodología PMO] --> E[Contexto Fijo]
        F[Backlog JSON] --> G[Base de datos / API]
    end

    subgraph "Consulta y Procesamiento"
        H[Usuario / PMO Copilot] --> I{Tipo de consulta}
        I -->|Preguntas sobre metodología| E
        I -->|Preguntas sobre estado/acciones| B
        I -->|Datos estructurados del backlog| G
    end

    subgraph "Herramientas y Validación"
        G --> H
        B --> H
        H --> J[Generación de respuesta]
        J --> K{¿Cambio en Backlog?}
        K -->|Sí| L[Confirmación Humana]
        K -->|No| M[Entrega al usuario]
        L --> M
    end
```

## 3. Resultados de la prueba de concepto

**E3-01 · Resume el acta del 17 de noviembre en tres líneas.**
*   **Recupera:** Acta del 17/11 (Acciones, Introducción). Metodología (sección Actas).
*   **Resultado:** Correcto. Permite generar el resumen solicitado.

**E3-02 · Extrae las acciones del acta del 24 de noviembre con responsable y fecha.**
*   **Recupera:** Metodología (sección Actas), Acta del 17/11 (Acciones), Acta del 03/11 (Acciones).
*   **Falla:** No recupera el acta del 24/11. La consulta falla al no encontrar la fuente específica solicitada.

**E3-03 · Convierte en historia de usuario la petición de Nortia del aviso a 30 minutos.**
*   **Recupera:** Acta del 03/11 (Puntos tratados, Acciones), Acta del 10/11 (Introducción).
*   **Resultado:** Correcto. Proporciona la información necesaria para redactar la historia según la metodología.

**E3-04 · ¿Qué riesgos hay que escalar a dirección?**
*   **Recupera:** Metodología (sección Riesgos), Informe de estado (Riesgos abiertos, Decisiones).
*   **Resultado:** Correcto. Identifica correctamente el umbral de escalado (exposición >= 15) y los riesgos actuales.

**E3-05 · ¿Qué color de semáforo corresponde a una desviación de plazo del 8 %?**
*   **Recupera:** Informe de estado (Semáforo), Metodología (Informe de estado semanal), Informe de estado (Decisiones).
*   **Resultado:** Correcto. Permite determinar el color ámbar basándose en la tabla de criterios.