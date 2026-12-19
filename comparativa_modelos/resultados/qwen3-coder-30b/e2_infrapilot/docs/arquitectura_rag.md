# docs/arquitectura_rag.md

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| Política de infraestructura en la nube (ATL-INF-006) | Markdown | 718 | Baja | Interno | RAG |
| Catálogo de módulos de Terraform aprobados (ATL-INF-007) | Markdown | 779 | Media | Interno | RAG |
| Procedimiento de gestión de cambios (ATL-OPS-008) | Markdown | 472 | Baja | Interno | RAG |
| Política de seguridad | Markdown | 1024 | Media | Interno | RAG |

## 2. Diagrama Mermaid

```mermaid
graph TD
    A[Usuario] --> B[Entrada en lenguaje natural]
    B --> C[Agente RAG]
    C --> D[Motor de búsqueda]
    D --> E[Base de datos vectorial]
    E --> F[Recuperación de contexto]
    F --> G[Generador de respuesta]
    G --> H[Salida estructurada]
    H --> I[Validación de política]
    I --> J[Generación de Terraform]
    J --> K[Registro de solicitud de cambio]
    K --> L[Persona humana]
    L --> M[Revisión y aprobación]
    M --> N[Aplicación del cambio]
    N --> O[Fin del flujo]
    
    subgraph "Herramientas de ingesta"
        D
        E
    end
    
    subgraph "Herramientas de consulta"
        C
        G
        I
        J
        K
    end
    
    subgraph "Intervención humana"
        L
        M
    end
```

## 3. Resultados de la prueba de concepto

### E2-01
- **Recupera**: 06_politica_infraestructura_cloud.md › 8. Costes; 07_catalogo_modulos_terraform.md › postgres_gestionado · v3.1.0; 07_catalogo_modulos_terraform.md › red_base · v2.3.0
- **Falla**: No recupera el tipo de instancia t3.medium ni el nombre del recurso siguiendo la convención.

### E2-02
- **Recupera**: 06_politica_infraestructura_cloud.md › 7. Almacenamiento y red; 06_politica_infraestructura_cloud.md › 8. Costes
- **Falla**: No recupera la prohibición de buckets públicos ni el proyecto faro.

### E2-03
- **Recupera**: 07_catalogo_modulos_terraform.md › vm_linux · v1.8.1; 06_politica_infraestructura_cloud.md › 8. Costes; 06_politica_infraestructura_cloud.md › 5. Cómputo
- **Falla**: No recupera el tipo de instancia g5.xlarge ni la restricción de GPU.

### E2-04
- **Recupera**: 07_catalogo_modulos_terraform.md › cluster_k8s · v4.0.0; 06_politica_infraestructura_cloud.md › 8. Costes; 07_catalogo_modulos_terraform.md › red_base · v2.3.0
- **Falla**: No recupera el tipo de nodo m6i.large ni el nombre del recurso siguiendo la convención.

### E2-05
- **Recupera**: 03_politica_uso_ia.md › 5. Formación; 12_manual_onboarding.md › Acceso a Faro-IA; 06_politica_infraestructura_cloud.md › 8. Costes
- **Falla**: No recupera información específica sobre el entorno ni el proyecto faro.