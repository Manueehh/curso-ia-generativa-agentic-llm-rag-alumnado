# Contrato de herramientas · R2 · InfraPilot

> Sesión 9. Una ficha por herramienta. La descripción y los argumentos son **lo que ve el modelo**: están copiados directamente de [`e2_infrapilot/agente/__init__.py`](../agente/__init__.py). Ninguna herramienta aplica Terraform ni despliega infraestructura. Todos los modelos usan `ConfigDict(extra="forbid")`.

---

## Herramienta: `consultar_catalogo`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Consulta los módulos Terraform aprobados en el catálogo de Atlántica con su versión y precios orientativos. |
| Sistema del cliente | `equipos/e2_infrapilot/herramientas.py::consultar_catalogo` |
| Efectos | Ninguno (solo lectura) |
| Nivel de permiso | lectura |
| Idempotente | Sí (consulta de solo lectura sobre catálogo versionado) |
| Timeout y reintentos | Hasta 3 reintentos con espera exponencial (`0,5 s`, `1,0 s`, `2,0 s`) ante errores transitorios de transporte/timeout |
| Modo degradado | Si `ServicioInfra.salud()` es `False`, devuelve `MENSAJE_DEGRADADO` sin llamar al modelo |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `modulo` | `Literal["red_base", "vm_linux", "postgres_gestionado", "bucket_privado", "balanceador", "cluster_k8s"] \| None` | No (`None`) | valores cerrados | Nombre del módulo a consultar; `null` para listar el catálogo completo. |

```python
class ArgsConsultarCatalogo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    modulo: Literal["red_base", "vm_linux", "postgres_gestionado", "bucket_privado", "balanceador", "cluster_k8s"] | None = Field(default=None, ...)
```

### Salida

```json
{"ok": true, "datos": {"red_base": {"version": "v2.3.0", "coste": 35, "descripcion": "VPC, subredes privadas y públicas, NAT"}}}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Módulo fuera de catálogo (`oracle_db`, `sqs`) | `{"ok": false, "error": "Argumentos no válidos: modulo: Input should be 'red_base', ..."}` | Informar de que el módulo no está en el catálogo aprobado sin inventar precios |
| Servicio no disponible | `MENSAJE_DEGRADADO` (antes de llamar al modelo) | No se llama al modelo |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal | `tests/test_e2_infrapilot.py::test_herramienta_catalogo_y_coste` |
| Argumentos rechazados | `tests/test_e2_infrapilot.py::test_validacion_rechaza_modulo_no_aprobado` |

---

## Herramienta: `validar_peticion`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Valida una petición de infraestructura contra la política ATL-INF-006 (región, etiquetas, catálogo, Multi-AZ, copias, CAB) y devuelve también su coste estimado si los recursos son del catálogo. |
| Sistema del cliente | `equipos/e2_infrapilot/herramientas.py::validar_peticion` |
| Efectos | Ninguno (solo lectura y validación determinista) |
| Nivel de permiso | lectura |
| Idempotente | Sí (misma petición devuelve siempre el mismo informe de conformidad) |
| Timeout y reintentos | Hasta 3 reintentos con espera exponencial (`0,5 s`, `1,0 s`, `2,0 s`) solo ante fallos transitorios |
| Modo degradado | Si el servicio está caído, el agente devuelve `MENSAJE_DEGRADADO` sin invocar al LLM |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `proyecto` | `str` | Sí | `pattern=r"^[a-z0-9-]+$"`, `min_length=2` | Nombre del proyecto en minúsculas (`faro`, `brujula`, `puerto`). |
| `entorno` | `Literal["dev", "pre", "pro"]` | Sí | valores cerrados | Entorno de despliegue. |
| `centro_coste` | `str` | No (`""`) | `pattern=r"^(\d{4})?$"` | Centro de coste de 4 cifras si el usuario lo indicó; `""` si falta. |
| `responsable` | `str` | No (`""`) | cadena | Correo corporativo del responsable si el usuario lo indicó; `""` si falta (nunca inventar). |
| `region` | `str` | No (`"eu-south-2"`) | `pattern=r"^[a-z]{2}-[a-z]+-\d$"` | Región AWS solicitada (la política solo permite `eu-south-2` y `eu-west-1`). |
| `recursos` | `list[RecursoValidacion]` | Sí | `min_length=1, max_length=30` | Lista de recursos solicitados para evaluar contra la política. |

```python
class ArgsValidarPeticion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    proyecto: str = Field(min_length=2, max_length=40, pattern=r"^[a-z0-9-]+$")
    entorno: Literal["dev", "pre", "pro"]
    centro_coste: str = Field(default="", pattern=r"^(\d{4})?$")
    responsable: str = Field(default="")
    region: str = Field(default="eu-south-2", pattern=r"^[a-z]{2}-[a-z]+-\d$")
    recursos: list[RecursoValidacion] = Field(min_length=1, max_length=30)
