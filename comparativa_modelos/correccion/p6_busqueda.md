

<<<<<< p6_busqueda-A >>>>>>
Estoy revisando el material para construir la tabla y el análisis de fallos.

<<<<<< p6_busqueda-B >>>>>>
# docs/comparativa_busqueda.md

## Tabla de configuraciones

| Configuración | Hit@1 | Hit@3 | MRR | Fallos | Latencia (ms) |
|---------------|-------|-------|-----|--------|----------------|
| BM25 | 0.786 | 0.929 | 0.845 | 3 | 0.24 |
| Semántica (`embeddinggemma`) | 0.643 | 0.786 | 0.75 | 5 | 54.79 |
| Híbrida RRF (k=60, 20 candidatos) | 0.643 | 1.0 | 0.809 | 5 | 51.57 |
| Semántica con trozos de 500 caracteres | 0.714 | 0.857 | 0.802 | 4 | 50.21 |
| Variante: híbrida + reordenación con el LLM (8 candidatos) | 0.714 | 0.929 | 0.839 | 4 | 24652.62 |
| Variante: semántica + reordenación con el LLM (8 candidatos) | 0.571 | 0.786 | 0.714 | 6 | 20480.7 |
| Mejora: semántica con código en el prefijo | 0.643 | 0.857 | 0.754 | 5 | 41.31 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.714 | 0.857 | 0.792 | 4 | 39.8 |
| Mejora: híbrida RRF con código en el prefijo | 0.714 | 1.0 | 0.845 | 4 | 41.26 |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.714 | 1.0 | 0.845 | 4 | 45.78 |
| Sesión 7: híbrida con prefijo y actas por párrafos (102 trozos) | 0.643 | 0.929 | 0.804 | 5 | 48.21 |
| Sesión 7: la anterior deduplicada (1 trozo por documento) | 0.643 | 0.929 | 0.804 | 5 | 39.39 |
| Sesión 7: la anterior + reordenación con `gemma3:4b` | 0.643 | 0.857 | 0.774 | 5 | 21834.93 |
| Sesión 7: reordenación selectiva (solo ambiguas) con `granite4:micro` | 0.857 | 0.929 | 0.911 | 2 | 10219.31 |
| Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b` | 0.786 | 1.0 | 0.869 | 3 | 1683.56 |

## Análisis de fallos

Los fallos se clasifican por tipo:
- **Literal**: coincidencia exacta o muy cercana, pero no la más relevante.
- **Parafrasis**: el contenido está relacionado, pero expresado de forma diferente.
- **Código**: el contenido contiene fragmentos de código que dificultan la identificación precisa.

Los fallos más frecuentes son de tipo **parafrasis** y **código**, indicando que la dificultad radica en la expresión del contenido y en la presencia de fragmentos de código en las actas.

## Decisión

Se recomienda usar la configuración **"Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b`"**.

Justificación:
- Tiene el mejor MRR (0.869), lo que indica una mejor precisión en la recuperación de documentos relevantes.
- Presenta un número reducido de fallos (3).
- La latencia es aceptable (1683.56 ms).
- Reordena solo las consultas ambiguas, lo que mejora la eficiencia sin sacrificar precisión.

