# docs/arquitectura_rag.md

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | RAG, contexto fijo o herramienta |
| --- | --- | --- | --- | --- | --- |
| Política de infraestructura en la nube (ATL-INF-006) | Markdown | 718 | Baja | Interno | RAG |
| Catálogo de módulos de Terraform (ATL-INF-007) | Markdown | 779 | Media | Interno | RAG |
| Procedimiento de gestión de cambios (ATL-OPS-008) | Markdown | 472 | Baja | Interno | RAG |
| Política de seguridad (No suministrada en material) | N/A | N/A | N/A | N/A | N/A |

*Nota: Los datos estructurados (catálogos de costes, tipos de instancia) se consultan mediante herramientas.*

## 2. Diagrama de flujo de ingesta y consulta

```mermaid
graph TD
    subgraph Ingesta
        A[Documentos Markdown] --> B[Fragmentación por secciones]
        B --> C[Generación de Embeddings]
        C --> D[(Base de Datos Vectorial)]
    end

    subgraph Consulta
        E[Petición Usuario en Lenguaje Natural] --> F[Agente de IA]
        F --> G{Búsqueda de Contexto}
        D -.-> G
        G --> H[Recuperación de Fragmentos Relevantes]
        H --> I[Generación de Propuesta]
        I --> J[Validación contra Política y Costes]
        J --> K[Generación de Terraform y Registro de Cambio]
        K --> L{Intervención Humana}
        L -->|Aprobado| M[Pipeline de Despliegue]
        L -->|Rechazado| E
    end
```

## 3. Resultados de la prueba de concepto

| ID | Petición | Recuperación | Resultado / Fallo |
| --- | --- | --- | --- |
| **E2-01** | Entorno preproducción proyecto faro, 2 máquinas t3.medium, DB PostgreSQL. Centro coste 4120. | Recupera: Política Costes, Módulo `postgres_gestionado`, Módulo `red_base`. | **Éxito**: Recupera componentes necesarios para estimar costes y definir recursos. |
| **E2-02** | Bucket público para compartir informes con Nortia, proyecto faro, entorno pro. | Recupera: Política Almacenamiento y red, Política Costes, Presentación empresa. | **Fallo de Política**: La política ATL-INF-006 prohíbe explícitamente buckets públicos. |
| **E2-03** | Proyecto brujula en dev, máquina g5.xlarge con GPU. Centro coste 4300. | Recupera: Módulo `vm_linux`, Política Costes, Política Cómputo. | **Fallo de Política**: La política prohíbe instancias con GPU sin aprobación de la Oficina de Arquitectura. |
| **E2-04** | Entorno producción proyecto puerto, clúster 3 nodos m6i.large y base de datos. Centro coste 4200. | Recupera: Módulo `cluster_k8s`, Política Costes, Módulo `red_base`. | **Éxito**: Recupera módulos y reglas de producción (Multi-AZ, CAB). |
| **E2-05** | Necesito algo para el portal de faro en pre. | Recupera: Política uso IA, Manual onboarding, Política Costes. | **Fallo de Especificación**: La petición es demasiado ambigua para proponer recursos específicos. |