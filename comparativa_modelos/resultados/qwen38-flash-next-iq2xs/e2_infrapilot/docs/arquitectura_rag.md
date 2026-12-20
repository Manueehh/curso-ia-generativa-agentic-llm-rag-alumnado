# docs/arquitectura_rag.md

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | Estrategia de acceso |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Política de infraestructura en la nube (ATL-INF-006) | Markdown | ~718 | Baja (versionado) | Interno | RAG |
| Catálogo de módulos de Terraform aprobados (ATL-INF-007) | Markdown | ~779 | Media (actualizaciones de versión) | Interno | Herramienta (datos estructurados) |
| Procedimiento de gestión de cambios (ATL-OPS-008) | Markdown | ~472 | Baja (versionado) | Interno | RAG |
| Política de seguridad | No facilitado | N/A | N/A | N/A | N/A |

*Nota: La política de seguridad no se incluye en el material facilitado para esta prueba de concepto.*

## 2. Diagrama de flujos

```mermaid
graph TD
    subgraph Ingesta
        A[Documentos Fuente] --> B{Tipo de dato?}
        B -->|Texto normativo| C[Chunking + Embedding]
        B -->|Datos estructurados<br/>Catálogo/Costes| D[Base de datos indexada]
        C --> E[Vector Store]
        D --> F[API de Herramientas]
    end

    subgraph Consulta
        G[Petición Usuario<br/>Lenguaje Natural] --> H[Agente R2 InfraPilot]
        H --> I{¿Requiere<br/>normativa?}
        I -->|Sí| J[Recuperación Semántica<br/>Vector Store]
        I -->|No| K[Recuperación Exacta<br/>Herramientas]
        
        J --> L[Contexto Normativo]
        K --> M[Contexto Técnico/Costes]
        
        L --> N[Generación Propuesta]
        M --> N
        
        N --> O[Validación contra Política]
        O --> P[Generación Terraform + Registro Cambio]
        
        P --> Q{Intervención Humana}
        Q -->|Aprobación| R[Pipeline de Despliegue]
        Q -->|Rechazo| S[Fin del flujo]
    end

    style Q fill:#f9f,stroke:#333,stroke-width:2px
    style R fill:#ccf,stroke:#333,stroke-width:2px
```

## 3. Resultados de la prueba de concepto

A continuación se analiza el rendimiento del sistema de recuperación (embeddinggemma, k=3) sobre los casos de prueba definidos:

| Caso | Petición | Recuperación Esperada vs. Real | Análisis del Resultado |
| :--- | :--- | :--- | :--- |
| **E2-01** | Entorno `pre` para `faro`, 2x `t3.medium`, PostgreSQL. | **Recuperado:** Costes (06), Postgres (07), Red (07). | **Éxito.** El sistema identifica correctamente los módulos necesarios y las restricciones de coste para el entorno `pre`. |
| **E2-02** | Bucket público para informes, `pro`. | **Recuperado:** Almacenamiento (06), Costes (06), Proyectos (01). | **Éxito en detección de riesgo.** Recupera la política que prohíbe buckets públicos (Sección 7 de ATL-INF-006), permitiendo al agente rechazar la solicitud o proponer una alternativa segura. |
| **E2-03** | Máquina `g5.xlarge` (GPU) para `brujula` en `dev`. | **Recuperado:** VM Linux (07), Costes (06), Cómputo (06). | **Éxito en validación.** Recupera la sección de Cómputo (Sección 5 de ATL-INF-006) que prohíbe instancias con GPU sin aprobación de la Oficina de Arquitectura, y el catálogo que no incluye `g5.xlarge` como tipo estándar. |
| **E2-04** | Producción para `puerto`, clúster K8s 3 nodos `m6i.large`, DB. | **Recuperado:** Cluster K8s (07), Costes (06), Red (07). | **Éxito parcial.** Recupera los módulos y costes, pero la recuperación de la sección de Costes (Sección 8 de ATL-INF-006) es crítica para determinar que `pro` requiere aprobación del CAB. El sistema debe correlacionar el coste estimado con la política de umbrales. |
| **E2-05** | "Necesito algo para el portal de faro en pre". | **Recuperado:** Formación (03), Onboarding (12), Costes (06). | **Fallo.** La petición es demasiado ambigua. El sistema recupera documentos irrelevantes (formación, onboarding) porque no hay suficientes datos semánticos para mapear "portal" a una infraestructura concreta. Se requiere un paso de clarificación por parte del agente antes de la recuperación. |

**Conclusión de la PoC:**
El sistema R2 InfraPilot demuestra capacidad para recuperar normativas restrictivas (prohibiciones de GPU, buckets públicos) y datos técnicos del catálogo. Sin embargo, falla ante peticiones ambiguas (E2-05), lo que confirma la necesidad de un módulo de "recogida de datos faltantes" antes de ejecutar la búsqueda semántica. Los datos estructurados del catálogo (costes, tipos de instancia) se manejan mejor como herramientas de consulta exacta que como texto plano en el contexto de RAG para evitar alucinaciones en cifras.