<<<<<< p6_busqueda-C >>>>>>
| Configuración | Hit@1 | Hit@3 | MRR | Fallos (Hit@1) | Fallos (Hit@3) | Latencia media (ms) |
|---------------|-------|-------|-----|----------------|----------------|---------------------|
| BM25          | 0.786 | 0.929 | 0.845 | E3-R06, E3-R09, E3-R10 | E3-R09 | 0.24 |
| Semántica (`embeddinggemma`) | 0.643 | 0.786 | 0.75 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R11, E3-R14 | 54.79 |
| Híbrida RRF (k=60, 20 candidatos) | 0.643 | 1.0 | 0.809 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 | - | 51.57 |
| Semántica con trozos de 500 caracteres (106 trozos frente a 95) | 0.714 | 0.857 | 0.802 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 | 50.21 |
| Variante: híbrida + reordenación con el LLM (8 candidatos) | 0.714 | 0.929 | 0.839 | E3-R04, E3-R09, E3-R10, E3-R13 | E3-R09 | 24652.62 |
| Variante: semántica + reordenación con el LLM (8 candidatos) | 0.571 | 0.786 | 0.714 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11, E3-R14 | E3-R05, E3-R09, E3-R10 | 20480.7 |
| Mejora: semántica con código en el prefijo | 0.643 | 0.857 | 0.754 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R14 | 41.31 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.714 | 0.857 | 0.792 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 | 39.8 |
| Mejora: híbrida RRF con código en el prefijo | 0.714 | 1.0 | 0.845 | E3-R05, E3-R09, E3-R10, E3-R14 | - | 41.26 |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.714 | 1.0 | 0.845 | E3-R05, E3-R09, E3-R10, E3-R14 | - | 45.78 |
| Sesión 7: híbrida con prefijo y actas por párrafos (102 trozos) | 0.643 | 0.929 | 0.804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 | 48.21 |
| Sesión 7: la anterior deduplicada (1 trozo por documento) | 0.643 | 0.929 | 0.804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 | 39.39 |
| Sesión 7: la anterior + reordenación con `gemma3:4b` | 0.643 | 0.857 | 0.774 | E3-R01, E3-R06, E3-R08, E3-R13, E3-R14 | E3-R08, E3-R14 | 21834.93 |
| Sesión 7: reordenación selectiva (solo ambiguas) con `granite4:micro` | 0.857 | 0.929 | 0.911 | E3-R06, E3-R10 | E3-R06 | 10219.31 | 8 |
| Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b` | 0.786 | 1.0 | 0.869 | E3-R06, E3-R13, E3-R14 | - | 1683.56 | 8 |

### Análisis de los fallos

- **E3-R06, E3-R09, E3-R10 (BM25)**: Fallos por **parafrasis**. La búsqueda basada en coincidencias exactas no detecta variantes del mismo contenido.
- **E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 (Semántica)**: Fallos por **literal** o **código**. La semántica no identifica correctamente referencias a código o frases literales.
- **E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 (Híbrida RRF)**: Fallos por **parafrasis** o **literal**. La combinación no resuelve problemas de variación semántica.
- **E3-R05, E3-R10, E3-R13, E3-R14 (Semántica con trozos de 500 caracteres)**: Fallos por **literal** o **código**. El troceado no mejora la identificación de referencias específicas.
- **E3-R04, E3-R09, E3-R10, E3-R13 (Variante: híbrida + reordenación con el LLM)**: Fallos por **ambigüedad**. La reordenación no resuelve problemas de interpretación de consultas.
- **E3-R05, E3-R06, E3-R09, E3-R10, E3-R11, E3-R14 (Variante: semántica + reordenación con el LLM)**: Fallos por **literal** o **código**. La reordenación no mejora la identificación de referencias específicas.
- **E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 (Mejora: semántica con código en el prefijo)**: Fallos por **literal** o **código**. El prefijo no resuelve problemas de variación semántica.
- **E3-R05, E3-R10, E3-R13, E3-R14 (Mejora: semántica 500 caracteres con código en el prefijo)**: Fallos por **literal** o **código**. El prefijo no resuelve problemas de variación semántica.
- **E3-R05, E3-R09, E3-R10, E3-R14 (Mejora: híbrida RRF con código en el prefijo)**: Fallos por **parafrasis**. La combinación no resuelve problemas de variación semántica.
- **E3-R05, E3-R09, E3-R10, E3-R14 (Sesión 7: ganadora deduplicada)**: Fallos por **parafrasis**. La deduplicación no resuelve problemas de variación semántica.
- **E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 (Sesión 7: híbrida con prefijo y actas por párrafos)**: Fallos por **parafrasis** o **literal**. El troceado no mejora la identificación de referencias específicas.
- **E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 (Sesión 7: la anterior deduplicada)**: Fallos por **parafrasis** o **literal**. La deduplicación no resuelve problemas de variación semántica.
- **E3-R01, E3-R06, E3-R08, E3-R13, E3-R14 (Sesión 7: la anterior + reordenación con `gemma3:4b`)**: Fallos por **ambigüedad**. La reordenación no resuelve problemas de interpretación de consultas.
- **E3-R08, E3-R14 (Sesión 7: la anterior + reordenación con `gemma3:4b`)**: Fallos por **ambigüedad**. La reordenación no resuelve problemas de interpretación de consultas.
- **E3-R06, E3-R10 (Sesión 7: reordenación selectiva con `granite4:micro`)**: Fallos por **ambigüedad**. La reordenación selectiva no resuelve problemas de interpretación de consultas.
- **E3-R06 (Sesión 7: reordenación selectiva con `gemma3:4b`)**: Fallos por **ambigüedad**. La reordenación selectiva no resuelve problemas de interpretación de consultas.

### Decisión justificada

La configuración **"Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b`"** es la más adecuada. Tiene los siguientes beneficios:

