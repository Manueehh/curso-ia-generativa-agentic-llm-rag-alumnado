# Comparativa de estrategias de búsqueda · R1 DevAssist

**Fecha:** 11/12/2026 · **Entorno:** Ollama local, `embeddinggemma` y `bge-m3`, `rank-bm25` 0.2.2, Chroma 1.5.9.
**Corpus:** los 12 documentos de Atlántica troceados por secciones (76 trozos con 1.500 caracteres como máximo y 81 con 500).
**Preguntas:** [`evals/preguntas_recuperacion.jsonl`](../evals/preguntas_recuperacion.jsonl), 16 en total: 5 literales, 5 parafraseadas, 4 con códigos o identificadores y 2 sin fuente. Las métricas se calculan sobre las 14 que tienen fuente.
**Reproducción:** `python soluciones_profesor/sesion_06/practica/comparar.py e1_devassist`. El detalle de cada pregunta está en [`resultados_comparativa.json`](resultados_comparativa.json).

Hit@k y MRR se calculan por **documento**, como en el ejercicio 3: se mira el primer documento distinto del ranking. La latencia es la media por consulta medida con `medir`: incluye el embedding de la pregunta y no incluye la indexación.

## Tabla

| Configuración | Hit@1 | Hit@3 | MRR | Fallos (no está en el top 3) | Fallos solo en el top 1 | Latencia media |
| --- | ---: | ---: | ---: | --- | --- | ---: |
| BM25 | 0.786 | 0.857 | 0.839 | E1-R09, E1-R10 | E1-R07 | 0.1 ms |
| Semántica (`embeddinggemma`) | 0.786 | 0.857 | 0.850 | E1-R10, E1-R11 | E1-R12 | 44.1 ms |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.863 | E1-R09 | E1-R10, E1-R11 | 55.0 ms |
| Semántica con trozos de 500 caracteres | 0.786 | 0.857 | 0.850 | E1-R10, E1-R11 | E1-R12 | 45.6 ms |
| **Variante del equipo:** semántica con `bge-m3` | 0.786 | 0.857 | 0.824 | E1-R09, E1-R11 | E1-R10 | 90.3 ms |
| Variante: híbrida RRF con `bge-m3` | 0.786 | 0.929 | 0.845 | E1-R09 | E1-R10, E1-R11 | 87.7 ms |
| Mejora: semántica con el código en el prefijo | **0.929** | **1.000** | **0.964** | — | E1-R10 | 45.9 ms |
| Mejora: semántica 500 con el código en el prefijo | 0.929 | 1.000 | 0.964 | — | E1-R10 | 44.8 ms |
| Mejora: híbrida RRF con el código en el prefijo | 0.857 | 0.929 | 0.911 | E1-R09 | E1-R10 | 44.7 ms |

Las tres filas «Mejora» no estaban planificadas: salieron del análisis de los fallos E1-R11 y E1-R12, explicado más abajo.

## Análisis de fallos

| Pregunta | Dónde falla | Qué recupera en su lugar | Diagnóstico |
| --- | --- | --- | --- |
| **E1-R07** «¿Cómo dejo trazas en lugar de sacar mensajes por pantalla en producción?» | BM25 (top 1) | La política de seguridad, que habla de registros y producción | **Vocabulario.** La guía dice `print` y `logging`, y la pregunta no usa ninguna de las dos palabras. La semántica sí relaciona «sacar por pantalla» con `print`. |
| **E1-R09** «¿Cómo organizo las carpetas de un microservicio nuevo?» | BM25, híbrida, `bge-m3` | La guía de estilo y la política de seguridad | **Vocabulario.** La sección correcta («Estructura de un servicio») es casi solo un árbol de directorios: no contiene «carpetas» ni «microservicio». Con RRF, el ruido de BM25 hunde el acierto de la semántica, que la ponía primera. |
| **E1-R10** «Se me ha colado un token en un commit, ¿qué hago?» | Todas (en las ganadoras queda segunda) | La guía de estilo, por su apartado de commits | **Ambigüedad.** «Commit» apunta a la guía (Conventional Commits) y la respuesta está en ATL-SEG-002 §5, que dice «credenciales y claves de API», no «token». La pregunta mezcla dos temas, así que es razonable que la respuesta salga segunda con k=3. |
| **E1-R11** «¿Qué reglas de ruff exige ATL-DES-004?» | Semántica, 500 y `bge-m3` (ni siquiera en el top 3) | El catálogo de Terraform y la política de IA | **Troceado e ingesta.** `cargar_trozos` quita el front matter, así que el código `ATL-DES-004` solo queda en los metadatos: **ningún trozo contiene el código de su documento**. Con el código, el embedding de la pregunta se va a documentos que sí contienen códigos `ATL-…` en el cuerpo. |
| **E1-R12** «Según ATL-ARQ-005, ¿qué hace falta para usar una tecnología…?» | Semántica (top 1) | El manual de incorporación | **Troceado e ingesta.** La causa es la misma que en E1-R11. |

