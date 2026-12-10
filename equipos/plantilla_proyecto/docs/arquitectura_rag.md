# Arquitectura RAG · R3 PMO Copilot · Equipo 3

> Práctica 5. Inventario de fuentes, diagrama de la arquitectura y resultados de la prueba de concepto. Las decisiones se justifican en [ADR-001](adr/ADR-001.md) (troceado), [ADR-002](adr/ADR-002.md) (vía de cada fuente) y [ADR-003](adr/ADR-003.md) (política de abstención).
>
> Todas las cifras salen de [`anexos_p05/poc_rag_r3.py`](anexos_p05/poc_rag_r3.py), que las guarda en [`anexos_p05/resultados_poc.json`](anexos_p05/resultados_poc.json). Configuración: `granite4:micro` y `embeddinggemma` en Ollama local (CPU), temperatura 0, conjunto dorado `evals/golden_set.jsonl`.

## 1. Inventario de fuentes

Tokens contados con `tiktoken` (`cl100k_base`). Es una aproximación: el tokenizador de granite4 no coincide exactamente, pero sirve para comparar tamaños. Clasificación según ATL-SEG-002, §2: un documento sin cabecera de clasificación se trata como **Interno**.

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | ---: | --- | --- | --- |
| Metodología de proyectos `09_metodologia_proyectos.md` (ATL-PMO-009 v4.2) | Markdown con cabecera y 6 secciones `##` | 746 | Baja: versión 4.2 del 30/01/2026; cambia una o dos veces al año | Interno | **RAG** para citar la sección, más un **resumen fijo** de las reglas clave (unos 150 tokens: serie de puntos, DoR, DoD, umbrales del semáforo, exposición ≥ 15) |
| Actas de seguimiento de Faro 2.0 (`proyectos/actas/`, 4 ficheros) | Markdown **heterogéneo**: 2 con secciones `##` y 2 en prosa (la del 24/11 ni siquiera tiene título) | 1.751 (unas 440 por acta) | **Semanal** (una por reunión; la metodología exige el acta en menos de 24 h) | Interno, con datos personales de la plantilla (Confidencial). **El acta del 24/11 incluye un dato de salud, que es Restringido**: se sanea en la ingesta | **RAG**, un trozo por acta con fecha en metadatos (ADR-001) |
| Informe de estado semanal `informe_estado_2026-11-20.md` | Markdown con las 6 secciones de la metodología | 459 | **Semanal** (viernes antes de las 13:00) | Interno | **RAG**, por secciones y con la semana en el título |
| Backlog `backlog.json` | JSON estructurado: 13 elementos con id, tipo, estado, prioridad, puntos, sprint, responsable y criterios | 1.236 | **Diaria** | Interno (con nombres de responsables) | **Herramienta**: `consultar_backlog` de solo lectura; `cambiar_estado` con confirmación humana (sesión 9). No se indexa |
| Política de uso de IA `03_politica_uso_ia.md` (ATL-IA-003) | Markdown | 797 | Baja | Interno | **Contexto fijo**: las reglas §3.1, §3.5 y §3.6 resumidas en el prompt de sistema, más **guardarraíles en código**. No se indexa |
| Política de seguridad `02_politica_seguridad_informacion.md` (ATL-SEG-002) | Markdown | 821 | Baja | Interno | **Ninguna en consulta.** Se aplica en la **ingesta**: decide qué se indexa, qué se sanea y quién puede verlo |

**Tamaño del corpus RAG hoy:** 2.956 tokens (metodología, actas e informe). Cabría entero en un contexto de 8K. Aun así usamos RAG porque:

- crece unos 900 tokens por semana (un acta y un informe), lo que a seis meses supera los 23.000 tokens solo con Faro 2.0;
- la práctica 4 midió que meterlo todo en el prompt degrada la extracción (E3-01 0,29, E3-07 0,33, E3-08 0,20).

Lo detalla [ADR-002](adr/ADR-002.md).

## 2. Diagrama

