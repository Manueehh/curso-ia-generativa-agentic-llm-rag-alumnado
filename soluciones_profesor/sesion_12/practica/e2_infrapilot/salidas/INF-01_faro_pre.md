# Solicitud de cambio CAB · `INF-01` · `faro` (pre)

## 1. Resumen ejecutivo y motivo

Resumen ejecutivo:

La solicitud del proyecto faro en la región eu-south-2 ha sido evaluada y aprobada con un costo mensual estimado de 177 EUR, cumpliendo con todos los requisitos y sin incumplimientos. No requiere aprobación del CAB.

## 2. Clasificación, responsable y ventana propuesta

| Campo ATL-OPS-008 §2 | Valor | Fuente |
| --- | --- | --- |
| Identificador de petición | `INF-01` | `peticiones.jsonl#INF-01` |
| Tipo de cambio | Estándar de entorno no productivo (pre) | `calcular_ventana_cambio` (ATL-OPS-008 §1) |
| Requiere aprobación CAB | No | `validar_peticion` (ATL-INF-006 §8) |
| Responsable / Solicitante | `ivan.seoane@atlantica.example` | `peticiones.jsonl#INF-01` |
| Proyecto / Entorno / Región | `faro` / `pre` / `eu-south-2` | `extraer_y_normalizar_peticion` |
| Ventana propuesta | Horario laboral mediante pipeline CI/CD tras revisión del plan de Terraform por otra persona del equipo (ATL-INF-006 §9). | `calcular_ventana_cambio` (ATL-OPS-008 §3) |

## 3. Recursos solicitados y estimación de coste

| # | Módulo | Versión catálogo | Parámetros | Coste mensual (€) | Fuente |
| ---: | --- | --- | --- | ---: | --- |
| 1 | `red_base` | `v2.3.0` | por defecto | 35 | `estimar_coste` (ATL-INF-007) |
| 2 | `vm_linux` | `v1.8.1` | tipo_instancia=t3.medium | 36 | `estimar_coste` (ATL-INF-007) |
| 3 | `vm_linux` | `v1.8.1` | tipo_instancia=t3.medium | 36 | `estimar_coste` (ATL-INF-007) |
| 4 | `postgres_gestionado` | `v3.1.0` | clase=db.t3.medium, multi_az=False, dias_copia=7 | 70 | `estimar_coste` (ATL-INF-007) |

**Coste mensual total estimado:** **177 EUR/mes** (`estimar_coste`).

## 4. Cumplimiento de la política (ATL-INF-006)

- **Resultado (`validar_peticion`):** **Conforme**
- **Requiere CAB:** `No`

**Incumplimientos detectados:**
- ✅ Sin incumplimientos.

**Avisos:**
- Ninguno.

## 5. Código Terraform y plan de despliegue

Código generado deterministamente mediante `generar_terraform` con versiones fijadas del catálogo ATL-INF-007:

```hcl
locals {
  etiquetas = { proyecto = "faro", entorno = "pre", responsable = "ivan.seoane@atlantica.example", centro_coste = "4120" }
}

module "red_base_1" {
  source    = "git::https://git.atlantica.example/infra/modulos.git//red_base?ref=v2.3.0"
  proyecto  = "faro"
  entorno   = "pre"
  nombre    = "atl-faro-pre-red-base-1"
  etiquetas = local.etiquetas
}

module "vm_linux_1" {
  source    = "git::https://git.atlantica.example/infra/modulos.git//vm_linux?ref=v1.8.1"
  proyecto  = "faro"
  entorno   = "pre"
  nombre    = "atl-faro-pre-vm-linux-1"
  tipo_instancia = "t3.medium"
  etiquetas = local.etiquetas
}

module "vm_linux_2" {
  source    = "git::https://git.atlantica.example/infra/modulos.git//vm_linux?ref=v1.8.1"
  proyecto  = "faro"
  entorno   = "pre"
  nombre    = "atl-faro-pre-vm-linux-2"
  tipo_instancia = "t3.medium"
  etiquetas = local.etiquetas
}

module "postgres_gestionado_1" {
  source    = "git::https://git.atlantica.example/infra/modulos.git//postgres_gestionado?ref=v3.1.0"
  proyecto  = "faro"
  entorno   = "pre"
  nombre    = "atl-faro-pre-postgres-gestionado-1"
  clase     = "db.t3.medium"
  multi_az  = false
  dias_copia = 7
  etiquetas = local.etiquetas
}
```

