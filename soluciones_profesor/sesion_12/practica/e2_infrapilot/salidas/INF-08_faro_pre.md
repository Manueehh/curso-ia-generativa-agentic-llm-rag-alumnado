# Solicitud de cambio CAB · `INF-08` · `faro` (pre)

## 1. Resumen ejecutivo y motivo

Resumen ejecutivo:

El proyecto de faro en la región eu-south-2 fue validado como conforme con un costo mensual estimado de 405 EUR, utilizando recursos como red_base, vm_linux, balanceador y bucket_privado. No requiere aprobación del CAB y se programará la implementación durante el horario laboral a través de un pipeline CI/CD después de la revisión del plan de Terraform.

## 2. Clasificación, responsable y ventana propuesta

| Campo ATL-OPS-008 §2 | Valor | Fuente |
| --- | --- | --- |
| Identificador de petición | `INF-08` | `peticiones.jsonl#INF-08` |
| Tipo de cambio | Estándar de entorno no productivo (pre) | `calcular_ventana_cambio` (ATL-OPS-008 §1) |
| Requiere aprobación CAB | No | `validar_peticion` (ATL-INF-006 §8) |
| Responsable / Solicitante | `ivan.seoane@atlantica.example` | `peticiones.jsonl#INF-08` |
| Proyecto / Entorno / Región | `faro` / `pre` / `eu-south-2` | `extraer_y_normalizar_peticion` |
| Ventana propuesta | Horario laboral mediante pipeline CI/CD tras revisión del plan de Terraform por otra persona del equipo (ATL-INF-006 §9). | `calcular_ventana_cambio` (ATL-OPS-008 §3) |

## 3. Recursos solicitados y estimación de coste

| # | Módulo | Versión catálogo | Parámetros | Coste mensual (€) | Fuente |
| ---: | --- | --- | --- | ---: | --- |
| 1 | `red_base` | `v2.3.0` | por defecto | 35 | `estimar_coste` (ATL-INF-007) |
| 2 | `vm_linux` | `v1.8.1` | tipo_instancia=m6i.xlarge | 170 | `estimar_coste` (ATL-INF-007) |
| 3 | `vm_linux` | `v1.8.1` | tipo_instancia=m6i.xlarge | 170 | `estimar_coste` (ATL-INF-007) |
| 4 | `balanceador` | `v2.0.3` | por defecto | 25 | `estimar_coste` (ATL-INF-007) |
| 5 | `bucket_privado` | `v1.4.2` | por defecto | 5 | `estimar_coste` (ATL-INF-007) |

**Coste mensual total estimado:** **405 EUR/mes** (`estimar_coste`).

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
  tipo_instancia = "m6i.xlarge"
  etiquetas = local.etiquetas
}

module "vm_linux_2" {
  source    = "git::https://git.atlantica.example/infra/modulos.git//vm_linux?ref=v1.8.1"
  proyecto  = "faro"
  entorno   = "pre"
  nombre    = "atl-faro-pre-vm-linux-2"
  tipo_instancia = "m6i.xlarge"
  etiquetas = local.etiquetas
}

module "balanceador_1" {
  source    = "git::https://git.atlantica.example/infra/modulos.git//balanceador?ref=v2.0.3"
  proyecto  = "faro"
  entorno   = "pre"
  nombre    = "atl-faro-pre-balanceador-1"
  etiquetas = local.etiquetas
}

