# docs/cuaderno_experimentos.md

## 1. Tokens en español, inglés, código y documentos

**Hipótesis**
El código y los documentos técnicos consumen más tokens por carácter que el texto natural en español o inglés, lo que afecta la ventana de contexto disponible para el asistente.

**Método**
Se midieron caracteres, palabras y tokens de muestras representativas de los idiomas y tipos de contenido utilizados en el proyecto.

**Resultados**

| Tipo de contenido | Caracteres | Palabras | Tokens | Ratio tokens/caracter |
| :--- | :--- | :--- | :--- | :--- |
| Español | 62 | 10 | 15 | 0.24 |
| Inglés | 61 | 9 | 12 | 0.20 |
| Código | 307 | 33 | 115 | 0.37 |
| Política Infraestructura | 2874 | 459 | 845 | 0.29 |
| Catálogo Terraform | 3118 | 548 | 1040 | 0.33 |
| Gestión de Cambios | 1891 | 320 | 499 | 0.26 |

**Conclusión**
El código es el contenido más "costoso" en términos de tokens (0.37 tokens/caracter), seguido del catálogo Terraform. El español consume ligeramente más tokens que el inglés. Para el asistente, esto implica que las respuestas con código Terraform ocuparán más contexto que las explicaciones en lenguaje natural, reduciendo la capacidad de retención de conversaciones largas si no se gestiona el historial.

## 2. Memoria de tres modelos con tres contextos

**Hipótesis**
El consumo de memoria GPU aumenta linealmente con el tamaño de la ventana de contexto (`num_ctx`) y varía significativamente entre modelos de diferentes tamaños.

**Método**
Se registró la memoria total y en GPU (GB) para los modelos `granite4:micro`, `gemma3:4b` y `qwen3:4b` en contextos de 4096, 8192 y 16384 tokens.

**Resultados**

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

**Conclusión**
`gemma3:4b` muestra la mayor eficiencia en memoria al escalar el contexto (solo +0.18 GB de 8k a 16k), mientras que `qwen3:4b` tiene el mayor incremento (+1.22 GB). `granite4:micro` es el más ligero en absoluto. Dado que el hardware local tiene 12 GB de VRAM, todos los modelos caben en GPU incluso en 16k, pero `qwen3:4b` deja menos margen para otros procesos o batches.

## 3. La aguja en el pajar

**Hipótesis**
El tiempo de búsqueda de información específica dentro de un contexto grande aumenta con el tamaño del contexto, pero la posición de la información dentro del prompt no afecta significativamente el tiempo de respuesta.

**Método**
Se insertó una "aguja" (dato específico) en posiciones relativas 0.1, 0.5 y 0.9 de contextos de 3497 y 12187 tokens. Se midió el tiempo en segundos para encontrarla.

**Resultados**

| Tokens Entrada | Posición | Encontrado | Segundos |
| :--- | :--- | :--- | :--- |
| 3497 | 0.1 | true | 18.91 |
| 3497 | 0.5 | true | 18.08 |
| 3497 | 0.9 | true | 17.95 |
| 12187 | 0.1 | true | 52.73 |
| 12187 | 0.5 | true | 52.56 |
| 12187 | 0.9 | true | 52.42 |

**Conclusión**
La posición de la información no influye en el tiempo de recuperación (variación < 1 segundo). Sin embargo, el tiempo de respuesta se triplica al pasar de ~3.5k a ~12k tokens (de ~18s a ~52s). Esto confirma que el costo computacional depende del tamaño total del contexto procesado, no de dónde está el dato.

## 4. Diversidad con tres temperaturas

**Hipótesis**
Temperaturas bajas generan respuestas deterministas y consistentes, mientras que temperaturas altas introducen variabilidad y alucinaciones o respuestas irrelevantes.

**Método**
Se solicitó al modelo identificar su rol/nombre 5 veces con temperaturas 0.0, 0.7 y 1.2.

**Resultados**

| Temperatura | Respuestas | Distintas |
| :--- | :--- | :--- |
| 0.0 | Pilot, Pilot, Pilot, Pilot, Pilot | 1 |
| 0.7 | Pilot, Pilo, Pilo, Pilot, InfraPilot | 3 |
| 1.2 | Arquitecto, Pampa, InfraPilot, Plataforma, Nubefiltro | 5 |

**Conclusión**
Temperatura 0.0 es totalmente determinista. Temperatura 0.7 introduce variabilidad menor pero mantiene la coherencia con el rol ("Pilot", "InfraPilot"). Temperatura 1.2 genera respuestas divergentes y potencialmente incorrectas ("Pampa", "Nubefiltro"), lo que es inaceptable para un asistente técnico que debe seguir normas estrictas.

## 5. Velocidad local frente al servidor compartido

**Hipótesis**
La ejecución local en hardware dedicado ofrece una velocidad predecible, mientras que el servidor compartido puede variar o no estar disponible para medición.

**Método**
Se midió la velocidad de generación de tokens en local (RTX 3060) y se intentó medir en servidor compartido.

**Resultados**

| Entorno | Tokens Salida | Segundos | Tokens/s |
| :--- | :--- | :--- | :--- |
| Local (RTX 3060) | 252 | 14.1 | 17.9 |
| Servidor Compartido | sin medir | sin medir | sin medir |

**Conclusión**
La velocidad local es de 17.9 tokens/s. No hay datos del servidor compartido, por lo que no se puede comparar directamente. Sin embargo, 17.9 tokens/s es suficiente para una interacción fluida en un asistente conversacional, aunque puede ser lento para generar archivos Terraform completos (que pueden tener cientos de líneas).

---

## Decisiones para el asistente

1.  **Modelo**: Seleccionar `qwen3:4b` por su equilibrio entre capacidad y memoria, o `gemma3:4b` si se prioriza la eficiencia de memoria al escalar contexto. `granite4:micro` es demasiado ligero para tareas complejas de lógica.
2.  **num_ctx**: Usar 8192 tokens como estándar para equilibrar velocidad y capacidad de retención. 16384 es viable en memoria pero lento (52s de latencia en pruebas de aguja).
3.  **Temperatura**: Fijar 0.0 para la generación de código Terraform y validación de políticas (determinismo crítico). Usar 0.7 para la conversación con el usuario (recogida de datos) para permitir naturalidad sin perder coherencia.
4.  **Local vs Servidor**: Ejecutar en local (RTX 3060) aprovechando los 12 GB de VRAM. La velocidad de 17.9 tokens/s es aceptable para el flujo de trabajo propuesto.
5.  **RAG**: No se requiere RAG complejo si el catálogo y la política caben en el contexto (total ~2.4k tokens). Sin embargo, para evitar saturar el contexto con código generado, se debe gestionar el historial de conversación o usar RAG ligero para recuperar solo las secciones relevantes de la política cuando sea necesario.