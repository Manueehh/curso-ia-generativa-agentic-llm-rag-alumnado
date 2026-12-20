# docs/comparativa_busqueda.md

## Tabla de Configuraciones Medidas

| Configuración | Hit@1 | Hit@3 | MRR | Latencia (ms) | Fallos Hit@1 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| BM25 | 0.643 | 0.929 | 0.774 | 0.17 | E2-R06, E2-R07, E2-R10, E2-R11, E2-R12 |
| Semántica (`embeddinggemma`) | 0.786 | 1.0 | 0.893 | 39.14 | E2-R10, E2-R11, E2-R13 |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.863 | 38.81 | E2-R06, E2-R10, E2-R12 |
| Semántica con trozos de 500 caracteres | 0.857 | 1.0 | 0.929 | 37.97 | E2-R10, E2-R13 |
| Variante: híbrida RRF k=10, 10 candidatos | 0.786 | 0.929 | 0.863 | 40.81 | E2-R06, E2-R10, E2-R12 |
| Variante: híbrida RRF k=60, 5 candidatos | 0.786 | 1.0 | 0.881 | 38.48 | E2-R06, E2-R10, E2-R12 |
| Mejora: semántica con código en el prefijo | 0.857 | 1.0 | 0.929 | 37.92 | E2-R10, E2-R11 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.929 | 1.0 | 0.964 | 36.92 | E2-R10 |
| Mejora: híbrida RRF con código en el prefijo | 0.714 | 0.929 | 0.827 | 40.19 | E2-R06, E2-R07, E2-R10, E2-R12 |
| Sesión 7: ganadora deduplicada | 0.929 | 1.0 | 0.964 | 36.69 | E2-R10 |

## Análisis de Fallos

*   **Vocabulario/Parafrasis:** Se observa en fallos como E2-R06 y E2-R07 en configuraciones BM25 e Híbridas. El modelo de búsqueda falla al identificar la intención cuando la pregunta no coincide exactamente con las palabras clave del documento.
*   **Código:** Fallos como E2-R11 y E2-R12 indican dificultades en la recuperación de fragmentos técnicos específicos cuando se usan métodos de búsqueda menos precisos.
*   **Troceado (Chunking):** La mejora en la configuración de "500 caracteres" y la "Sesión 7" demuestra que el tamaño del trozo y la deduplicación son críticos para evitar que la información se pierda o se fragmente excesivamente.
*   **Pregunta Ambigua:** El fallo persistente E2-R10 en casi todas las configuraciones sugiere una ambigüedad en la consulta que dificulta la distinción entre procedimientos de gestión de cambios y otros documentos.

## Decisión Justificada

**Configuración seleccionada:** Sesión 7: ganadora deduplicada (1 trozo por documento).

**Justificación:**
1.  **Máximo Rendimiento:** Presenta el mejor **MRR (0.964)** y un **Hit@1 de 0.929**, empatado con la mejor variante de semántica con código.
2.  **Eficiencia:** Logra una de las latencias más bajas entre las configuraciones de alto rendimiento (**36.69 ms**).
3.  **Robustez:** La deduplicación de trozos asegura que la información sea coherente, reduciendo el ruido en la recuperación de datos para el equipo de Plataforma.