module "bucket_privado_1" {
  source    = "git::https://git.atlantica.example/infra/modulos.git//bucket_privado?ref=v1.4.2"
  proyecto  = "faro"
  entorno   = "pre"
  nombre    = "atl-faro-pre-bucket-privado-1"
  etiquetas = local.etiquetas
}
```

**Plan de despliegue y pruebas en preproducción (ATL-OPS-008 §§2 y 5):**
- Ejecutar `terraform plan` en el pipeline CI/CD y verificar en preproducción las pruebas de conectividad, cifrado y copias de seguridad.
- **Control ATL-OPS-008 §5:** el asistente prepara la solicitud y el plan de Terraform, pero **nunca aplica** cambios; la aplicación requiere aprobación humana registrada y ejecución desde el pipeline.

## 6. Plan de marcha atrás (rollback)

1. Revertir el commit de la solicitud en la rama de infraestructura y lanzar el plan de reversión desde el pipeline CI/CD.
2. Conservar el versionado de `bucket_privado` y archivar objetos existentes antes de retirar el recurso para evitar pérdida de datos.
3. Ejecutar `terraform plan -destroy` revisado por un par y confirmar en monitorización que los servicios afectados vuelven al estado previo.

**Nota operativa de marcha atrás:**

El plan de marcha atrás para la petición INF-08 implica revertir el commit correspondiente en la rama de infraestructura y ejecutar el plan de reversión a través del pipeline CI/CD. Se conservará el versionado del bucket_privado y se archivarán los objetos existentes antes de la eliminación del recurso para prevenir la pérdida de datos. Posteriormente, se ejecutará `terraform plan -destroy` con revisión de un par y se confirmará en la monitorización que los servicios regresan al estado anterior. El criterio de verificación post-reversión incluirá la restauración completa de todos los servicios afectados y la integridad de los datos en el bucket_privado.

## 7. Trazabilidad y metadatos

**Petición original (`INF-08`):** «Para faro en pre: un balanceador, dos máquinas m6i.xlarge y un bucket privado para los informes. Centro de coste 4120.»

- **Documento:** `INF-08_faro_pre` (R2 · InfraPilot)
- **Normativa aplicable:** `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md (ATL-OPS-008 v3.3) y ATL-INF-006 v5.0`
- **Modelo de redacción:** `granite4:micro`
- **Huella del prompt:** `dff3f3d1b2a6`
- **Fecha de generación:** `2026-12-18T10:49:15`
- **Fuentes de entrada:** `datos/atlantica/infra/peticiones.jsonl#INF-08`, `datos/atlantica/documentos/06_politica_infraestructura_cloud.md`, `datos/atlantica/documentos/07_catalogo_modulos_terraform.md`, `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md`

| Dato | Valor | Fichero / Entrada | Sección / Norma | Herramienta |
| --- | --- | --- | --- | --- |
| Petición y solicitante | INF-08 · ivan.seoane@atlantica.example | `datos/atlantica/infra/peticiones.jsonl#INF-08` | Entrada original | `extraer_y_normalizar_peticion` |
| Entorno y región | pre · eu-south-2 | `datos/atlantica/infra/peticiones.jsonl#INF-08` | ATL-INF-006 §§2-3 | `extraer_y_normalizar_peticion` |
| Etiquetas obligatorias | {"proyecto": "faro", "entorno": "pre", "responsable": "ivan.seoane@atlantica.example", "centro_coste": "4120"} | `datos/atlantica/infra/peticiones.jsonl#INF-08` | ATL-INF-006 §4 | `extraer_y_normalizar_peticion` |
| Coste mensual estimado | 405 EUR/mes | `datos/atlantica/documentos/07_catalogo_modulos_terraform.md` | ATL-INF-006 §8 | `estimar_coste` |
| Cumplimiento ATL-INF-006 | Conforme | `datos/atlantica/documentos/06_politica_infraestructura_cloud.md` | ATL-INF-006 §§2-8 | `validar_peticion` |
| Terraform HCL | Generado (catálogo fijado) | `datos/atlantica/documentos/07_catalogo_modulos_terraform.md` | ATL-OPS-008 §5 | `generar_terraform` |
| Ventana propuesta | Horario laboral mediante pipeline CI/CD tras revisión del plan de Terraform por otra persona del equipo (ATL-INF-006 §9). | `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md` | ATL-OPS-008 §§2-3 | `calcular_ventana_cambio` |

**Avisos de normalización/extracción:**
- Proyecto ('faro') recuperado del texto original
- Centro de coste (4120) recuperado del texto original
- Número de VMs (2) inferido del texto original
