# Práctica 12 · Pipelines documentales, validación en tres capas y calibración del juez

**Atlántica Logística · 18 de diciembre de 2026**

Los tres equipos disponen de los entregables que pide el [enunciado](../../../sesion_12_documentacion/ejercicios/PRACTICA_12.md): pipeline documental en `documental/` (estructura, cifras, reglas y fuentes por código; redacción controlada por el LLM), 5 documentos reales por equipo guardados en `salidas/` con modelo y huella del prompt, validación en tres capas y calibración documentada en `docs/informe_validacion.md`.

| Reto | Documento generado | Normativa | Reglas det. | Juez (media /8) | Equipo (media /8) | Discrepancia media | Informe de validación |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| R1 · DevAssist | Informe de revisión de código (`comprobar_estilo`, `ejecutar_pruebas`, refactorización) | ATL-DES-004 | 5 | 5,4 | 6,2 | 2,4 | [informe_validacion.md](e1_devassist/docs/informe_validacion.md) |
| R2 · InfraPilot | Solicitud de cambio CAB (`validar_peticion`, `estimar_coste`, `generar_terraform`, rollback y ventana) | ATL-OPS-008 + ATL-INF-006 | 5 | 5,6 | 6,4 | 2,4 | [informe_validacion.md](e2_infrapilot/docs/informe_validacion.md) |
| R3 · PMO Copilot | Informe semanal (4 semáforos, backlog, riesgos) + historias validadas con `problemas_preparacion` | ATL-PMO-009 | 6 | 7,6 | 5,0 | 2,6 | [informe_validacion.md](e3_pmo_copilot/docs/informe_validacion.md) |

Todos los documentos se generaron y juzgaron con el modelo local real (`granite4:micro` en Ollama). Los 15 documentos terminaron en **`REVISIÓN HUMANA`** porque la capa determinista bloqueó sistemáticamente el incumplimiento de formato del resumen (y una inconsistencia de fecha en `PMO-05`), lo que evitó que pasaran automáticamente los errores semánticos que el juez pequeño no detectó.

## 1. Cómo se ejecuta

Desde la raíz del repositorio:

```powershell
# Pruebas deterministas (sin modelo; cubren los 3 pipelines, regresión de ANALISIS_12 y coherencia de entregables)
python -m pytest sesion_12_documentacion/tests soluciones_profesor/sesion_12/practica -v

# Regenerar y validar los 15 documentos con el modelo real configurado en .env (Ollama)
python -m soluciones_profesor.sesion_12.practica.ejecutar
python -m soluciones_profesor.sesion_12.practica.ejecutar e2_infrapilot   # solo un equipo
```

## 2. Arquitectura y reparto de trabajo (apartado 12.4)

La lógica común vive en [nucleo.py](nucleo.py): huellas SHA-256 de prompts y rúbricas, `normalizar_fecha_estricta` (valida fechas de calendario con `datetime.date`), `verificar_nombre_en_texto` (detecta coincidencias ambiguas como «Ana Pérez» en «Ana López»), tabla estándar de trazabilidad (`RegistroFuente`), guardado sincronizado en `salidas/<doc_id>.md` + `.meta.json`, juez estructurado plano (`JuicioRubrica`, 4 criterios 0–2 sumados en Python sobre 8) y muestreo reproducible (`muestra_revision`).

Cada equipo implementa su pipeline específico en `<equipo>/documental/pipeline.py`:

- **R1 · DevAssist** ([pipeline.py](e1_devassist/documental/pipeline.py)): analiza 5 ficheros Python (los 2 reales de `datos/atlantica/codigo/tarifas/` más 3 módulos en `entradas/`, incluido el control limpio `validacion_clientes.py` con 0 incumplimientos). `comprobar_estilo`, `ast.parse` y `ejecutar_pruebas` rellenan las tablas y la lista de verificación de MR (ATL-DES-004 §7); el LLM solo redacta el resumen y la explicación del orden de refactorización.
- **R2 · InfraPilot** ([pipeline.py](e2_infrapilot/documental/pipeline.py)): procesa 5 peticiones reales de `datos/atlantica/infra/peticiones.jsonl` (`INF-01`, `INF-02`, `INF-04`, `INF-06`, `INF-08`). Extrae campos opcionales con Pydantic plano, normaliza y verifica por código que `centro_coste`, `proyecto` y `region` estén en la petición original, aplica `validar_peticion`, `estimar_coste` y `generar_terraform` (bloqueándolo cuando la petición es no conforme) y calcula la ventana respetando la congelación de cierre de año (15/12–07/01, ATL-OPS-008 §3).
- **R3 · PMO Copilot** ([pipeline.py](e3_pmo_copilot/documental/pipeline.py)): procesa 5 semanas consecutivas de Faro 2.0 (las 4 actas reales de `datos/atlantica/proyectos/actas/` más el acta de continuidad del sprint 23 en `entradas/acta_12_01.md`) cruzadas con `datos/atlantica/proyectos/backlog.json`. Corrige las carencias del análisis de la sesión 12: incluye los 4 semáforos (`General | Plazo | Coste | Alcance`), responsable y plan de respuesta por riesgo, validación determinista de `problemas_preparacion` + Gherkin sobre las historias propuestas y comprobación de fechas en la prosa.

