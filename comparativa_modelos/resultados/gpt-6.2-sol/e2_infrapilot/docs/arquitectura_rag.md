# Arquitectura RAG de InfraPilot

## Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | ---: | --- | --- | --- |
| Política de infraestructura en la nube (ATL-INF-006, v5.0) | Markdown | ~718 | No indicada | Interno | RAG para recuperar las reglas aplicables por sección. |
| Catálogo de módulos de Terraform aprobados (ATL-INF-007, v2026.11) | Markdown con tablas y HCL | ~635 | No indicada | Interno | RAG para las descripciones. Herramienta para consultar los datos estructurados de módulos, versiones, variables y costes. |
| Procedimiento de gestión de cambios (ATL-OPS-008, v3.3) | Markdown | ~472 | No indicada | Interno | RAG para consultar aprobaciones, plazos, ventanas y requisitos de la solicitud. |
| Política de seguridad | No facilitado | No facilitado | No indicada | No facilitada | Pendiente de incorporar cuando se facilite. Las reglas de seguridad disponibles se recuperan de ATL-INF-006. |

El contexto fijo define el papel del asistente, la recogida de datos faltantes y el límite de ejecución. El asistente prepara el Terraform y la solicitud. El pipeline aplica el cambio tras la revisión o aprobación humana que corresponda.

## Flujos de ingesta y consulta

```mermaid
flowchart TD
    subgraph Ingesta
        A["Documentos disponibles"] --> B["Troceado por secciones con metadatos de fuente y versión"]
        B --> C["Embeddings con embeddinggemma"]
        C --> D["Índice vectorial"]
        E["Tablas del catálogo"] --> F["Catálogo estructurado"]
    end

    subgraph Consulta
        G["Petición en lenguaje natural"] --> H["Identificar proyecto, entorno y recursos"]
        H --> I{"¿Faltan datos para definir la propuesta?"}
        I -->|Sí| J["Pedir los datos al solicitante"]
        J --> H
        I -->|No| K["Recuperar secciones relevantes"]
        D --> K
        I -->|No| L["Herramienta de consulta del catálogo"]
        F --> L
        K --> M["Validar la propuesta contra la política"]
        L --> M
        M --> N{"¿La propuesta es conforme?"}
        N -->|No| O["Explicar el bloqueo y tramitar la excepción si procede"]
        N -->|Sí| P["Estimar el coste y generar Terraform"]
        P --> Q["Herramienta de registro de solicitudes"]
        Q --> R["Intervención humana: revisión del plan y aprobación según corresponda"]
        R -->|Cambio autorizado| S["El pipeline aplica el cambio"]
    end
```

## Resultados de la prueba de concepto

La prueba usó `embeddinggemma`, troceado por secciones y `k=3`. Los resultados muestran qué secciones recuperó el buscador. El material solo aporta resultados de recuperación.

| Caso | Secciones recuperadas | Qué falla |
| --- | --- | --- |
| E2-01 · Faro `pre`, dos `t3.medium` y PostgreSQL | ATL-INF-006 §8 Costes. ATL-INF-007 `postgres_gestionado` v3.1.0 y `red_base` v2.3.0. | Falta `vm_linux` v1.8.1, que aporta los parámetros y el coste de las dos máquinas. Tampoco se recuperan las etiquetas obligatorias. La petición omite el correo del responsable. |
| E2-02 · Bucket público para Nortia, Faro `pro` | ATL-INF-006 §7 Almacenamiento y red y §8 Costes. `01_presentacion_empresa.md`, Proyectos estratégicos 2026. | La sección de almacenamiento permite detectar la prohibición del acceso público. Falta `bucket_privado` v1.4.2 para proponer una opción privada del catálogo. La presentación de empresa no aporta una configuración de acceso. |
| E2-03 · Brújula `dev`, `g5.xlarge` con GPU | ATL-INF-007 `vm_linux` v1.8.1. ATL-INF-006 §8 Costes y §5 Cómputo. | La recuperación identifica que el tipo requiere aprobación de la Oficina de Arquitectura. El catálogo aportado carece de precio para `g5.xlarge`, por lo que queda pendiente estimar el coste solicitado. |
| E2-04 · Puerto `pro`, clúster de tres `m6i.large` y base de datos | ATL-INF-007 `cluster_k8s` v4.0.0 y `red_base` v2.3.0. ATL-INF-006 §8 Costes. | Faltan `postgres_gestionado` v3.1.0, las reglas de base de datos de producción y ATL-OPS-008. La recuperación permite identificar el CAB, pero deja sin cubrir la configuración de PostgreSQL, su coste y los requisitos de la solicitud de cambio. |
| E2-05 · Portal de Faro `pre` | `03_politica_uso_ia.md`, §5 Formación. `12_manual_onboarding.md`, Acceso a Faro-IA. ATL-INF-006 §8 Costes. | Dos resultados se refieren a formación o acceso a Faro-IA y el tercero solo aporta el umbral de aprobación. La petición requiere aclarar qué necesita el portal antes de seleccionar módulos o estimar el coste. |