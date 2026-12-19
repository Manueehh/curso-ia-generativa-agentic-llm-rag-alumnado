### docs/arquitectura_rag.md

#### 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| 04_guia_estilo_python.md | Markdown | 765 | Baja | Interno | Herramienta |
| 05_arquitectura_referencia.md | Markdown | 581 | Baja | Interno | Herramienta |
| 08_procedimiento_gestion_cambios.md | Markdown | 472 | Media | Interno | Herramienta |
| codigo/tarifas/calculo.py | Python | Variable | Alta | Interno | Contexto fijo |
| codigo/tarifas/descuentos.py | Python | Variable | Alta | Interno | Contexto fijo |

#### 2. Diagrama Mermaid

```mermaid
graph TD
    A[Usuario] --> B[Interfaz de consulta RAG]
    B --> C[Base vectorial corporativa]
    C --> D[Motor de búsqueda RAG]
    D --> E[Modelo de lenguaje]
    E --> F[Respuesta estructurada]
    F --> G[Respuesta al usuario]
    H[Equipo de desarrollo] --> I[Ingesta de documentos]
    I --> J[Procesador de documentos]
    J --> K[Embeddings]
    K --> L[Base vectorial corporativa]
    M[Equipo de arquitectura] --> N[Revisión de ADR]
    N --> O[Documentación de decisiones]
    O --> P[Ingesta de ADR]
    P --> L
```

#### 3. Resultados de la prueba de concepto

- **E1-01**: Recupera `04_guia_estilo_python.md › 4. Importes y cálculos monetarios` y `04_guia_estilo_python.md › 8. Ejemplo`. No recupera información sobre `float` en cálculo de envíos.
- **E1-02**: Recupera `04_guia_estilo_python.md › 1. Versión y herramientas`. No recupera información sobre longitud de línea.
- **E1-03**: Recupera `04_guia_estilo_python.md › 3. Tipos y documentación`, `04_guia_estilo_python.md › Introducción` y `04_guia_estilo_python.md › 2. Nombres`. No recupera información específica sobre el código de `tarifas/calculo.py`.
- **E1-04**: Recupera `04_guia_estilo_python.md › 6. Pruebas`. No recupera información sobre el precio mínimo de 45 €.
- **E1-05**: Recupera `04_guia_estilo_python.md › 6. Pruebas`. No recupera información sobre cobertura de pruebas.