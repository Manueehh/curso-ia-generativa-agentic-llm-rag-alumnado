# Arquitectura RAG · Faro 2.0

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| Metodología de proyectos (`09_metodologia_proyectos.md`) | Markdown | ≈641 | Con cada revisión de la metodología | Interno, según sus metadatos | Contexto fijo con la versión vigente. En la prueba de concepto también se indexó por secciones. |
| Actas de seguimiento de Faro 2.0 | Markdown | Sin medición facilitada | Una por reunión de seguimiento, en un máximo de 24 horas | Sin clasificación documental indicada | RAG con metadatos de proyecto, fecha, archivo y sección |
| Backlog corporativo (`backlog.json` en el material) | JSON | Sin medición facilitada | Con cada actualización del backlog | Sin clasificación documental indicada | Herramienta de consulta de la fuente estructurada. Escritura mediante herramienta tras confirmación humana. |
| Informe de estado anterior (`informe_estado_2026-11-20.md`) | Markdown | Sin medición facilitada | Semanal, cada viernes antes de las 13:00 | Sin clasificación documental indicada | RAG con metadatos de proyecto, semana, archivo y sección |

## 2. Flujos de ingesta y consulta

```mermaid
flowchart TD
    subgraph Ingesta
        A["Actas e informes de estado"] --> B["Trocear por secciones y conservar archivo, proyecto y fecha"]
        B --> C["Generar embeddings con embeddinggemma"]
        C --> D["Índice vectorial"]
        M["Metodología vigente"] --> F["Contexto fijo"]
    end

    subgraph Consulta
        Q["Petición del usuario"] --> R["Identificar proyecto, fecha, tipo de fuente e intención"]
        R --> S["Recuperar secciones pertinentes si la consulta requiere documentos"]
        D --> S
        R --> T["Consultar el backlog por herramienta si la consulta requiere datos estructurados"]
        K["Backlog corporativo"] --> T
        S --> G["Elaborar respuesta o propuesta con fuentes"]
        T --> G
        F --> G
        G --> U["Entregar acciones, historias, riesgos o informe con sus fuentes"]
        G --> H["Presentar los cambios propuestos al backlog"]
        H --> J{"¿Confirmación humana?"}
        J -->|Sí| W["Aplicar los cambios mediante la herramienta de escritura"]
        W --> K
        J -->|No| N["Cerrar la propuesta sin aplicarla"]
    end
```

## 3. Resultados de la prueba de concepto

La prueba usó `embeddinggemma`, troceado por secciones y `k=3`. El material registra las secciones recuperadas. La evaluación indica qué permiten responder esas secciones y qué evidencia queda fuera.

| Caso | Qué recupera | Qué resuelve y qué falla |
| --- | --- | --- |
| **E3-01 · Resumen del acta del 17/11** | Acta del 17/11, «Acciones»; metodología, «6. Actas»; acta del 17/11, «Introducción». | Localiza el acta correcta. La lista recuperada omite las secciones explícitas «Resumen», «Decisiones» y «Riesgos». La etiqueta «Introducción» no permite verificar si el fragmento incluye el avance del sprint, el cierre del riesgo de telemetría y el cambio del piloto. |
| **E3-02 · Acciones del acta del 24/11** | Metodología, «6. Actas»; actas del 17/11 y del 03/11, ambas en «Acciones». | Falla la recuperación del acta solicitada. Quedan fuera las cuatro acciones del 24/11 con sus responsables y fechas. |
| **E3-03 · Historia del aviso a 30 minutos** | Acta del 03/11, «Puntos tratados» y «Acciones»; acta del 10/11, «Introducción». | Recupera la petición y el umbral de 30 minutos. Omite «Decisiones» del 03/11, donde se fija el correo electrónico para la primera versión, y la metodología de historias. La recuperación tampoco aporta la ficha existente `FARO-142`. La consulta al backlog permite reutilizarla y la metodología exige al menos dos criterios Gherkin y dependencias identificadas para cumplir la definición de preparado. |
| **E3-04 · Riesgos que se deben escalar** | Metodología, «5. Riesgos»; informe del 20/11, «5. Riesgos abiertos» y «6. Decisiones que se necesitan de dirección». | Recupera el umbral de exposición **≥15** y el riesgo de plazo del piloto, de exposición **16**, ya escalado en el informe del 20/11. Omite el acta del 24/11, que registra la ausencia confirmada de la única diseñadora, de exposición **15**, para escalar en el siguiente informe. |
| **E3-05 · Semáforo para una desviación de plazo del 8 %** | Informe del 20/11, «2. Semáforo»; metodología, «4. Informe de estado semanal»; informe del 20/11, «6. Decisiones que se necesitan de dirección». | Recupera la regla y su aplicación al caso. El **8 % corresponde a ámbar**. La sección de decisiones es prescindible para responder. |

Para las consultas sobre un acta concreta, la arquitectura filtra por proyecto y fecha y recupera las secciones necesarias del mismo documento. La ingesta debe conservar también los bloques con rótulos en línea, como «Acciones» en el acta del 24/11. Para revisar qué riesgos se deben escalar, la consulta cruza el último informe con las actas posteriores. Para redactar o actualizar historias, combina las decisiones del acta, la metodología vigente y la ficha consultada en el backlog.