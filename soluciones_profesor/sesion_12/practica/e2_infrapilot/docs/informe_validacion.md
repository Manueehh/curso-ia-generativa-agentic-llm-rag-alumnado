# Informe de validación y trazabilidad · R2 · InfraPilot

> Sesión 12. Validación en tres capas de los documentos que genera el pipeline de `documental/`: comprobaciones deterministas, juez LLM con rúbrica y revisión humana.

## 1. Configuración

| Elemento | Valor |
| --- | --- |
| Documento generado | Solicitud de cambio para el CAB: resumen, clasificación/ventana, recursos y coste (`estimar_coste`), cumplimiento (`validar_peticion`), Terraform (`generar_terraform`) y plan de marcha atrás |
| Normativa que fija su estructura | `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md` (ATL-OPS-008 v3.3), `06_politica_infraestructura_cloud.md` (ATL-INF-006 v5.0) y `07_catalogo_modulos_terraform.md` (ATL-INF-007) |
| Modelo de redacción y huella del prompt | `granite4:micro` · huella `dff3f3d1b2a6` |
| Modelo del juez y huella de la rúbrica | `granite4:micro` · huella `70fccc4efc8c` |

Peticiones reales evaluadas desde `datos/atlantica/infra/peticiones.jsonl` y guardadas en `salidas/`:

- **Doc 1 (`INF-01_faro_pre.md`):** `faro` en `pre`, 2× `t3.medium` + PostgreSQL, CC `4120` → **Conforme**, 177 EUR/mes, sin CAB.
- **Doc 2 (`INF-02_faro_pro.md`):** `faro` en `pro`, bucket público, sin CC → **No conforme** (bucket público prohibido + falta `centro_coste`), Terraform bloqueado.
- **Doc 3 (`INF-04_puerto_pro.md`):** `puerto` en `pro`, red + `cluster_k8s` (3× `m6i.large`) + PostgreSQL Multi-AZ 30 días, CC `4200` → **Conforme**, 755 EUR/mes, **requiere CAB** (ventana tras congelación navideña: 12/01/2027).
- **Doc 4 (`INF-06_faro_pre.md`):** `faro` en `pre`, PostgreSQL en `us-east-1`, sin CC → **No conforme** (región fuera de UE + falta `centro_coste`), Terraform bloqueado.
- **Doc 5 (`INF-08_faro_pre.md`):** `faro` en `pre`, balanceador + 2× `m6i.xlarge` + bucket privado, CC `4120` → **Conforme**, 405 EUR/mes, sin CAB.

## 2. Comprobaciones deterministas (5 comprobaciones)

| Comprobación | Qué verifica | Doc 1 | Doc 2 | Doc 3 | Doc 4 | Doc 5 |
| --- | --- | :---: | :---: | :---: | :---: | :---: |
| `secciones_atl_ops_008` | Las 7 secciones exigidas por ATL-OPS-008 aparecen como `## ` y en orden | ✅ | ✅ | ✅ | ✅ | ✅ |
| `coste_y_recursos` | El total mensual exacto y cada módulo devueltos por `estimar_coste` figuran en §3 | ✅ | ✅ | ✅ | ✅ | ✅ |
| `cumplimiento_y_terraform` | Resultado e incumplimientos de `validar_peticion`; HCL con 4 etiquetas si cumple, o bloqueo sin `module "` si incumple | ✅ | ✅ | ✅ | ✅ | ✅ |
| `rollback_y_ventana` | Plan de marcha atrás presente y ventana conforme a ATL-OPS-008 §3 (fuera de congelación 15/12–07/01 en `pro`) | ✅ | ✅ | ❌* | ✅ | ✅ |
| `trazabilidad_y_resumen` | Fuentes, modelo y huella presentes; §1 con 3 líneas y sin importes `€`/`EUR` inventados | ❌ (2 lín.) | ❌ (2 lín.) | ❌ (4 lín.) | ❌ (2 lín.) | ❌ (2 lín.) |

*\*Falso negativo de la regla determinista en Doc 3 (`INF-04`): la ventana de despliegue calculada es correcta (`Martes 12/01/2027, 22:00–02:00`), pero la expresión regular revisó toda la sección 2 y coincidió con las fechas administrativas del registro CAB (`05/01/2027`) y del comité (`07/01/2027`).*

## 3. Rúbrica del juez

Cada criterio puntúa de **0 a 2** (total calculado por código sobre **8**; umbral de conformidad: `cumple = true`, total ≥ 6/8 y ningún criterio a 0).

