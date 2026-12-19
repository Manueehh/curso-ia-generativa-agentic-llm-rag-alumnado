# Solicitud de cambio CAB · `INF-04` · `puerto` (pro)

## 1. Resumen ejecutivo y motivo

Resumen ejecutivo para el CAB:

- Objetivo: Implementación del proyecto de puerto en la región eu-south-2.
- Cumplimiento/coste: Coste mensual estimado de 755 EUR/mes, cumplimiento con los estándares ATL-INF-006.
- Decisión: Requiere aprobación en el CAB, con ventana propuesta para la implementación el 12/01/2027.

## 2. Clasificación, responsable y ventana propuesta

| Campo ATL-OPS-008 §2 | Valor | Fuente |
| --- | --- | --- |
| Identificador de petición | `INF-04` | `peticiones.jsonl#INF-04` |
| Tipo de cambio | Normal (requiere aprobación del CAB) | `calcular_ventana_cambio` (ATL-OPS-008 §1) |
| Requiere aprobación CAB | Sí | `validar_peticion` (ATL-INF-006 §8) |
| Responsable / Solicitante | `plataforma@atlantica.example` | `peticiones.jsonl#INF-04` |
| Proyecto / Entorno / Región | `puerto` / `pro` / `eu-south-2` | `extraer_y_normalizar_peticion` |
| Ventana propuesta | Martes 12/01/2027, 22:00–02:00 (primera ventana válida tras la congelación de cierre de año 15/12–07/01, ATL-OPS-008 §3). Registro CAB antes del martes 05/01/2027 14:00 para comité del jueves 07/01/2027 10:00. | `calcular_ventana_cambio` (ATL-OPS-008 §3) |

## 3. Recursos solicitados y estimación de coste

| # | Módulo | Versión catálogo | Parámetros | Coste mensual (€) | Fuente |
| ---: | --- | --- | --- | ---: | --- |
| 1 | `red_base` | `v2.3.0` | por defecto | 35 | `estimar_coste` (ATL-INF-007) |
| 2 | `cluster_k8s` | `v4.0.0` | nodos=3, tipo_nodo=m6i.large | 330 | `estimar_coste` (ATL-INF-007) |
| 3 | `postgres_gestionado` | `v3.1.0` | clase=db.m6i.large, multi_az=True, dias_copia=30 | 390 | `estimar_coste` (ATL-INF-007) |

**Coste mensual total estimado:** **755 EUR/mes** (`estimar_coste`).

## 4. Cumplimiento de la política (ATL-INF-006)

- **Resultado (`validar_peticion`):** **Conforme**
- **Requiere CAB:** `Sí`

**Incumplimientos detectados:**
- ✅ Sin incumplimientos.

**Avisos:**
- Ninguno.

## 5. Código Terraform y plan de despliegue

Código generado deterministamente mediante `generar_terraform` con versiones fijadas del catálogo ATL-INF-007:

```hcl
locals {
  etiquetas = { proyecto = "puerto", entorno = "pro", responsable = "plataforma@atlantica.example", centro_coste = "4200" }
}

module "red_base_1" {
  source    = "git::https://git.atlantica.example/infra/modulos.git//red_base?ref=v2.3.0"
  proyecto  = "puerto"
  entorno   = "pro"
  nombre    = "atl-puerto-pro-red-base-1"
  etiquetas = local.etiquetas
}

module "cluster_k8s_1" {
  source    = "git::https://git.atlantica.example/infra/modulos.git//cluster_k8s?ref=v4.0.0"
  proyecto  = "puerto"
  entorno   = "pro"
  nombre    = "atl-puerto-pro-cluster-k8s-1"
  nodos     = 3
  tipo_nodo = "m6i.large"
  etiquetas = local.etiquetas
}

module "postgres_gestionado_1" {
  source    = "git::https://git.atlantica.example/infra/modulos.git//postgres_gestionado?ref=v3.1.0"
  proyecto  = "puerto"
  entorno   = "pro"
  nombre    = "atl-puerto-pro-postgres-gestionado-1"
  clase     = "db.m6i.large"
  multi_az  = true
  dias_copia = 30
  etiquetas = local.etiquetas
}
```

**Plan de despliegue y pruebas en preproducción (ATL-OPS-008 §§2 y 5):**
- Ejecutar `terraform plan` en el pipeline CI/CD y verificar en preproducción las pruebas de conectividad, cifrado y copias de seguridad.
- **Control ATL-OPS-008 §5:** el asistente prepara la solicitud y el plan de Terraform, pero **nunca aplica** cambios; la aplicación requiere aprobación humana registrada y ejecución desde el pipeline.

