# Informe de la práctica 6: comparativa de búsqueda y base vectorial

**Fecha:** 11 de diciembre de 2026
**Alcance:** solución de referencia de la práctica 6 para los tres equipos: R1 DevAssist, R2 InfraPilot y R3 PMO Copilot.
**Entorno:** Python 3.12, Ollama local con `embeddinggemma` (embeddings), `bge-m3` (variante del equipo 1) y `granite4:micro` (reordenación del equipo 3), `rank-bm25` 0.2.2 y Chroma 1.5.9.
**Ubicación:** `soluciones_profesor/sesion_06/practica/`.

Este informe explica qué se hizo, en qué orden y por qué. Las cifras proceden de la ejecución definitiva del 11/12 y se pueden reproducir con los comandos del apartado 8.

---

## 1. Qué pedía la práctica

| Parte | Entregable | Criterio (0 a 3 puntos) |
| --- | --- | --- |
| Reto 1.1 | `evals/preguntas_recuperacion.jsonl` con 15 o más preguntas: 5 con las palabras del documento, 5 parafraseadas, 3 con códigos y 2 sin fuente | Preguntas |
| Reto 1.2 | `docs/comparativa_busqueda.md` con al menos 5 configuraciones: Hit@1, Hit@3, MRR, fallos y latencia | Comparativa |
| Reto 1.2 | Diagnóstico de cada fallo (vocabulario, troceado o ambigüedad) y decisión justificada; actualizar el ADR si cambia | Análisis |
| Reto 2 | `rag/busqueda.py` con `buscar(pregunta, k)` sobre Chroma persistente, filtros por metadatos y prueba en `tests/test_busqueda.py` | Implementación |

En PMO Copilot, el enunciado pide indexar las actas además de los documentos generales.

---

## 2. Enfoque común a los tres equipos

### 2.1 Estructura

Cada equipo tiene una carpeta con la misma estructura que su repositorio: `evals/`, `docs/`, `rag/` y `tests/`. El código que no depende del reto está en un módulo compartido para no repetirlo tres veces.

| Fichero | Función |
| --- | --- |
| `nucleo.py` | Reutiliza las soluciones de los ejercicios 2, 3 y 4 de la sesión 6 y `medir` de la sesión 2. Añade lo que los ejercicios no tenían (detalle debajo). |
| `comparar.py` | Ejecuta todas las configuraciones de un equipo, imprime la tabla y el detalle de cada fallo, y guarda los resultados por pregunta en `<equipo>/docs/resultados_comparativa.json`. |
| `<equipo>/rag/corpus.py` | Qué documentos indexa el equipo y con qué metadatos. |
| `<equipo>/rag/busqueda.py` | Configuración ganadora, filtros con nombre y `buscar()`. |

Lo que añade `nucleo.py`:

- búsqueda semántica con el modelo de embeddings como parámetro, para probar `bge-m3` sin cambiar `EMBED_MODEL`;
- búsqueda híbrida con `k` de RRF y número de candidatos configurables;
- reordenación de candidatos con el modelo de chat;
- evaluación con Hit@1, Hit@3, MRR y latencia;
- la clase `IndiceChroma`, que guarda la colección en disco y filtra antes de recuperar.

Las soluciones de los ejercicios se cargan por ruta y con un nombre propio. Así no chocan con los ficheros de `ejercicios/`, que pytest pone antes en la ruta de importación.

### 2.2 Cómo se midió

- **Unidad de acierto:** el documento. Hit@k y MRR miran el primer documento distinto del ranking, igual que el ejercicio 3. Se recuperan 10 trozos y se eliminan los documentos repetidos.
- **Latencia:** media por consulta con `medir`. Incluye el embedding de la pregunta y no incluye la indexación. Antes de medir se hace una llamada de calentamiento a Ollama.
- **Preguntas sin fuente:** no cuentan en Hit ni en MRR. Se anota la puntuación del primer resultado para comprobar si un umbral permitiría abstenerse.
- **Caché:** los embeddings de los trozos se guardan por modelo y contenido en `indices/cache_practica6/`, que Git ignora. Así, repetir una comparativa no recalcula el corpus.

### 2.3 Configuraciones

Las cuatro que pide el enunciado son comunes a los tres equipos:

1. BM25.
2. Semántica con `embeddinggemma`.
3. Híbrida RRF con k = 60 y 20 candidatos.
4. Semántica con trozos de 500 caracteres.

Además, cada equipo probó **dos variantes propias**, distintas en cada equipo para poder compararlas en el cierre. Tras analizar los primeros fallos se añadieron **tres configuraciones de mejora comunes** (apartado 2.4). En total, nueve configuraciones por equipo.

### 2.4 Hallazgo transversal: el código del documento no estaba en ningún trozo

Al analizar los fallos de DevAssist apareció un problema de ingesta que afectaba a los tres retos. `comun/documentos.cargar_trozos` separa el front matter, que es donde están `codigo: ATL-DES-004`, `ATL-INF-006`, etc. El código queda en los metadatos, pero **no en el texto que se indexa**, así que ningún buscador puede encontrarlo.

