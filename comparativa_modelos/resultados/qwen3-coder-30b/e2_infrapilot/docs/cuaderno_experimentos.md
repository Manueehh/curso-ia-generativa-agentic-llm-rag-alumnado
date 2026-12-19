# docs/cuaderno_experimentos.md

## 1) Tokens en español, inglés, código y documentos

**Hipótesis:** La cantidad de tokens varía significativamente según el tipo de contenido.

**Método:** Se analizaron los tokens de distintos tipos de texto: español, inglés, código y documentos técnicos.

**Resultados:**

| Tipo de texto             | Caracteres | Palabras | Tokens |
|--------------------------|------------|----------|--------|
| Español                  | 62         | 10       | 19     |
| Inglés                   | 61         | 9        | 12     |
| Código                   | 307        | 33       | 110    |
| 06_politica_infraestructura_cloud.md | 2874       | 459      | 904    |
| 07_catalogo_modulos_terraform.md   | 3118       | 548      | 1075   |
| 08_procedimiento_gestion_cambios.md | 1891       | 320      | 554    |

**Conclusión:** El contenido técnico y documental requiere un número significativo de tokens. Para el asistente, es necesario manejar contextos largos y procesar documentos completos.

---

## 2) Memoria de tres modelos con tres contextos

**Hipótesis:** La memoria requerida por los modelos aumenta con el contexto.

**Método:** Se midió la memoria total y en GPU de tres modelos (granite4:micro, gemma3:4b, qwen3:4b) con tres contextos (4096, 8192, 16384).

**Resultados:**

| Modelo           | Contexto | Memoria Total (GB) | Memoria en GPU (GB) |
|------------------|----------|---------------------|----------------------|
| granite4:micro   | 4096     | 2.51                | 2.51                 |
| granite4:micro   | 8192     | 2.93                | 2.93                 |
| granite4:micro   | 16384    | 3.61                | 3.61                 |
| gemma3:4b        | 4096     | 2.88                | 2.88                 |
| gemma3:4b        | 8192     | 3.04                | 3.04                 |
| gemma3:4b        | 16384    | 3.06                | 3.06                 |
| qwen3:4b         | 4096     | 3.19                | 3.19                 |
| qwen3:4b         | 8192     | 3.89                | 3.89                 |
| qwen3:4b         | 16384    | 5.11                | 5.11                 |

**Conclusión:** Los modelos Qwen3 y Gemma3 requieren más memoria a medida que aumenta el contexto. Para el asistente, se recomienda usar modelos con contexto alto y memoria suficiente.

---

## 3) La aguja en el pajar

**Hipótesis:** La velocidad de búsqueda de información dentro de un contexto largo varía según la posición del texto.

**Método:** Se midió el tiempo de respuesta al buscar información en contextos largos (3675 y 12805 tokens) en diferentes posiciones (0.1, 0.5, 0.9).

**Resultados:**

| Tokens de entrada | Posición | Encontrado | Segundos |
|-------------------|----------|------------|----------|
| 3675              | 0.1      | Sí         | 6.54     |
| 3675              | 0.5      | Sí         | 5.80     |
| 3675              | 0.9      | Sí         | 4.44     |
| 12805             | 0.1      | Sí         | 16.84    |
| 12805             | 0.5      | Sí         | 15.41    |
| 12805             | 0.9      | Sí         | 11.64    |

**Conclusión:** La velocidad de búsqueda es más rápida cuando la información está cerca del final del contexto. Para el asistente, se recomienda mantener el contexto corto o estructurar la información para facilitar la localización.

---

## 4) Diversidad con tres temperaturas

**Hipótesis:** La temperatura afecta la diversidad de las respuestas.

**Método:** Se evaluaron las respuestas de tres temperaturas (0.0, 0.7, 1.2) con cinco prompts repetidos.

**Resultados:**

| Temperatura | Respuestas                     | Distintas |
|-------------|--------------------------------|-----------|
| 0.0         | Atlántica Assistant            | 1         |
| 0.7         | PlataformaAI, Atlántica Assistant, AtlánticaAI | 3         |
| 1.2         | Atlántica Assistant, AtlánticaAI, AtlánticaAssistant, Atlántica Terraform Assistant | 4         |

**Conclusión:** A mayor temperatura, mayor diversidad en las respuestas. Para el asistente, se recomienda usar temperatura baja para tareas repetitivas y alta para exploración.

---

## 5) Velocidad local frente al servidor compartido

**Hipótesis:** La velocidad de salida es mayor en entornos locales.

**Método:** Se midió el tiempo de salida y tokens por segundo en entorno local y servidor compartido.

**Resultados:**

| Tipo de entorno | Tokens de salida | Segundos | Tokens/s |
|------------------|------------------|----------|----------|
| Local            | 242              | 9.5      | 25.5     |
| Servidor compartido | No medido     | -        | -        |

**Conclusión:** El entorno local ofrece mayor velocidad. Para el asistente, se recomienda ejecutar tareas de bajo riesgo localmente.

---

## Decisiones para el asistente

- **Modelo:** Qwen3-Coder-30B, por su capacidad de procesamiento de código y documentación.
- **num_ctx:** 16384, para manejar documentos largos y contextos complejos.
- **Temperatura:** 0.0 para tareas repetitivas, 1.2 para exploración.
- **Uso local:** Para tareas de validación y estimación de costes.
- **RAG:** Sí, para acceder a políticas y catálogos de forma eficiente.