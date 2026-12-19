1) Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| Política de infraestructura | Markdown | ~718 | Periódica (v5.0, 2026-06-10) | Interno | RAG |
| Catálogo de módulos Terraform | Markdown | ~779 | Periódica (v2026.11, 2026-11-02) | Interno | RAG |
| Procedimiento de gestión de cambios | Markdown | ~472 | Periódica (v3.3, 2026-02-11) | Interno | RAG |
| Política de seguridad | Markdown | No facilitado | No facilitado | No facilitado | No facilitado |

2) Diagrama Mermaid

```mermaid
flowchart TD
    A[Fuentes documentales] --> B[Ingesta: chunking por secciones]
    B --> C[Índice vectorial]
    D[Petición del usuario] --> E[Consulta RAG]
    C --> E
    E --> F[Contexto recuperado]
    F --> G[Agente]
    H[Herramientas: catálogo, costes, validación] --> G
    G --> I[Propuesta de recursos]
    I --> J[Validación contra política]
    J --> K[Estimación de coste]
    K --> L[Generación de Terraform]
    L --> M[Solicitud de cambio]
    M --> N[Aprobación humana]
    N --> O[Pipeline aplica cambios]
```

3) Resultados de la prueba de concepto

- E2-01: Recupera política de costes, módulo postgres_gestionado y red_base. Falta el módulo vm_linux para las dos máquinas t3.medium.
- E2-02: Recupera almacenamiento/red y costes, pero no la política de seguridad ni la clasificación de datos; el bucket público está prohibido.
- E2-03: Recupera vm_linux, costes y cómputo. Falta la aprobación de la Oficina de Arquitectura para instancias con GPU.
- E2-04: Recupera cluster_k8s, costes y red_base. Falta postgres_gestionado para la base de datos.
- E2-05: Recupera política de uso de IA y onboarding, pero no la política de infraestructura ni el catálogo; la petición es ambigua.