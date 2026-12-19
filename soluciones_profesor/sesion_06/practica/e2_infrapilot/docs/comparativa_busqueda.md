# Comparativa de estrategias de búsqueda · R2 InfraPilot

**Fecha:** 11/12/2026 · **Entorno:** Ollama local, `embeddinggemma`, `rank-bm25` 0.2.2, Chroma 1.5.9.
**Corpus:** los 12 documentos de Atlántica troceados por secciones (76 trozos con 1.500 caracteres como máximo y 81 con 500).
**Preguntas:** [`evals/preguntas_recuperacion.jsonl`](../evals/preguntas_recuperacion.jsonl), 16 en total: 5 literales, 5 parafraseadas, 4 con códigos o identificadores (`m6i.large`, `postgres_gestionado`, `ATL-INF-006`, `cluster_k8s`) y 2 sin fuente. Las métricas se calculan sobre las 14 que tienen fuente.
**Reproducción:** `python soluciones_profesor/sesion_06/practica/comparar.py e2_infrapilot`. El detalle de cada pregunta está en [`resultados_comparativa.json`](resultados_comparativa.json).

Hit@k y MRR se calculan por documento (primer documento distinto del ranking). La latencia es la media por consulta medida con `medir` y no incluye la indexación.

## Tabla

| Configuración | Hit@1 | Hit@3 | MRR | Fallos (no está en el top 3) | Fallos solo en el top 1 | Latencia media |
| --- | ---: | ---: | ---: | --- | --- | ---: |
| BM25 | 0.643 | 0.929 | 0.774 | E2-R06 | E2-R07, E2-R10, E2-R11, E2-R12 | 0.1 ms |
| Semántica (`embeddinggemma`) | 0.786 | 1.000 | 0.893 | — | E2-R10, E2-R11, E2-R13 | 41.8 ms |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.863 | E2-R06 | E2-R10, E2-R12 | 53.0 ms |
| Semántica con trozos de 500 caracteres | 0.857 | 1.000 | 0.929 | — | E2-R10, E2-R13 | 43.5 ms |
| **Variante del equipo:** híbrida RRF con k=10 y 10 candidatos | 0.786 | 0.929 | 0.863 | E2-R06 | E2-R10, E2-R12 | 42.1 ms |
| Variante: híbrida RRF con k=60 y 5 candidatos | 0.786 | 1.000 | 0.881 | — | E2-R06, E2-R10, E2-R12 | 43.1 ms |
| Mejora: semántica con el código en el prefijo | 0.857 | 1.000 | 0.929 | — | E2-R10, E2-R11 | 40.9 ms |
| Mejora: semántica 500 con el código en el prefijo | **0.929** | **1.000** | **0.964** | — | E2-R10 | 38.8 ms |
| Mejora: híbrida RRF con el código en el prefijo | 0.714 | 0.929 | 0.827 | E2-R06 | E2-R07, E2-R10, E2-R12 | 39.1 ms |

La idea de las filas «Mejora» (código del documento en la cabecera de cada trozo) sale del análisis de E2-R13 y la comparten los tres equipos.

## Análisis de fallos

| Pregunta | Dónde falla | Qué recupera en su lugar | Diagnóstico |
| --- | --- | --- | --- |
| **E2-R06** «¿Puedo levantar una máquina con tarjeta gráfica…?» | BM25 y todas las híbridas salvo la de 5 candidatos | El catálogo (`vm_linux`) | **Vocabulario.** La política dice «GPU» y la pregunta, «tarjeta gráfica». BM25 se queda con «máquina» y arrastra a RRF. La semántica la resuelve siempre. |
| **E2-R07** «¿Puedo dejar un almacenamiento de ficheros abierto a todo el mundo?» | BM25 (top 1) | La política de seguridad («Público… cualquiera») | **Vocabulario.** La respuesta dice «bucket con acceso público». La política de seguridad comparte «público» en otro sentido (clasificación de la información). |
| **E2-R10** «¿El asistente de IA puede desplegar él mismo lo que propone?» | Todas (queda segunda) | La semántica trae Incidencias §5 («Uso de IA en incidencias») y BM25, la política de uso de IA | **Ambigüedad.** Tres documentos tienen una sección sobre IA y la pregunta no dice «Terraform» ni «cambio». La respuesta (ATL-OPS-008 §5) sale segunda en todas las configuraciones, así que con k=3 llega al modelo. |
| **E2-R11** «¿Cuánto cuesta una m6i.large al mes?» | BM25 y semántica de 1.500 (top 1) | La política (§5 Cómputo, que lista `m6i.large` como permitida) | **Troceado.** Con 1.500 caracteres, la sección `vm_linux` del catálogo mezcla la tabla de variables y los precios. Con 500 se divide en dos, y el trozo de precios («Coste estimado por máquina: … `m6i.large` 85 €») queda solo y gana. |
| **E2-R12** «¿Qué variables obligatorias tiene `postgres_gestionado`?» | BM25 e híbridas (top 1) | La política §6 y la guía de estilo | **Troceado y longitud.** BM25 penaliza los trozos largos: la política §6 es corta y menciona `postgres_gestionado`, mientras que la sección del catálogo es una tabla larga. Además, «variables» aparece en la guía de estilo. |
| **E2-R13** «Según ATL-INF-006, ¿se puede abrir el puerto 22 a Internet?» | Semántica sin prefijo (top 1) | El catálogo | **Ingesta.** La política no contiene su propio código, porque está en el front matter que se quita, y el catálogo sí lo menciona en «Etiquetas». **El buscador manda al usuario al documento que cita la norma, no a la norma.** Se resuelve con el código en el prefijo. |