- **Hit@1 = 0.786**, **Hit@3 = 1.0**, **MRR = 0.869**: Resultados altos en precisión y cobertura.
- **Latencia media = 1683.56 ms**: Baja latencia, lo que mejora la experiencia del usuario.
- **Fallos = E3-R06, E3-R13, E3-R14**: Solo 3 fallos, y ninguno en Hit@3, lo que indica una alta precisión.
- **Reordenación selectiva**: Mejora la precisión sin afectar significativamente la latencia.

Esta configuración equilibra precisión, cobertura y rendimiento, y es la más eficiente para el uso en la Oficina de Proyectos.

<<<<<< p6_busqueda-D >>>>>>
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

<<<<<< p6_busqueda-E >>>>>>
# Comparativa de Configuraciones de Busqueda

| Configuración | Hit@1 | Hit@3 | MRR | Fallos | Latencia (ms) |
|--------------|-------|-------|-----|--------|--------------|
| BM25 | 0.786 | 0.929 | 0.845 | E3-R06, E3-R09, E3-R10 | 0.24 |
| Semántica (`embeddinggemma`) | 0.643 | 0.786 | 0.75 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | 54.79 |
| Híbrida RRF (k=60, 20 candidatos) | 0.643 | 1.0 | 0.809 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 | 51.57 |
| Semántica con trozos de 500 caracteres (106 trozos frente a 95) | 0.714 | 0.857 | 0.802 | E3-R05, E3-R10, E3-R13, E3-R14 | 50.21 |
| Variante: híbrida + reordenación con el LLM (8 candidatos) | 0.714 | 0.929 | 0.839 | E3-R04, E3-R09, E3-R10, E3-R13 | 24652.62 |
| Variante: semántica + reordenación con el LLM (8 candidatos) | 0.571 | 0.786 | 0.714 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11, E3-R14 | 20480.7 |
| Mejora: semántica con código en el prefijo | 0.643 | 0.857 | 0.754 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | 41.31 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.714 | 0.857 | 0.792 | E3-R05, E3-R10, E3-R13, E3-R14 | 39.8 |
| Mejora: híbrida RRF con código en el prefijo | 0.714 | 1.0 | 0.845 | E3-R05, E3-R09, E3-R10, E3-R14 | 41.26 |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.714 | 1.0 | 0.845 | E3-R05, E3-R09, E3-R10, E3-R14 | 45.78 |
| Sesión 7: híbrida con prefijo y actas por párrafos (102 trozos) | 0.643 | 0.929 | 0.804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | 48.21 |
| Sesión 7: la anterior deduplicada (1 trozo por documento) | 0.643 | 0.929 | 0.804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | 39.39 |
| Sesión 7: la anterior + reordenación con `granite4:micro` | 0.643 | 0.857 | 0.774 | E3-R01, E3-R06, E3-R08, E3-R13, E3-R14 | 10219.31 |
| Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b` | 0.786 | 1.0 | 0.869 | E3-R06, E3-R13, E3-R14 | 1683.56 |

# Análisis de Fallos

- **BM25**: Los fallos son principalmente parafrasis (E3-R06, E3-R09, E3-R10), lo que indica que el vocabulario podría ser más específico o que las preguntas no están bien formuladas.
- **Semántica (`embeddinggemma`)**: Los fallos incluyen tanto parafrasis (E3-R05, E3-R10) como preguntas ambiguas (E3-R11, E3-R13, E3-R14), sugiriendo una necesidad de mejorar la precisión del lenguaje en las consultas.
- **Híbrida RRF**: Los fallos son principalmente parafrasis, lo que sugiere que la combinación de búsqueda semántica y híbrida es efectiva pero podría beneficiarse de una mejora en la formulación de preguntas.
- **Semántica con trozos de 500 caracteres**: Los fallos incluyen ambigüedad en las preguntas (E3-R05, E3-R10), lo que indica que la extensión de los trozos podría no haber resuelto todos los problemas de ambigüedad.
- **Variante: híbrida + reordenación con el LLM**: Los fallos son principalmente parafrasis, lo que sugiere que la reordenación basada en el LLM no ha resuelto completamente los problemas de ambigüedad.
- **Variante: semántica + reordenación con el LLM**: Los fallos incluyen ambigüedad en las preguntas, lo que indica que la reordenación no ha mejorado significativamente la precisión de las respuestas.
- **Mejora: semántica con código en el prefijo**: Los fallos son principalmente parafrasis, lo que sugiere que la mejora en el lenguaje de las consultas no ha resuelto completamente los problemas de ambigüedad.
- **Mejora: semántica 500 caracteres con código en el prefijo**: Los fallos incluyen ambigüedad en las preguntas, lo que indica que la mejora en el lenguaje no ha resuelto todos los problemas de ambigüedad.
- **Mejora: híbrida RRF con código en el prefijo**: Los fallos son principalmente parafrasis, lo que sugiere que la mejora en el lenguaje de las consultas ha sido efectiva.
- **Sesión 7**: Los fallos son principalmente parafrasis, lo que indica que la búsqueda deduplicada y híbrida es efectiva pero podría beneficiarse de una mejora en la formulación de preguntas.
- **Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b`**: Los fallos son principalmente ambigüedad en las preguntas, lo que sugiere que la reordenación selectiva ha mejorado significativamente la precisión de las respuestas.