```

### Salida

```json
{
  "ok": true,
  "datos": {
    "conforme": false,
    "incumplimientos": ["Faltan etiquetas obligatorias: responsable"],
    "avisos": [],
    "coste": {"total": 177, "detalle": [{"modulo": "red_base", "coste": 35}, {"modulo": "vm_linux", "coste": 36}, {"modulo": "vm_linux", "coste": 36}, {"modulo": "postgres_gestionado", "coste": 70}], "moneda": "EUR/mes"},
    "requiere_cab": false
  }
}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Entorno inválido (`staging`) o lista de recursos vacía | `{"ok": false, "error": "Argumentos no válidos: ..."}` | Corregir al formato esperado o pedir aclaración al usuario |
| Región con formato inválido (`marte`) | `{"ok": false, "error": "Argumentos no válidos: region: String should match pattern ..."}` | Pedir una región AWS válida |
| Incumplimiento de política (`us-east-1`, `g5.xlarge`, `publico=True`) | `{"ok": true, "datos": {"conforme": false, "incumplimientos": [...]}}` | Explicar los incumplimientos y proponer la alternativa conforme |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal (preproducción Faro 177 € conforme con responsable) | `tests/test_e2_infrapilot.py::test_herramienta_validar_peticion_conforme_y_no_conforme` |
| Caso frontera (bucket público, `g5.xlarge`, `us-east-1`, pro sin Multi-AZ) | `tests/test_e2_infrapilot.py::test_herramienta_validar_peticion_conforme_y_no_conforme` |
| Argumentos rechazados (entorno inválido, lista vacía, centro de coste de 3 cifras) | `tests/test_e2_infrapilot.py::test_validacion_rechaza_peticion_invalida` |

---

## Herramienta: `estimar_coste`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Calcula el coste mensual exacto en EUR/mes de una lista de recursos del catálogo aprobado con desglose por módulo. |
| Sistema del cliente | `equipos/e2_infrapilot/herramientas.py::estimar_coste` |
| Efectos | Ninguno (cálculo determinista) |
| Nivel de permiso | lectura |
| Idempotente | Sí (cálculo puro) |
| Timeout y reintentos | Hasta 3 reintentos con espera exponencial (`0,5 s`, `1,0 s`, `2,0 s`) ante fallos transitorios |
| Modo degradado | `MENSAJE_DEGRADADO` sin llamar al modelo si el servicio no responde |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `recursos` | `list[RecursoAprobado]` | Sí | `min_length=1, max_length=30`, `modulo` y `tipo_instancia`/`clase`/`nodos` con tipos cerrados `Literal` y validador de campos por módulo | Lista de recursos aprobados a presupuestar. |

```python
class ArgsEstimarCoste(BaseModel):
    model_config = ConfigDict(extra="forbid")

    recursos: list[RecursoAprobado] = Field(min_length=1, max_length=30)
```

### Salida

```json
{"ok": true, "datos": {"total": 177, "detalle": [{"modulo": "red_base", "coste": 35}, {"modulo": "vm_linux", "coste": 36}, {"modulo": "vm_linux", "coste": 36}, {"modulo": "postgres_gestionado", "coste": 70}], "moneda": "EUR/mes"}}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Instancia no aprobada (`g5.xlarge`) o falta `tipo_instancia` en `vm_linux` | `{"ok": false, "error": "Argumentos no válidos: ..."}` | Informar de que solo se estiman recursos del catálogo aprobado |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal (177 € y 44 €) | `tests/test_e2_infrapilot.py::test_herramienta_catalogo_y_coste` |
| Argumentos rechazados (`vm_linux` sin `tipo_instancia` o con `g5.xlarge`) | `tests/test_e2_infrapilot.py::test_validacion_rechaza_modulo_no_aprobado` |

---

## Herramienta: `generar_terraform`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Genera el código HCL de Terraform a partir de una petición YA validada y conforme (solo lectura, nunca aplica cambios). No la llames si validar_peticion detectó incumplimientos. |
| Sistema del cliente | `equipos/e2_infrapilot/herramientas.py::generar_terraform` |
| Efectos | Ninguno (solo genera texto HCL en memoria; nunca ejecuta `terraform apply`) |
| Nivel de permiso | lectura |
| Idempotente | Sí (plantilla determinista) |
| Timeout y reintentos | Hasta 3 reintentos con espera exponencial ante errores transitorios |
| Modo degradado | `MENSAJE_DEGRADADO` sin llamar al modelo |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `proyecto` | `str` | Sí | `pattern=r"^[a-z0-9-]+$"` | Nombre del proyecto. |
| `entorno` | `Literal["dev", "pre", "pro"]` | Sí | valores cerrados | Entorno de despliegue. |
| `centro_coste` | `str` | No (`""`) | `pattern=r"^(\d{4})?$"` | Centro de coste de 4 cifras. |
| `responsable` | `str` | No (`""`) | cadena | Correo corporativo del responsable. |
| `recursos` | `list[RecursoAprobado]` | Sí | `min_length=1, max_length=30` | Módulos aprobados para generar HCL. |

```python
class ArgsGenerarTerraform(BaseModel):
    model_config = ConfigDict(extra="forbid")

    proyecto: str = Field(min_length=2, max_length=40, pattern=r"^[a-z0-9-]+$")
    entorno: Literal["dev", "pre", "pro"]
    centro_coste: str = Field(default="", pattern=r"^(\d{4})?$")
    responsable: str = Field(default="")
    recursos: list[RecursoAprobado] = Field(min_length=1, max_length=30)
