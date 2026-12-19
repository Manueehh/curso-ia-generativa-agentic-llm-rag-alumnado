# Informe de validación y trazabilidad · R3 · PMO Copilot

> Sesión 12. Validación en tres capas de los documentos que genera el pipeline de `documental/`: comprobaciones deterministas, juez LLM con rúbrica y revisión humana.

## 1. Configuración

| Elemento | Valor |
| --- | --- |
| Documento generado | Informe de estado semanal (ATL-PMO-009: resumen, 4 semáforos, avance de sprint con contraste de `backlog.json`, hitos, riesgos con responsable/plan y escalado ≥ 15, decisiones) + historias propuestas desde las acciones validadas con `problemas_preparacion` |
| Normativa que fija su estructura | `datos/atlantica/documentos/09_metodologia_proyectos.md` (ATL-PMO-009 v4.2) |
| Modelo de redacción y huella del prompt | `granite4:micro` · huella `39b895d53ef2` |
| Modelo del juez y huella de la rúbrica | `granite4:micro` · huella `0f400a646810` |

Cinco semanas consecutivas de Faro 2.0 evaluadas con `datos/atlantica/proyectos/backlog.json` y guardadas en `salidas/`:

- **Doc 1 (`PMO-01_11-03.md`):** Semana 2–6 nov · `datos/atlantica/proyectos/actas/2026-11-03_seguimiento_faro2.md` (cierre sprint 21: 26/31 pts, 4 verdes, 1 riesgo sin escalar, 3 historias propuestas).
- **Doc 2 (`PMO-02_11-10.md`):** Semana 9–13 nov · `datos/atlantica/proyectos/actas/2026-11-10_seguimiento_faro2.md` (acta en prosa; inicio sprint 22: 0/34 pts, 4 verdes, 2 riesgos, 0 acciones extraídas).
- **Doc 3 (`PMO-03_11-17.md`):** Semana 16–20 nov · `datos/atlantica/proyectos/actas/2026-11-17_seguimiento_faro2.md` + `informe_estado_2026-11-20.md` (mitad sprint 22: 18/34 pts, Rojo/Rojo/Verde/Ámbar, 1 riesgo escalado, 3 historias).
- **Doc 4 (`PMO-04_11-24.md`):** Semana 23–27 nov · `datos/atlantica/proyectos/actas/2026-11-24_seguimiento_faro2.md` + `informe_estado_2026-11-20.md` (acta en prosa; cierre sprint 22: 30/34 pts, Rojo/Rojo/Verde/Ámbar, 2 riesgos escalados, 3 historias, 4 avisos de trazabilidad).
- **Doc 5 (`PMO-05_12-01.md`):** Semana 30 nov–4 dic · `documental/entradas/acta_12_01.md` (mitad sprint 23: 16/32 pts, Rojo/Rojo/Verde/Verde, 1 riesgo escalado, 3 historias).

## 2. Comprobaciones deterministas (6 comprobaciones)

| Comprobación | Qué verifica | Doc 1 | Doc 2 | Doc 3 | Doc 4 | Doc 5 |
| --- | --- | :---: | :---: | :---: | :---: | :---: |
| `secciones_atl_pmo_009` | Las 8 secciones exigidas (6 de ATL-PMO-009 §4 + historias + trazabilidad) en orden | ✅ | ✅ | ✅ | ✅ | ✅ |
| `semaforo_cuatro_columnas` | Tabla `General \| Plazo \| Coste \| Alcance` exactamente igual al recálculo determinista | ✅ | ✅ | ✅ | ✅ | ✅ |
| `cifras_y_escalado` | `\bX de Y puntos completados (Z %)` + riesgos ordenados por exposición y escalado `Sí` si ≥ 15 | ✅ | ✅ | ✅ | ✅ | ✅ |
| `resumen_y_fechas_prosa` | §1 tiene exactamente 3 líneas y toda fecha `DD/MM/AAAA` en prosa existe en las fuentes | ❌ (1 lín.) | ❌ (1 lín.) | ❌ (1 lín.) | ❌ (1 lín.) | ❌ (1 lín. + `4/12/2026`*) |
| `historias_validadas_dor` | Cada historia propuesta muestra la salida real de `problemas_preparacion` y Gherkin | ✅ | ✅ | ✅ | ✅ | ✅ |
| `trazabilidad_fuentes` | Modelo, huella del prompt y todas las fuentes de acta, backlog y herramientas presentes | ✅ | ✅ | ✅ | ✅ | ✅ |

*\*En Doc 5, `granite4:micro` escribió `4/12/2026` sin cero inicial mientras el acta contenía `04/12/2026`; la regla detectó el desajuste de formato además de la línea única.*

## 3. Rúbrica del juez

Cada criterio puntúa de **0 a 2** (total calculado por código sobre **8**; umbral de conformidad: `cumple = true`, total ≥ 6/8 y ningún criterio a 0).

