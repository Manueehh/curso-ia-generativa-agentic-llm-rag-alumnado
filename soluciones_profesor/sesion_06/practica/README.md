# Práctica 6 · Solución de referencia para los tres equipos

Cada carpeta de equipo reproduce la estructura de su repositorio (`evals/`, `docs/`, `rag/`, `tests/`). El código común está en `nucleo.py` para no repetirlo tres veces. Un equipo real lo tendría dentro de su propio `rag/`.

| Equipo | Preguntas | Comparativa | Búsqueda persistente | Prueba |
| --- | --- | --- | --- | --- |
| R1 · DevAssist | [`e1_devassist/evals/preguntas_recuperacion.jsonl`](e1_devassist/evals/preguntas_recuperacion.jsonl) | [`e1_devassist/docs/comparativa_busqueda.md`](e1_devassist/docs/comparativa_busqueda.md) | [`e1_devassist/rag/busqueda.py`](e1_devassist/rag/busqueda.py) | [`e1_devassist/tests/test_busqueda.py`](e1_devassist/tests/test_busqueda.py) |
| R2 · InfraPilot | [`e2_infrapilot/evals/preguntas_recuperacion.jsonl`](e2_infrapilot/evals/preguntas_recuperacion.jsonl) | [`e2_infrapilot/docs/comparativa_busqueda.md`](e2_infrapilot/docs/comparativa_busqueda.md) | [`e2_infrapilot/rag/busqueda.py`](e2_infrapilot/rag/busqueda.py) | [`e2_infrapilot/tests/test_busqueda.py`](e2_infrapilot/tests/test_busqueda.py) |
| R3 · PMO Copilot | [`e3_pmo_copilot/evals/preguntas_recuperacion.jsonl`](e3_pmo_copilot/evals/preguntas_recuperacion.jsonl) | [`e3_pmo_copilot/docs/comparativa_busqueda.md`](e3_pmo_copilot/docs/comparativa_busqueda.md) | [`e3_pmo_copilot/rag/busqueda.py`](e3_pmo_copilot/rag/busqueda.py) | [`e3_pmo_copilot/tests/test_busqueda.py`](e3_pmo_copilot/tests/test_busqueda.py) |

El paso a paso de lo que se hizo en cada equipo está en [`INFORME_PRACTICA_06.md`](INFORME_PRACTICA_06.md). Las conclusiones comunes y la decisión de arquitectura están en [`soluciones_profesor/sesion_06/ADR-004.md`](../ADR-004.md).

## Piezas

- `nucleo.py`: reutiliza las soluciones de los ejercicios 2, 3 y 4 y `medir` de la sesión 2. Añade la semántica con el modelo como parámetro, la híbrida con `k` de RRF configurable, la reordenación con el LLM, la evaluación con Hit@1, Hit@3, MRR y latencia, y `IndiceChroma` (persistente, con filtros antes de recuperar y reindexado solo si cambia el corpus).
- `comparar.py`: mide todas las configuraciones de un equipo y guarda el detalle por pregunta en `<equipo>/docs/resultados_comparativa.json`. Incluye las mejoras del punto 10 del informe: Hit@3 por trozo, deduplicación por documento, actas por párrafos y reordenación con `gemma3:4b` o solo para las preguntas ambiguas.
- `generacion.py` (punto 10.3, puente con la sesión 7): genera la respuesta con abstención, en texto libre o con salida estructurada, y con comprobación de citas. La evalúa con las métricas del ejercicio 2 de la sesión 7 y guarda `<equipo>/docs/resultados_generacion.json`.
- `<equipo>/rag/corpus.py`: qué se indexa y con qué metadatos. PMO añade las actas y el informe y redacta el dato de salud del acta del 24/11.

## Cómo se ejecuta

```bash
# Reto 1: comparativa (necesita Ollama con embeddinggemma; el equipo 1 también bge-m3)
python soluciones_profesor/sesion_06/practica/comparar.py todos

# Punto 10.3: generación con abstención (necesita granite4:micro y gemma3:4b; unos 10 min por equipo en CPU)
python soluciones_profesor/sesion_06/practica/generacion.py todos

# Pruebas (desde la raíz del curso): lógica con el LLM falso; humo con el modelo real
pytest soluciones_profesor/sesion_06/practica
CURSO_LLM_REAL=1 pytest soluciones_profesor/sesion_06/practica
# En PowerShell: $env:CURSO_LLM_REAL=1; pytest soluciones_profesor/sesion_06/practica

# Reto 2: búsqueda (desde la carpeta practica)
cd soluciones_profesor/sesion_06/practica
python -m e2_infrapilot.rag.busqueda "¿Cuántos nodos admite cluster_k8s?"
```

El índice queda en `indices/chroma_practica6/` (una colección por equipo y modelo de embeddings) y la caché de embeddings de la comparativa en `indices/cache_practica6/`. Git ignora las dos.
