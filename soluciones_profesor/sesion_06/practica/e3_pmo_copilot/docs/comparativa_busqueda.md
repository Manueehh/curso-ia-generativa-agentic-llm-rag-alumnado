# Comparativa de estrategias de búsqueda · R3 PMO Copilot

**Fecha:** 11/12/2026 · **Entorno:** Ollama local, `embeddinggemma` para los embeddings y `granite4:micro` para reordenar, `rank-bm25` 0.2.2, Chroma 1.5.9.
**Corpus:** los 12 documentos generales, las 4 actas de Faro 2.0 (`cargar_trozos(carpeta=DATOS / "proyectos" / "actas")`) y el informe de estado del 20/11. Son 95 trozos con 1.500 caracteres como máximo y 106 con 500. El acta del 24/11 se indexa **minimizada**: «estará de baja … por una intervención programada» pasa a «estará ausente … [motivo personal omitido]» (ADR-003). El backlog no se indexa (ADR-002).
**Preguntas:** [`evals/preguntas_recuperacion.jsonl`](../evals/preguntas_recuperacion.jsonl), 16 en total: 5 literales, 5 parafraseadas, 4 con códigos, fechas o siglas (`FARO-142`, `FARO-123`, «17/11», «DoR») y 2 sin fuente. Las métricas se calculan sobre las 14 que tienen fuente. 7 de las 14 tienen su respuesta en actas o en el informe.
**Reproducción:** `python soluciones_profesor/sesion_06/practica/comparar.py e3_pmo_copilot`. El detalle de cada pregunta está en [`resultados_comparativa.json`](resultados_comparativa.json).

Hit@k y MRR se calculan por documento (primer documento distinto del ranking). La latencia es la media por consulta medida con `medir` y no incluye la indexación.

## Tabla

| Configuración | Hit@1 | Hit@3 | MRR | Fallos (no está en el top 3) | Fallos solo en el top 1 | Latencia media |
| --- | ---: | ---: | ---: | --- | --- | ---: |
| BM25 | 0.786 | 0.929 | 0.845 | E3-R09 | E3-R06, E3-R10 | 0.1 ms |
| Semántica (`embeddinggemma`) | 0.643 | 0.786 | 0.750 | E3-R10, E3-R11, E3-R14 | E3-R05, E3-R13 | 44.5 ms |
| Híbrida RRF (k=60, 20 candidatos) | 0.643 | 1.000 | 0.809 | — | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 | 53.3 ms |
| Semántica con trozos de 500 caracteres | 0.714 | 0.857 | 0.802 | E3-R05, E3-R14 | E3-R10, E3-R13 | 45.0 ms |
| **Variante del equipo:** híbrida + reordenación con el LLM (8 candidatos) | 0.786 | 0.929 | 0.875 | E3-R09 | E3-R10, E3-R13 | 3.713 ms |
| Variante: semántica + reordenación con el LLM (8 candidatos) | 0.571 | 0.786 | 0.708 | E3-R05, E3-R09, E3-R10 | E3-R06, E3-R11, E3-R14 | 3.587 ms |
| Mejora: semántica con código o fecha en el prefijo | 0.643 | 0.857 | 0.754 | E3-R10, E3-R14 | E3-R05, E3-R11, E3-R13 | 47.3 ms |
| Mejora: semántica 500 con código o fecha en el prefijo | 0.714 | 0.857 | 0.792 | E3-R05, E3-R14 | E3-R10, E3-R13 | 45.0 ms |
| Mejora: **híbrida RRF con código o fecha en el prefijo** | 0.714 | **1.000** | 0.845 | — | E3-R05, E3-R09, E3-R10, E3-R14 | 48.1 ms |

En las filas «Mejora», la cabecera de cada trozo lleva el código del documento (`ATL-PMO-009`) o, en actas e informes, su fecha (`Acta de seguimiento · Proyecto Faro 2.0 (acta del 17/11/2026) — Decisiones`). Tres de las cuatro actas tienen el mismo título y la fecha no aparecía en ningún trozo salvo en la introducción.

La latencia de la reordenación varía mucho. En una primera ejecución, con el modelo de chat aún sin cargar, la media fue de **21,9 s** por consulta; en la definitiva, de 3,7 s. Los aciertos fueron idénticos en las dos (temperatura 0). Al repetir la comparativa en la sesión 7 (con tres modelos cargados a la vez en CPU) la media subió a 24,7 s y los aciertos cambiaron: 0.714 · 0.929 · 0.839. **La temperatura 0 no garantiza que la reordenación sea reproducible** (ver la sección de la sesión 7).

## Análisis de fallos