| Criterio | 0 | 1 | 2 |
| --- | --- | --- | --- |
| **C1 · Exactitud de cifras, fechas y semáforo** | Alguna cifra de sprint, fecha de hito o color del semáforo (4 columnas) contradice los datos | Cifras y semáforo correctos pero alguna imprecisión menor en la redacción del resumen | Todas las cifras, fechas y los 4 colores del semáforo coinciden exactamente con los datos verificados |
| **C2 · Gestión de riesgos y escalado ATL-PMO-009 §5** | Omite riesgos abiertos, falla P×I o no marca «Sí» en riesgos con exposición ≥ 15 | Cálculo y escalado correctos pero falta detalle operativo en responsable o plan de respuesta | Todos los riesgos ordenados por exposición con P, I, escalado ≥ 15, responsable y plan de respuesta |
| **C3 · Historias propuestas y validación DoR** | No propone historias desde las acciones o ignora `problemas_preparacion` | Propone historias con validación pero con redacción poco fiel a las acciones del acta | Historias derivadas de acciones reales del acta y validadas rigurosamente con `problemas_preparacion` y Gherkin |
| **C4 · Conformidad, no invención y trazabilidad** | Faltan secciones obligatorias, inventa datos ajenos al acta/backlog o faltan fuentes/huella | Estructura completa pero alguna advertencia de trazabilidad o fuente queda incompleta | Ocho secciones en orden, cero invenciones en el resumen, todas las fuentes y huella presentes |

## 4. Calibración: juez frente a personas

| Documento | Nota del juez | Nota del equipo | Diferencia | En qué discrepan |
| --- | :---: | :---: | :---: | --- |
| Doc 1 (`PMO-01_11-03`) | 8/8 (2,2,2,2 · sí) | 5/8 (1,2,1,1) | +3 | **Sesgo indulgente del juez:** puntúa 2 en C1/C2 pese a copiar en los motivos el texto del nivel 1. No detecta que §1 sugiere escalar un riesgo de exposición 12 («escalar si no se entregan», cuando < 15 es `No`), ni que H2 inventa una «herramienta de gestión de historias» ajena a la petición de Nortia. |
| Doc 2 (`PMO-02_11-10`) | 6/8 (2,2,0,2 · sí) | 5/8 (2,2,0,1) | +1 | **Acierto parcial del juez en C3=0:** detecta correctamente que no se propusieron historias porque la extracción devolvió 0 acciones del acta en prosa. Sin embargo marca `cumple=true` pese a C3=0 (nuestro código bloquea `0 in puntuaciones`). El equipo descuenta 1 en C4 por formato de 1 línea. |
| Doc 3 (`PMO-03_11-17`) | 8/8 (2,2,2,2 · sí) | 6/8 (1,2,1,2) | +2 | El juez no detecta que §1 escribe «alcance amarillo» en vez de «Ámbar», presenta «ausencia de Nerea Galdós» como hecho consumado (en el acta del 17/11 aún era condicional) y H3 llama «reunión» al informe del viernes. |
| Doc 4 (`PMO-04_11-24`) | 8/8 (2,2,2,2 · sí) | 5/8 (1,2,1,1) | +3 | El juez no advierte que §1 reduce el semáforo de 4 colores a «Rojo-Ámbar-Verde» (omite una columna y altera el orden), ni que la extracción del acta en prosa dejó 4 avisos (fecha `None`, 3 acciones sin responsable y omisión de la fusión de historias duplicadas), ni que H2 malinterpreta el proyecto como «implementación del portal de empleados». |
| Doc 5 (`PMO-05_12-01`) | 8/8 (2,2,2,2 · sí) | 4/8 (1,2,0,1) | +4 | **Falso positivo crítico del juez:** da 8/8 sin detectar dos fallos graves: (a) §1 afirma «hitos del piloto en plazo» cuando el piloto está `En riesgo` (semáforo Rojo); (b) H3 interpreta «el piloto» (piloto con 20 tiendas) como un **piloto de avión** («operaciones aéreas», «entrenamiento de emergencia»). |

**Conclusión de calibración:** en R3 el juez `granite4:micro` muestra un marcado **sesgo de indulgencia** (8/8 en 4 de 5 informes; discrepancia media absoluta de **2,6 puntos sobre 8**). Solo coincidió con el equipo en penalizar la ausencia total de historias en Doc 2 (`C3=0`), pero fue completamente incapaz de detectar contradicciones semánticas entre el resumen y las tablas («hitos del piloto en plazo» vs `En riesgo`) o derivas de dominio en historias sintácticamente válidas («operaciones aéreas»).

## 5. Errores encontrados y capa que los detectó