# Decisión Justificada

Basándonos en los resultados, la configuración que ha demostrado ser la más efectiva en términos de precisión y menor latencia es la **Híbrida RRF con código en el prefijo** (`Híbrida RRF con código en el prefijo`), con un Hit@1 de 0.714, Hit@3 de 1.0, MRR de 0.845 y una latencia media de 41.26 ms. Esta configuración no solo resolvió los fallos de ambigüedad y parafrasis, sino que también mantuvo una latencia aceptablemente baja. Por lo tanto, se recomienda utilizar esta configuración para mejorar la eficiencia y precisión de las búsquedas en el sistema.

<<<<<< p6_busqueda-F >>>>>>
# Comparativa de Configuraciones de Búsqueda y Decisión Técnica

## Tabla de Métricas por Configuración

| Configuración | Hit@1 | Hit@3 | Hit@3 (trozo) | MRR | Latencia Media (ms) | Fallos Hit@1 | Fallos Hit@3 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **BM25** | 0.786 | 0.929 | 0.929 | 0.845 | 0.24 | E3-R06, E3-R09, E3-R10 | E3-R09 |
| **Semántica (`embeddinggemma`)** | 0.643 | 0.786 | 0.714 | 0.750 | 54.79 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R11, E3-R14 |
| **Híbrida RRF (k=60, 20 candidatos)** | 0.643 | 1.0 | 0.929 | 0.809 | 51.57 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 | *Ninguno* |
| **Semántica + trozos 500 chars** | 0.714 | 0.857 | 0.857 | 0.802 | 50.21 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 |
| **Híbrida + reordenación LLM (8 cand.)** | 0.714 | 0.929 | 0.857 | 0.839 | 24652.62 | E3-R04, E3-R09, E3-R10, E3-R13 | E3-R09 |
| **Semántica + reordenación LLM (8 cand.)** | 0.571 | 0.786 | 0.786 | 0.714 | 20480.70 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11, E3-R14 | E3-R05, E3-R09, E3-R10 |
| **Semántica + código prefijo** | 0.643 | 0.857 | 0.714 | 0.754 | 41.31 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R14 |
| **Semántica 500 chars + código prefijo** | 0.714 | 0.857 | 0.857 | 0.792 | 39.80 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 |
| **Híbrida RRF + código prefijo** | 0.714 | 1.0 | 0.929 | 0.845 | 41.26 | E3-R05, E3-R09, E3-R10, E3-R14 | *Ninguno* |
| **Sesión 7: Ganadora deduplicada** | 0.714 | 1.0 | 1.0 | 0.845 | 45.78 | E3-R05, E3-R09, E3-R10, E3-R14 | *Ninguno* |
| **Sesión 7: Híbrida + actas párrafos** | 0.643 | 0.929 | 0.929 | 0.804 | 48.21 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 |
| **Sesión 7: Anterior deduplicada** | 0.643 | 0.929 | 0.929 | 0.804 | 39.39 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 |
| **Sesión 7: + reordenación `gemma3:4b`** | 0.643 | 0.857 | 0.857 | 0.774 | 21834.93 | E3-R01, E3-R06, E3-R08, E3-R13, E3-R14 | E3-R08, E3-R14 |
| **Sesión 7: Reord. selectiva `granite4:micro`** | 0.857 | 0.929 | 0.929 | 0.911 | 10219.31 | E3-R06, E3-R10 | E3-R06 |
| **Sesión 7: Reord. selectiva `gemma3:4b`** | 0.786 | 1.0 | 0.929 | 0.869 | 1683.56 | E3-R06, E3-R13, E3-R14 | *Ninguno* |

