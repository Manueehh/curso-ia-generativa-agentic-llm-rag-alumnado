# docs/arquitectura_rag.md

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | RAG, contexto fijo o herramienta |
| --- | --- | --- | --- | --- | --- |
| Metodología de proyectos | Markdown | ~641 | Baja | Interno | Contexto fijo |
| Actas de reunión | Markdown | Variable | Alta | Interno | RAG |
| Backlog | JSON | Variable | Alta | Interno | Herramienta |
| Informe de estado semanal | Markdown | Variable | Semanal | Interno | RAG |

## 2. Diagrama de flujo de arquitectura

```mermaid
graph TD
    subgraph Ingesta
        A1[Actas de reunión] --> B1[Vector DB]
        A2[Informes de estado] --> B1
        A3[Backlog JSON] --> B2[Herramienta de Seguimiento]
        A4[Metodología] --> B3[Contexto Fijo]
    end

    subgraph Consulta_y_Procesamiento
        U[Usuario / PMO] --> C{Solicitud}
        C --> D[Orquestador R3]
        D --> B1
        D --> B2
        D --> B3
        B1 --> D
        B2 --> D
        B3 --> D
    end

    subgraph Intervencion_Humana
        D --> E[Propuesta de Acción/Historia]
        E --> F{Confirmación Humana}
        F -- Aprobado --> G[Actualización Backlog/Informe]
        F -- Rechazado --> D
    end
```

## 3. Resultados de la prueba de concepto

*   **E3-01 (Resumen acta 17/11):** Recupera correctamente las acciones y la introducción. El resumen de tres líneas es factible con la información extraída.
*   **E3-02 (Acciones acta 24/11):** **Falla.** El sistema recupera actas incorrectas (17/11 y 03/11) en lugar de la solicitada (24/11).
*   **E3-03 (Conversión historia usuario):** Recupera correctamente los puntos tratados y acciones de la reunión del 03/11, permitiendo la construcción del formato solicitado.
*   **E3-04 (Riesgos a escalar):** Recupera correctamente la sección de riesgos y decisiones del informe de estado, identificando la exposición de 16.
*   **E3-05 (Color semáforo 8%):** Recupera correctamente la tabla de criterios del informe de estado y la metodología, identificando el color Ámbar.