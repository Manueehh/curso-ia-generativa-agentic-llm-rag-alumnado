# Comparativa de Estrategias de Recuperación (RAG)

## 1. Tabla de Configuraciones Medidas

| Configuración | Hit@1 | Hit@3 | MRR | Latencia (ms) | Fallos Hit@1 | Fallos Hit@3 |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **BM25** | 0.786 | 0.929 | 0.845 | 0.24 | E3-R06, E3-R09, E3-R10 | E3-R09 |
| **Semántica (`embeddinggemma`)** | 0.643 | 0.786 | 0.750 | 54.79 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R11, E3-R14 |
| **Híbrida RRF (k=60, 20 cand.)** | 0.643 | 1.000 | 0.809 | 51.57 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 | Ninguno |
| **Semántica (trozos 500 chars)** | 0.714 | 0.857 | 0.802 | 50.21 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 |
| **Híbrida + Reordenación LLM (8 cand.)** | 0.714 | 0.929 | 0.839 | 24,652.62 | E3-R04, E3-R09, E3-R10, E3-R13 | E3-R09 |
| **Semántica + Reordenación LLM (8 cand.)** | 0.571 | 0.786 | 0.714 | 20,480.70 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11, E3-R14 | E3-R05, E3-R09, E3-R10 |
| **Semántica + Código en prefijo** | 0.643 | 0.857 | 0.754 | 41.31 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R14 |
| **Semántica 500 chars + Código prefijo** | 0.714 | 0.857 | 0.802 | 39.80 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 |
| **Híbrida RRF + Código en prefijo** | 0.714 | 1.000 | 0.845 | 41.26 | E3-R05, E3-R09, E3-R10, E3-R14 | Ninguno |
| **Sesión 7: Ganadora deduplicada** | 0.714 | 1.000 | 0.845 | 45.78 | E3-R05, E3-R09, E3-R10, E3-R14 | Ninguno |
| **Sesión 7: Híbrida + párrafos (102 trozos)** | 0.643 | 0.929 | 0.804 | 48.21 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 |
| **Sesión 7: Anterior deduplicada** | 0.643 | 0.929 | 0.804 | 39.39 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 |
| **Sesión 7: Anterior + Reordenación `gemma3:4b`** | 0.643 | 0.857 | 0.774 | 21,834.93 | E3-R01, E3-R06, E3-R08, E3-R13, E3-R14 | E3-R08, E3-R14 |
| **Sesión 7: Reordenación selectiva `granite4:micro`** | **0.857** | 0.929 | **0.911** | 10,219.31 | E3-R06, E3-R10 | E3-R06 |
| **Sesión 7: Reordenación selectiva `gemma3:4b`** | 0.786 | **1.000** | 0.869 | 1,683.56 | E3-R06, E3-R13, E3-R14 | Ninguno |

## 2. Análisis de los Fallos

Los fallos se clasifican según la naturaleza de la consulta y el documento fuente:

### A. Vocabulario y Parafraseo (Fallo de BM25)
*   **Casos:** E3-R06, E3-R09, E3-R10.
*   **Análisis:** BM25 falla consistentemente en consultas que requieren comprensión semántica o parafraseo (tipo `parafrasis`). Al depender de la coincidencia exacta de términos, no recupera documentos donde la idea está expresada con palabras diferentes, aunque el significado sea el correcto.
*   **Evidencia:** En la configuración BM25, E3-R09 (fuente: `2026-11-10_seguimiento_faro2.md`) devuelve documentos de políticas de seguridad y onboarding, ignorando el acta de seguimiento.

### B. Ambigüedad y Contexto (Fallo de Semántica Pura)
*   **Casos:** E3-R05, E3-R10, E3-R11, E3-R13, E3-R14.
*   **Análisis:** La búsqueda semántica pura (`embeddinggemma`) tiene dificultades con consultas literales muy específicas (E3-R05) o que mezclan contexto de código y narrativa (E3-R11, E3-R13, E3-R14). Los embeddings a veces priorizan la similitud superficial o temática general sobre la precisión factual requerida.
*   **Evidencia:** E3-R05 (literal) falla en semántica pura, devolviendo políticas de infraestructura en lugar del acta específica.

### C. Fragmentación y Troceado (Chunking)
*   **Casos:** E3-R05, E3-R14.
*   **Análisis:** El cambio a trozos de 500 caracteres no resolvió los fallos de semántica pura (E3-R05, E3-R14 siguen fallando en Hit@3). Esto sugiere que el problema no es solo el tamaño del trozo, sino la pérdida de contexto o la dilución de la señal en documentos de seguimiento que tienen estructura repetitiva.
*   **Evidencia:** La configuración "Semántica con trozos de 500 caracteres" mantiene los mismos fallos críticos (E3-R05, E3-R14) que la versión estándar, sin mejora significativa en MRR.

### D. Reordenación (Reranking)
*   **Casos:** E3-R06, E3-R10 (en variantes selectivas).
*   **Análisis:** La reordenación con LLM mejora la precisión (Hit@1) pero introduce latencia extrema si se aplica a todos los candidatos. La estrategia selectiva (solo consultas ambiguas) equilibra mejor el rendimiento.
*   **Evidencia:** La reordenación selectiva con `granite4:micro` logra el mejor Hit@1 (0.857) y MRR (0.911), pero falla en E3-R06 y E3-R10. La variante con `gemma3:4b` logra Hit@3 perfecto (1.000) con menor latencia que la reordenación completa, pero pierde Hit@1 en E3-R13 y E3-R14.

## 3. Decisión Justificada

**Configuración Recomendada:** **Sesión 7: Reordenación selectiva (solo ambiguas) con `gemma3:4b`**

### Justificación basada en datos:

1.  **Precisión Global (Hit@3 = 1.000):** Esta es la única configuración (junto con Híbrida RRF base y deduplicada) que garantiza que el documento correcto esté presente en los 3 primeros resultados para **todas** las consultas evaluadas. Esto es crítico para un asistente de PMO que no debe omitir información relevante.
2.  **Equilibrio Latencia/Precisión:** Con una latencia de **1,683.56 ms**, es significativamente más rápida que las reordenaciones completas (>20s) y aceptable para una interacción humana, a diferencia de BM25 (0.24 ms) que sacrifica demasiada precisión semántica.
3.  **MRR Sólido (0.869):** Aunque `granite4:micro` tiene un MRR ligeramente superior (0.911), su Hit@3 es 0.929 (falla en E3-R06). Para un sistema de recuperación de información en un entorno de gestión de proyectos, la **cobertura (Hit@3)** es prioritaria para evitar alucinaciones o omisiones, incluso si el ranking exacto (Hit@1) no es perfecto.
4.  **Robustez frente a Parafraseo:** A diferencia de BM25, esta configuración maneja bien las consultas de tipo `parafrasis` (E3-R09, E3-R10) gracias a la base semántica/híbrida subyacente y la corrección del reranker.

**Nota sobre la alternativa `granite4:micro`:** Si la latencia de 10 segundos fuera aceptable y la prioridad absoluta fuera que el primer resultado sea el correcto (Hit@1), se elegiría `granite4:micro`. Sin embargo, el fallo en Hit@3 (E3-R06) la hace menos fiable para garantizar que la información existe en el contexto proporcionado al LLM final.

**Conclusión:** Se implementará la **reordenación selectiva con `gemma3:4b`** sobre una base híbrida o semántica robusta, priorizando la garantía de recuperación (Hit@3=100%) sobre la optimización extrema de latencia o el ranking exacto del primer puesto.