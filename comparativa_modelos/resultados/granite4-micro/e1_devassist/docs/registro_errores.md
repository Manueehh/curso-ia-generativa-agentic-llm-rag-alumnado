# Encargo

Revisa estas ejecuciones del agente y escribe `docs/registro_errores.md`: una tabla con una fila por caso y las columnas Caso, Qué pasó, Tipo de error, Paso de la traza donde empieza y Corrección propuesta. Si el caso es correcto, escribe «Sin error». Tipos: recuperación insuficiente, datos inventados, herramienta equivocada o no usada, argumentos inválidos, objetivo malinterpretado, bucle, exceso de autonomía. Termina con el error más frecuente y la mejora prioritaria.

| Caso | Qué pasó | Tipo de error | Paso de la traza donde empieza | Corrección propuesta |
|------|---------|---------------|--------------------------------|----------------------|
| 1 | Se intentó calcular el precio de un envío usando `float` | Uso incorrecto de tipo numérico | En la función `calcular_tarifa` cuando se procesa el parámetro `km` | Asegurar que `km` siempre sea de tipo `Decimal` y redondear al redondeo `ROUND_HALF_UP` a 2 decimales | 
| 2 | No se cumplía con la longitud máxima de línea de 100 caracteres según `black` | Formateo de código | En el archivo `calculo.py` donde se define la función `calcular_tarifa` | Ajustar el código para que cumpla con el formateador `black` con longitud de línea de 100 caracteres | 
| 3 | No se usaban docstrings ni tipos en la función `calcular_tarifa` | Falta de documentación y tipos | En la función `calcular_tarifa` | Agregar docstrings y especificar tipos para todos los parámetros y el retorno | 
| 4 | No se usaba `print` sino `logging` para mensajes informativos | Uso incorrecto de funcionalidad | En el bloque de código que imprime el resultado de la tarifa | Reemplazar `print` por `logging.info` o `logging.debug` | 
| 5 | No se usaban importaciones específicas de módulos | Importación incorrecta | En el archivo `calculo.py` donde se importan los módulos | Importar solo los módulos necesarios en lugar de `from ... import *` | 
| 6 | No se comparaban valores con `== True` o `!= None` | Comparación incorrecta | En las condiciones de los if dentro de la función `calcular_tarifa` | Usar comparaciones directas como `km == 125.5` y `km != None` | 
| 7 | No se revisó la cobertura de pruebas mínima del 80% | Falta de pruebas | En la carpeta `tests/` del repositorio | Asegurar que se escriban al menos 80% de pruebas con `pytest` | 
| 8 | No se confirmó la aprobación de otra persona ni el pipeline verde | Proceso de integración incorrecto | En la solicitud de merge request | Asegurar que haya al menos una aprobación de otro miembro y que el pipeline esté en verde | 
| 9 | No se consultó la versión de Java de Faro | Información incorrecta | En la documentación de la integración con Faro | Confirmar que Faro usa Java 17 | 
| 10 | No se revisó la cobertura de pruebas ni la aprobación de otra persona | Proceso de integración incorrecto | En la solicitud de merge request | Asegurar que se cumpla con las reglas de revisión y cobertura de pruebas | 

### Error más frecuente y mejora prioritaria

El error más frecuente identificado es **No se cumplía con la longitud máxima de línea de 100 caracteres según `black`**. Esta es una de las más críticas ya que afecta la legibilidad y el cumplimiento de la guía de estilo. La mejora prioritaria es **Ajustar el código para que cumpla con el formateador `black` con longitud de línea de 100 caracteres**. Esto asegurará que todo el código sea consistente y fácil de leer, facilitando la revisión y el mantenimiento.