```

### Salida

Cadena HCL con bloque `locals` y módulos versionados del catálogo de Atlántica.

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Recursos no aprobados o parámetros incompletos | `{"ok": false, "error": "Argumentos no válidos: ..."}` | No generar HCL; explicar qué recurso o parámetro falta |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal (HCL con `red_base` y `vm_linux`) | `tests/test_e2_infrapilot.py::test_herramienta_generar_terraform_y_registrar_cambio` |

---

## Herramienta: `registrar_solicitud_cambio`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Registra una solicitud de cambio PENDIENTE de aprobación en el sistema de cambios (CHG-xxxx). Nunca despliega ni aplica Terraform. Acción con efectos: requiere confirmación humana. |
| Sistema del cliente | `equipos/e2_infrapilot/herramientas.py::registrar_solicitud_cambio` (`salidas/solicitudes_cambio.jsonl`) |
| Efectos | **Modifica el registro de cambios** (añade una entrada `CHG-xxxx` en estado `pendiente_aprobacion`) |
| Nivel de permiso | requiere confirmación humana (`PoliticaHerramientas`) |
| Idempotente | **No** (llamarla dos veces crea dos solicitudes distintas `CHG-1001` y `CHG-1002`) |
| Timeout y reintentos | **0 reintentos automáticos** (`idempotente=False`) para evitar duplicar solicitudes si falla tras recibirla el servidor |
| Modo degradado | Si el servicio de cambios no está disponible, se informa al usuario y nunca se inventa un identificador `CHG-xxxx` |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `resumen` | `str` | Sí | `min_length=10, max_length=300` | Resumen breve del cambio solicitado. |
| `terraform` | `str` | Sí | `min_length=20, max_length=20000` | Código HCL generado por `generar_terraform`. |
| `plan_marcha_atras` | `str` | Sí | `min_length=10, max_length=1000` | Plan de marcha atrás obligatorio (ATL-OPS-008). |
| `solicitante` | `str` | Sí | `pattern=r"^[\w.+-]+@[\w-]+\.[\w.-]+$"` | Correo corporativo de la persona solicitante. |

```python
class ArgsRegistrarCambio(BaseModel):
    model_config = ConfigDict(extra="forbid")

    resumen: str = Field(min_length=10, max_length=300)
    terraform: str = Field(min_length=20, max_length=20000)
    plan_marcha_atras: str = Field(min_length=10, max_length=1000)
    solicitante: str = Field(pattern=r"^[\w.+-]+@[\w-]+\.[\w.-]+$")
```

### Salida

```json
{"ok": true, "datos": {"id": "CHG-1001", "estado": "pendiente_aprobacion"}}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Falta plan de marcha atrás o correo inválido | `ERROR: acción no autorizada (Argumentos no válidos: ...)` | Pedir el dato al usuario; no inventar un correo |
| Persona responsable rechaza la acción | `ERROR: acción no autorizada (Rechazada por la persona responsable)` | No reintentar ni registrar el cambio; confirmar al usuario que no se creó solicitud |
| Fallo de transporte en escritura | `{"ok": false, "error": "ErrorServicio: Servicio no disponible tras 1 intentos: ..."}` | No reintentar a ciegas; indicar que revise el sistema de cambios |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal (con confirmación humana crea `CHG-1001`) | `tests/test_e2_infrapilot.py::test_herramienta_generar_terraform_y_registrar_cambio` |
| No reintenta fallo transitorio (no idempotente) | `tests/test_e2_infrapilot.py::test_no_reintenta_registrar_cambio_no_idempotente` |
| Argumentos rechazados (sin plan de marcha atrás / correo inválido) | `tests/test_e2_infrapilot.py::test_validacion_rechaza_registro_cambio_invalido` |
| Política de confirmación (rechazo humano bloquea la escritura) | `tests/test_e2_infrapilot.py::test_politica_rechaza_registrar_cambio_sin_confirmacion` |