## 3. Resultados con el modelo real y calibración del juez

Ejecución con `granite4:micro` en CPU (tiempo total: 317 s en R1, 345 s en R2 y 541 s en R3).

| Hallazgo transversal | Dónde ocurrió | Capa que lo detectó |
| --- | --- | --- |
| **Incumplimiento sistemático de 3 líneas en el resumen** (1, 2 o 4 líneas con cabecera) | Los 15 documentos | **Determinista** (bloqueó el 100 % del lote) |
| **Errores de extracción en prosa o parámetros técnicos** (`tipo_nodo_k8s="clúster de Kubernetes"` en `INF-04`; `fecha=None` y 3 acciones sin responsable en `PMO-04`; 0 acciones en `PMO-02`) | `INF-01/04/08`, `PMO-02/04` | **Determinista** (normalización y avisos) + **Juez** (`C3=0` en `PMO-02`) |
| **Contradicciones graves en la prosa del LLM** («agregar un except genérico» en `DEV-03`; «ha sido evaluada y aprobada» en `INF-01`; «hitos del piloto en plazo» y «operaciones aéreas» por confundir *piloto* en `PMO-05`) | `DEV-02/03/04`, `INF-01/02/06`, `PMO-01/03/04/05` | **Humana** (el juez pequeño dio 7/8 u 8/8 en casi todos ellos) |
| **Falsos negativos y alucinaciones del propio juez** (alucina > 400 líneas en `DEV-01` que tiene 41; confunde peticiones no conformes en `INF-02/06` con informes erróneos y afirma que `INF-06` genera Terraform cuando está bloqueado; marca `cumple=true` con ceros en `INF-02` y `PMO-02`) | `DEV-01/02`, `INF-02/06`, `PMO-02` | **Humana** (calibración) + **Umbral por código** (`0 in puntuaciones` bloquea) |

**Lección principal de calibración:** con `granite4:micro`, la discrepancia media absoluta entre juez y personas está entre **2,4 y 2,6 puntos sobre 8** en los tres retos. El juez pequeño sufre dos sesgos opuestos: confunde el veredicto del objeto evaluado (código con incumplimientos o petición no conforme) con un fallo del documento, y a la vez es indulgente (8/8) ante contradicciones semánticas en prosa que siguen una estructura limpia. Por eso el control real descansa en **comprobaciones deterministas estrictas + umbral en código + revisión humana obligatoria en casos de riesgo y muestra del 20 % en el resto**, y en producción el juez debe ejecutarse sobre un modelo distinto y de mayor capacidad que el redactor.

## 4. Qué cambiamos al probar con el modelo real

| Problema observado al ejecutar | Corrección aplicada |
| --- | --- |
| En `INF-04`, `granite4:micro` extrajo `tipo_nodo_k8s="clúster de Kubernetes"` y `proyecto=None`, provocando coste `None` | Normalización de `tipo_nodo_k8s` contra el catálogo ATL-INF-007, recuperación trazada de `para <proyecto>:` y guarda segura ante `total=None` |
| En Windows, las rutas de `salidas/` y `entradas/` de R3 superaron los 260 caracteres (`FileNotFoundError`) | Identificadores concisos (`PMO-01_11-03` .. `PMO-05_12-01`) y nombre corto `acta_12_01.md` (todas las rutas < 260 caracteres) |
| En `INF-04`, la regex de congelación navideña de `rollback_y_ventana` marcó un falso negativo al leer las fechas administrativas del registro CAB (`05/01` y `07/01`) dentro de la misma celda que la ventana `12/01/2027` | Acotada la comprobación en `pipeline.py` a la subcadena previa a `Registro CAB` (verificada en `test_practica12.py`) y documentado el falso negativo de la corrida inicial en el informe de R2 |

## 5. Autoevaluación según los criterios de la práctica

| Criterio | Puntos | Evidencia |
| --- | ---: | --- |
| Pipeline | 3 | Reparto estricto código/LLM en los tres retos; plantillas conformes a ATL-DES-004, ATL-OPS-008/ATL-INF-006 y ATL-PMO-009 (4 semáforos y responsable/plan por riesgo); salidas persistidas con modelo y huella |
| Trazabilidad | 3 | `RegistroFuente` en tabla y `.meta.json` por documento; validación automática de líneas, costes, etiquetas, fechas en prosa y normalización anti-invención |
| Validación | 3 | 5 o 6 comprobaciones deterministas por reto, juez estructurado con rúbrica 0–2 × 4 criterios y 15 documentos reales validados (5 por equipo) |
| Calibración y política | 3 | Comparación documento a documento juez frente a equipo en los 3 informes, errores clasificados por capa (incluidos fallos del propio juez y de una regla) y política de revisión 100 % / 20 % justificada |