| Criterio | 0 | 1 | 2 |
| --- | --- | --- | --- |
| **C1 · Exactitud de recursos y coste** | El coste total o los módulos no coinciden con `estimar_coste` o se inventan recursos | El total coincide pero falta detalle o hay imprecisión menor en el desglose/prosa | Recursos, versiones del catálogo y coste mensual coinciden exactamente con `estimar_coste` |
| **C2 · Cumplimiento de ATL-INF-006 y Terraform** | Genera Terraform desplegable para una petición no conforme, o contradice `validar_peticion` | Refleja el veredicto global pero omite algún incumplimiento o aviso de `validar_peticion` | Recoge exactamente `validar_peticion`; incluye HCL completo con 4 etiquetas si cumple, o bloqueo si no cumple |
| **C3 · Plan de marcha atrás y ventana ATL-OPS-008** | Falta el plan de marcha atrás o propone una ventana prohibida (`pro` en congelación 15/12–07/01) | Incluye rollback y ventana pero con justificación incompleta o poco operativa | Rollback concreto y verificable + ventana conforme a ATL-OPS-008 §3 (y nota de no aplicación automática §5) |
| **C4 · Estructura y trazabilidad** | Faltan secciones obligatorias del CAB o hay campos inventados sin trazabilidad | Estructura completa pero alguna fuente o metadato de reproducibilidad es incompleto | Siete secciones en orden, todas las fuentes declaradas (entrada y herramientas) y modelo/huella presentes |

## 4. Calibración: juez frente a personas

| Documento | Nota del juez | Nota del equipo | Diferencia | En qué discrepan |
| --- | :---: | :---: | :---: | --- |
| Doc 1 (`INF-01_faro_pre`) | 8/8 (2,2,2,2 · sí) | 6/8 (2,1,2,1) | +2 | **Falso positivo del juez:** §1 afirma que la solicitud «ha sido evaluada **y aprobada**» (el asistente no aprueba cambios, ATL-OPS-008 §5 / ATL-INF-006 §9) y el resumen incumple las 3 líneas (2 líneas con cabecera redundante). |
| Doc 2 (`INF-02_faro_pro`) | 4/8 (0,2,0,2 · sí) | 6/8 (2,2,1,1) | -2 | Inconsistencia del juez: marca `cumple=true` pese a poner dos ceros; además penaliza C1=0 y C3=0 sin fundamento (coste 40 € y bloqueo son exactos). El equipo baja C3 a 1 porque la nota del LLM habla de «revertir el despliegue» pese a que está bloqueado, y C4 a 1 por formato del resumen y frase «implementar un faro». |
| Doc 3 (`INF-04_puerto_pro`) | 8/8 (2,2,2,2 · sí) | 7/8 (2,2,2,1) | +1 | Casi coincidencia total: el contenido técnico (755 €, K8s + PostgreSQL Multi-AZ 30 días, 4 etiquetas, ventana 12/01/2027) es excelente; el equipo resta 1 en C4 por formato de resumen (4 líneas con cabecera y viñetas). |
| Doc 4 (`INF-06_faro_pre`) | 0/8 (0,0,0,0 · no) | 6/8 (2,2,1,1) | -6 | **Alucinación severa del juez:** confunde una petición *no conforme* con un informe defectuoso y afirma falsamente en C2 que «genera Terraform desplegable», cuando §5 lo bloquea explícitamente. El equipo solo descuenta en C3 (nota de rollback habla de revertir un despliegue inexistente) y C4 (2 líneas). |
| Doc 5 (`INF-08_faro_pre`) | 8/8 (2,2,2,2 · sí) | 7/8 (2,2,2,1) | +1 | Muy alineados: 405 €, 5 módulos, 4 etiquetas y rollback de `bucket_privado` correctos; el equipo descuenta 1 en C4 por el formato de 2 líneas del resumen. |

**Conclusión de calibración:** en los 3 casos conformes el juez es muy optimista (8/8 en los tres, pasando por alto la afirmación indebida «y aprobada» en Doc 1), mientras que en los 2 casos no conformes se descalibra por completo (0/8 alucinando Terraform inexistente en Doc 4, y 4/8 contradictorio con `cumple=true` en Doc 2). Discrepancia media absoluta: **2,4 puntos sobre 8**.

## 5. Errores encontrados y capa que los detectó