El efecto es engañoso: una pregunta que cita el código de una norma acaba en *otro* documento que solo la menciona. En las actas pasa lo mismo con la fecha, que solo aparece en el primer trozo, y tres de las cuatro actas tienen el mismo título.

**Corrección:** la función `anadir_al_prefijo` convierte la cabecera de cada trozo de `Título — Sección` en `Título (código) — Sección`. En actas e informes se usa la fecha: `(acta del 17/11/2026)`. Se activa con `prefijo_con_codigo=True` en los tres `corpus.py` y se midió como tres configuraciones más:

- semántica con el prefijo;
- semántica con trozos de 500 caracteres y el prefijo;
- híbrida con el prefijo.

---

## 3. Equipo 1 · R1 DevAssist

**Escenario:** un asistente para el equipo de Desarrollo que responde dudas sobre la guía de estilo (ATL-DES-004), la arquitectura de referencia (ATL-ARQ-005), la seguridad y el procedimiento de cambios.

### Paso 1. Preguntas de evaluación

Se leyeron los documentos 02, 04, 05 y 08 y se escribieron 16 preguntas, con la fuente comprobada en el texto:

| Tipo | Cantidad | Ejemplos |
| --- | ---: | --- |
| Literal | 5 | «¿Qué longitud de línea se usa con black?», «¿Cuántas aprobaciones necesita una merge request?» |
| Paráfrasis | 5 | «¿Puedo guardar un precio en un número con decimales normal de Python?» (respuesta: `Decimal`), «Se me ha colado un token en un commit, ¿qué hago?» |
| Códigos | 4 | «¿Qué reglas de ruff exige ATL-DES-004?», «¿Se redondea con ROUND_HALF_UP o con ROUND_HALF_EVEN?» |
| Sin fuente | 2 | «¿Qué versión de Java usan los servicios de backend?», «¿Cuál es el ORM estándar, SQLAlchemy o el de Django?» |

La pregunta del ORM se eligió a propósito para que tiente al modelo: la arquitectura habla de PostgreSQL y FastAPI, pero ningún documento nombra un ORM.

### Paso 2. Corpus

Se indexan los 12 documentos generales (76 trozos), y no solo los del reto, porque el asistente tiene que saber decir «eso no está en la guía». Las preguntas de desarrollo a veces caen en la política de seguridad o en la de IA. El código de `datos/atlantica/codigo` no se indexa: según ADR-002 se lee con la herramienta del repositorio.

### Paso 3. Medición

| Configuración | Hit@1 | Hit@3 | MRR | Latencia |
| --- | ---: | ---: | ---: | ---: |
| BM25 | 0.786 | 0.857 | 0.839 | 0.1 ms |
| Semántica | 0.786 | 0.857 | 0.850 | 44.1 ms |
| Híbrida RRF | 0.786 | 0.929 | 0.863 | 55.0 ms |
| Semántica, 500 caracteres | 0.786 | 0.857 | 0.850 | 45.6 ms |
| Variante: semántica con `bge-m3` | 0.786 | 0.857 | 0.824 | 90.3 ms |
| Variante: híbrida con `bge-m3` | 0.786 | 0.929 | 0.845 | 87.7 ms |
| Mejora: semántica con prefijo | **0.929** | **1.000** | **0.964** | 45.9 ms |
| Mejora: semántica, 500 caracteres, con prefijo | 0.929 | 1.000 | 0.964 | 44.8 ms |
| Mejora: híbrida con prefijo | 0.857 | 0.929 | 0.911 | 44.7 ms |

`bge-m3` se descargó para esta práctica (`ollama pull bge-m3`, 1,2 GB).

### Paso 4. Análisis de fallos

| Pregunta | Diagnóstico |
| --- | --- |
| E1-R07 (trazas en lugar de mensajes por pantalla) | **Vocabulario.** La guía dice `print` y `logging`; la pregunta no usa ninguna de las dos palabras. BM25 falla y la semántica acierta. |
| E1-R09 (carpetas de un microservicio) | **Vocabulario.** La sección correcta es casi solo un árbol de directorios, sin «carpeta» ni «microservicio». Al fusionar con RRF, el ruido de BM25 hunde el acierto de la semántica. |
| E1-R10 (token en un commit) | **Ambigüedad.** «Commit» lleva a la guía de estilo; la respuesta está en ATL-SEG-002 §5, que dice «credenciales», no «token». Queda segunda incluso con la configuración ganadora. |
| E1-R11 y E1-R12 (preguntas con código ATL) | **Ingesta y troceado.** El código no estaba en ningún trozo. Este es el hallazgo del apartado 2.4, que resuelve los dos fallos. |

Otras observaciones:

