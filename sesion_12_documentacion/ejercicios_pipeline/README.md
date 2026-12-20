# Sesión 12 · Los tres ejercicios conectados

[Resultados y calibración simulada](INFORME_COMPARATIVO.md) · [Ejemplo del 24 de noviembre](salidas/2026-11-24/informe.md) · [Validación de ese archivo](salidas/2026-11-24/validacion.md)

Esta versión del laboratorio usa las cuatro actas del curso. No necesita backlog, historias de usuario ni entradas simuladas. El quinto documento de la práctica por equipos queda fuera del laboratorio.

## Ejecución desde la raíz del curso

Usa el entorno Python del curso con Pydantic 2, el cliente OpenAI y pytest. La configuración de Ollama se lee desde `comun.llm`. Para ejecutar las tres etapas con el modelo configurado usa el siguiente comando.

```powershell
python -X utf8 -m sesion_12_documentacion.ejercicios_pipeline.pipeline
```

Para comprobar los resultados entregados sin consultar al modelo y ejecutar las pruebas utiliza estos comandos.

```powershell
python -X utf8 -m sesion_12_documentacion.ejercicios_pipeline.pipeline --verificar
$dir = Join-Path $env:TEMP ([guid]::NewGuid().ToString('N'))
python -m pytest sesion_12_documentacion/ejercicios_pipeline/tests --basetemp=$dir
```

Para repetir el experimento original, el procesamiento de los mismos borradores y las pruebas de sensibilidad del juez, ejecuta en este orden.

```powershell
python -X utf8 sesion_12_documentacion/ejercicios_pipeline/original.py
python -X utf8 -m sesion_12_documentacion.ejercicios_pipeline.pipeline --comparar
python -X utf8 -m sesion_12_documentacion.ejercicios_pipeline.contraste
```

Cada ejecución escribe en `salidas/`. Conserva una copia si necesitas comparar versiones posteriores. El informe comparativo documenta la ejecución entregada. El modo `--solo-validar` vuelve a consultar al juez sobre el Markdown guardado, incluso si se ha modificado. El modo `--verificar` solo actualiza el índice del lote y comprueba la integridad de las versiones evaluadas.

## Recorrido del dato

1. [Extracción](s12_ej1_extraccion.py). El modelo produce un borrador estructurado. Las reglas del laboratorio localizan acciones en tablas, viñetas y pasajes de prosa, validan fechas y registran discrepancias. Cada `acta.json` conserva el borrador y un diccionario de evidencias por línea. En modo comparativo el borrador viene de [original.py](original.py), tras la normalización original.
2. [Generación](s12_ej2_generacion.py). Se vuelve a leer ese JSON. El modelo elige un extracto para la primera línea del resumen. Si altera la cita o su referencia, se utiliza la primera opción verificable. Python compone las otras dos líneas y las seis secciones. El fichero `generacion.json` registra solicitud, respuesta, sustituciones, tiempos y huellas.
3. [Validación](s12_ej3_validacion.py). Se vuelve a abrir el Markdown, se compara con el acta y se envía ese texto al juez. La nota suma un punto base y cuatro criterios booleanos. Los motivos y reglas quedan en `validacion.json` y `validacion.md`. El [índice](salidas/lote.json) separa las alertas obligatorias de una muestra reproducible del 20 %.
4. [Contraste](contraste.py). Se alteran dos copias temporales. Las respuestas y controles quedan en [contraste.json](salidas/contraste.json). Los originales se conservan.

## Límites del ejercicio

La extracción de acciones y acuerdos utiliza patrones específicos de las cuatro actas. Para admitir otro formato hay que ampliar los patrones y sus pruebas. Los indicadores de plazo y coste se muestran como «Sin dato» cuando faltan desviaciones. La versión actual solo utiliza la reunión de esa semana. No arrastra hitos ni riesgos de semanas anteriores. La selección de citas limita la capacidad de síntesis del modelo. Varias comprobaciones reconstruyen la plantilla con las mismas funciones, por lo que un error común puede pasar inadvertido. Las pruebas con valores esperados independientes y la revisión de las fuentes complementan esos controles.
