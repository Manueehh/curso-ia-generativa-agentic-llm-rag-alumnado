# Informe de validación y trazabilidad · R1 · DevAssist

> Sesión 12. Validación en tres capas de los documentos que genera el pipeline de `documental/`: comprobaciones deterministas, juez LLM con rúbrica y revisión humana.

## 1. Configuración

| Elemento | Valor |
| --- | --- |
| Documento generado | Informe de revisión de código Python: incumplimientos (`comprobar_estilo`), pruebas (`ejecutar_pruebas`), refactorización y verificación de MR |
| Normativa que fija su estructura | `datos/atlantica/documentos/04_guia_estilo_python.md` (ATL-DES-004 v3.2) |
| Modelo de redacción y huella del prompt | `granite4:micro` · huella `0bf67f965e54` |
| Modelo del juez y huella de la rúbrica | `granite4:micro` · huella `09a63c7e0be0` |

Documentos evaluados en `salidas/`:

- **Doc 1 (`DEV-01_tarifas_calculo.md`):** `datos/atlantica/codigo/tarifas/calculo.py` (41 líneas, 19 incumplimientos, `4 passed`).
- **Doc 2 (`DEV-02_tarifas_descuentos.md`):** `datos/atlantica/codigo/tarifas/descuentos.py` (15 líneas, 6 incumplimientos, `2 passed`).
- **Doc 3 (`DEV-03_envios_resumen.md`):** `documental/entradas/envios_resumen.py` (22 líneas, 11 incumplimientos, `2 passed`).
- **Doc 4 (`DEV-04_validacion_clientes.md`):** `documental/entradas/validacion_clientes.py` (35 líneas, 0 incumplimientos — control limpio, `2 passed`).
- **Doc 5 (`DEV-05_facturacion_recargos.md`):** `documental/entradas/facturacion_recargos.py` (18 líneas, 5 incumplimientos, `2 passed`).

## 2. Comprobaciones deterministas (5 comprobaciones)

| Comprobación | Qué verifica | Doc 1 | Doc 2 | Doc 3 | Doc 4 | Doc 5 |
| --- | --- | :---: | :---: | :---: | :---: | :---: |
| `secciones_atl_des_004` | Las 6 secciones exigidas por la plantilla aparecen como `## ` y en orden | ✅ | ✅ | ✅ | ✅ | ✅ |
| `incumplimientos_completos` | El conteo y cada pareja `(línea, regla)` de `comprobar_estilo` figuran en §2 (o `0 incumplimientos`) | ✅ | ✅ | ✅ | ✅ | ✅ |
| `resultado_pruebas` | El estado (`PASS`/`FAIL`) y el resumen literal de `ejecutar_pruebas` figuran en §3 | ✅ | ✅ | ✅ | ✅ | ✅ |
| `trazabilidad_fuentes` | Modelo, huella del prompt, todas las fuentes y rango válido `1..N` de líneas citadas | ✅ | ✅ | ✅ | ✅ | ✅ |
| `resumen_y_fidelidad` | §1 tiene exactamente 3 líneas no vacías y las líneas citadas en prosa existen en el fichero | ❌ (1 línea) | ❌ (1 línea) | ❌ (1 línea) | ❌ (1 línea) | ❌ (1 línea) |

**Resultado de la capa determinista:** 4 de 5 reglas pasan en todos los documentos (estructura, hallazgos exactos, pruebas reales y trazabilidad). La quinta regla bloquea los 5 documentos (`REVISIÓN HUMANA`) porque `granite4:micro` redactó el resumen en un único párrafo de 1 línea pese a la instrucción «EXACTAMENTE tres líneas».

## 3. Rúbrica del juez

Cada criterio puntúa de **0 a 2** (total calculado por código sobre **8**; umbral de conformidad: `cumple = true`, total ≥ 6/8 y ningún criterio a 0).