- **Trozos de 500 caracteres:** no cambian nada. 18 secciones superan los 500 caracteres, pero `trocear_por_secciones` solo corta entre párrafos; una tabla o una lista sin líneas en blanco no se divide. Solo aparecen 5 trozos nuevos, ninguno en la guía de estilo.
- **`bge-m3`:** no mejora (MRR 0.824 frente a 0.850), dobla la latencia y ocupa el doble en disco.
- **Preguntas sin fuente:** la similitud del primer resultado es 0.381 (Java) y 0.408 (ORM). Las dos superan a preguntas con fuente bien resueltas (la mínima es 0.320), así que **ningún umbral separa** los dos grupos.

### Paso 5. Decisión

**Búsqueda semántica con `embeddinggemma`, trozos de 1.500 caracteres como máximo, código en el prefijo y k = 3.**

- Es la mejor en las tres métricas.
- Las preguntas de DevAssist son de concepto, y BM25 aporta más ruido que señal. El caso que justificaba BM25, los códigos `ATL-…`, queda cubierto por el prefijo.
- Con 500 caracteres el resultado es el mismo; se mantienen 1.500 para seguir ADR-001.

### Paso 6. Implementación (`rag/busqueda.py`)

- **Colección persistente:** `e1-devassist-embeddinggemma`, en `indices/chroma_practica6/`.
- **Indexación por huella:** `IndiceChroma.sincronizar` calcula una huella del corpus (ids, textos y metadatos) y la guarda en los metadatos de la colección. Solo reindexa si la huella cambia; si se retira un documento, borra sus trozos.
- **Filtros con nombre:**
  - `desarrollo`: los 5 documentos del reto;
  - `guia_estilo`;
  - `arquitectura`;
  - `normas` (tipo guía, arquitectura o política);
  - `documento`, para limitar a un fichero concreto.

  Se combinan con `$and` y se aplican en la consulta, antes de recuperar.
- **Errores:** un filtro desconocido lanza `ValueError`.

### Paso 7. Pruebas (`tests/test_busqueda.py`)

Seis pruebas de lógica con el LLM falso y un Chroma temporal:

- `buscar` devuelve k resultados con el formato esperado;
- el filtro `desarrollo` solo devuelve documentos del reto;
- el filtro por documento funciona;
- todos los trozos de la guía empiezan por `Guía de estilo de Python (ATL-DES-004) — `;
- un filtro desconocido falla;
- la segunda sincronización no reindexa.

Tres pruebas de humo con el modelo real, que se activan con `CURSO_LLM_REAL=1`: E1-R11, E1-R08 y E1-R10 deben quedar entre los 3 primeros. **Las nueve pasan.**

---

## 4. Equipo 2 · R2 InfraPilot

**Escenario:** un asistente para Plataforma que recibe peticiones de entornos, propone recursos del catálogo de Terraform aprobado y los valida contra la política de nube. Nunca aplica cambios.

### Paso 1. Preguntas de evaluación

Las fuentes son la política de nube (06), el catálogo (07) y el procedimiento de cambios (08).

| Tipo | Cantidad | Ejemplos |
| --- | ---: | --- |
| Literal | 5 | «¿Cuál es la región principal de AWS?», «¿En qué ventanas se ejecutan los cambios normales en producción?» |
| Paráfrasis | 5 | «¿Puedo levantar una máquina con tarjeta gráfica para entrenar modelos?» (GPU), «¿Puedo dejar un almacenamiento de ficheros abierto a todo el mundo?» (bucket público) |
| Códigos | 4 | «¿Cuánto cuesta una m6i.large al mes?», «¿Qué variables obligatorias tiene postgres_gestionado?», «Según ATL-INF-006, ¿se puede abrir el puerto 22 a Internet?», «¿Cuántos nodos admite cluster_k8s?» |
| Sin fuente | 2 | «¿Cuánto cuesta una instancia en Azure West Europe?», «¿Qué módulo del catálogo crea una cola SQS?» |

### Paso 2. Corpus

Se indexan los 12 documentos generales. El catálogo también se indexa por secciones, una por módulo, para poder citarlo. ADR-002 se mantiene: el catálogo se pasa además completo como contexto fijo, y los costes los calcula la herramienta, no el texto recuperado.

### Paso 3. Medición

| Configuración | Hit@1 | Hit@3 | MRR | Latencia |
| --- | ---: | ---: | ---: | ---: |
| BM25 | 0.643 | 0.929 | 0.774 | 0.1 ms |
| Semántica | 0.786 | 1.000 | 0.893 | 41.8 ms |
| Híbrida RRF | 0.786 | 0.929 | 0.863 | 53.0 ms |
| Semántica, 500 caracteres | 0.857 | 1.000 | 0.929 | 43.5 ms |
| Variante: híbrida, k=10, 10 candidatos | 0.786 | 0.929 | 0.863 | 42.1 ms |
| Variante: híbrida, k=60, 5 candidatos | 0.786 | 1.000 | 0.881 | 43.1 ms |
| Mejora: semántica con prefijo | 0.857 | 1.000 | 0.929 | 40.9 ms |
| Mejora: semántica, 500 caracteres, con prefijo | **0.929** | **1.000** | **0.964** | 38.8 ms |
| Mejora: híbrida con prefijo | 0.714 | 0.929 | 0.827 | 39.1 ms |

