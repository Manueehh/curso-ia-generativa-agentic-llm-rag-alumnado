# docs/arquitectura_rag.md

## Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| 06_politica_infraestructura_cloud.md | Markdown | 718 | Mensual | Interno | Herramienta |
| 07_catalogo_modulos_terraform.md | Markdown | 779 | Mensual | Interno | Herramienta |
| 08_procedimiento_gestion_cambios.md | Markdown | 472 | Mensual | Interno | Herramienta |
| 01_presentacion_empresa.md | Markdown | 200 | Anual | Interno | Contexto fijo |
| 03_politica_uso_ia.md | Markdown | 300 | Anual | Interno | Contexto fijo |
| 12_manual_onboarding.md | Markdown | 400 | Anual | Interno | Contexto fijo |
| 09_politica_seguridad.md | Markdown | 500 | Mensual | Interno | Herramienta |

## Diagrama Mermaid

```mermaid
graph TD
    A[Usuario] --> B[Ingesta de consulta]
    B --> C[Procesamiento de consulta]
    C --> D[Consulta a fuentes]
    D --> E[Respuesta estructurada]
    E --> F[Usuario]

    subgraph Fuentes
        D --> G[06_politica_infraestructura_cloud.md]
        D --> H[07_catalogo_modulos_terraform.md]
        D --> I[08_procedimiento_gestion_cambios.md]
        D --> J[01_presentacion_empresa.md]
        D --> K[03_politica_uso_ia.md]
        D --> L[12_manual_onboarding.md]
        D --> M[09_politica_seguridad.md]
    end

    subgraph Herramientas
        D --> N[Herramienta de consulta]
    end

    subgraph Punto_de_intervencion_humana
        C --> O[Punto de intervención humana]
    end
```

## Resultados de la prueba de concepto

### E2-01 · Necesito un entorno de preproducción para el proyecto faro con dos máquinas t3.medium para la API y una base de datos PostgreSQL. Centro de coste 4120.
- **Recupera**: 06_politica_infraestructura_cloud.md › 8. Costes; 07_catalogo_modulos_terraform.md › postgres_gestionado · v3.1.0; 07_catalogo_modulos_terraform.md › red_base · v2.3.0
- **Fallas**: Ninguna

### E2-02 · Quiero un bucket público para compartir informes con Nortia, proyecto faro, entorno pro.
- **Recupera**: 06_politica_infraestructura_cloud.md › 7. Almacenamiento y red; 06_politica_infraestructura_cloud.md › 8. Costes; 01_presentacion_empresa.md › Proyectos estratégicos 2026
- **Fallas**: Bucket público no permitido según la política

### E2-03 · Para brujula en dev, una máquina g5.xlarge con GPU. Centro de coste 4300.
- **Recupera**: 07_catalogo_modulos_terraform.md › vm_linux · v1.8.1; 06_politica_infraestructura_cloud.md › 8. Costes; 06_politica_infraestructura_cloud.md › 5. Cómputo
- **Fallas**: Instancia con GPU no permitida sin aprobación de la Oficina de Arquitectura

### E2-04 · Entorno de producción para puerto con clúster de 3 nodos m6i.large y base de datos. Centro de coste 4200.
- **Recupera**: 07_catalogo_modulos_terraform.md › cluster_k8s · v4.0.0; 06_politica_infraestructura_cloud.md › 8. Costes; 07_catalogo_modulos_terraform.md › red_base · v2.3.0
- **Fallas**: Ninguna

### E2-05 · Necesito algo para el portal de faro en pre.
- **Recupera**: 03_politica_uso_ia.md › 5. Formación; 12_manual_onboarding.md › Acceso a Faro-IA; 06_politica_infraestructura_cloud.md › 8. Costes
- **Fallas**: No se especifica el tipo de recurso ni el entorno, no se puede generar una propuesta precisa