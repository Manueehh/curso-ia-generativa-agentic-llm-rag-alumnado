# Sesión 12. Soluciones del profesor

[Práctica 12 de los tres equipos](practica/INFORME_PRACTICA_12.md) · Pipelines documentales (estructura y cifras por código, redacción controlada por el LLM), 15 documentos trazables en `salidas/`, validación en tres capas, calibración juez frente a personas, informes `docs/informe_validacion.md` y [comparativa de jueces](practica/COMPARATIVA_JUEZ.md) (`granite4:micro` frente a `gemma3:4b`).

Consulta también el [análisis de los ejercicios resueltos](../../sesion_12_documentacion/ANALISIS_12.md) y el [informe comparativo de la sesión 12](../../sesion_12_documentacion/INFORME_COMPARATIVO_12.md).

1. **Extracción estructurada y trazabilidad** (`s12_ej1_extraccion.py`). Actas a JSON Pydantic con normalización determinista de fechas y comprobación de nombres.
2. **Generación documental controlada** (`s12_ej2_generacion.py`). Plantilla de informe de estado con cálculos, semáforo y ordenación por código; resumen redactado por el LLM.
3. **Validación en tres capas** (`s12_ej3_validacion.py`). Comprobaciones deterministas, LLM como juez con salida estructurada y muestreo reproducible para revisión humana.

Desde la raíz del curso, ejecuta todas las pruebas deterministas (sin depender del modelo) con:

```bash
python -m pytest sesion_12_documentacion/tests soluciones_profesor/sesion_12/practica -v
```
