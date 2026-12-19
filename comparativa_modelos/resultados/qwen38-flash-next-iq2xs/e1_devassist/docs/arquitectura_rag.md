# docs/arquitectura_rag.md

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | Estrategia de acceso |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `04_guia_estilo_python.md` | Markdown | ~765 | Baja (versionado) | Interno | **RAG** (Contexto dinámico) |
| `05_arquitectura_referencia.md` | Markdown | ~581 | Baja (versionado) | Interno | **RAG** (Contexto dinámico) |
| `08_procedimiento_gestion_cambios.md` | Markdown | ~472 | Baja (versionado) | Interno | **RAG** (Contexto dinámico) |
| `codigo/tarifas/calculo.py` | Python | N/A (código) | Media (mantenimiento) | Interno | **Herramienta** (Ejecución/Análisis estático) |
| `codigo/tarifas/descuentos.py` | Python | N/A (código) | Media (mantenimiento) | Interno | **Herramienta** (Ejecución/Análisis estático) |

*Nota: El código fuente no se indexa en el vector store para búsqueda semántica de "normas", sino que se expone como herramienta para que el agente ejecute pruebas, revise estilo con `ruff` o calcule tarifas reales.*

## 2. Diagrama de flujos (Mermaid)

```mermaid
graph TD
    subgraph "Ingesta y Almacenamiento"
        A[Repositorio Git] -->|Webhook/CI| B{Tipo de activo}
        B -->|Docs .md| C[Chunking & Embedding]
        B -->|Código .py| D[Índice de Código / AST]
        C --> E[Vector Store]
        D --> F[Herramientas de Ejecución/Análisis]
    end

    subgraph "Consulta y Razonamiento"
        U[Usuario DevAssist] -->|Pregunta| G[Agente R1]
        G -->|Búsqueda semántica| E
        G -->|Solicitud de ejecución| F
        E -->|Contexto normativo| G
        F -->|Resultados código/pruebas| G
    end

    subgraph "Intervención Humana"
        G -->|Propuesta de código/cambio| H[Revisión Humana]
        H -->|Aprobación| I[Pipeline CI/CD]
        H -->|Rechazo/Feedback| G
    end

    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
```

## 3. Resultados de la prueba de concepto

La prueba de concepto con `embeddinggemma` (troceado por secciones, k=3) muestra una recuperación aceptable para normas textuales, pero fallos críticos en la correlación con código y ruido en fuentes irrelevantes.

| Caso | Pregunta | Recuperación (Top 3) | Análisis |
| :--- | :--- | :--- | :--- |
| **E1-01** | ¿Puedo usar float para calcular el precio de un envío? | 1. Guía › 4. Importes<br>2. Guía › 8. Ejemplo<br>3. Política Infra › 8. Costes | **Éxito parcial.** Recupera la norma correcta (`Decimal` vs `float`). El tercer resultado es ruido irrelevante (costes de infraestructura). |
| **E1-02** | ¿Qué longitud máxima de línea usamos? | 1. Guía › 1. Versión<br>2. Guía › 7. Control<br>3. Política Infra › 8. Costes | **Éxito parcial.** La respuesta está en el primer chunk. El resto es ruido. La pregunta es muy específica y corta, lo que dificulta la precisión semántica sin filtros. |
| **E1-03** | Revisa la función `calc` de `tarifas/calculo.py` según la guía. | 1. Guía › 3. Tipos<br>2. Guía › Intro<br>3. Guía › 2. Nombres | **Fallo crítico.** El modelo recupera la *norma*, pero **no recupera el código** para compararlo. El agente no puede "ver" la función `calc` en el contexto para aplicar la revisión. Se requiere una herramienta de lectura de ficheros. |
| **E1-04** | Escribe pruebas pytest para el precio mínimo de 45 € de `calc`. | 1. Guía › 6. Pruebas<br>2. Política Infra › 8. Costes<br>3. Guía › 1. Versión | **Fallo crítico.** Recupera la norma de pruebas, pero no tiene acceso a la lógica de `calc` (donde está el `if p < 45`). No puede generar la prueba sin ejecutar/leer el código. |
| **E1-05** | ¿Qué cobertura de pruebas necesita un módulo nuevo? | 1. Guía › 6. Pruebas<br>2. Catálogo Terraform › Intro<br>3. Catálogo Terraform › Etiquetas | **Éxito parcial.** La respuesta (80%) está en el primer chunk. Los resultados 2 y 3 son ruido total (Terraform no tiene relación con cobertura de Python). |

**Conclusión de la PoC:**
1.  **RAG es insuficiente para tareas de código:** Las preguntas E1-03 y E1-04 fallan porque el contexto vectorial no contiene el código fuente ni su lógica interna.
2.  **Ruido en fuentes irrelevantes:** La política de infraestructura y el catálogo de Terraform aparecen frecuentemente en consultas de desarrollo de software, contaminando el contexto.
3.  **Solución propuesta:** Implementar un sistema híbrido donde el RAG responda a "qué dice la norma" y las **herramientas** (lectura de ficheros, ejecución de `pytest`, `ruff`) respondan a "cómo está el código" y "qué hace la función".