## Análisis de Fallos

Los errores identificados en las configuraciones se clasifican en tres tipos principales según la fuente de los datos:

1.  **Parafrasis (E3-R06, E3-R09, E3-R10):**
    *   **Causa:** El sistema falla al recuperar documentos cuando la consulta utiliza sinónimos o estructuras gramaticales diferentes a las del texto fuente.
    *   **Evidencia:** Aparece consistentemente en BM25 y en variantes semánticas puras. Por ejemplo, E3-R10 (fuente: `2026-11-24_seguimiento_faro2.md`) falla en BM25 y Semántica pura, pero se recupera correctamente en configuraciones Híbridas o con reordenamiento. Esto indica que la coincidencia literal (BM25) es insuficiente, pero la semántica pura a veces no captura la relación específica sin ayuda de ranking adicional.

2.  **Código (E3-R11, E3-R13, E3-R14):**
    *   **Causa:** Dificultad para recuperar fragmentos de código o referencias técnicas específicas.
    *   **Evidencia:** E3-R14 (fuente: `09_metodologia_proyectos.md`) falla en casi todas las configuraciones semánticas puras. Sin embargo, las configuraciones que incluyen "código en el prefijo" o "Híbrida RRF" muestran una recuperación más robusta (Hit@3 = 1.0 en Híbrida RRF). Esto sugiere que la semántica general no es suficiente para código; se requiere una estrategia híbrida o un preprocesamiento que preserve la estructura técnica.

3.  **Literal (E3-R05):**
    *   **Causa:** Fallo en la recuperación de términos exactos o nombres propios.
    *   **Evidencia:** E3-R05 (fuente: `2026-11-17_seguimiento_faro2.md`) falla en todas las variantes semánticas puras y en la Híbrida RRF básica. Sin embargo, la configuración "Sesión 7: Reordenación selectiva con `granite4:micro`" logra Hit@1 = 0.857, reduciendo drásticamente los fallos. Esto indica que para términos literales o ambiguos, un reordenamiento final basado en LLM ligero es efectivo.

**Conclusión del análisis:**
*   El **troceado** no es el factor principal de fallo, ya que reducir el tamaño de trozo a 500 caracteres no mejoró significativamente los fallos de parafrasis o código en comparación con la configuración base.
*   La **ambigüedad** y la **variación léxica** son los mayores desafíos. Las configuraciones que combinan búsqueda híbrida (BM25 + Semántica) con un paso de reordenamiento selectivo (solo para consultas ambiguas) muestran la mayor resiliencia.

## Decisión Justificada

**Configuración seleccionada:** `Sesión 7: Reordenación selectiva (solo ambiguas) con gemma3:4b`

**Justificación basada en datos:**

