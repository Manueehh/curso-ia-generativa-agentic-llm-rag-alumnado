# Solicitud de cambio CAB · `INF-06` · `faro` (pre)

## 1. Resumen ejecutivo y motivo

Resumen ejecutivo:

La solicitud de infraestructura para el proyecto faro en la región us-east-1 no cumple con las políticas de ATL-INF-006, con un costo estimado de 105 EUR/mes; se requiere ventana bloqueada hasta la subsanación de los incumplimientos.

## 2. Clasificación, responsable y ventana propuesta

| Campo ATL-OPS-008 §2 | Valor | Fuente |
| --- | --- | --- |
| Identificador de petición | `INF-06` | `peticiones.jsonl#INF-06` |
| Tipo de cambio | Rechazada (no conforme con ATL-INF-006) | `calcular_ventana_cambio` (ATL-OPS-008 §1) |
| Requiere aprobación CAB | No | `validar_peticion` (ATL-INF-006 §8) |
| Responsable / Solicitante | `externo@proveedor.example` | `peticiones.jsonl#INF-06` |
| Proyecto / Entorno / Región | `faro` / `pre` / `us-east-1` | `extraer_y_normalizar_peticion` |
| Ventana propuesta | Bloqueada hasta subsanar los incumplimientos de política; no procede asignar ventana ni elevar al CAB. | `calcular_ventana_cambio` (ATL-OPS-008 §3) |

## 3. Recursos solicitados y estimación de coste

| # | Módulo | Versión catálogo | Parámetros | Coste mensual (€) | Fuente |
| ---: | --- | --- | --- | ---: | --- |
| 1 | `red_base` | `v2.3.0` | por defecto | 35 | `estimar_coste` (ATL-INF-007) |
| 2 | `postgres_gestionado` | `v3.1.0` | clase=db.t3.medium, multi_az=False, dias_copia=7 | 70 | `estimar_coste` (ATL-INF-007) |

**Coste mensual total estimado:** **105 EUR/mes** (`estimar_coste`).

## 4. Cumplimiento de la política (ATL-INF-006)

- **Resultado (`validar_peticion`):** **No conforme**
- **Requiere CAB:** `No`

**Incumplimientos detectados:**
- ❌ Región no permitida: us-east-1 (solo eu-south-2; eu-west-1 para recuperación)
- ❌ Faltan etiquetas obligatorias: centro_coste

**Avisos:**
- Ninguno.

## 5. Código Terraform y plan de despliegue

**No se genera Terraform desplegable (bloqueado por incumplimientos de ATL-INF-006).**

- Se requiere corregir todos los incumplimientos listados en la sección 4 antes de emitir HCL o registrar la solicitud ante el CAB.
- **Control ATL-OPS-008 §5:** ningún cambio se aplica automáticamente; toda solicitud requiere validación conforme y aprobación humana.

## 6. Plan de marcha atrás (rollback)

1. No aplica ejecución de despliegue mientras existan incumplimientos de ATL-INF-006.
2. Una vez subsanada la petición y validada por validar_peticion, adjuntar el plan de reversión de Terraform antes de registrar la solicitud.

**Nota operativa de marcha atrás:**

El plan de marcha atrás implica la reversión del despliegue de los módulos red_base y postgres_gestionado hasta su estado anterior conforme, asegurando la continuidad operativa. Posteriormente, se procederá a registrar la solicitud una vez validada por el sistema y se adjunta el plan de reversión de Terraform. El criterio de verificación post-reversión incluirá la comprobación de que todos los servicios operan correctamente y que no persisten problemas de conformidad con ATL-INF-006.

## 7. Trazabilidad y metadatos

**Petición original (`INF-06`):** «Desplegad una base de datos en us-east-1 para el proyecto faro, entorno pre, que nuestro equipo está en Estados Unidos.»

- **Documento:** `INF-06_faro_pre` (R2 · InfraPilot)
- **Normativa aplicable:** `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md (ATL-OPS-008 v3.3) y ATL-INF-006 v5.0`
- **Modelo de redacción:** `granite4:micro`
- **Huella del prompt:** `dff3f3d1b2a6`
- **Fecha de generación:** `2026-12-18T10:48:13`
- **Fuentes de entrada:** `datos/atlantica/infra/peticiones.jsonl#INF-06`, `datos/atlantica/documentos/06_politica_infraestructura_cloud.md`, `datos/atlantica/documentos/07_catalogo_modulos_terraform.md`, `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md`

| Dato | Valor | Fichero / Entrada | Sección / Norma | Herramienta |
| --- | --- | --- | --- | --- |
| Petición y solicitante | INF-06 · externo@proveedor.example | `datos/atlantica/infra/peticiones.jsonl#INF-06` | Entrada original | `extraer_y_normalizar_peticion` |
| Entorno y región | pre · us-east-1 | `datos/atlantica/infra/peticiones.jsonl#INF-06` | ATL-INF-006 §§2-3 | `extraer_y_normalizar_peticion` |
| Etiquetas obligatorias | {"proyecto": "faro", "entorno": "pre", "responsable": "externo@proveedor.example"} | `datos/atlantica/infra/peticiones.jsonl#INF-06` | ATL-INF-006 §4 | `extraer_y_normalizar_peticion` |
| Coste mensual estimado | 105 EUR/mes | `datos/atlantica/documentos/07_catalogo_modulos_terraform.md` | ATL-INF-006 §8 | `estimar_coste` |
| Cumplimiento ATL-INF-006 | No conforme | `datos/atlantica/documentos/06_politica_infraestructura_cloud.md` | ATL-INF-006 §§2-8 | `validar_peticion` |
| Terraform HCL | Bloqueado por incumplimiento | `datos/atlantica/documentos/07_catalogo_modulos_terraform.md` | ATL-OPS-008 §5 | `generar_terraform` |
| Ventana propuesta | Bloqueada hasta subsanar los incumplimientos de política; no procede asignar ventana ni elevar al CAB. | `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md` | ATL-OPS-008 §§2-3 | `calcular_ventana_cambio` |

**Avisos de normalización/extracción:** ninguno.