Otras observaciones:

- **Variantes de RRF:** cambiar `k` (60 → 10) no cambia nada, porque el orden relativo de las fusiones es el mismo. Reducir los candidatos a 5 recupera E2-R06 en el top 3, pero el MRR (0.881) sigue por debajo de la semántica sola. En este reto BM25 es la estrategia más débil (Hit@1 0.643) y fusionarla resta.
- **Identificadores técnicos:** la intuición era que BM25 ganaría con `m6i.large` o `cluster_k8s`, pero no fue así. `embeddinggemma` los trata bien porque aparecen literalmente en trozos cortos. Donde falla es cuando el identificador no está en el texto (E2-R13).
- **Preguntas sin fuente:** la similitud del primer resultado es 0.474 para Azure (E2-R15), que trae el catálogo, y 0.358 para SQS (E2-R16). Azure supera a preguntas con fuente bien resueltas (la mínima es 0.309), así que **ningún umbral separa** los dos grupos. Es un riesgo concreto para InfraPilot: con el catálogo en contexto, el modelo podría «estimar» un coste en Azure. La abstención y la validación del proveedor se hacen en la generación y en las herramientas deterministas (ADR-002), no en el buscador.

## Decisión

**Búsqueda semántica con `embeddinggemma`, trozos de 500 caracteres como máximo (divididos por párrafos dentro de cada sección), código del documento en el prefijo y k = 3.**

- Es la mejor en las tres métricas (Hit@1 0.929, Hit@3 1.000, MRR 0.964) y la más rápida de las semánticas (39 ms).
- Los 500 caracteres sí aportan en este reto, a diferencia de DevAssist: dividen la sección `vm_linux` del catálogo en la tabla de variables (540 caracteres) y los precios por tipo de máquina (194). La pregunta de coste más habitual de InfraPilot cae ahora en un trozo que solo contiene precios. **Esto modifica ADR-001**, que fijaba 1.500 caracteres para todos, y queda registrado en [ADR-004](../../../ADR-004.md).
- No cambia ADR-002: el catálogo se sigue pasando completo como contexto fijo y los costes los calcula la herramienta. La búsqueda sirve para citar la norma o el módulo, no para calcular.

La implementación está en [`rag/busqueda.py`](../rag/busqueda.py). El filtro `plataforma` busca solo en la política y el catálogo (el ejemplo del enunciado). También están los filtros `infraestructura` (con el procedimiento de cambios), `politica`, `catalogo` y `cambios`.

## Sesión 7: trozos frente a documentos

La comparativa mide ahora también **Hit@3 por trozo**: si la fuente está en los tres primeros trozos sin deduplicar, que es lo que recibe el modelo con `buscar(k=3)`. Con la configuración elegida (semántica de 500 caracteres con código en el prefijo) vale **1.000**, igual que Hit@3 por documento. La fila «Sesión 7: ganadora deduplicada (1 trozo por documento)» de [`resultados_comparativa.json`](resultados_comparativa.json) da los mismos resultados. Por eso `rag/busqueda.py` deja `MAX_POR_DOCUMENTO = None`, aunque admite el parámetro `max_por_documento`. La abstención en la generación está medida en [`resultados_generacion.json`](resultados_generacion.json).
