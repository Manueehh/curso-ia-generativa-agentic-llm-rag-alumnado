# docs/cuaderno_experimentos.md

## Experimento 1: Tokens por tipo de contenido
**Hipótesis:** El contenido de código y documentos requiere una mayor densidad de tokens por palabra en comparación con idiomas naturales.
**Método:** Comparación de tokens, palabras y caracteres en cuatro categorías de texto.
**Resultados:**
| Texto | Caracteres | Palabras | Tokens |
| :--- | :--- | :--- | :--- |
| Español | 62 | 10 | 14 |
| Inglés | 61 | 9 | 10 |
| Código | 307 | 33 | 121 |
| 09_metodologia_proyectos.md | 2566 | 415 | 693 |
**Conclusión:** El código y los documentos técnicos presentan una mayor complejidad de tokenización. El asistente debe priorizar el manejo de contextos largos para documentos de metodología.

## Experimento 2: Memoria de modelos y contextos
**Hipótesis:** El aumento del contexto (num_ctx) incrementa proporcionalmente el uso de memoria en GPU.
**Método:** Medición de memoria total y en GPU para tres modelos con tres niveles de contexto.
**Resultados:**
| Modelo | num_ctx | Memoria Total (GB) | En GPU (GB) |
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
**Conclusión:** El modelo qwen3:4b es el más exigente en memoria al escalar a 16384 tokens. Se recomienda granite4:micro para eficiencia de memoria.

## Experimento 3: La aguja en el pajar
**Hipótesis:** El modelo mantiene la recuperación de información específica en diferentes posiciones del contexto.
**Método:** Búsqueda de información en posiciones 0.1, 0.5 y 0.9 con diferentes volúmenes de tokens de entrada.
**Resultados:**
| Tokens Entrada | Posición | Encontrado | Segundos |
| :--- | :--- | :--- | :--- |
| 3453 | 0.1 | true | 2.88 |
| 3453 | 0.5 | true | 2.86 |
| 3453 | 0.9 | true | 2.96 |
| 12033 | 0.1 | true | 9.76 |
| 12033 | 0.5 | true | 8.29 |
| 12033 | 0.9 | true | 8.17 |
**Conclusión:** El modelo es capaz de recuperar información en cualquier posición, aunque el tiempo de respuesta aumenta significativamente con mayor volumen de tokens.

## Experimento 4: Diversidad con temperaturas
**Hipótesis:** La temperatura influye en la variabilidad de las respuestas del modelo.
**Método:** Evaluación de respuestas para la etiqueta "PMO Copilot" en tres niveles de temperatura.
**Resultados:**
| Temperatura | Respuestas | Distintas |
| :--- | :--- | :--- |
| 0.0 | PMO Copilot (x5) | 1 |
| 0.7 | PMO Copilot (x5) | 1 |
| 1.2 | PMO Copilot (x5) | 1 |
**Conclusión:** Para tareas de precisión como la gestión de actas y backlog, se debe mantener una temperatura baja para asegurar consistencia.

## Experimento 5: Velocidad local vs Servidor compartido
**Hipótesis:** El procesamiento local ofrece una velocidad de respuesta medible frente a la infraestructura compartida.
**Método:** Medición de tokens de salida y velocidad en entorno local.
**Resultados:**
| Métrica | Valor |
| :--- | :--- |
| Tokens Salida | 266 |
| Segundos | 4.2 |
| Tokens/s | 63.7 |
| Servidor Compartido | sin medir |
**Conclusión:** La velocidad local es de 63.7 tokens/s, suficiente para tareas de oficina. Se requiere medir el servidor para decidir la ubicación del despliegue.

## Decisiones para el asistente
Modelo: granite4:micro por su eficiencia en memoria.
num_ctx: 16384 para procesar documentos de metodología completos.
Temperatura: 0.0 para tareas de extracción de acciones y 0.7 para redacción de informes.
Local: Ejecución en local (RTX 3060) para garantizar privacidad de datos de Atlántica Logística.
RAG: Necesario para consultar el histórico de actas y el backlog completo sin exceder el contexto.