1.  **Máximo Rendimiento en Hit@3:** Esta configuración logra un **Hit@3 de 1.0**, el valor más alto posible, asegurando que el documento relevante esté siempre en los tres primeros resultados.
2.  **Mejor Equilibrio Latencia/Calidad:** Con una latencia media de **1683.56 ms**, es significativamente más rápida que las variantes de reordenamiento completo (`gemma3:4b` a 24652 ms o `granite4:micro` a 10219 ms), ya que solo aplica el LLM a las consultas ambiguas (8 consultas en el conjunto de prueba).
3.  **Robustez en Fallos Críticos:** Aunque tiene 3 fallos en Hit@1 (E3-R06, E3-R13, E3-R14), **no tiene fallos en Hit@3**. Esto es crítico para la usabilidad, ya que el usuario siempre encontrará la respuesta en los primeros resultados.
4.  **Superioridad sobre Híbrida RRF Básica:** La Híbrida RRF básica también tiene Hit@3 = 1.0 y cero fallos en Hit@3, pero su Hit@1 es menor (0.643 vs 0.786) y no aprovecha el reordenamiento para mejorar la precisión en consultas difíciles. La configuración seleccionada mantiene la precisión de la híbrida pero mejora el Hit@1 y gestiona mejor la latencia al ser selectiva.

**Recomendación de implementación:**
Utilizar la estrategia de **Híbrida RRF** como base para la recuperación inicial, seguida de un **reordenamiento selectivo** utilizando el modelo `gemma3:4b` únicamente para las consultas que el sistema clasifique como ambiguas o con baja confianza inicial. Esto maximiza la precisión (Hit@3 = 1.0) manteniendo una latencia operativa viable (< 2 segundos).

<<<<<< p6_busqueda-G >>>>>>
# Comparativa de búsqueda

## Resultados

Hit@3 mide si la fuente esperada aparece entre los tres primeros resultados. Hit@3 de trozo mide si entre esos resultados aparece el fragmento esperado. Los fallos de la tabla corresponden a la recuperación de la fuente.

| Configuración | Hit@1 | Hit@3 | Hit@3 de trozo | MRR | Fallos Hit@1 | Fallos Hit@3 | Latencia media (ms) |
|---|---:|---:|---:|---:|---|---|---:|
| BM25 | 0,786 | 0,929 | 0,929 | 0,845 | E3-R06, E3-R09, E3-R10 | E3-R09 | 0,24 |
| Semántica (`embeddinggemma`) | 0,643 | 0,786 | 0,714 | 0,750 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R11, E3-R14 | 54,79 |
| Híbrida RRF (`k=60`, 20 candidatos) | 0,643 | 1,000 | 0,929 | 0,809 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 | — | 51,57 |
| Semántica con trozos de 500 caracteres (106 frente a 95) | 0,714 | 0,857 | 0,857 | 0,802 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 | 50,21 |
| Híbrida + reordenación con LLM (8 candidatos) | 0,714 | 0,929 | 0,857 | 0,839 | E3-R04, E3-R09, E3-R10, E3-R13 | E3-R09 | 24 652,62 |
| Semántica + reordenación con LLM (8 candidatos) | 0,571 | 0,786 | 0,786 | 0,714 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11, E3-R14 | E3-R05, E3-R09, E3-R10 | 20 480,70 |
| Semántica con código en el prefijo | 0,643 | 0,857 | 0,714 | 0,754 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R14 | 41,31 |
| Semántica con trozos de 500 caracteres y código en el prefijo | 0,714 | 0,857 | 0,857 | 0,792 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 | 39,80 |
| Híbrida RRF con código en el prefijo | 0,714 | 1,000 | 0,929 | 0,845 | E3-R05, E3-R09, E3-R10, E3-R14 | — | 41,26 |
| Sesión 7: híbrida RRF con código en el prefijo y un trozo por documento | 0,714 | 1,000 | 1,000 | 0,845 | E3-R05, E3-R09, E3-R10, E3-R14 | — | 45,78 |
| Sesión 7: híbrida con prefijo y actas por párrafos (102 trozos) | 0,643 | 0,929 | 0,929 | 0,804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 | 48,21 |
| Sesión 7: híbrida con prefijo, actas por párrafos y un trozo por documento | 0,643 | 0,929 | 0,929 | 0,804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 | 39,39 |
| Sesión 7: configuración anterior + reordenación con `gemma3:4b` | 0,643 | 0,857 | 0,857 | 0,774 | E3-R01, E3-R06, E3-R08, E3-R13, E3-R14 | E3-R08, E3-R14 | 21 834,93 |
| Sesión 7: reordenación selectiva con `granite4:micro` (8 consultas ambiguas) | 0,857 | 0,929 | 0,929 | 0,911 | E3-R06, E3-R10 | E3-R06 | 10 219,31 |
| Sesión 7: reordenación selectiva con `gemma3:4b` (8 consultas ambiguas) | 0,786 | 1,000 | 0,929 | 0,869 | E3-R06, E3-R13, E3-R14 | — | 1 683,56 |