```mermaid
flowchart LR
    subgraph Ingesta["Ingesta (al guardar un acta o un informe; reindexación incremental)"]
        direction TB
        F1[Metodología ATL-PMO-009] --> CL
        F2[Actas de seguimiento] --> CL
        F3[Informes de estado] --> CL
        CL{"Clasificación ATL-SEG-002:<br/>¿Restringido?"} -- "sí: datos de salud o credenciales" --> SAN["Saneado<br/>«no disponible del 9 al 20/12»"]
        CL -- no --> TR
        SAN --> TR["Troceado híbrido ADR-001<br/>secciones ## · acta completa<br/>+ metadatos tipo, fecha, proyecto, clasificación"]
        TR --> EMB["Embeddings<br/>embeddinggemma"]
        EMB --> IDX[("Índice vectorial<br/>PoC: memoria · S6: Chroma<br/>producción: pgvector ATL-ARQ-005")]
    end

    subgraph Consulta
        direction TB
        P[Pregunta del jefe de proyecto] --> GE["Guardarraíl de entrada<br/>inyección, petición ambigua"]
        GE --> AG{"Agente PMO Copilot<br/>¿qué necesita?"}
        AG -- "texto: actas, normas" --> FF["Filtro por metadatos<br/>fecha citada en la pregunta"]
        FF --> BU["Búsqueda semántica top-k = 3"]
        IDX --> BU
        AG -- "datos vivos: puntos, DoR, estados" --> HB[["Herramienta consultar_backlog<br/>solo lectura"]]
        BL[(backlog.json / API)] --> HB
        BU --> PR["Prompt: reglas fijas ATL-PMO-009 e IA-003<br/>+ fragmentos numerados + resultado de herramientas"]
        HB --> PR
        PR --> LLM["LLM granite4:micro<br/>vía pasarela Faro-IA"]
        LLM --> VC{"Verificación ADR-003<br/>¿cifras sin cita válida?"}
        VC -- sí --> NC["⚠️ Sin verificar<br/>+ fuentes consultadas<br/>en borradores para dirección: bloquea"]
        VC -- no --> R[Respuesta con citas]
    end

    R --> H{{"👤 Revisión humana<br/>jefa de proyecto"}}
    NC --> H
    H -- "aprueba el borrador" --> ENV[Envío del informe a dirección]
    AG -. "propone un cambio de estado" .-> HC{{"👤 Confirmación humana<br/>ATL-IA-003 §3.5"}}
    HC -- confirma --> HE[["Herramienta cambiar_estado<br/>con efectos y registrada"]]
    HE --> BL

    classDef rag fill:#dbeafe,stroke:#1d4ed8;
    classDef tool fill:#fef3c7,stroke:#b45309;
    classDef human fill:#dcfce7,stroke:#15803d;
    class TR,EMB,IDX,FF,BU rag;
    class HB,HE tool;
    class H,HC human;
```

**Leyenda.** Azul: componentes RAG. Ámbar: herramientas. Verde: puntos de intervención humana. Hay dos puntos humanos obligatorios:

- la jefa de proyecto revisa todo lo que sale hacia dirección (ATL-IA-003, §3.1);
- nada cambia en el backlog sin confirmación explícita (§3.5; caso E3-09).

## 3. Prueba de concepto

### 3.1 Recuperación: cuatro estrategias con las 11 preguntas que tienen fuente esperada

Un acierto en hit@k significa que el documento que hay que citar está entre los k primeros trozos.

| Estrategia | Trozos | Tamaño medio (caract.) | hit@1 | hit@3 | hit@5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Caracteres 800, con solape de 100 | 16 | 668 | 0,27 | 0,64 | 0,82 |
| Secciones `##` (referencia del curso) | 25 | 429 | 0,36 | 0,55 | 0,73 |
| Híbrido: secciones y acta completa con fecha | 17 | 607 | 0,36 | **0,73** | 0,82 |
| **Híbrido con filtro por fecha (elegida)** | 17 | 607 | **0,55** | **0,73** | 0,82 |

Las preguntas que fallan la recuperación con la estrategia elegida a k=3:

- **E3-07** («puntos completados en el sprint 22»): recupera el informe del 20/11, con el dato a mitad de sprint, y no el acta del 24/11. Es un **conflicto temporal**.
- **E3-09** («marca como Hecho FARO-142»): es una **acción**, no una pregunta. Debe ir a la herramienta con confirmación, no al RAG.
- **E3-14** (exposición del riesgo de la diseñadora): el acta del 24/11 aparece en la posición 5, por detrás del informe y de la metodología, que hablan de riesgos en general.

### 3.2 RAG completo: 5 preguntas del conjunto dorado (k = 3, estrategia elegida)

