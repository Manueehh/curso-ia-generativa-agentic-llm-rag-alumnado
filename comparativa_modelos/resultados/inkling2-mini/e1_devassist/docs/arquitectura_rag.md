1) Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| Guía de estilo de Python (`04_guia_estilo_python.md`) | Markdown | ~765 | Baja (versión 3.2, 2026-02-20) | Interno | RAG |
| Arquitectura de referencia (`05_arquitectura_referencia.md`) | Markdown | ~581 | Baja (versión 2.4, 2026-04-02) | Interno | RAG |
| Código de `tarifas/` (`calculo.py`, `descuentos.py`) | Python | No especificado | Media (código heredado, sin tests) | Interno | Herramienta (lectura de ficheros + ejecución) |
| Procedimiento de cambios (`08_procedimiento_gestion_cambios.md`) | Markdown | ~472 | Baja (versión 3.3, 2026-02-11) | Interno | RAG |

Nota: los tamaños de los ficheros de código no están especificados en el material; se indica "No especificado".

2) Diagrama Mermaid

```mermaid
flowchart TD
    A[Fuentes] --> B[Ingesta]
    B --> C[Índice vectorial RAG]
    B --> D[Contexto fijo]
    B --> E[Herramientas]
    C --> F[Consulta]
    D --> F
    E --> F
    F --> G[Respuesta]
    G --> H{¿Punto de intervención humana?}
    H -->|Sí| I[Revisión humana]
    H -->|No| J[Entrega]
    I --> J
```

3) Resultados de la prueba de concepto

- E1-01: recupera la sección de importes y el ejemplo, pero también recupera una sección de costes de infraestructura cloud no relacionada (06_politica_infraestructura_cloud.md › 8. Costes).
- E1-02: recupera la sección de herramientas y la de control de versiones, pero también recupera una sección de costes de infraestructura cloud no relacionada.
- E1-03: recupera tipos/documentación, introducción y nombres, pero no la sección de importes/cálculos monetarios ni la de errores/registro, que son críticas para revisar `calc`.
- E1-04: recupera la sección de pruebas, pero también recupera una sección de costes de infraestructura cloud no relacionada y la de herramientas.
- E1-05: recupera la sección de pruebas, pero también recupera secciones de catálogo de módulos Terraform no relacionadas.

Fallas principales: recuperación de secciones irrelevantes (costes de infraestructura cloud, catálogo de módulos Terraform) y omisión de secciones críticas para la tarea (importes/cálculos monetarios, errores/registro).