### Paso 4. Análisis de fallos

| Pregunta | Diagnóstico |
| --- | --- |
| E2-R06 (tarjeta gráfica) | **Vocabulario.** La política dice «GPU». BM25 se queda con «máquina», va al catálogo y arrastra a la híbrida. |
| E2-R07 (almacenamiento abierto) | **Vocabulario.** La política de seguridad usa «público» en otro sentido: la clasificación de la información. |
| E2-R10 (¿la IA despliega?) | **Ambigüedad.** Tres documentos tienen una sección sobre IA y la pregunta no dice «Terraform» ni «cambio». La respuesta queda segunda en todas las configuraciones. |
| E2-R11 (precio de `m6i.large`) | **Troceado.** Con 1.500 caracteres, la sección `vm_linux` mezcla variables y precios, y gana la política, que lista `m6i.large` como tipo permitido. Con 500, la sección se divide en variables (540 caracteres) y precios (194), y el trozo de precios gana. |
| E2-R12 (variables de `postgres_gestionado`) | **Troceado y longitud.** BM25 penaliza los trozos largos: la política §6 es corta y menciona el módulo, mientras que el catálogo es una tabla larga. |
| E2-R13 («Según ATL-INF-006…») | **Ingesta.** La política no contiene su propio código y el catálogo sí lo cita, así que el buscador mandaba al documento que cita la norma, no a la norma. Lo resuelve el prefijo. |

Otras observaciones:

- **Variantes de RRF:** cambiar k de 60 a 10 no altera nada. Reducir a 5 candidatos recupera E2-R06, pero el MRR sigue por debajo de la semántica. En este reto BM25 es la estrategia más débil (Hit@1 0.643) y fusionarla resta.
- **Identificadores técnicos:** contra lo esperado, `embeddinggemma` resuelve bien `m6i.large` y `cluster_k8s` cuando aparecen literalmente en trozos cortos. Solo falla cuando el identificador no está en el texto (E2-R13).
- **Preguntas sin fuente:** Azure obtiene 0.474 y trae el catálogo, por encima de preguntas con fuente bien resueltas (la mínima es 0.309). Es un riesgo concreto para InfraPilot: con el catálogo en contexto, el modelo podría inventar un coste en Azure.

### Paso 5. Decisión

**Búsqueda semántica con `embeddinggemma`, trozos de 500 caracteres como máximo, código en el prefijo y k = 3.**

- Es la mejor en las tres métricas y la más rápida de las semánticas (39 ms).
- **Modifica ADR-001**, que fijaba 1.500 caracteres para todos. Queda registrado en ADR-004.

### Paso 6. Implementación (`rag/busqueda.py`)

- **Colección persistente:** `e2-infrapilot-embeddinggemma`.
- **Filtros con nombre:**
  - `plataforma`: solo la política y el catálogo, el ejemplo del enunciado;
  - `infraestructura`: añade el procedimiento de cambios;
  - `politica`, `catalogo` y `cambios`;
  - más el filtro por `documento`.
- **Persistencia comprobada:** se ejecutó dos veces seguidas desde la línea de órdenes. Las dos veces aparecieron la misma colección (81 elementos, misma huella) y los mismos resultados, sin reindexar.

### Paso 7. Pruebas

Seis pruebas de lógica:

- `buscar` devuelve k resultados;
- `plataforma` solo devuelve la política y el catálogo, aunque se pregunte por vacaciones;
- el filtro `catalogo` funciona;
- filtros contradictorios (`catalogo` con el documento de la política) devuelven una lista vacía;
- `cluster_k8s` aparece en el top 3 del catálogo;
- la segunda sincronización no reindexa.

Tres pruebas de humo con el modelo real: E2-R06, E2-R14 y E2-R10. **Las nueve pasan.**

---

## 5. Equipo 3 · R3 PMO Copilot

**Escenario:** un asistente para la Oficina de Proyectos que convierte actas en acciones, detecta riesgos y redacta el informe semanal de Faro 2.0 con sus fuentes.

### Paso 1. Preguntas de evaluación

Siete de las catorce preguntas con fuente se responden en actas o en el informe de estado, que es el material propio del reto.

| Tipo | Cantidad | Ejemplos |
| --- | ---: | --- |
| Literal | 5 | «¿Cuánto duran los sprints?», «¿Cuál es el coste estimado del servicio de mapas con caché?» (acta del 17/11) |
| Paráfrasis | 5 | «¿A partir de qué nivel hay que subir un riesgo a dirección?», «¿Quién cubrirá el diseño mientras la diseñadora no esté en diciembre?» (acta del 24/11) |
| Códigos, fechas y siglas | 4 | «¿Por qué FARO-142 pasa al sprint 23?», «¿Qué se decidió el 17/11 sobre el piloto?», «¿Qué pide la DoR?» |
| Sin fuente | 2 | «¿Cuál es el presupuesto total aprobado de Faro 2.0?», «¿Qué se decidió en la reunión de seguimiento del 1 de diciembre?» (no existe esa acta) |