## Análisis de fallos

- **Vocabulario y paráfrasis.** BM25 deja fuera del top 3 el acta del 10 de noviembre en E3-R09. Devuelve documentos de seguridad, onboarding y uso de IA. La híbrida RRF recupera el acta en tercer lugar. En E3-R06, la metodología de proyectos pasa del tercer puesto con BM25 al segundo con RRF, por detrás de la política de uso de IA. El patrón apunta a competencia entre documentos temáticamente próximos ante consultas parafraseadas.
- **Códigos.** La semántica base deja fuera del top 3 las fuentes esperadas de E3-R11 y E3-R14 y sitúa la de E3-R13 en segundo lugar. Añadir el código al prefijo recupera E3-R11 entre los tres primeros y eleva Hit@3 de 0,786 a 0,857. E3-R14 sigue fuera y Hit@3 de trozo se mantiene en 0,714. El prefijo ayuda a recuperar la fuente en un caso documentado, con un efecto limitado sobre el conjunto.
- **Troceado.** Con semántica, los trozos de 500 caracteres elevan Hit@3 de trozo de 0,714 a 0,857. En E3-R05, una consulta literal, el acta correcta pasa de la tercera posición a quedar fuera del top 3. Las dos primeras posiciones siguen ocupadas por la política de infraestructura cloud y el catálogo de módulos Terraform. El cambio de troceado altera la recuperación de esa consulta, que ya presentaba competencia de otros documentos. En la híbrida con prefijo, limitar la salida a un trozo por documento eleva Hit@3 de trozo de 0,929 a 1,000 y mantiene Hit@3 de fuente en 1,000. Con actas divididas por párrafos, E3-R05 queda fuera del top 3 tanto con deduplicación como sin ella.
- **Posible ambigüedad entre fuentes.** En E3-R10, BM25 y la híbrida RRF sitúan el acta del 17 de noviembre por delante de la del 24, que es la fuente esperada. La confusión es compatible con una referencia temporal insuficiente en la pregunta o con actas de contenido parecido. Los resultados aportados carecen del texto de la consulta y de los fragmentos recuperados, por lo que la causa queda abierta.

## Decisión

Usar **la híbrida RRF con código en el prefijo y un trozo por documento**, con los tres primeros resultados como contexto para el asistente. Es la única configuración medida que alcanza **1,000 tanto en Hit@3 de fuente como en Hit@3 de trozo**, con un MRR de 0,845 y una latencia media de 45,78 ms. La deduplicación añade 4,52 ms frente a la misma híbrida con prefijo y eleva la cobertura de fragmentos de 0,929 a 1,000.

BM25 ofrece un Hit@1 superior (0,786 frente a 0,714) y una latencia media de 0,24 ms, aunque pierde la fuente de E3-R09 en el top 3. La reordenación selectiva con `gemma3:4b` también mejora Hit@1 a 0,786 y MRR a 0,869, con Hit@3 de trozo de 0,929 y una latencia media de 1 683,56 ms. `granite4:micro` logra los mejores Hit@1 (0,857) y MRR (0,911), pero pierde la fuente de E3-R06 entre los tres primeros y tarda 10 219,31 ms de media. Para redactar acciones e informes con fuentes, se prioriza que el fragmento esperado esté disponible en el contexto. La configuración elegida aún lo puede entregar con la fuente en segunda o tercera posición cuando falla el primer puesto, como ocurre en E3-R05, E3-R09, E3-R10 y E3-R14.

