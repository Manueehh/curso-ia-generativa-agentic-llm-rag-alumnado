# Práctica 7 · Solución de referencia

Continuación de la práctica 6 para DevAssist, InfraPilot y PMO Copilot. Cada equipo tiene su ingesta, tres preguntas nuevas sin fuente y su evaluación. La [clasificación](docs/clasificacion_soluciones.md) es común.

| Reto | Ingesta | Checklist | Ficha |
| --- | --- | --- | --- |
| DevAssist | [rag/ingesta.py](e1_devassist/rag/ingesta.py) | [Calidad](e1_devassist/docs/checklist_rag.md) | [Patrón](e1_devassist/docs/ficha_patron_agente.md) |
| InfraPilot | [rag/ingesta.py](e2_infrapilot/rag/ingesta.py) | [Calidad](e2_infrapilot/docs/checklist_rag.md) | [Patrón](e2_infrapilot/docs/ficha_patron_agente.md) |
| PMO Copilot | [rag/ingesta.py](e3_pmo_copilot/rag/ingesta.py) | [Calidad](e3_pmo_copilot/docs/checklist_rag.md) | [Patrón](e3_pmo_copilot/docs/ficha_patron_agente.md) |

## Reproducción

Desde la raíz, instala las dependencias del curso y arranca Ollama con `embeddinggemma` y `gemma3:4b`. Para reproducir con Ollama local en PowerShell:

```powershell
$env:LLM_BASE_URL = 'http://localhost:11434/v1'
$env:EMBED_MODEL = 'embeddinggemma'
$p = 'soluciones_profesor/sesion_07/practica/practica.py'
python $p todos --ingesta
python $p todos --ingesta
python $p todos --evaluar
```

La segunda ingesta devuelve cero trozos indexados. Los índices se guardan en `indices/chroma_practica7/`; usa `--indice` para regenerarlos en una carpeta vacía. Ejecuta las ingestas de una misma colección en serie.

Se conserva el corpus y el ranking de la práctica 6. DevAssist usa semántica y cortes de hasta 1500 caracteres. InfraPilot usa semántica y cortes de hasta 500. PMO Copilot usa BM25 + semántica con RRF 60 y un máximo de un fragmento por documento. PMO excluye las fuentes restringidas antes de la recuperación. El texto y los metadatos de cada documento determinan su huella. Los trozos incorporan la huella en Chroma, lo que permite detectar cambios y eliminar fragmentos retirados.

La evaluación toma las 16 preguntas del equipo de la práctica 6 y añade tres sin fuente. Recupera cuatro fragmentos y genera con `gemma3:4b`, salida estructurada y comprobación de citas. Guarda el texto, las referencias, la latencia y la puntuación por pregunta en el JSON del equipo.

## Demostración

Abre la [presentación de la revisión intermedia](../../../docs/presentacion/practica_07_revision.html) y selecciona el reto. Cada equipo dispone de ocho minutos.

```powershell
python $p e1_devassist --pregunta '¿Se redondea con ROUND_HALF_UP o con ROUND_HALF_EVEN?'
python $p e1_devassist --pregunta '¿Qué versión de Kotlin exige la guía para los servicios Android?'
python $p e2_infrapilot --pregunta '¿Cuántos nodos admite cluster_k8s?'
python $p e2_infrapilot --pregunta '¿Qué módulo del catálogo crea una cola SQS?'
python $p e3_pmo_copilot --pregunta '¿Por qué FARO-142 pasa al sprint 23?'
python $p e3_pmo_copilot --pregunta '¿Cuál es el presupuesto total aprobado de Faro 2.0?'
```

## Pruebas

```powershell
python -m pytest sesion_07_indexacion_agentes soluciones_profesor/sesion_06/practica -q --basetemp "indices/pytest-s07-$PID"
```
