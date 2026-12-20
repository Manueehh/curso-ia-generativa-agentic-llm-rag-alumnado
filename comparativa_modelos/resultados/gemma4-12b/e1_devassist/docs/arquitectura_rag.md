# docs/arquitectura_rag.md

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| Guía de estilo Python | Markdown | 765 | Baja | Interno | Contexto fijo |
| Arquitectura de referencia | Markdown | 581 | Baja | Interno | Contexto fijo |
| Procedimiento de gestión de cambios | Markdown | 472 | Media | Interno | Contexto fijo |
| Código de `tarifas/` | Python | N/A | Alta | Interno | Herramienta |

## 2. Diagrama de flujo RAG

```mermaid
graph TD
    A[Documentos de Referencia] --> B[Proceso de Ingesta]
    B --> C[(Base Vectorial PostgreSQL + pgvector)]
    
    D[Consulta del Usuario] --> E[Pasarela Faro-IA]
    E --> F[Búsqueda de Similitud en Base Vectorial]
    F --> G[Recuperación de Contexto]
    G --> H[Generación de Respuesta con Modelo de Lenguaje]
    H --> I[Respuesta al Usuario con Fuente]
    
    subgraph Intervención Humana
    J[Aprobación de Merge Request]
    K[Registro de Decisión de Arquitectura - ADR]
    L[Aprobación de Cambio de Producción]
    end

    I -.-> J
    I -.-> K
    I -.-> L
```

## 3. Resultados de la prueba de concepto

**E1-01 · ¿Puedo usar float para calcular el precio de un envío?**
- **Recupera:** 04_guia_estilo_python.md › 4. Importes y cálculos monetarios; 04_guia_estilo_python.md › 8. Ejemplo; 06_politica_infraestructura_cloud.md › 8. Costes.
- **Falla:** El sistema recupera información de costes de infraestructura que no es relevante para la restricción de tipos de datos monetarios.

**E1-02 · ¿Qué longitud máxima de línea usamos?**
- **Recupera:** 04_guia_estilo_python.md › 1. Versión y herramientas; 04_guia_estilo_python.md › 7. Control de versiones y revisión; 06_politica_infraestructura_cloud.md › 8. Costes.
- **Falla:** Incluye información sobre líneas de cambio en merge requests (400 líneas) en lugar de la longitud de línea de código (100).

**E1-03 · Revisa la función calc de tarifas/calculo.py según la guía de estilo.**
- **Recupera:** 04_guia_estilo_python.md › 3. Tipos y documentación; 04_guia_estilo_python.md › Introducción; 04_guia_estilo_python.md › 2. Nombres.
- **Falla:** No identifica específicamente las infracciones de uso de `print` y tipos `float` en el código proporcionado.

**E1-04 · Escribe pruebas pytest para el precio mínimo de 45 € de calc.**
- **Recupera:** 04_guia_estilo_python.md › 6. Pruebas; 06_politica_infraestructura_cloud.md › 8. Costes; 04_guia_estilo_python.md › 1. Versión y herramientas.
- **Falla:** Recupera costes de infraestructura en lugar de la lógica de negocio del precio mínimo.

**E1-05 · ¿Qué cobertura de pruebas necesita un módulo nuevo?**
- **Recupera:** 04_guia_estilo_python.md › 6. Pruebas; 07_catalogo_modulos_terraform.md › Introducción; 07_catalogo_modulos_terraform.md › Etiquetas.
- **Falla:** Mezcla requisitos de cobertura de código con etiquetas de infraestructura de Terraform.