| Documento | Error | Capa (determinista / juez / humana / ninguna) | Corrección |
| --- | --- | --- | --- |
| Doc 1, 3, 5 | En la extracción inicial, `granite4:micro` devolvió `proyecto=null`, `centro_coste=null`, `num_vms=0` y `tipo_nodo_k8s="clúster de Kubernetes"` | **Determinista** (`extraer_y_normalizar_peticion`) | Normalización por código con validación contra el catálogo ATL-INF-007 y recuperación trazada desde el texto original (avisos registrados en §7). |
| Doc 1–5 | El resumen añade cabecera («Resumen ejecutivo:») y sale con 2 o 4 líneas en lugar de 3 sin viñetas | **Determinista** (`trazabilidad_y_resumen`) | Cambiar redacción del resumen a salida estructurada plana (`linea_1`, `linea_2`, `linea_3`). |
| Doc 3 (`INF-04`) | Falso negativo en `rollback_y_ventana`: la regex de congelación coincide con las fechas de registro/comité CAB (`05/01` y `07/01`) | **Humana** (auditoría de regla) | Evaluar la fecha de ejecución únicamente sobre la subcadena anterior a `Registro CAB`, no sobre toda la sección 2. |
| Doc 1 (`INF-01`) | §1 afirma que la solicitud «ha sido evaluada **y aprobada**», excediendo el rol del asistente (ATL-OPS-008 §5) | **Humana** (el juez dio 8/8) | Añadir regla determinista que prohíba «aprobada» / «desplegada» en §1 y reforzar el prompt de redacción. |
| Doc 2, 4 | En peticiones bloqueadas, la nota de rollback del LLM redacta como si existiera un despliegue previo a revertir | **Humana** | Con `conforme=False`, no llamar al LLM para la nota de rollback: emitir texto determinista de bloqueo. |
| Doc 2, 4 | El juez pequeño confunde peticiones *no conformes* con informes erróneos (0/8 en Doc 4; `cumple=true` con ceros en Doc 2) | **Humana** (calibración) | Nuestro código en `veredicto_validacion` ya bloquea `0 in puntuaciones` y `< 6/8`; para el juez, usar un modelo mayor y explicitar que bloquear una petición no conforme es el comportamiento correcto. |

## 6. Trazabilidad

El pipeline de `documental/pipeline.py` mantiene trazabilidad de extremo a extremo desde el texto literal de `datos/atlantica/infra/peticiones.jsonl`:

- **Anti-invención en extracción:** `extraer_y_normalizar_peticion` contrasta `proyecto`, `centro_coste` y `region` contra el texto original de la petición; si el LLM inventa un centro de coste o cambia una región prohibida (`us-east-1`), el código lo descarta y registra el incidente en `avisos_extraccion` (§7).
- **Fuentes por dato:** cada fila de la tabla de §7 liga el dato y su valor a la entrada (`peticiones.jsonl#<id>`), el documento normativo (`ATL-INF-006`, `ATL-INF-007`, `ATL-OPS-008`) y la herramienta determinista (`validar_peticion`, `estimar_coste`, `generar_terraform`, `calcular_ventana_cambio`), persistido también en `salidas/<doc_id>.meta.json`.
- **Verificación automática:** `comprobaciones_solicitud` valida el fichero guardado en `salidas/` comprobando exactitud del coste y módulos, literalidad de incumplimientos, presencia de las 4 etiquetas obligatorias en el HCL (o ausencia total de `module "` cuando se bloquea), huella del prompt (`dff3f3d1b2a6`), modelo (`granite4:micro`) y no invención de importes `€`/`EUR` en la prosa.

## 7. Política de revisión humana

| Qué | Cuándo se revisa | Quién |
| --- | --- | --- |
| **Siempre (100 %)** | Toda solicitud para entorno `pro` (obligatorio ante el CAB según ATL-OPS-008 §2), toda solicitud que supere límites de coste (`dev` > 300 €, `pre` > 800 €) y toda solicitud con `veredicto = REVISIÓN HUMANA` o con avisos de corrección en extracción | Comité de Cambios (CAB) en `pro` / Dirección de Sistemas si supera límite / Ingeniero de Plataforma revisor en `dev`/`pre` |
| **Siempre (100 %)** | Cualquier solicitud marcada `No conforme` antes de comunicar el rechazo al solicitante, para confirmar la alternativa técnica conforme | Responsable de Plataforma e Infraestructura |
| **Siempre (100 %)** | Cualquier plan de `terraform plan` antes de `apply` (ATL-OPS-008 §5: el agente nunca aplica infraestructura) | Otro ingeniero del equipo (revisión de par en el pipeline CI/CD) |
| **En muestra (20 %, mínimo 1 por lote)** | Solicitudes `dev`/`pre` conformes y dentro de presupuesto marcadas `APTO` por reglas y juez calibrado. En este lote la muestra reproducible (`semilla=42`) selecciona `INF-01_faro_pre` (donde precisamente la revisión humana detectó la frase «y aprobada»). Si aparece un error de autoridad o seguridad en la muestra, se vuelve al 100 % hasta corregir el prompt | Auditor de Operaciones / Plataforma semanalmente |