| Pregunta | Dónde falla | Qué recupera en su lugar | Diagnóstico |
| --- | --- | --- | --- |
| **E3-R05** «¿Cuál es el coste estimado del servicio de mapas con caché?» | Semánticas (top 1 o fuera) e híbridas (top 1) | La política de infraestructura (§8 Costes) y el catálogo | **Vocabulario de dominio.** «Coste estimado» es el lenguaje del catálogo y de la política de nube. En el acta del 17/11 es una viñeta entre otras cinco. BM25 acierta gracias a «mapas» y «caché». |
| **E3-R06** «¿A partir de qué nivel hay que subir un riesgo a dirección?» | BM25 e híbrida (top 1) | La política de uso de IA (clasificación de riesgo de los sistemas de IA) | **Vocabulario.** «Riesgo» y «nivel» coinciden con la política de IA; la metodología dice «exposición… se escalan al comité de dirección». La semántica sí entiende «subir» como «escalar». |
| **E3-R09** «¿Qué pidió el responsable de seguridad sobre los datos de los conductores en el portal?» | BM25 y la reordenación (fuera); el resto, top 1 | La política de seguridad y el manual de incorporación | **Troceado.** El acta del 10/11 no tiene encabezados `##`: es **un único trozo de 1.459 caracteres** con cuatro temas (telemetría, seguridad, mapas e historias), y su embedding se diluye. BM25 se va a la política de seguridad por «seguridad» y «datos». La reordenación con el LLM también prefiere la política: confunde «trata del tema» con «responde a la pregunta». |
| **E3-R10** «¿Quién cubrirá el diseño mientras la diseñadora no esté en diciembre?» | Todas (top 1) | El acta del 17/11 | **Ambigüedad.** El 17/11 se registra el riesgo («el equipo de diseño solo tiene una persona») y el 24/11 la solución. Las dos son pertinentes, y la correcta sale segunda en las mejores configuraciones. |
| **E3-R11** «¿Por qué FARO-142 pasa al sprint 23?» | Semántica (fuera del top 3 sin prefijo) | El informe de estado y el acta del 17/11 | **Vocabulario: identificador.** El embedding no distingue `FARO-142`, solo «sprint». BM25 lo encuentra a la primera. Es el caso de manual para la búsqueda híbrida. |
| **E3-R13** «¿Qué se decidió el 17/11 sobre el piloto?» | Semánticas (top 1) | El informe de estado, que también habla del piloto | **Troceado.** La fecha «17 de noviembre» solo está en el primer trozo del acta, no en el de «Decisiones». Las híbridas la aciertan con y sin prefijo gracias a BM25 («piloto»). La semántica falla incluso con la fecha en todos los trozos: el embedding no da peso a «17/11». |
| **E3-R14** «¿Qué pide la DoR?» | Semánticas (fuera del top 3) | Actas | **Vocabulario: sigla.** «DoR» aparece una vez, entre paréntesis. El embedding de una pregunta tan corta no la relaciona con «Definición de preparado». BM25 sí. |

**Diferencia entre trozo y documento:** la evaluación cuenta documentos distintos, pero `buscar(k=3)` devuelve trozos. En E3-R09, con la configuración ganadora, el acta es el tercer **documento** y el cuarto **trozo**, porque delante van dos trozos de ATL-SEG-002. Por eso no se usa en la prueba de humo. Al pasar a la sesión 7 conviene medir también hit@k por trozo o deduplicar por documento antes de construir el contexto.

**Preguntas sin fuente:** con la semántica, la similitud del primer resultado es **0.519** para el presupuesto de Faro 2.0 (E3-R15), por encima de la mediana de las preguntas con fuente (0.428), y 0.391 para la reunión inexistente del 1/12 (E3-R16). Con RRF la puntuación ni siquiera es una similitud (unos 0.03 en todos los casos). Los dos son riesgos típicos de PMO: un importe que no existe y una reunión que no se celebró. **El buscador no puede filtrarlos;** la abstención va en el prompt y en la comprobación de citas.

## Decisión

**Búsqueda híbrida (BM25 + `embeddinggemma`, RRF con k=60 sobre 20 candidatos), troceado por secciones de 1.500 caracteres como máximo, código o fecha en el prefijo de cada trozo y k = 3.**

- Es una de las dos configuraciones con **Hit@3 = 1.000** (la otra es la híbrida sin prefijo, con MRR 0.809). Para PMO lo más importante es que el acta correcta llegue al contexto: el modelo puede elegir entre tres trozos, pero no puede citar lo que no recibe.
- En este reto BM25 es necesario: los identificadores (`FARO-142`), las siglas (`DoR`) y las fechas de las actas hunden a la semántica sola (Hit@3 0.786).
- **Reordenación con el LLM: descartada por ahora.** Mejora el MRR (0.875) y Hit@1, pero pierde E3-R09 del top 3 y es entre 70 y 450 veces más lenta (de 3,7 a 21,9 s frente a 48 ms). Se ha vuelto a probar en la sesión 7 con un modelo mayor y solo para preguntas ambiguas (ver abajo).
- **Sesión 7:** la búsqueda deduplica por documento (`MAX_POR_DOCUMENTO = 1`). El troceado por párrafos de las actas sin encabezados se probó y se descartó (ver abajo).

La implementación está en [`rag/busqueda.py`](../rag/busqueda.py):

- Filtros `proyecto`, `actas`, `informes`, `metodologia` y `pmo`, más un rango de fechas `desde` y `hasta` en formato AAAAMMDD.
- Los trozos `Restringido` se excluyen **por defecto en la consulta a Chroma**, antes de recuperar, salvo con `autorizado_restringido=True`. Una prueba negativa lo comprueba.
- La redacción del dato de salud se hace en la ingesta ([`rag/corpus.py`](../rag/corpus.py)) y también tiene prueba.

