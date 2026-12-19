# docs/cuaderno_experimentos.md

## Experimento 1: Tokens en diferentes idiomas y tipos de contenido
**Hipótesis:** El contenido de código y los documentos técnicos generarán una mayor cantidad de tokens por unidad de caracteres en comparación con el texto plano.
**Método:** Comparar la relación de tokens frente a caracteres y palabras en español, inglés, código y tres archivos de documentación.
**Resultados:**
| Texto | Caracteres | Palabras | Tokens |
| :--- | :--- | :--- | :--- |
| Español | 62 | 10 | 14 |
| Inglés | 61 | 9 | 10 |
| Código | 307 | 33 | 121 |
| 04_guia_estilo_python.md | 3061 | 456 | 863 |
| 05_arquitectura_referencia.md | 2325 | 352 | 566 |
| 08_procedimiento_gestion_cambios.md | 1891 | 320 | 494 |
**Conclusión:** El código es el contenido más denso en tokens por palabra. Se debe considerar este factor al calcular límites de contexto para revisiones de código.

## Experimento 2: Memoria de modelos con tres contextos
**Hipótesis:** El uso de contextos más amplios incrementará significativamente el consumo de memoria en GPU.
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
**Conclusión:** El modelo qwen3:4b muestra el mayor crecimiento de memoria al escalar el contexto, mientras que gemma3:4b es el más eficiente en contextos altos.

## Experimento 3: La aguja en el pajar
**Hipótesis:** La recuperación de información específica (aguja) es consistente en diferentes posiciones del contexto.
**Método:** Evaluar la recuperación de una "aguja" en posiciones 0.1, 0.5 y 0.9 con 3453 y 12033 tokens de entrada.
**Resultados:**
| Tokens Entrada | Posición | Encontrado | Segundos |
| :--- | :--- | :--- | :--- |
| 3453 | 0.1 | true | 2.9 |
| 3453 | 0.5 | true | 2.85 |
| 3453 | 0.9 | true | 2.89 |
| 12033 | 0.1 | true | 9.94 |
| 12033 | 0.5 | true | 8.34 |
| 12033 | 0.9 | true | 8.24 |
**Conclusión:** El modelo recupera la información correctamente en todas las posiciones, aunque el tiempo de respuesta aumenta con el volumen de tokens.

## Experimento 4: Diversidad con tres temperaturas
**Hipótesis:** Una temperatura de 0.0 garantiza respuestas consistentes, mientras que temperaturas altas pueden alterar el nombre del asistente.
**Método:** Comparar las respuestas del modelo ante tres niveles de temperatura (0.0, 0.7, 1.2).
**Resultados:**
| Temperatura | Respuestas | Distintas |
| :--- | :--- | :--- |
| 0.0 | DevAssist, DevAssist, DevAssist, DevAssist, DevAssist | 1 |
| 0.7 | DevAssist Atlántica, DevAssist Atlántica, DevAssist Atlántica, DevAssist Atlántica, DevAssist Atlántica | 1 |
| 1.2 | DevAssist_Atlantica, DevAssist_Atlantica, DevAssist_Atlantica, DevAssist_Atlantica, DevAssist_Atlantica | 1 |
**Conclusión:** Se debe usar temperatura 0.0 para tareas de precisión técnica y 0.7 para interacciones más naturales.

## Experimento 5: Velocidad local frente al servidor compartido
**Hipótesis:** La ejecución local ofrece una velocidad de tokens por segundo superior a la del servidor compartido.
**Método:** Comparar la velocidad de tokens de salida en entorno local frente a la medición del servidor.
**Resultados:**
| Entorno | Tokens Salida | Segundos | Tokens/s |
| :--- | :--- | :--- | :--- |
| Velocidad Local | 266 | 4.2 | 63.9 |
| Servidor Compartido | sin medir | sin medir | sin medir |
**Conclusión:** La velocidad local es de 63.9 tokens/s; se requiere medición del servidor para comparar.

## Decisiones para el asistente
Modelo: Gemma 4 12B.
num_ctx: 16384 para asegurar capacidad de lectura de documentos completos.
Temperatura: 0.0 para revisión de código y arquitectura; 0.7 para dudas generales.
Local: Ejecución en local para aprovechar la velocidad de 63.9 tokens/s.
RAG: No se requiere para documentos cortos, pero se evaluará si el volumen de archivos crece.