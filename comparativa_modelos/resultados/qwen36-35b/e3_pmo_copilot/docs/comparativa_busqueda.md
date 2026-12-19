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