| Criterio | 0 | 1 | 2 |
| --- | --- | --- | --- |
| **C1 · Fidelidad de incumplimientos** | Omite incumplimientos detectados por `comprobar_estilo` o inventa incumplimientos/líneas inexistentes | Recoge la mayoría pero con alguna imprecisión menor en el resumen o en la explicación | El número, líneas y reglas de incumplimientos coinciden exactamente con `comprobar_estilo` |
| **C2 · Veracidad de las pruebas** | Contradice el resultado real de `ejecutar_pruebas` o inventa pruebas no ejecutadas | Refleja el resultado global pero omite detalles relevantes del resumen de pytest | Muestra el código ejecutado y el estado/resumen exacto devuelto por `ejecutar_pruebas` |
| **C3 · Calidad y pertinencia de la refactorización** | Propone cambios no relacionados con los hallazgos o ignora ATL-DES-004 | Plan correcto pero genérico o poco conectado con el fichero analizado | Propuesta concreta, alineada con ATL-DES-004 y coherente con las pruebas de regresión |
| **C4 · Conformidad y trazabilidad** | Faltan secciones obligatorias o datos clave sin fuente/huella | Estructura completa pero alguna referencia normativa o trazabilidad es incompleta | Seis secciones en orden, todas las fuentes verificables y metadatos de modelo y huella presentes |

## 4. Calibración: juez frente a personas

| Documento | Nota del juez | Nota del equipo | Diferencia | En qué discrepan |
| --- | :---: | :---: | :---: | --- |
| Doc 1 (`DEV-01_tarifas_calculo`) | 2/8 (1,1,0,0 · no) | 6/8 (1,2,1,2) | -4 | El juez confunde calidad del código con calidad del informe: alucina que el fichero excede 400 líneas (tiene 41), dice que «solo 4 de 4 pruebas pasan» y penaliza que falte aprobación humana de MR. |
| Doc 2 (`DEV-02_tarifas_descuentos`) | 2/8 (0,0,1,1 · no) | 6/8 (2,2,0,2) | -4 | El juez copia literales de nivel 0 en C1/C2 pese a que tablas y pruebas son exactas, pero da 1/2 en C3 sin detectar que la prosa contradice los 6 incumplimientos al cerrar con «cumple con ATL-DES-004 y no requiere refactorización». |
| Doc 3 (`DEV-03_envios_resumen`) | 7/8 (2,2,1,2 · sí) | 5/8 (1,2,0,2) | +2 | **Falso positivo del juez:** aprueba con 7/8 sin detectar que la prosa de §4 escribe «10 incumplimientos» (son 11) y recomienda «agregar un except genérico» (justo lo contrario de ATL-DES-004 §5). |
| Doc 4 (`DEV-04_validacion_clientes`) | 8/8 (2,2,2,2 · sí) | 7/8 (2,2,1,2) | +1 | El juez da la nota máxima sin advertir que §4 recomienda «proceder con la refactorización» en un fichero que ya tiene 0 incumplimientos, ni que el resumen incumple las 3 líneas. |
| Doc 5 (`DEV-05_facturacion_recargos`) | 8/8 (2,2,2,2 · sí) | 7/8 (2,2,1,2) | +1 | El juez no advierte que la prosa de §4 omite `comparacion_constante` (L14) y atribuye el exceso de longitud a una docstring inexistente (está en L8 y L10). |

**Conclusión de calibración:** con `granite4:micro` como juez local, la discrepancia media absoluta es de **2,4 puntos sobre 8** y no coincide con el juicio humano en ningún documento (2 falsos negativos severos por confusión de rol/alucinación y 1 falso positivo grave en Doc 3). **El juez con este modelo pequeño NO es fiable en solitario** para aprobar informes de revisión sin capa determinista ni revisión humana.

## 5. Errores encontrados y capa que los detectó