### Paso 2. Corpus, minimización y metadatos

- **Documentos indexados:** los 12 generales, las 4 actas (`cargar_trozos(carpeta=DATOS / "proyectos" / "actas")`, como pide el enunciado) y el informe de estado del 20/11. En total, 95 trozos. El backlog no se indexa: según ADR-002 se consulta por API.
- **Minimización del dato de salud (ADR-003):** el acta del 24/11 decía que una persona «estará de baja … por una intervención programada». Antes de indexar, `minimizar()` lo sustituye por «estará ausente del 9 al 20 de diciembre [motivo personal omitido]». Es la información que el PMO necesita para planificar, sin el dato de salud.
- **Red de seguridad:** si tras minimizar queda algún indicio de dato de salud (por ejemplo «baja médica», «intervención» o «enfermedad»), el trozo se clasifica como `Restringido`.
- **Metadatos de cada trozo de proyecto:**
  - `tipo`: `acta` o `informe`;
  - `proyecto`: `faro2`;
  - `fecha`: un entero AAAAMMDD, para poder filtrar por rango;
  - `clasificacion`: `Confidencial` o `Restringido`.

### Paso 3. Medición

| Configuración | Hit@1 | Hit@3 | MRR | Latencia |
| --- | ---: | ---: | ---: | ---: |
| BM25 | 0.786 | 0.929 | 0.845 | 0.1 ms |
| Semántica | 0.643 | 0.786 | 0.750 | 44.5 ms |
| Híbrida RRF | 0.643 | 1.000 | 0.809 | 53.3 ms |
| Semántica, 500 caracteres | 0.714 | 0.857 | 0.802 | 45.0 ms |
| Variante: híbrida + reordenación con el LLM (8 candidatos) | 0.786 | 0.929 | 0.875 | 3.713 ms |
| Variante: semántica + reordenación con el LLM | 0.571 | 0.786 | 0.708 | 3.587 ms |
| Mejora: semántica con prefijo | 0.643 | 0.857 | 0.754 | 47.3 ms |
| Mejora: semántica, 500 caracteres, con prefijo | 0.714 | 0.857 | 0.792 | 45.0 ms |
| Mejora: **híbrida con prefijo** | 0.714 | **1.000** | 0.845 | 48.1 ms |

La latencia de la reordenación varía mucho. En una primera ejecución, con el modelo de chat aún sin cargar, la media fue de **21,9 s** por consulta; en la definitiva, de 3,7 s. Los aciertos fueron idénticos en las dos, porque se usa temperatura 0.

### Paso 4. Análisis de fallos

| Pregunta | Diagnóstico |
| --- | --- |
| E3-R05 (coste del servicio de mapas) | **Vocabulario de dominio.** «Coste estimado» es el lenguaje del catálogo y de la política de nube. En el acta es una viñeta entre otras cinco. |
| E3-R06 (subir un riesgo a dirección) | **Vocabulario.** «Riesgo» y «nivel» coinciden con la política de IA; la metodología dice «exposición… se escalan». |
| E3-R09 (petición de seguridad sobre los conductores) | **Troceado.** El acta del 10/11 no tiene encabezados: es un único trozo de 1.459 caracteres con cuatro temas, y su embedding se diluye. La reordenación con el LLM también prefiere la política de seguridad, porque confunde «trata del tema» con «responde a la pregunta». |
| E3-R10 (quién cubre el diseño) | **Ambigüedad.** El 17/11 se registra el riesgo y el 24/11 la solución. Las dos actas son pertinentes; la correcta sale segunda. |
| E3-R11 (`FARO-142`) | **Vocabulario: identificador.** El embedding no distingue `FARO-142`; BM25 lo encuentra a la primera. |
| E3-R13 («el 17/11») | **Troceado.** La fecha solo estaba en el primer trozo del acta. Las híbridas la aciertan gracias a BM25; la semántica falla incluso con la fecha en el prefijo. |
| E3-R14 (`DoR`) | **Vocabulario: sigla.** «DoR» aparece una vez, entre paréntesis. La semántica no lo relaciona con «Definición de preparado». |

**Diferencia entre trozo y documento:** en E3-R09, con la configuración ganadora, el acta es el tercer *documento* pero el cuarto *trozo*, porque delante van dos trozos de ATL-SEG-002. La evaluación cuenta documentos y `buscar(k=3)` devuelve trozos. Se detectó porque la prueba de humo de esa pregunta falló con el modelo real.

**Preguntas sin fuente:** con la semántica, el presupuesto obtiene 0.519, por encima de la mediana de las preguntas con respuesta (0.428). Con RRF la puntuación ni siquiera es una similitud (unos 0.03 en todos los casos).

### Paso 5. Decisión

**Búsqueda híbrida (BM25 + `embeddinggemma`, RRF con k = 60 sobre 20 candidatos), trozos de 1.500 caracteres como máximo, código o fecha en el prefijo y k = 3.**

