1) Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| Metodología de proyectos (`09_metodologia_proyectos.md`) | Markdown | ~641 | Baja (versión 4.2, 2026-01-30) | Interno | Contexto fijo (reglas estables) |
| Actas de seguimiento (`2026-11-03`, `2026-11-10`, `2026-11-17`, `2026-11-24`) | Markdown | No especificado | Alta (semanal) | Interno | RAG |
| Backlog (`backlog.json`) | JSON | No especificado | Alta (diaria/semanal) | Interno | Herramienta (consulta estructurada) |
| Informe de estado anterior (`informe_estado_2026-11-20.md`) | Markdown | No especificado | Semanal | Interno | RAG |

2) Diagrama Mermaid

```mermaid
flowchart TD
    A[Fuentes] --> B[Ingesta]
    B --> C[Índice RAG]
    B --> D[Herramienta de backlog]
    C --> E[Consulta RAG]
    D --> E
    E --> F[Asistente PMO]
    F --> G[Punto de intervención humana]
    G --> H[Salida]
```

3) Resultados de la prueba de concepto

- E3-01: Recupera acciones y metodología de actas; falla en resumir el acta del 17/11 en tres líneas (no recupera el resumen).
- E3-02: Recupera metodología de actas y acciones de actas anteriores; falla en extraer las acciones del acta del 24/11 (responsable y fecha).
- E3-03: Recupera puntos tratados y acciones del acta del 3/11; falla en convertir la petición de Nortia del aviso a 30 minutos en historia de usuario.
- E3-04: Recupera metodología de riesgos y riesgos abiertos del informe; falla en identificar qué riesgos hay que escalar a dirección.
- E3-05: Recupera semáforo y metodología de informe; falla en responder qué color corresponde a una desviación del 8 %.