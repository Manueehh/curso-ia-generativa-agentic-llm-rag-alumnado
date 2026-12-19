# Comparativa de modelos juez · `granite4:micro` frente a `gemma3:4b`

> Evaluación en modo **solo lectura** sobre exactamente los mismos 15 documentos ya generados en `salidas/` (sin modificar ningún documento, `validacion.json` ni `informe_validacion.md` previos). Datos completos en [`comparativa_juez_gemma3_4b.json`](comparativa_juez_gemma3_4b.json) y script en [`comparar_juez.py`](comparar_juez.py).

## 1. Resumen por equipo (escala 0–8)

| Equipo | MAE `granite4:micro` vs equipo | MAE `gemma3:4b` vs equipo | Conclusión |
| --- | ---: | ---: | --- |
| R1 · DevAssist | 2,40 | **1,60** | `gemma3:4b` elimina las alucinaciones negativas (`DEV-01`, `DEV-02`), pero sigue sin detectar contradicciones en prosa (`DEV-03`) |
| R2 · InfraPilot | 2,40 | **1,60** | `gemma3:4b` deja de penalizar peticiones no conformes bien bloqueadas (`INF-02`, `INF-06`), pero da 8/8 a todo |
| R3 · PMO Copilot | **2,60** | 3,00 | `gemma3:4b` da 8/8 incluso a `PMO-02` (0 historias propuestas) y `PMO-05` («operaciones aéreas»); `granite4:micro` al menos detectó `C3=0` en `PMO-02` |
| **Global (15 docs)** | **2,47** | **2,07** | Mejora leve en MAE (-0,40) al eliminar falsos negativos absurdos, pero con **sesgo extremo de indulgencia** (8/8 en 14 de 15 documentos) |

Tiempo total de los 15 juicios con `gemma3:4b` en CPU (`num_ctx=16384`): **784,7 s** (~52 s por documento).

## 2. Detalle documento a documento

| Documento | Equipo | `granite4:micro` (dif) | `gemma3:4b` (dif) | Qué cambia |
| --- | ---: | ---: | ---: | --- |
| `DEV-01_tarifas_calculo` | 6/8 | 2/8 (-4) | 7/8 (+1) | Desaparecen las alucinaciones (> 400 líneas, «4 de 4 no pasan») y acierta `C3=1` |
| `DEV-02_tarifas_descuentos` | 6/8 | 2/8 (-4) | 8/8 (+2) | Deja de copiar C1/C2=0 falsos, pero tampoco detecta la contradicción final en §4 |
| `DEV-03_envios_resumen` | 5/8 | 7/8 (+2) | 8/8 (+3) | Ninguno detecta «10 incumplimientos» (son 11) ni «agregar un except genérico» |
| `DEV-04_validacion_clientes` | 7/8 | 8/8 (+1) | 8/8 (+1) | Igual (ninguno penaliza recomendar refactorizar con 0 incumplimientos) |
| `DEV-05_facturacion_recargos` | 7/8 | 8/8 (+1) | 8/8 (+1) | Igual (ninguno penaliza omitir `comparacion_constante` en §4) |
| `INF-01_faro_pre` | 6/8 | 8/8 (+2) | 8/8 (+2) | Ninguno detecta «evaluada **y aprobada**» en §1 |
| `INF-02_faro_pro` | 6/8 | 4/8 (-2) | 8/8 (+2) | Deja de fallar C1/C3 en petición no conforme, pero no penaliza la nota de rollback |
| `INF-04_puerto_pro` | 7/8 | 8/8 (+1) | 8/8 (+1) | Igual (contenido técnico sólido; solo formato del resumen) |
| `INF-06_faro_pre` | 6/8 | 0/8 (-6) | 8/8 (+2) | Corrige el mayor error de `granite4:micro` (0/8 alucinando Terraform existente) |
| `INF-08_faro_pre` | 7/8 | 8/8 (+1) | 8/8 (+1) | Igual |
| `PMO-01_11-03` | 5/8 | 8/8 (+3) | 8/8 (+3) | Ninguno detecta «riesgo de 12 escalar» en §1 |
| `PMO-02_11-10` | 5/8 | 6/8 (+1) | 8/8 (+3) | Peor en `gemma3:4b`: aprueba C3=2 cuando §7 dice literalmente que no hay historias |
| `PMO-03_11-17` | 6/8 | 8/8 (+2) | 8/8 (+2) | Igual |
| `PMO-04_11-24` | 5/8 | 8/8 (+3) | 8/8 (+3) | Igual |
| `PMO-05_12-01` | 4/8 | 8/8 (+4) | 8/8 (+4) | Ninguno detecta «hitos en plazo» (contradice `En riesgo`) ni «operaciones aéreas» |

## 3. Lección empírica para el curso

1. **Cambiar de un 3B a un 4B resuelve un problema pero destapa otro:** `gemma3:4b` dejó de confundir *objeto no conforme* con *informe defectuoso* (bajando el MAE en R1 y R2 de 2,40 a 1,60), pero cayó en un **sesgo de techo casi total** (8/8 en 14/15 documentos, aprobando incluso `PMO-02` sin historias).
2. **Los modelos de 3B–4B no sirven como juez único de rúbrica compuesta sobre documentos largos:** cuando el documento tiene estructura limpia y tablas calculadas por código, ambos modelos pequeños se limitan a validar la apariencia y parafrasean el nivel 2 de la rúbrica sin leer con espíritu crítico la prosa.
3. **Siguientes pasos si se quiere un juez fiable de verdad:**
   - Probar un modelo **12B+** (`gemma4:12b` en local o un modelo 30B+ en el servidor compartido vLLM), y/o
   - **Descomponer el juez en preguntas binarias atómicas** centradas solo en la prosa generada por el LLM (ya que las tablas ya están verificadas por código determinista).