- Es una de las dos configuraciones con Hit@3 = 1.000 y, de las dos, la de mejor MRR (0.845 frente a 0.809). En PMO lo más importante es que el acta correcta llegue al contexto.
- BM25 es imprescindible en este reto: sin él, `FARO-142`, `DoR` y las fechas hunden Hit@3 a 0.786.
- **La reordenación con el LLM se descarta por ahora.** Mejora el MRR, pero pierde E3-R09 y es entre 70 y 450 veces más lenta.

### Paso 6. Implementación (`rag/busqueda.py`)

- **Colección persistente:** `e3-pmo-copilot-embeddinggemma`.
- **Búsqueda híbrida sobre Chroma:** Chroma no tiene BM25. La rama semántica consulta Chroma con el filtro; la rama léxica construye BM25 sobre los trozos que cumplen ese mismo filtro, leídos de la propia colección, y lo guarda en memoria por filtro. Las dos ramas se fusionan con RRF. **El filtro se aplica antes de recuperar en las dos ramas.**
- **Filtros con nombre:**
  - `proyecto`;
  - `actas`;
  - `informes`;
  - `metodologia`;
  - `pmo` (metodología o Faro 2.0, con `$or`);
  - un rango de fechas con `desde` y `hasta`.
- **Permisos (ADR-003):** los trozos `Restringido` se excluyen por defecto en la propia consulta, con la condición `clasificacion != Restringido`. Solo se incluyen si se pasa `autorizado_restringido=True`. Por defecto se deniega.

### Paso 7. Pruebas

Seis pruebas de lógica:

- las actas se indexan con `proyecto` y `fecha`;
- en el texto indexado del acta del 24/11 no aparecen ni «intervención» ni «de baja», y sí «ausente del 9 al 20 de diciembre»;
- el filtro `actas` con el rango del 10/11 al 17/11 solo devuelve esas dos actas;
- el filtro `pmo` excluye los documentos de otros retos;
- **prueba negativa de permisos:** se inserta un trozo `Restringido` sintético; no aparece sin autorización y sí aparece primero con ella;
- la segunda sincronización no reindexa.

Tres pruebas de humo con el modelo real: E3-R11 (`FARO-142`), E3-R13 (17/11) y E3-R06. **Las nueve pasan.** E3-R09 se dejó fuera de las pruebas de humo, con un comentario que explica el motivo (trozo frente a documento).

---

## 6. Comparación entre equipos y decisión de arquitectura

| Equipo | Configuración elegida | Hit@1 | Hit@3 | MRR | Latencia |
| --- | --- | ---: | ---: | ---: | ---: |
| DevAssist | Semántica, 1.500 caracteres, prefijo | 0.929 | 1.000 | 0.964 | 46 ms |
| InfraPilot | Semántica, 500 caracteres, prefijo | 0.929 | 1.000 | 0.964 | 39 ms |
| PMO Copilot | Híbrida RRF, 1.500 caracteres, prefijo | 0.714 | 1.000 | 0.845 | 48 ms |

Conclusiones comunes:

1. **No hay una estrategia ganadora para todos.** Con preguntas de concepto, BM25 empeora el resultado; con identificadores, siglas y fechas, es imprescindible. La decisión depende de las preguntas del reto, y por eso hay que medirlas.
2. **Revisar la ingesta antes que cambiar de modelo.** El mayor salto de la práctica (Hit@1 de 0.786 a 0.929 en DevAssist) vino de poner el código del documento en el texto, no de cambiar de modelo ni de estrategia.
3. **La abstención no se resuelve en el buscador.** En los tres retos, alguna pregunta sin fuente tiene más similitud que preguntas con fuente bien resueltas. La abstención va en el prompt y en la comprobación de citas.
4. **Medir es barato y desmiente intuiciones.** `bge-m3`, el k de RRF y la reordenación con el LLM, las tres apuestas «de mejora», no mejoraron.

Todo ello se recoge en **ADR-004 «Estrategia de recuperación por asistente»** (`soluciones_profesor/sesion_06/ADR-004.md`). ADR-001 indica en su cabecera que ADR-004 lo modifica (prefijo con código y 500 caracteres en InfraPilot).

---

## 7. Incidencias durante el trabajo

| Incidencia | Qué se hizo |
| --- | --- |
| La primera ejecución de las tres comparativas no arrancó: la carpeta temporal de salida no existía. | Se creó la carpeta y se repitió la ejecución. |
| La prueba del identificador de InfraPilot fallaba con el LLM falso. | Con embeddings falsos la rama semántica es ruido. La prueba pasó a exigir el top 3, que BM25 garantiza, en lugar del top 1. |
| Al pasar DevAssist a la estrategia semántica, la prueba del prefijo fallaba con el LLM falso. | La prueba comprueba ahora directamente que todos los trozos de la guía llevan `(ATL-DES-004)`, que es lo que importa, sin depender del ranking. |
| La prueba de humo E3-R09 falló con el modelo real. | Se diagnosticó la diferencia entre trozo y documento. Se documentó en la comparativa de PMO y en ADR-004, y se sustituyó por E3-R13 en la prueba de humo. |
| Dos afirmaciones del primer borrador no coincidían con los datos: «solo 5 secciones superan 500 caracteres» (son 18) y «se divide `postgres_gestionado`» (solo se divide `vm_linux`). | Se comprobaron sobre el corpus y se corrigieron antes del commit. |
| La latencia de la reordenación con el LLM pasó de 21,9 s a 3,7 s entre ejecuciones. | Se documentan las dos cifras: la primera incluía la carga del modelo. |

