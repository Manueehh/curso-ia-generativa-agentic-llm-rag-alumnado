# docs/arquitectura_rag.md

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| Política de infraestructura en la nube (ATL-INF-006) | Markdown | ~718 | Baja (versiones puntuales) | Interno | Contexto fijo (políticas y reglas) |
| Catálogo de módulos de Terraform aprobados (ATL-INF-007) | Markdown | ~779 | Baja (versiones de módulos) | Interno | Contexto fijo (especificaciones técnicas) |
| Procedimiento de gestión de cambios (ATL-OPS-008) | Markdown | ~472 | Baja (procesos administrativos) | Interno | Contexto fijo (flujos de aprobación) |
| Política de seguridad (01_presentacion_empresa.md / 03_politica_uso_ia.md) | Markdown | Variable | Variable | Interno | Contexto fijo (normativas generales) |

*Nota: Los datos estructurados como listas de módulos, costes y variables se consultan mediante herramientas (funciones) que leen el catálogo, no mediante RAG semántico directo para evitar alucinaciones en tipos de datos.*

## 2. Diagrama de flujos

```mermaid
graph TD
    User[Usuario / Solicitante] -->|Petición en lenguaje natural| Agent[Agente R2 InfraPilot]
    
    subgraph "Procesamiento y Validación"
        Agent -->|Extraer entidades| Extractor[Extractor de Entidades]
        Extractor -->|Datos faltantes| User
        User -->|Datos faltantes| Agent
        Agent -->|Consulta catálogo| ToolCatalog[Tool: Catálogo Módulos]
        ToolCatalog -->|Especificaciones técnicas| Agent
        Agent -->|Validar contra política| PolicyCheck[Validador: Política ATL-INF-006]
        PolicyCheck -->|Resultado Validación| Agent
    end
    
    subgraph "Generación y Coste"
        Agent -->|Estimar coste| CostEstimator[Estimador de Costes]
        CostEstimator -->|Coste Total| Agent
        Agent -->|Generar Terraform| TFGenerator[Generador Terraform]
        TFGenerator -->|Código HCL| Agent
    end
    
    subgraph "Gestión de Cambios"
        Agent -->|Crear Solicitud de Cambio| ChangeRequest[Registro Solicitud de Cambio]
        ChangeRequest -->|Tipo: Estándar/Normal/Emergencia| CAB[Comité de Cambios / Pipeline]
        CAB -->|Aprobación Humana| Approval[Validación Humana]
        Approval -->|Aprobado| Pipeline[Pipeline de Despliegue]
        Pipeline -->|Aplicar Infraestructura| Cloud[AWS]
    end
    
    Agent -.->|No aplica cambios directamente| Cloud
```

## 3. Resultados de la prueba de concepto

### E2-01 · Entorno preproducción faro (API + DB)
- **Recupera correctamente:**
  - Política de costes (Sección 8): Identifica el límite de 800 € para `pre`.
  - Catálogo de módulos: Identifica `postgres_gestionado` y `red_base`.
- **Falla/Incompleto:**
  - No recupera explícitamente el módulo `vm_linux` para las dos máquinas de la API, aunque sí el de la base de datos.
  - No valida automáticamente la clase de la base de datos (`db.t3.medium` para pre) frente a la política sin intervención explícita del agente.

### E2-02 · Bucket público para informes
- **Recupera correctamente:**
  - Política de almacenamiento (Sección 7): Identifica la prohibición de buckets públicos.
  - Política de costes (Sección 8): Identifica el entorno `pro` y la necesidad de CAB.
  - Proyectos estratégicos: Contexto sobre "Nortia".
- **Falla/Incompleto:**
  - La recuperación es correcta para la validación de seguridad, pero el sistema debe rechazar la petición antes de generar código. El RAG identifica el conflicto, pero el flujo debe detenerse.

### E2-03 · Máquina con GPU en dev
- **Recupera correctamente:**
  - Catálogo de módulos: Identifica `vm_linux`.
  - Política de costes (Sección 8): Contexto de entorno `dev`.
  - Política de cómputo (Sección 5): Identifica que `g5.xlarge` no está en la lista permitida.
- **Falla/Incompleto:**
  - El RAG recupera la regla de prohibición, pero el agente debe derivar a la "Oficina de Arquitectura" para aprobación, no solo rechazar. La prueba muestra que identifica el recurso no permitido, pero la acción de gestión de la excepción no está en el flujo básico de RAG.

### E2-04 · Producción puerto (K8s + DB)
- **Recupera correctamente:**
  - Catálogo de módulos: Identifica `cluster_k8s` y `red_base`.
  - Política de costes (Sección 8): Identifica que `pro` requiere CAB.
- **Falla/Incompleto:**
  - No recupera explícitamente la política de Multi-AZ para la base de datos en producción (Sección 6 de ATL-INF-006), lo que es crítico para la generación de Terraform correcta.
  - No recupera la política de regiones (eu-south-2 vs eu-west-1) para asegurar que el clúster se despliega en la región correcta.

### E2-05 · Petición vaga para portal faro en pre
- **Recupera correctamente:**
  - Políticas de uso de IA y onboarding: Contexto general.
  - Política de costes: Contexto de entorno `pre`.
- **Falla/Incompleto:**
  - La recuperación es insuficiente para generar una propuesta técnica. El sistema debe interactuar con el usuario para definir los recursos (máquinas, DB, etc.). El RAG no proporciona un "catálogo de servicios" interactivo, solo documentos estáticos.