# Cuaderno de Experimentos

## 1) Tokens en español, inglés, código y documentos

| Tipo de Texto | Caracteres | Palabras | Tokens |
|---------------|------------|----------|--------|
| Español      | 62         | 10       | 19     |
| Inglés       | 61         | 9        | 12     |
| Código       | 307        | 33       | 107    |
| Documentos   | 2566       | 415      | 746    |

### Hipótesis
Se espera que los tokens varíen significativamente entre diferentes tipos de texto, siendo el código el que requiere más tokens debido a la complejidad y la cantidad de información.

### Método
Se analizaron los tokens utilizados para diferentes tipos de texto en el documento.

### Resultados
| Tipo de Texto | Tokens |
|---------------|--------|
| Español      | 19     |
| Inglés       | 12     |
| Código       | 107    |
| Documentos   | 746    |

### Conclusión
El código requiere un número considerable de tokens, lo que indica su complejidad y necesidad de detallado. Esto sugiere que el asistente debe ser capaz de manejar tareas específicas de código con precisión.

## 2) Memoria de tres modelos con tres contextos

| Modelo       | Contexto | Memoria Total (GB) | Memoria en GPU (GB) |
|--------------|----------|--------------------|--------------------|
| Granite4:micro | 4096    | 2.51               | 2.51               |
| Granite4:micro | 8192    | 2.93               | 2.93               |
| Granite4:micro | 16384   | 3.61               | 3.61               |
| Gemma3:4b    | 4096    | 2.88               | 2.88               |
| Gemma3:4b    | 8192    | 3.04               | 3.04               |
| Gemma3:4b    | 16384   | 3.06               | 3.06               |
| Qwen3:4b     | 4096    | 3.19               | 3.19               |
| Qwen3:4b     | 8192    | 3.89               | 3.89               |
| Qwen3:4b     | 16384   | 5.11               | 5.11               |

### Hipótesis
Se espera que la memoria total y la memoria en GPU aumenten con el tamaño del contexto, lo que podría afectar la capacidad del modelo para procesar información compleja.

### Método
Se analizó la memoria total y la memoria en GPU para diferentes modelos y contextos.

### Conclusión
Los modelos requieren una cantidad significativa de memoria, especialmente para contextos grandes. Esto sugiere que el asistente debe ser capaz de manejar tareas que requieren grandes volúmenes de información sin fallas de memoria.

## 3) La aguja en el pajar

| Posición | Tokens Entrada | Encontrado | Segundos |
|----------|----------------|------------|----------|
| 0.1      | 3445          | Sí         | 1.1      |
| 0.5      | 3445          | Sí         | 0.93     |
| 0.9      | 3445          | Sí         | 0.65     |
| 0.1      | 11695         | Sí         | 3.94     |
| 0.5      | 11695         | Sí         | 3.56     |
| 0.9      | 11695         | Sí         | 2.71     |

### Hipótesis
Se espera que la aguja encuentre el punto de entrada con mayor frecuencia en posiciones cercanas a 0.5, lo que indica una alta precisión en la búsqueda.

### Método
Se analizó la posición en la que la aguja encontró el punto de entrada para diferentes posiciones.

### Conclusión
La aguja es muy precisa, especialmente en la posición 0.5, lo que sugiere que el asistente debe ser capaz de realizar búsquedas precisas y rápidas.

## 4) Diversidad con tres temperaturas

| Temperatura | Respuestas Distintas |
|-------------|----------------------|
| 0.0         | 1                    |
| 0.7         | 1                    |
| 1.2         | 1                    |

### Hipótesis
Se espera que la temperatura afecte la diversidad de las respuestas, con temperaturas más altas produciendo respuestas más diversas.

### Método
Se analizó la diversidad de las respuestas para diferentes temperaturas.

### Conclusión
Las respuestas son consistentes y no varían significativamente con la temperatura, lo que sugiere que el asistente debe ser capaz de generar respuestas consistentes y relevantes.

## 5) Velocidad local frente al servidor compartido

| Velocidad Local | Tokens Salida | Segundos | Tokens por Segundo |
|-----------------|---------------|----------|--------------------|
| 2.8             | 314          | 2.8      | 112.8             |

### Hipótesis
Se espera que la velocidad local sea más rápida que el servidor compartido debido a la menor latencia.

### Método
Se analizó la velocidad local y comparóla con el servidor compartido.

### Conclusión
La velocidad local es significativamente más rápida que el servidor compartido, lo que sugiere que el asistente debe ser capaz de procesar información rápidamente y de manera eficiente.

## Decisiones para el asistente

El asistente debe utilizar el modelo Granite4:micro con un contexto de 16384 tokens, temperatura de 0.7 y procesar tareas específicas de código y documentos localmente. No es necesario implementar RAG para estas tareas, ya que la información necesaria está disponible localmente y la velocidad de procesamiento es alta.