## Sesión 7: mejoras del punto 10 del informe

**Reproducción:** la misma orden. Las filas nuevas están al final de [`resultados_comparativa.json`](resultados_comparativa.json), que ahora incluye también **Hit@3 por trozo**: si la fuente está en los tres primeros trozos sin deduplicar, que es lo que recibe el modelo con `buscar(k=3)`.

| Configuración | Hit@1 | Hit@3 | Hit@3 por trozo | MRR | Fallos (no está en el top 3) | Latencia media |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Ganadora: híbrida RRF con código o fecha en el prefijo | 0.714 | 1.000 | 0.929 | 0.845 | — | 41 ms |
| **10.2 · Ganadora deduplicada (1 trozo por documento)** | 0.714 | 1.000 | **1.000** | 0.845 | — | 46 ms |
| 10.1 · Híbrida con prefijo y actas por párrafos (102 trozos) | 0.643 | 0.929 | 0.929 | 0.804 | E3-R05 | 48 ms |
| 10.1 · La anterior deduplicada | 0.643 | 0.929 | 0.929 | 0.804 | E3-R05 | 39 ms |
| 10.4 · Actas por párrafos + reordenación con `gemma3:4b` (8 candidatos) | 0.643 | 0.857 | 0.857 | 0.774 | E3-R08, E3-R14 | 21.835 ms |
| 10.4 · Reordenación selectiva con `granite4:micro` (8 de 16 consultas) | **0.857** | 0.929 | 0.929 | **0.911** | E3-R06 | 10.219 ms |
| 10.4 · Reordenación selectiva con `gemma3:4b` (8 de 16 consultas) | 0.786 | **1.000** | 0.929 | 0.869 | — | 1.684 ms |

**10.1 · Troceado por párrafos (descartado).** Con `max_sin_encabezados=400`, el acta del 10/11 pasa de 1 a 5 trozos y la del 24/11 de 1 a 4, y cada tema queda solo (el trozo de seguridad ya no habla de telemetría). E3-R09 sube del 3.er al 2.º documento (RR de 0.33 a 0.50), pero **E3-R05 sale del top 3**: el párrafo del 10/11 sobre el servicio de mapas y la caché, ahora aislado, se parece más a «coste estimado del servicio de mapas con caché» que el acta del 17/11, que es la que da la cifra. Trocear más fino arregla una pregunta y rompe otra. El parámetro queda en `rag/corpus.py`, sin activar.

**10.2 · Trozos frente a documentos (adoptado).** Con la ganadora, E3-R09 era el 3.er documento pero el 4.º trozo, porque ATL-SEG-002 ocupaba dos puestos. Con un trozo por documento, **Hit@3 por trozo pasa de 0.929 a 1.000** sin cambiar nada más. `rag/busqueda.py` lo aplica por defecto (`MAX_POR_DOCUMENTO = 1`), y E3-R09 vuelve a la prueba de humo. En DevAssist e InfraPilot, Hit@3 por trozo ya era 1.000 y deduplicar no cambia nada.

**10.4 · Reordenación (sigue sin adoptarse).**

- **Con un modelo mayor sobre todas las preguntas, es peor.** `gemma3:4b` pierde E3-R08 y E3-R14 y tarda 22 s de media.
- **La selectiva es la mejor idea.** Una pregunta es ambigua si BM25 y la semántica ponen primero documentos distintos. Eso ocurre en 8 de las 16, así que la otra mitad no paga el coste del LLM.
  - Con `granite4:micro` da el mejor Hit@1 y MRR de toda la comparativa (0.857 y 0.911), pero pierde E3-R06 del top 3.
  - Con `gemma3:4b` mantiene Hit@3 = 1.000 y sube el MRR a 0.869, a 1,7 s de media.
- **Por qué no se adopta.** Con k = 3 lo que importa es Hit@3, y ninguna variante mejora el 1.000 de la ganadora deduplicada. Además, la misma configuración con `granite4:micro` dio resultados distintos en dos ejecuciones, y la selectiva se midió sobre el corpus con actas por párrafos, no sobre el ganador.
- **Cuándo repetirla.** Sobre el corpus ganador, cuando haya GPU o el conjunto de preguntas crezca y Hit@1 empiece a importar (por ejemplo, para responder con un solo trozo).

**10.3 · Abstención en la generación.** Está medida en [`resultados_generacion.json`](resultados_generacion.json) (detalle en el [informe](../../INFORME_PRACTICA_06.md#10-mejoras-para-la-sesión-7)). En PMO, las cuatro variantes se abstienen ante el presupuesto inexistente (E3-R15), pero ninguna ante la reunión del 1/12 (E3-R16): responden con las decisiones de otra acta. Hace falta un control por metadatos: si la pregunta nombra una fecha, filtrar por `fecha` y, si no hay acta de ese día, responder «No consta».

La decisión se recoge en [ADR-004](../../../ADR-004.md).