| Documento | Error | Capa (determinista / juez / humana / ninguna) | Corrección |
| --- | --- | --- | --- |
| Doc 1–5 | Resumen redactado en 1 línea corrida en lugar de 3 líneas exactas | **Determinista** (`resumen_y_fechas_prosa`) | Usar salida estructurada plana (`linea_1`, `linea_2`, `linea_3`) para el resumen. |
| Doc 5 | Fecha `4/12/2026` sin cero inicial frente a `04/12/2026` en el acta | **Determinista** (`resumen_y_fechas_prosa`) | Normalizar ambos lados con `normalizar_fecha_estricta` antes de comparar fechas de prosa y fuentes. |
| Doc 4 | En el acta en prosa del 24/11, el extractor devolvió `fecha=None` y dejó sin responsable 3 acciones | **Determinista** (`extraer_y_verificar_acta`, 4 avisos registrados en §8) | Bloquear paso a `APTO` si existen avisos de extracción y exigir validación humana en actas sin estructura tabular. |
| Doc 2 | En el acta en prosa del 10/11, el extractor devolvió 0 acciones (omitió caché de mapas de Iván y criterios de Andrés) | **Juez** (`C3=0`) + **Humana** | Incluir en la capa determinista un detector heurístico de compromisos en prosa (fechas límite o verbos de acción) que avise si `acciones == []`. |
| Doc 1 | §1 afirma «riesgo de retraso de 12 escalar», contradiciendo `¿Escalar? = No` (< 15) | **Humana** (el juez dio 8/8) | Contrastar deterministamente si §1 menciona «escalar» cuando `riesgos_escalados == 0`. |
| Doc 4 | §1 resume el semáforo de 4 ejes como «Rojo-Ámbar-Verde» y H2 confunde Faro 2.0 con el portal de empleados | **Humana** (el juez dio 8/8) | Generar la frase de semáforo por código y pasar el contexto del proyecto Faro 2.0 en cada llamada de `PropuestaHistoria`. |
| Doc 5 | §1 dice «hitos del piloto en plazo» cuando el piloto está `En riesgo`, y H3 interpreta «el piloto» como piloto de avión («operaciones aéreas») | **Humana** (las reglas sintácticas DoR pasaron y el juez dio 8/8) | Pasar glosario de dominio de Atlántica («piloto = puesta en marcha controlada con 20 tiendas de Nortia») en `SISTEMA_HISTORIAS` y revisar siempre por el responsable de producto antes de crear historias en el backlog. |

## 6. Trazabilidad

El pipeline de `documental/pipeline.py` conecta la extracción del acta real, el backlog (`datos/atlantica/proyectos/backlog.json`) y la generación documental con trazabilidad verificable:

- **Normalización y verificación de extracción:** `normalizar_fecha_estricta` valida fechas reales de calendario con `datetime.date` (rechaza `31/02/2026`) usando el año de la reunión para fechas parciales; `verificar_nombre_en_texto` distingue coincidencia completa, solo nombre de pila y coincidencias ambiguas (p. ej. rechaza «Ana Pérez» en un texto que dice «Ana López»). Cualquier campo faltante o no verificable queda listado en los avisos de §8.
- **Fuentes por dato y artefactos:** cada cifra, hito, riesgo (con responsable y plan de respuesta según ATL-PMO-009 §5), métrica de `backlog.json` (`metricas_sprint`, `historias_no_preparadas`) y resultado de `problemas_preparacion` lleva su fichero y herramienta en la tabla de §8 y en `salidas/<doc_id>.meta.json`, junto con el modelo (`granite4:micro`) y la huella del prompt (`39b895d53ef2`).
- **Comprobación automática robusta:** `comprobaciones_informe` lee exactamente el fichero guardado en `salidas/`, recalcula los 4 colores del semáforo desde las entradas, valida `\bX de Y puntos completados (Z %)` con límites de palabra (inmune a `130 de 34`), verifica ordenación y escalado de riesgos (`≥ 15`) y contrasta las fechas de la prosa contra las fuentes.

## 7. Política de revisión humana

| Qué | Cuándo se revisa | Quién |
| --- | --- | --- |
| **Siempre (100 %)** | Todo informe con semáforo general `Rojo`, con uno o más riesgos escalados a dirección (`exposición ≥ 15`), con avisos de extracción en actas en prosa o con `veredicto = REVISIÓN HUMANA` | Jefa de proyecto (Lucía Prieto) antes del envío a dirección (viernes antes de las 13:00, ATL-PMO-009 §4) |
| **Siempre (100 %)** | Todas las historias propuestas en §7 antes de ejecutar `crear_historia` en el backlog corporativo (las reglas sintácticas DoR no detectan derivas semánticas como «operaciones aéreas» en Doc 5) | Responsable de producto (Andrés Couto) en el refinamiento semanal |
| **En muestra (20 %, mínimo 1 por lote)** | Informes con semáforo `Verde`/`Ámbar` sin riesgos escalados que superen todas las reglas deterministas y un juez calibrado. En este lote la muestra reproducible (`semilla=42`) selecciona `PMO-01_11-03` (donde la revisión humana detectó la mención errónea a escalar un riesgo de exposición 12). Si la muestra detecta cualquier error factual, se sube a revisión del 50 % durante 4 semanas | Oficina de Proyectos (PMO) en auditoría semanal |