**Corrección aplicada:** se añade el código del documento a la cabecera de cada trozo (`Guía de estilo de Python (ATL-DES-004) — 1. Versión y herramientas`). Con eso se resuelven E1-R11 y E1-R12 en la semántica, sube Hit@1 de 0.786 a 0.929 y la latencia no cambia.

Otras observaciones:

- **Trozos de 500 caracteres:** apenas cambia nada. 18 secciones superan los 500 caracteres, pero `trocear_por_secciones` solo corta entre párrafos, y una tabla o una lista sin líneas en blanco no se puede dividir. El resultado es que solo aparecen 5 trozos nuevos (de 76 a 81), y ninguno en la guía de estilo. En este corpus el tamaño máximo no es la palanca.
- **`bge-m3`:** no mejora (MRR 0.824 frente a 0.850), dobla la latencia (90 ms frente a 44 ms) y ocupa el doble en disco (1,2 GB frente a 621 MB). Se descarta para estos documentos en español.
- **Preguntas sin fuente:** con la ganadora, la similitud del primer resultado es 0.381 para Java (E1-R15) y 0.408 para el ORM (E1-R16). Las dos superan a preguntas con fuente que se aciertan (la mínima es 0.320). **No hay umbral de similitud que separe** «sin fuente» de «con fuente». Además, E1-R16 trae la arquitectura de referencia (PostgreSQL y FastAPI), un contexto que tienta al modelo a inventar «SQLAlchemy». La abstención tiene que resolverse en la generación (prompt con «si no está en las fuentes, dilo» y comprobación de citas), no en el buscador.

## Decisión

**Búsqueda semántica con `embeddinggemma`, troceado por secciones de 1.500 caracteres como máximo, código del documento en el prefijo de cada trozo y k = 3.**

- Es la mejor en las tres métricas (Hit@1 0.929, Hit@3 1.000, MRR 0.964) con 46 ms por consulta.
- La híbrida con prefijo es peor (MRR 0.911): en este reto las preguntas son de concepto («organizo las carpetas», «decimales normal») y BM25 aporta más ruido que señal. El caso que justificaba BM25 (códigos `ATL-…`) queda cubierto por el prefijo.
- Con 500 caracteres el resultado es el mismo, pero se queda en 1.500 porque genera menos trozos y es lo que ya decidió ADR-001.

La decisión se recoge en [ADR-004](../../../ADR-004.md). La implementación está en [`rag/busqueda.py`](../rag/busqueda.py), con colección Chroma persistente y los filtros `desarrollo`, `guia_estilo`, `arquitectura` y `normas`, o un `documento` concreto.

## Sesión 7: trozos frente a documentos

La comparativa mide ahora también **Hit@3 por trozo**: si la fuente está en los tres primeros trozos sin deduplicar, que es lo que recibe el modelo con `buscar(k=3)`. Con la configuración elegida (semántica con código en el prefijo) vale **1.000**, igual que Hit@3 por documento. La fila «Sesión 7: ganadora deduplicada (1 trozo por documento)» de [`resultados_comparativa.json`](resultados_comparativa.json) da los mismos resultados. Por eso `rag/busqueda.py` deja `MAX_POR_DOCUMENTO = None`, aunque admite el parámetro `max_por_documento`. La abstención en la generación está medida en [`resultados_generacion.json`](resultados_generacion.json).