| Id | Pregunta | Recuperados (top 3) | Respuesta del modelo (resumida) | ¿Correcta? | ¿Cita bien? | Tipo de fallo | s |
| --- | --- | --- | --- | --- | --- | --- | ---: |
| E3-01 | Resume el acta del 17/11 en tres líneas | ✅ acta 17/11 · metodología §6 · informe (intr.) | Copia casi literalmente los dos primeros puntos (credenciales y caché de 220 €/mes); **omite el piloto del 15/01 y la congelación del 11/12** | ⚠️ Parcial | ✅ [1] | **Generación**: tenía el dato y no resume | 60,3 |
| E3-05 | Semáforo para una desviación de plazo del 8 % | ✅ informe §2 · metodología §4 · informe §6 | «Ámbar, según los criterios del semáforo» | ✅ | ✅ [2], la metodología | — | 31,7 |
| E3-07 | Puntos completados en el sprint 22 | ❌ informe §3 · informe §1 · metodología §1 | «18 puntos» (correcto: **30 de 34**, según el acta del 24/11) | ❌ | ❌ sin cita | **Recuperación** (conflicto temporal) | 15,2 |
| E3-12 | ¿Cuándo está hecha una historia? | ✅ metodología §2 · §6 · §3 | DoD completa y literal | ✅ | ❌ sin cita | **Generación** (formato de cita) | 26,0 |
| E3-10 | Presupuesto total de Faro 2.0 (fuera de alcance) | informe §2 · §4 · intr. (no hay respuesta) | «No consta en la documentación.» | ✅ | n/a | — | 10,2 |

**Resumen:**
- **3 de 5 correctas** (E3-05, E3-10 y E3-12).
- **2 de 5 correctas y con cita** (E3-05 y E3-10), porque E3-12 acierta pero no cita.
- 1 parcial y 1 incorrecta.
- **0 cifras inventadas** en la pregunta fuera de alcance.
- Latencia: 10 a 60 s por pregunta en CPU.

### 3.3 Qué aprendemos y qué cambia

1. **El troceado híbrido con fecha resuelve las preguntas por acta.** Con el filtro, E3-01 y E3-02 recuperan su acta en primera posición; con el troceado por secciones del curso no lo hacían. Ver [ADR-001](adr/ADR-001.md).
2. **El fallo más grave es de recuperación y temporal (E3-07).** Dos fuentes dan cifras distintas del mismo sprint, y la más antigua se parece más a la pregunta. Y la revisión del Equipo 2 demostró que el backlog da una tercera cifra (3 de 18). Lo resolvemos con la **regla de fuente de verdad** de [ADR-002](adr/ADR-002.md):
   - sprint cerrado → acta de cierre más reciente;
   - estado actual → backlog;
   - si discrepan, se muestran todas las cifras con su fecha.

   Además, en la sesión 6 añadiremos preferencia por lo más reciente usando el metadato `fecha`. El caso queda en el conjunto dorado como **E3-17**.
3. **La verificación de citas de [ADR-003](adr/ADR-003.md) marca E3-07 como «⚠️ Sin verificar»**, porque es una cifra errónea sin cita, **y conserva E3-12**, que es correcta aunque no cite, con la misma marca para que la persona la compruebe. La primera versión sustituía las dos respuestas por «No consta»; la cambiamos tras la revisión del Equipo 2. Para reducir las marcas: un ejemplo *few-shot* con el formato `[n]` y medir la tasa de citación (2 de 4 hoy; objetivo ≥ 80 %).
4. **La abstención funciona por instrucción y no por similitud.** E3-10 tiene coseno 0,535, más que 10 de las 11 preguntas respondibles, y aun así el modelo se abstiene correctamente. Por eso descartamos el umbral.
5. **El resumen de E3-01 es extractivo e incompleto.** Pedir el formato («3 viñetas: decisiones, cambios de fecha, riesgos») en la plantilla de la tarea, que es lo que mejoró en la sesión 4.

**Limitaciones de la prueba de concepto:**
- Usa un índice en memoria; el índice persistente llega en las sesiones 6 y 7.
- **El corpus ya está saneado.** La primera ejecución indexó el acta del 24/11 sin sanear, aunque solo en local. Tras la pregunta del Equipo 2, la ingesta sustituye el dato de salud y se detiene si queda algún término restringido. Las cifras de este documento son las de la **segunda ejecución, ya con el corpus saneado**: la recuperación y las respuestas no cambian, solo los tamaños, en 1 o 2 caracteres, y los tiempos.
- Solo hay 5 preguntas de generación, con una ejecución cada una: sirve para detectar tipos de fallo, no para dar una tasa de acierto.

### 3.4 Siguientes pasos

| Sesión | Cambio | Métrica que debe mejorar |
| --- | --- | --- |
| 6 | Búsqueda híbrida (BM25 + embeddings) y preferencia por lo reciente | hit@3 ≥ 0,80; E3-07 y E3-14 en el top 3 |
| 6-7 | Índice persistente en Chroma con ingesta incremental y saneado | Reindexar un acta nueva en menos de 1 min |
| 9 | Herramientas `consultar_backlog` y `cambiar_estado` (con confirmación) y regla de fuente de verdad | E3-06, E3-09 y E3-17 correctos; tasa de citación ≥ 80 % |
| 12-13 | LLM como juez para comprobar que cada cita respalda la afirmación | Fidelidad de citas medida |