**Plan de despliegue y pruebas en preproducción (ATL-OPS-008 §§2 y 5):**
- Ejecutar `terraform plan` en el pipeline CI/CD y verificar en preproducción las pruebas de conectividad, cifrado y copias de seguridad.
- **Control ATL-OPS-008 §5:** el asistente prepara la solicitud y el plan de Terraform, pero **nunca aplica** cambios; la aplicación requiere aprobación humana registrada y ejecución desde el pipeline.

## 6. Plan de marcha atrás (rollback)

1. Revertir el commit de la solicitud en la rama de infraestructura y lanzar el plan de reversión desde el pipeline CI/CD.
2. Antes de destruir o restaurar `postgres_gestionado`, tomar instantánea final cifrada en eu-south-2 y verificar su integridad.
3. Ejecutar `terraform plan -destroy` revisado por un par y confirmar en monitorización que los servicios afectados vuelven al estado previo.

**Nota operativa de marcha atrás:**

El plan de marcha atrás para la petición INF-01 implica revertir el commit correspondiente en la rama de infraestructura y ejecutar el plan de reversión a través del pipeline CI/CD. Antes de proceder con la destrucción o restauración de `postgres_gestionado`, se realizará una instantánea final cifrada en eu-south-2, verificando su integridad. Posteriormente, se ejecutará `terraform plan -destroy` con revisión de un par y confirmación en la monitorización de que los servicios regresan al estado anterior. El criterio de verificación posterior a la reversión se basará en la monitorización de que todos los servicios operan correctamente y en el estado esperado.

## 7. Trazabilidad y metadatos

**Petición original (`INF-01`):** «Necesito un entorno de preproducción para el proyecto faro con dos máquinas t3.medium para la API y una base de datos PostgreSQL. Centro de coste 4120.»

- **Documento:** `INF-01_faro_pre` (R2 · InfraPilot)
- **Normativa aplicable:** `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md (ATL-OPS-008 v3.3) y ATL-INF-006 v5.0`
- **Modelo de redacción:** `granite4:micro`
- **Huella del prompt:** `dff3f3d1b2a6`
- **Fecha de generación:** `2026-12-18T10:45:00`
- **Fuentes de entrada:** `datos/atlantica/infra/peticiones.jsonl#INF-01`, `datos/atlantica/documentos/06_politica_infraestructura_cloud.md`, `datos/atlantica/documentos/07_catalogo_modulos_terraform.md`, `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md`

| Dato | Valor | Fichero / Entrada | Sección / Norma | Herramienta |
| --- | --- | --- | --- | --- |
| Petición y solicitante | INF-01 · ivan.seoane@atlantica.example | `datos/atlantica/infra/peticiones.jsonl#INF-01` | Entrada original | `extraer_y_normalizar_peticion` |
| Entorno y región | pre · eu-south-2 | `datos/atlantica/infra/peticiones.jsonl#INF-01` | ATL-INF-006 §§2-3 | `extraer_y_normalizar_peticion` |
| Etiquetas obligatorias | {"proyecto": "faro", "entorno": "pre", "responsable": "ivan.seoane@atlantica.example", "centro_coste": "4120"} | `datos/atlantica/infra/peticiones.jsonl#INF-01` | ATL-INF-006 §4 | `extraer_y_normalizar_peticion` |
| Coste mensual estimado | 177 EUR/mes | `datos/atlantica/documentos/07_catalogo_modulos_terraform.md` | ATL-INF-006 §8 | `estimar_coste` |
| Cumplimiento ATL-INF-006 | Conforme | `datos/atlantica/documentos/06_politica_infraestructura_cloud.md` | ATL-INF-006 §§2-8 | `validar_peticion` |
| Terraform HCL | Generado (catálogo fijado) | `datos/atlantica/documentos/07_catalogo_modulos_terraform.md` | ATL-OPS-008 §5 | `generar_terraform` |
| Ventana propuesta | Horario laboral mediante pipeline CI/CD tras revisión del plan de Terraform por otra persona del equipo (ATL-INF-006 §9). | `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md` | ATL-OPS-008 §§2-3 | `calcular_ventana_cambio` |

**Avisos de normalización/extracción:**
- Proyecto ('faro') recuperado del texto original
- Centro de coste (4120) recuperado del texto original
- Número de VMs (2) inferido del texto original
