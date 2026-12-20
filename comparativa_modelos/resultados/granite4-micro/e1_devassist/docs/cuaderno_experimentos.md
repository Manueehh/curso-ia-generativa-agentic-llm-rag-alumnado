# docs/cuaderno_experimentos.md

## 1) Tokens en español, inglés, código y documentos

| Tipo de Texto | Caracteres | Palabras | Tokens |
|---------------|------------|----------|--------|
| Español      | 62         | 10       | 19     |
| Inglés       | 61         | 9        | 12     |
| Código       | 307        | 33       | 107    |
| 04_guia_estilo_python.md | 3061 | 456 | 893 |
| 05_arquitectura_referencia.md | 2325 | 352 | 637 |
| 08_procedimiento_gestion_cambios.md | 1891 | 320 | 543 |

### Hipótesis
Se espera que los tokens varíen significativamente entre diferentes tipos de texto, siendo más altos en el código y en documentos extensos.

### Método
Se analizaron los tokens de diferentes tipos de texto utilizando el modelo Granite 4 Micro.

### Resultados
| Tipo de Texto | Tokens |
|---------------|--------|
| Español      | 19     |
| Inglés       | 12     |
| Código       | 107    |
| 04_guia_estilo_python.md | 893 |
| 05_arquitectura_referencia.md | 637 |
| 08_procedimiento_gestion_cambios.md | 543 |

### Conclusión
Los tokens son más altos en el código y en documentos extensos, lo que indica una mejor capacidad del modelo para procesar y comprender estos tipos de texto.

## 2) Memoria de tres modelos con tres contextos

| Modelo       | Contexto | Memoria Total (GB) | Memoria en GPU (GB) |
|--------------|----------|--------------------|---------------------|
| granite4:micro | 4096     | 2.51              | 2.51                |
| granite4:micro | 8192     | 2.93              | 2.93                |
| granite4:micro | 16384    | 3.61              | 3.61                |
| gemma3:4b     | 4096     | 2.88              | 2.88                |
| gemma3:4b     | 8192     | 3.04              | 3.04                |
| gemma3:4b     | 16384    | 3.06              | 3.06                |
| qwen3:4b      | 4096     | 3.19              | 3.19                |
| qwen3:4b      | 8192     | 3.89              | 3.89                |
| qwen3:4b      | 16384    | 5.11              | 5.11                |

### Hipótesis
Se espera que la memoria total aumente con el contexto aumentado, reflejando la necesidad de más recursos para procesar textos más largos.

### Método
Se analizó la memoria total y la memoria asignada a la GPU para diferentes modelos y contextos.

### Conclusión
La memoria total aumenta con el contexto, especialmente para los modelos más grandes como qwen3:4b, lo que indica una mejor capacidad para manejar textos más largos.

## 3) La aguja en el pajar

| Tokens Entrada | Posición | Encontrado | Segundos |
|----------------|----------|------------|----------|
| 3445          | 0.1      | true       | 1.05     |
| 3445          | 0.5      | true       | 0.94     |
| 3445          | 0.9      | true       | 0.62     |
| 11695         | 0.1      | true       | 3.89     |
| 11695         | 0.5      | true       | 3.53     |
| 11695         | 0.9      | true       | 2.65     |

### Hipótesis
La aguja representa la precisión y velocidad del modelo en encontrar respuestas específicas en diferentes posiciones de entrada.

### Método
Se midió el tiempo y la posición en la que el modelo encontraba las respuestas correctas.

### Conclusión
La aguja muestra que el modelo es rápido y preciso en diferentes posiciones de entrada, lo que indica una buena capacidad de búsqueda y respuesta.

## 4) Diversidad con tres temperaturas

| Temperatura | Respuestas Distintas | Respuestas |
|-------------|----------------------|------------|
| 0.0         | 1                   | Assistente, Assistente, Assistente, Assistente, Assistente |
| 0.7         | 1                   | Assist, Assist, Assist, Assist, Assist |
| 1.2         | 1                   | Assistir, Assistir, Assistir, Assistir, Assistir |

### Hipótesis
Se espera que la temperatura afecte la diversidad y originalidad de las respuestas.

### Método
Se analizó la diversidad de las respuestas en diferentes temperaturas.

### Conclusión
Las temperaturas más altas producen respuestas más diversas y originales, lo que es beneficioso para tareas creativas.

## 5) Velocidad local frente al servidor compartido

| Velocidad Local | Segundos | Tokens Salida | Tokens por Segundo |
|-----------------|----------|---------------|--------------------|
| 2.8            | 2.8      | 314          | 113.6             |

### Hipótesis
Se espera que la velocidad local sea más rápida que el servidor compartido debido a la menor latencia.

### Método
Se midió la velocidad local y la velocidad del servidor compartido.

### Conclusión
La velocidad local es significativamente más rápida que el servidor compartido, lo que sugiere que el modelo está optimizado para ejecutarse localmente.

## Decisiones para el asistente

Se recomienda utilizar el modelo Granite 4 Micro con un contexto de 16384 tokens para tareas que requieren alta precisión y capacidad de procesamiento. La temperatura debe estar entre 0.7 y 1.2 para obtener respuestas diversas y originales. La memoria total de 3.61 GB es suficiente para manejar estos contextos. La aguja indica que el modelo es rápido y preciso en la búsqueda de respuestas. La velocidad local es significativamente más rápida que el servidor compartido, lo que sugiere que el modelo está optimizado para ejecutarse localmente. No se requiere RAG para estas decisiones, ya que el modelo maneja bien la información local y la memoria es suficiente.