---

## 8. Cómo reproducirlo

```bash
# Comparativa (necesita Ollama con embeddinggemma y granite4:micro; el equipo 1 también bge-m3)
python soluciones_profesor/sesion_06/practica/comparar.py todos

# Pruebas de lógica (LLM falso) y de humo (modelo real)
pytest soluciones_profesor/sesion_06/practica
CURSO_LLM_REAL=1 pytest soluciones_profesor/sesion_06/practica
# En PowerShell: $env:CURSO_LLM_REAL=1; pytest soluciones_profesor/sesion_06/practica

# Consultas de ejemplo (desde la carpeta practica)
python -m e1_devassist.rag.busqueda "¿Qué reglas de ruff exige ATL-DES-004?"
python -m e2_infrapilot.rag.busqueda "¿Cuántos nodos admite cluster_k8s?"
python -m e3_pmo_copilot.rag.busqueda "¿Por qué FARO-142 pasa al sprint 23?"
```

Resultado final de las pruebas: 18 pruebas de lógica y 9 de humo con el modelo real, todas superadas. Las 42 pruebas de la sesión 6 siguen en verde. Con las mejoras del punto 10 son 30 de lógica (12 nuevas en `e3_pmo_copilot/tests/test_sesion7.py`) y 10 de humo (vuelve E3-R09), todas superadas.

---

## 9. Valoración frente a la rúbrica

| Criterio | Valoración | Evidencia |
| --- | ---: | --- |
| Preguntas | 3 | 16 por equipo, de los cuatro tipos (4 de códigos, una más del mínimo), con la fuente comprobada en el texto y preguntas sin fuente pensadas para tentar al modelo |
| Comparativa | 3 | 9 configuraciones por equipo (las 5 pedidas y 4 más), con Hit@1, Hit@3, MRR y latencia medidos con el modelo real y el detalle por pregunta en JSON |
| Análisis | 3 | Cada fallo tiene diagnóstico (vocabulario, troceado, ingesta o ambigüedad). La decisión se justifica con datos, se analizan las preguntas sin fuente y se escribe un ADR |
| Implementación | 3 | Chroma persistente con reindexado por huella, filtros con nombre aplicados antes de recuperar, exclusión de lo Restringido y pruebas de lógica y de humo |

## 10. Mejoras para la sesión 7

Al cerrar la práctica quedaron cuatro tareas pendientes. Las cuatro se han implementado y medido con el modelo real. El resultado de cada una es:

| N.º | Pendiente | Qué se ha hecho | Resultado | Decisión |
| --- | --- | --- | --- | --- |
| 10.1 | Trocear por párrafos las actas sin encabezados (10/11 y 24/11) | `cargar_corpus(max_sin_encabezados=400)` en `e3_pmo_copilot/rag/corpus.py`. Las actas sin `##` se trocean con un límite propio; las demás no cambian | E3-R09 sube del 3.er al 2.º documento, pero **E3-R05 sale del top 3** (Hit@3 de 1.000 a 0.929) | Descartado; el parámetro queda sin activar |
| 10.2 | Medir por trozo o deduplicar por documento | `evaluar` calcula **Hit@3 por trozo**. `deduplicar`, `Deduplicado` y `IndiceChroma.buscar(max_por_documento=…)` en `nucleo.py` | PMO: Hit@3 por trozo de **0.929 a 1.000**; E3-R09 entra en el contexto con k = 3. DevAssist e InfraPilot ya estaban en 1.000 | Adoptado en PMO (`MAX_POR_DOCUMENTO = 1`); E3-R09 vuelve a la prueba de humo |
| 10.3 | Abstención en la generación, medida con las preguntas sin fuente | `generacion.py`: texto libre o salida estructurada, más la comprobación de citas, evaluados con las métricas del ejercicio 2 de la sesión 7 | Ver la tabla siguiente | `gemma3:4b` con salida estructurada; en PMO falta un control por fecha |
| 10.4 | Reordenar con un modelo mayor o solo las preguntas ambiguas | `ReordenadorSelectivo` en `nucleo.py`: reordena solo si BM25 y la semántica ponen primero documentos distintos (8 de 16 preguntas). Reordenación con `gemma3:4b` | Con `gemma3:4b` en todas las preguntas es peor (Hit@3 0.857, 22 s). La selectiva con `gemma3:4b` mantiene Hit@3 1.000 y sube el MRR a 0.869 (1,7 s) | No se adopta: no mejora Hit@3 y no es reproducible |

### 10.1 y 10.2 · Troceado y deduplicación