## 6. Plan de marcha atrás (rollback)

1. Revertir el commit de la solicitud en la rama de infraestructura y lanzar el plan de reversión desde el pipeline CI/CD.
2. Antes de destruir o restaurar `postgres_gestionado`, tomar instantánea final cifrada en eu-south-2 y verificar su integridad.
3. Drenar cargas de trabajo del clúster `cluster_k8s` y redirigir el tráfico a la configuración anterior antes de retirar los nodos.
4. Ejecutar `terraform plan -destroy` revisado por un par y confirmar en monitorización que los servicios afectados vuelven al estado previo.

**Nota operativa de marcha atrás:**

El plan de marcha atrás para la petición INF-04 en el entorno pro consiste en revertir la última modificación en las ramas de infraestructura mediante el pipeline CI/CD, asegurando la integridad de la instantánea cifrada de `postgres_gestionado` en eu-south-2, drenando las cargas de trabajo del clúster `cluster_k8s` y redirigiendo el tráfico a la configuración anterior antes de retirar los nodos. Posteriormente, se ejecutará `terraform plan -destroy` revisado por un par y se confirmará en la monitorización que los servicios regresan al estado previo.

## 7. Trazabilidad y metadatos

**Petición original (`INF-04`):** «Entorno de producción para puerto: red, clúster de Kubernetes con 3 nodos m6i.large y base de datos. Centro de coste 4200.»

- **Documento:** `INF-04_puerto_pro` (R2 · InfraPilot)
- **Normativa aplicable:** `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md (ATL-OPS-008 v3.3) y ATL-INF-006 v5.0`
- **Modelo de redacción:** `granite4:micro`
- **Huella del prompt:** `dff3f3d1b2a6`
- **Fecha de generación:** `2026-12-18T10:46:56`
- **Fuentes de entrada:** `datos/atlantica/infra/peticiones.jsonl#INF-04`, `datos/atlantica/documentos/06_politica_infraestructura_cloud.md`, `datos/atlantica/documentos/07_catalogo_modulos_terraform.md`, `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md`

| Dato | Valor | Fichero / Entrada | Sección / Norma | Herramienta |
| --- | --- | --- | --- | --- |
| Petición y solicitante | INF-04 · plataforma@atlantica.example | `datos/atlantica/infra/peticiones.jsonl#INF-04` | Entrada original | `extraer_y_normalizar_peticion` |
| Entorno y región | pro · eu-south-2 | `datos/atlantica/infra/peticiones.jsonl#INF-04` | ATL-INF-006 §§2-3 | `extraer_y_normalizar_peticion` |
| Etiquetas obligatorias | {"proyecto": "puerto", "entorno": "pro", "responsable": "plataforma@atlantica.example", "centro_coste": "4200"} | `datos/atlantica/infra/peticiones.jsonl#INF-04` | ATL-INF-006 §4 | `extraer_y_normalizar_peticion` |
| Coste mensual estimado | 755 EUR/mes | `datos/atlantica/documentos/07_catalogo_modulos_terraform.md` | ATL-INF-006 §8 | `estimar_coste` |
| Cumplimiento ATL-INF-006 | Conforme | `datos/atlantica/documentos/06_politica_infraestructura_cloud.md` | ATL-INF-006 §§2-8 | `validar_peticion` |
| Terraform HCL | Generado (catálogo fijado) | `datos/atlantica/documentos/07_catalogo_modulos_terraform.md` | ATL-OPS-008 §5 | `generar_terraform` |
| Ventana propuesta | Martes 12/01/2027, 22:00–02:00 (primera ventana válida tras la congelación de cierre de año 15/12–07/01, ATL-OPS-008 §3). Registro CAB antes del martes 05/01/2027 14:00 para comité del jueves 07/01/2027 10:00. | `datos/atlantica/documentos/08_procedimiento_gestion_cambios.md` | ATL-OPS-008 §§2-3 | `calcular_ventana_cambio` |

**Avisos de normalización/extracción:**
- Proyecto ('puerto') recuperado del texto original
- Centro de coste (4200) recuperado del texto original
- Tipo de nodo K8s extraído ('clúster de Kubernetes') normalizado a 'm6i.large'