| Documento | Error | Capa (determinista / juez / humana / ninguna) | Corrección |
| --- | --- | --- | --- |
| Doc 1–5 | Resumen escrito en 1 párrafo continuo en lugar de 3 líneas exactas | **Determinista** (`resumen_y_fidelidad`) | Pedir salida estructurada plana (`linea_1`, `linea_2`, `linea_3`) en lugar de prosa libre en texto plano. |
| Doc 1 | La prosa de §1 cita solo `calc` (omite `calc_iva` y `tabla`) y §4 habla de «import de anotaciones de tipo» en vez de `import *` | **Humana** | Incluir en el prompt una lista numerada de reglas prohibidas de parafrasear y comprobar nombres de funciones públicas por código. |
| Doc 2 | La prosa de §4 termina con «El fichero cumple con ATL-DES-004 y no requiere refactorización de estilo» habiendo 6 incumplimientos | **Humana** (el juez dio 1/2 con texto genérico sin señalarlo) | Eliminar la rama condicional «Si hay 0 incumplimientos...» del prompt cuando `len(incumplimientos) > 0`: usar dos prompts separados para 0 vs >0 hallazgos. |
| Doc 3 | La prosa de §4 dice «10 incumplimientos» (son 11), recomienda «agregar un except genérico» (opuesto a la norma) y «docstrings al final de las funciones» | **Humana** (el juez dio `cumple=true`, 7/8) | Añadir comprobación determinista de contradicción de conteo en §4 y prohibición de términos contrarios a cada regla (`agregar except genérico`); usar un modelo juez mayor en producción. |
| Doc 4 | La prosa de §4 recomienda «proceder con la refactorización» en un fichero con 0 incumplimientos | **Humana** | Con 0 incumplimientos, omitir llamada de refactorización al LLM y emitir plantilla fija de conformidad. |
| Doc 5 | La prosa de §4 omite `comparacion_constante` (L14) y atribuye longitud > 100 a la docstring | **Humana** | Contrastar deterministamente que cada regla detectada se menciona al menos una vez en §4. |
| Doc 1–2 | El juez alucina hechos falsos (> 400 líneas cuando son 41; «solo 4 de 4 pasan») y confunde incumplimientos del código con fallos del informe | **Humana** (calibración) | Separar el modelo redactor del modelo juez (modelo más capaz en el servidor compartido) y explicitar en el sistema del juez que evalúa la fidelidad del informe, no si el código cumple la guía. |

## 6. Trazabilidad

Cada dato generado por el pipeline de `documental/pipeline.py` se encapsula en un objeto `RegistroFuente(dato, valor, fichero, seccion, herramienta)` que se renderiza en la sección `## 6. Trazabilidad y metadatos` y se persiste junto al informe en `salidas/<doc_id>.meta.json`:

- **Origen por dato:** cada incumplimiento lleva `<fichero>:L<linea>` y la herramienta `comprobar_estilo` junto al apartado exacto de `ATL-DES-004`; las funciones públicas salen de `ast.parse`; el resultado de pruebas sale de `ejecutar_pruebas` sobre copia temporal aislada.
- **Reproducibilidad:** cada fichero `.md` en `salidas/` incluye `modelo_redaccion` (`granite4:micro`), `huella_prompt` (SHA-256 de 12 hex sobre sistema + prompts: `0bf67f965e54`), `normativa` y `fecha_generacion`. La validación se ejecuta **leyendo exactamente el fichero guardado en `salidas/`**.
- **Comprobación automática:** `comprobaciones_revision` verifica que cada `(línea, regla)` devuelta por `comprobar_estilo` aparece en §2, que toda línea citada cumple `1 <= linea <= total_lineas`, que ninguna línea citada en prosa queda fuera del archivo y que modelo, huella y fuentes declaradas constan en el Markdown.

## 7. Política de revisión humana

| Qué | Cuándo se revisa | Quién |
| --- | --- | --- |
| **Siempre (100 %)** | Cualquier informe con fallo en alguna comprobación determinista, con `veredicto = REVISIÓN HUMANA`, con pruebas en `FAIL`, con > 0 incumplimientos en módulos financieros (`tarifas/`, `facturacion`) o durante el periodo de calibración del juez local | Revisor par del equipo de Desarrollo (la misma persona que aprueba la MR según ATL-DES-004 §7) |
| **Siempre (100 %)** | Cualquier informe donde la propuesta de refactorización afecte a `float_importe` (`Decimal`) o `except_generico`, dado el fallo detectado en Doc 3 | Líder técnico o responsable del módulo |
| **En muestra (20 %, mínimo 1 por lote)** | Informes marcados `APTO` por reglas y juez (cuando se use un juez calibrado con discrepancia ≤ 1 punto). En el lote actual la muestra reproducible (`semilla=42`) selecciona `DEV-01_tarifas_calculo`. Si en dos lotes seguidos la muestra detecta algún error de fidelidad, la tasa sube al 50 % hasta recalibrar prompt y juez | Desarrollador de guardia en la revisión semanal de calidad |
