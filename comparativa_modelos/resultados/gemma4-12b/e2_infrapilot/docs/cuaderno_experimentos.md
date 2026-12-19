# docs/cuaderno_experimentos.md

## Experimento 1: Tokens en diferentes idiomas y tipos de contenido
**Hipótesis:** El contenido de código y los documentos técnicos consumen significativamente más tokens que el texto simple en idiomas naturales.
**Método:** Comparar la cantidad de tokens generados por fragmentos de texto en español, inglés, código y tres documentos de política/catálogo.
**Resultados:**
| Texto | Caracteres | Palabras | Tokens |
| :--- | :--- | :--- | :--- |
| Español | 62 | 10 | 14 |
| Inglés | 61 | 9 | 10 |
| Código | 307 | 33 | 121 |
| 06_politica_infraestructura_cloud.md | 2874 | 459 | 839 |
| 07_catalogo_modulos_terraform.md | 3118 | 548 | 1062 |
| 08_procedimiento_gestion_cambios.md | 1891 | 320 | 494 |
**Conclusión:** El asistente debe priorizar la eficiencia en el procesamiento de documentos técnicos, ya que un documento de política consume aproximadamente 60 veces más tokens que una frase en español.

## Experimento 2: Memoria de modelos con diferentes contextos
**Hipótesis:** El aumento del contexto (num_ctx) incrementa el consumo de memoria GPU de forma no lineal según el modelo.
**Método:** Medir la memoria total y en GPU para los modelos granite4:micro, gemma3:4b y qwen3:4b con contextos de 4096, 8192 y 16384.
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
**Conclusión:** El modelo qwen3:4b es el más exigente en memoria para contextos altos, mientras que gemma3:4b muestra mayor estabilidad de memoria al escalar a 16384.

## Experimento 3: La aguja en el pajar (Needle In A Haystack)
**Hipótesis:** El modelo mantiene la capacidad de recuperación de información en diferentes posiciones del contexto.
**Método:** Insertar una "aguja" en contextos de 3453 y 12033 tokens en posiciones 0.1, 0.5 y 0.9.
**Resultados:**
| Tokens Entrada | Posición | Encontrado | Segundos |
| :--- | :--- | :--- | :--- |
| 3453 | 0.1 | true | 2.85 |
| 3453 | 0.5 | true | 2.82 |
| 3453 | 0.9 | true | 2.85 |
| 12033 | 0.1 | true | 9.77 |
| 12033 | 0.5 | true | 8.22 |
| 12033 | 0.9 | true | 8.17 |
**Conclusión:** El modelo es fiable para recuperar información en cualquier posición, aunque el tiempo de respuesta aumenta significativamente en contextos de 12033 tokens.

## Experimento 4: Diversidad con tres temperaturas
**Hipótesis:** La temperatura afecta la consistencia de la respuesta del nombre del asistente.
**Método:** Evaluar la respuesta a una consulta con temperaturas de 0.0, 0.7 y 1.2.
**Resultados:**
| Temperatura | Respuestas | Distintas |
| :--- | :--- | :--- |
| 0.0 | InfraBot | 1 |
| 0.7 | InfraPrompt | 1 |
| 1.2 | InfraProxy | 1 |
**Conclusión:** A mayor temperatura, el modelo tiende a variar el nombre del asistente, por lo que se debe usar una temperatura baja para tareas de precisión.

## Experimento 5: Velocidad local frente al servidor compartido
**Hipótesis:** El procesamiento local ofrece una velocidad de tokens por segundo superior a la infraestructura compartida.
**Método:** Comparar la velocidad de salida de tokens en entorno local frente al servidor compartido.
**Resultados:**
| Entorno | Tokens Salida | Segundos | Tokens/s |
| :--- | :--- | :--- | :--- |
| Velocidad Local | 266 | 4.1 | 64.1 |
| Servidor Compartido | sin medir | sin medir | sin medir |
**Conclusión:** La velocidad local es de 64.1 tokens/s; se requiere medición del servidor compartido para comparar.

## Decisiones para el asistente
Modelo: Gemma 4 12B.
num_ctx: 16384 para asegurar la lectura de documentos completos.
Temperatura: 0.0 para generación de Terraform y validación de políticas (precisión).
Local: Ejecución en local para aprovechar la velocidad de 64.1 tokens/s.
RAG: Necesario para consultar el catálogo de módulos y políticas de infraestructura de forma eficiente.