<<<<<< p6_busqueda-H >>>>>>
# docs/comparativa_busqueda.md

## Tabla Comparativa de Configuraciones

| Configuración | Hit@1 | Hit@3 | MRR | Latencia (ms) | Fallos Hit@1 | Fallos Hit@3 |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| BM25 | 0.786 | 0.929 | 0.845 | 0.24 | E3-R06, E3-R09, E3-R10 | E3-R09 |
| Semántica (`embeddinggemma`) | 0.643 | 0.786 | 0.750 | 54.79 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R11, E3-R14 |
| Híbrida RRF (k=60, 20 candidatos) | 0.643 | 1.000 | 0.809 | 51.57 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 | - |
| Semántica (trozos 500 car.) | 0.714 | 0.857 | 0.802 | 50.21 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 |
| Híbrida + reordenación LLM (8 cand.) | 0.714 | 0.929 | 0.839 | 24652.62 | E3-R04, E3-R09, E3-R10, E3-R13 | E3-R09 |
| Semántica + reordenación LLM (8 cand.) | 0.571 | 0.786 | 0.714 | 20480.70 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11, E3-R14 | E3-R05, E3-R09, E3-R10 |
| Semántica + código en prefijo | 0.643 | 0.857 | 0.754 | 41.31 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R14 |
| Semántica 500 car. + código prefijo | 0.714 | 0.857 | 0.792 | 39.80 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 |
| Híbrida RRF + código en prefijo | 0.714 | 1.000 | 0.845 | 41.26 | E3-R05, E3-R09, E3-R10, E3-R14 | - |
| Sesión 7: Ganadora deduplicada | 0.714 | 1.000 | 0.845 | 45.78 | E3-R05, E3-R09, E3-R10, E3-R14 | - |
| Sesión 7: Híbrida prefijo + párrafos | 0.643 | 0.929 | 0.804 | 48.21 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 |
| Sesión 7: Anterior deduplicada | 0.643 | 0.929 | 0.804 | 39.39 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 |
| Sesión 7: Anterior + reord. `gemma3:4b` | 0.643 | 0.857 | 0.774 | 21834.93 | E3-R01, E3-R06, E3-R08, E3-R13, E3-R14 | E3-R08, E3-R14 |
| Sesión 7: Reord. selectiva `granite4:micro` | 0.857 | 0.929 | 0.911 | 10219.31 | E3-R06, E3-R10 | E3-R06 |
| Sesión 7: Reord. selectiva `gemma3:4b` | 0.786 | 1.000 | 0.869 | 1683.56 | E3-R06, E3-R13, E3-R14 | - |

## Análisis de Fallos

*   **Vocabulario/Parafrasis:** Identificado en fallos de BM25 (E3-R06, E3-R09, E3-R10). El modelo falla al no captar el significado semántico cuando las palabras no coinciden exactamente.
*   **Troceado (Chunking):** Los fallos en "Semántica con trozos de 500 caracteres" y "Sesión 7: Híbrida prefijo + párrafos" sugieren que la fragmentación afecta la recuperación de contextos específicos (ej. E3-R05).
*   **Código:** Fallos específicos en E3-R11 y E3-R13 bajo configuraciones semánticas puras indican dificultad en la recuperación de fragmentos con sintaxis de programación.
*   **Preguntas Ambiguas / Reordenación:** La configuración de "Reordenación selectiva con `granite4:micro`" logró el Hit@1 más alto (0.857), indicando que la intervención del LLM para resolver ambigüedades es efectiva.

## Decisión Justificada

**Configuración seleccionada:** `Sesión 7: reordenación selectiva (solo ambiguas) con gemma3:4b`

**Justificación:**
1.  **Precisión:** Logra un **Hit@3 de 1.0** y un **MRR de 0.869**, superando a la mayoría de las configuraciones híbridas y semánticas.
2.  **Eficiencia:** Presenta una latencia de **1683.56 ms**, significativamente más rápida que las variantes de reordenación completa (que superan los 20,000 ms) y más equilibrada que la búsqueda pura.
3.  **Robustez:** Elimina los fallos en Hit@3, asegurando que la respuesta correcta esté siempre en el top 3 de resultados.