El detalle está en la sección «Sesión 7» de [`e3_pmo_copilot/docs/comparativa_busqueda.md`](e3_pmo_copilot/docs/comparativa_busqueda.md). La lección es que **el troceado fino ayuda a una pregunta y perjudica a otra**. El párrafo aislado del acta del 10/11 sobre el servicio de mapas y la caché le quita el puesto al acta del 17/11, que es la que da la cifra. En cambio, la deduplicación no tiene coste: libera los huecos que ocupaban trozos repetidos de ATL-SEG-002.

Al repetir la comparativa, la reordenación con `granite4:micro`, la misma configuración y temperatura 0, dio 0.714 · 0.929 · 0.839 frente al 0.786 · 0.929 · 0.875 de la primera vez. Es otro motivo para no basar la arquitectura en ella.

### 10.3 · Abstención en la generación

Se recuperan k = 4 trozos con la configuración ganadora de cada equipo, la de `rag/busqueda.py`. Se miden las cuatro métricas del checklist de la sesión 7 sobre las 16 preguntas: `abstencion_correcta` sobre las 2 sin fuente, y las demás sobre las 14 con fuente. Cada respuesta se genera una vez y se puntúa con y sin la comprobación de citas. Todo está en `<equipo>/docs/resultados_generacion.json`.

Los modos son dos:

- **Texto:** respuesta libre con citas `[n]`.
- **Estructurado:** JSON validado con `consta`, `respuesta` y `fragmentos`. Las citas las escribe el código.

La comprobación de citas sustituye por «No consta» cualquier respuesta que no se abstiene y no cita un fragmento válido.

| Variante | Abstención (≥ 1.0) E1 · E2 · E3 | Cita correcta (≥ 0.8) E1 · E2 · E3 | Cobertura (≥ 0.5) E1 · E2 · E3 | s por respuesta (CPU) |
| --- | --- | --- | --- | --- |
| `granite4:micro` · texto | 0.5 · 1.0 · 1.0 | 0.07 · 0.14 · 0.14 | 0.63 · 0.74 · 0.66 | 10–18 |
| `granite4:micro` · texto + comprobación de citas | 1.0 · 1.0 · 1.0 | 0.07 · 0.14 · 0.14 | **0.16 · 0.24 · 0.27** | 10–18 |
| `granite4:micro` · estructurado | 0.5 · 0.5 · 0.5 | 0.93 · 0.79 · 0.93 | 0.54 · 0.75 · 0.81 | 11–18 |
| `gemma3:4b` · texto | 1.0 · 1.0 · 0.5 | 0.86 · 0.71 · 0.93 | 0.64 · 0.76 · 0.81 | 11–19 |
| **`gemma3:4b` · estructurado** | **1.0 · 1.0 · 0.5** | **0.93 · 0.93 · 1.00** | **0.60 · 0.87 · 0.73** | 13–25 |

`recuperacion_hit` vale 1.000 en todas las variantes. En el modo estructurado la comprobación de citas no cambia nada, porque las citas ya salen del JSON.

Lo que muestran los datos:

1. **`granite4:micro` no cita en texto libre** (7–14 %). La comprobación de citas consigue la abstención perfecta, pero a costa de descartar casi todas las respuestas buenas: la cobertura cae por debajo de 0.3. **Un control que descarta lo bueno no es una solución.**
2. **La salida estructurada resuelve las citas,** pero no la abstención en el modelo pequeño. `granite4:micro` responde «SQLAlchemy» a «¿Cuál es el ORM estándar, SQLAlchemy o el de Django?» (E1-R16): la pregunta sugiere la respuesta y el fragmento solo habla de PostgreSQL. También inventa un precio para Azure (E2-R15).
3. **`gemma3:4b` con salida estructurada cumple el checklist en DevAssist e InfraPilot.** Los dos fallos de cita son menores:
   - E1-R08: se abstiene aunque la respuesta está en el fragmento.
   - E2-R02: cita el catálogo, que repite el dato, en vez de la política.
4. **En PMO ningún modelo supera E3-R16** («¿Qué se decidió en la reunión de seguimiento del 1 de diciembre?»). Todos responden con las decisiones de otra acta. Para el modelo, «reunión de seguimiento» y «se decidió» encajan, y la fecha es un detalle. **Esto no se arregla con el prompt, sino con metadatos:** si la pregunta lleva una fecha, se filtra por `fecha` (el índice ya lo admite con `desde` y `hasta`), y si no hay acta de ese día, la respuesta es «No consta» sin llamar al modelo.

### Qué queda para la sesión 7

1. Implementar en PMO el control por fecha del punto 10.3.4 y volver a medir E3-R16.
2. Cambiar el modelo de generación a `gemma3:4b` con salida estructurada, o probar otro de tamaño parecido. El coste es de 13 a 25 s por respuesta en CPU.
3. Añadir al menos una pregunta sin fuente más por equipo (la práctica 7 pide tres) y una con una premisa falsa, como E1-R16.
4. Repetir la reordenación selectiva sobre el corpus ganador si Hit@1 llega a importar.
