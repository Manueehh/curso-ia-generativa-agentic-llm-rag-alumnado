# Cuaderno de Experimentos - InfraPilot

## Experimento 1: Consumo de Tokens por Tipo de Contenido

**Hipótesis:** El código fuente y los documentos técnicos generan significativamente más tokens que el texto natural en español o inglés, afectando la capacidad de contexto útil.

**Método:** Medición del ratio de tokens por palabra y carácter en cuatro categorías: Español, Inglés, Código y documentos de política/catálogo.

**Resultados:**

| Tipo de Contenido | Caracteres | Palabras | Tokens | Ratio (Tok/Palabra) |
| :--- | :--- | :--- | :--- | :--- |
| Español | 62 | 10 | 15 | 1.5 |
| Inglés | 61 | 9 | 12 | 1.33 |
| Código | 307 | 33 | 115 | 3.48 |
| 06_politica_infraestructura_cloud.md | 2874 | 459 | 845 | 1.84 |
| 07_catalogo_modulos_terraform.md | 3118 | 548 | 1040 | 1.90 |
| 08_procedimiento_gestion_cambios.md | 1891 | 320 | 499 | 1.56 |

**Conclusión:** El código es casi el triple de denso en tokens que el lenguaje natural. Los documentos de política y catálogo tienen una densidad moderada. Para mantener un `num_ctx` de 16384, se debe reservar espacio significativo para el código generado y los documentos de referencia.

---

## Experimento 2: Consumo de Memoria por Modelo y Contexto

**Hipótesis:** El consumo de memoria en GPU aumenta linealmente con el tamaño del contexto (`num_ctx`) y varía según la arquitectura del modelo.

**Método:** Medición de memoria total y memoria en GPU para tres modelos (`granite4:micro`, `gemma3:4b`, `qwen3:4b`) en tres tamaños de contexto (4096, 8192, 16384).

**Resultados:**

| Modelo | num_ctx | Memoria Total (GB) | Memoria en GPU (GB) |
| :--- | :--- | :--- | :--- |
| granite4:micro | 4096 | 2.51 | 2.51 |
| granite4:micro | 8192 | 2.93 | 2.93 |
| granite4:micro | 16384 | 3.61 | 3.61 |
| gemma3:4b | 4096 | 2.88 | 2.88 |
| gemma3:4b | 8192 | 3.04 | 3.04 |
| gemma3:4b | 16384 | 3.06 | 3.06 |
| qwen3:4b | 4096 | 3.19 | 3.19 |
| qwen3:4b | 8192 | 3.89 | 3.89 |
| qwen3:4b | 16384 | 5.11 | 5.11 |

**Conclusión:** `qwen3:4b` con `num_ctx` 16384 requiere 5.11 GB en GPU, superando la capacidad de la RTX 3060 (12 GB) si se considera el overhead del sistema, pero cabe holgadamente en la VRAM dedicada. `granite4:micro` es el más eficiente en memoria. Todos los modelos cargan completamente en GPU en esta configuración.

---

## Experimento 3: Búsqueda de la Aguja en el Pajar (RAG)

**Hipótesis:** La capacidad de recuperar información específica (`encontrado: true`) es consistente independientemente de la posición en el contexto, siempre que el contexto sea suficiente.

**Método:** Inserción de una "aguja" (dato clave) en tres posiciones del contexto (10%, 50%, 90%) y medición del tiempo de inferencia y éxito de recuperación para dos tamaños de entrada de tokens (3497 y 12187).

**Resultados:**

| Tokens Entrada | Posición Aguja | Encontrado | Tiempo (seg) |
| :--- | :--- | :--- | :--- |
| 3497 | 0.1 | true | 5.18 |
| 3497 | 0.5 | true | 5.22 |
| 3497 | 0.9 | true | 5.14 |
| 12187 | 0.1 | true | 12.55 |
| 12187 | 0.5 | true | 12.58 |
| 12187 | 0.9 | true | 12.62 |

**Conclusión:** El modelo recupera la información correctamente en todas las posiciones. El tiempo de inferencia se duplica al cuadruplicar los tokens de entrada (de ~5.2s a ~12.6s), pero la precisión no se ve afectada por la posición. Esto valida el uso de RAG con contextos grandes para cargar políticas y catálogos completos.

---

## Experimento 4: Diversidad de Respuestas por Temperatura

**Hipótesis:** Temperaturas bajas producen respuestas deterministas, mientras que temperaturas altas introducen variabilidad no deseada en tareas técnicas.

**Método:** Ejecución de 5 prompts idénticos con temperaturas 0.0, 0.7 y 1.2, midiendo el número de respuestas distintas.

**Resultados:**

| Temperatura | Respuestas Obtenidas | Distintas |
| :--- | :--- | :--- |
| 0.0 | InfraPilot, InfraPilot, InfraPilot, InfraPilot, InfraPilot | 1 |
| 0.7 | InfraPilot, InfraPilot, InfraPilot, InfraPilot, InfraPilot | 1 |
| 1.2 | InfraPilot, InfraPilot, Atlánti, Atlán, InfraPilot | 3 |

**Conclusión:** Temperaturas 0.0 y 0.7 garantizan consistencia total. La temperatura 1.2 introduce variabilidad significativa y respuestas truncadas o inconsistentes ("Atlánti", "Atlán"). Para la generación de código y validación de políticas, se debe evitar temperaturas altas.

---

## Experimento 5: Velocidad Local vs Servidor Compartido

**Hipótesis:** La inferencia local ofrece latencia predecible y control, mientras que el servidor compartido no está medido en esta configuración.

**Método:** Medición de velocidad de generación de tokens en hardware local (RTX 3060) y comparación con disponibilidad de datos del servidor compartido.

**Resultados:**

| Entorno | Tokens Salida | Segundos | Tokens/seg |
| :--- | :--- | :--- | :--- |
| Local (RTX 3060) | 315 | 9.3 | 33.9 |
| Servidor Compartido | sin medir | sin medir | sin medir |

**Conclusión:** La velocidad local es de 33.9 tokens/segundo. No hay datos comparativos del servidor compartido. Dado el control sobre la privacidad de los datos de Atlántica Logística y la capacidad medida de la GPU, la inferencia local es viable y preferible para mantener la privacidad y evitar cuellos de botella de red no medidos.

---

## Decisiones para el asistente

1.  **Modelo:** Utilizar `qwen3:4b` o `granite4:micro` según disponibilidad, priorizando `qwen3:4b` por su rendimiento en tareas de código, asegurando que la VRAM de 12 GB sea suficiente para `num_ctx` 16384.
2.  **num_ctx:** Configurar `num_ctx` en 16384 para permitir la carga completa de las políticas, catálogos y procedimientos en el contexto, facilitando la búsqueda RAG precisa.
3.  **Temperatura:** Establecer `temperature` en 0.0 para todas las tareas de generación de código, validación de políticas y estimación de costes para garantizar determinismo y precisión.
4.  **Entorno de Ejecución:** Ejecutar el modelo localmente en la RTX 3060 para garantizar la privacidad de los datos de la empresa y tener control sobre la latencia, evitando la dependencia de un servidor compartido no medido.
5.  **RAG:** Implementar RAG obligatorio para cargar los documentos `06_politica_infraestructura_cloud.md`, `07_catalogo_modulos_terraform.md` y `08_procedimiento_gestion_cambios.md` en cada solicitud, asegurando que las propuestas se validen contra la política actual.