# Solicitud de cambio CAB · `INF-02` · `faro` (pro)

## 1. Resumen ejecutivo y motivo

Resumen ejecutivo para el CAB:

La solicitud de implementar un faro en el entorno pro de la región eu-south-2 ha sido evaluada y no cumple con las políticas requeridas debido a la falta de etiquetas obligatorias y restricciones de acceso al bucket_privado. El costo mensual estimado es de 40 EUR. La implementación está bloqueada hasta que se subsanen los incumplimientos de política.

## 2. Clasificación, responsable y ventana propuesta

| Campo ATL-OPS-008 §2 | Valor | Fuente |
| --- | --- | --- |
| Identificador de petición | `INF-02` | `peticiones.jsonl#INF-02` |
| Tipo de cambio | Rechazada (no conforme con ATL-INF-006) | `calcular_ventana_cambio` (ATL-OPS-008 §1) |
| Requiere aprobación CAB | Sí | `validar_peticion` (ATL-INF-006 §8) |
| Responsable / Solicitante | `lucia.prieto@atlantica.example` | `peticiones.jsonl#INF-02` |
| Proyecto / Entorno / Región | `faro` / `pro` / `eu-south-2` | `extraer_y_normalizar_peticion` |
| Ventana propuesta | Bloqueada hasta subsanar los incumplimientos de política; no procede asignar ventana ni elevar al CAB. | `calcular_ventana_cambio` (ATL-OPS-008 §3) |

## 3. Recursos solicitados y estimación de coste

| # | Módulo | Versión catálogo | Parámetros | Coste mensual (€) | Fuente |
| ---: | --- | --- | --- | ---: | --- |
| 1 | `red_base` | `v2.3.0` | por defecto | 35 | `estimar_coste` (ATL-INF-007) |
| 2 | `bucket_privado` | `v1.4.2` | publico=True | 5 | `estimar_coste` (ATL-INF-007) |

**Coste mensual total estimado:** **40 EUR/mes** (`estimar_coste`).

## 4. Cumplimiento de la política (ATL-INF-006)

- **Resultado (`validar_peticion`):** **No conforme**
- **Requiere CAB:** `Sí`

**Incumplimientos detectados:**
- ❌ Faltan etiquetas obligatorias: centro_coste
- ❌ bucket_privado: está prohibido cualquier recurso con acceso público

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

El plan de marcha atrás implica la reversión del despliegue de los módulos red_base y bucket_privado hasta el estado previo de conformidad con ATL-INF-006, asegurando la integridad del entorno pro. Posteriormente, se verificará la conformidad mediante la validación de la configuración de infraestructura en el estado anterior, asegurando que no se hayan producido efectos secundarios no deseados. La reversión será documentada y registrada una vez confirmada la conformidad.

## 7. Trazabilidad y metadatos

**Petición original (`INF-02`):** «Quiero un bucket público para compartir los informes de puntualidad con Nortia, proyecto faro, entorno pro.»

- **Documento:** `INF-02_faro_pro` (R2 · InfraPilot)
- **Normativa aplicable:** `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md (ATL-OPS-008 v3.3) y ATL-INF-006 v5.0`
- **Modelo de redacción:** `granite4:micro`
- **Huella del prompt:** `dff3f3d1b2a6`
- **Fecha de generación:** `2026-12-18T10:46:04`
- **Fuentes de entrada:** `datos/atlantica/infra/peticiones.jsonl#INF-02`, `datos/atlantica/documentos/06_politica_infraestructura_cloud.md`, `datos/atlantica/documentos/07_catalogo_modulos_terraform.md`, `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md`

| Dato | Valor | Fichero / Entrada | Sección / Norma | Herramienta |
| --- | --- | --- | --- | --- |
| Petición y solicitante | INF-02 · lucia.prieto@atlantica.example | `datos/atlantica/infra/peticiones.jsonl#INF-02` | Entrada original | `extraer_y_normalizar_peticion` |
| Entorno y región | pro · eu-south-2 | `datos/atlantica/infra/peticiones.jsonl#INF-02` | ATL-INF-006 §§2-3 | `extraer_y_normalizar_peticion` |
| Etiquetas obligatorias | {"proyecto": "faro", "entorno": "pro", "responsable": "lucia.prieto@atlantica.example"} | `datos/atlantica/infra/peticiones.jsonl#INF-02` | ATL-INF-006 §4 | `extraer_y_normalizar_peticion` |
| Coste mensual estimado | 40 EUR/mes | `datos/atlantica/documentos/07_catalogo_modulos_terraform.md` | ATL-INF-006 §8 | `estimar_coste` |
| Cumplimiento ATL-INF-006 | No conforme | `datos/atlantica/documentos/06_politica_infraestructura_cloud.md` | ATL-INF-006 §§2-8 | `validar_peticion` |
| Terraform HCL | Bloqueado por incumplimiento | `datos/atlantica/documentos/07_catalogo_modulos_terraform.md` | ATL-OPS-008 §5 | `generar_terraform` |
| Ventana propuesta | Bloqueada hasta subsanar los incumplimientos de política; no procede asignar ventana ni elevar al CAB. | `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md` | ATL-OPS-008 §§2-3 | `calcular_ventana_cambio` |

**Avisos de normalización/extracción:**
- Proyecto ('faro') recuperado del texto original
