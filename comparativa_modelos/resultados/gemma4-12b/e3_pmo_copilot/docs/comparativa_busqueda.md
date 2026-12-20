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