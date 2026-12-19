# Contrato de herramientas · R3 · PMO Copilot

> Sesión 9. Una ficha por herramienta. La descripción y los argumentos son **lo que ve el modelo**: están copiados directamente de [`e3_pmo_copilot/agente/__init__.py`](../agente/__init__.py). Las consultas de backlog pasan por `ClienteBacklog` (HTTP con timeout, reintentos exponenciales y modo degradado ante caída de `/salud`). Todos los modelos usan `ConfigDict(extra="forbid")`.

---

## Herramienta: `listar_historias`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Lista elementos del backlog de Faro 2.0 desde la API filtrando opcionalmente por estado y/o sprint. |
| Sistema del cliente | API REST `comun/api_backlog.py` (`GET /historias`) vía `ClienteBacklog` |
| Efectos | Ninguno (solo lectura) |
| Nivel de permiso | lectura |
| Idempotente | Sí (petición `GET` de solo lectura) |
| Timeout y reintentos | Timeout de `5 s`; hasta `3` reintentos con espera exponencial (`0,5 s`, `1,0 s`, `2,0 s`) solo en códigos `429, 500, 502, 503, 504` y `httpx.TransportError`; nunca reintenta `400/401/404/422` |
| Modo degradado | Antes de invocar al modelo se comprueba `GET /salud`; si la API no responde, se devuelve `MENSAJE_DEGRADADO` sin llamar al modelo |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `estado` | `Literal["Por hacer", "En curso", "En revisión", "Hecho"] \| None` | No (`None`) | valores cerrados | Filtrar por estado exacto del backlog. |
| `sprint` | `int \| None` | No (`None`) | `ge=1, le=200` | Filtrar por número de sprint (1 o más). |

```python
class ArgsListarHistorias(BaseModel):
    model_config = ConfigDict(extra="forbid")

    estado: Literal["Por hacer", "En curso", "En revisión", "Hecho"] | None = Field(default=None)
    sprint: int | None = Field(default=None, ge=1, le=200)
```

### Salida

```json
{"ok": true, "datos": [{"id": "FARO-142", "tipo": "historia", "titulo": "Como tienda quiero recibir un aviso cuando el camión esté a 30 minutos", "estado": "Por hacer", "puntos": 5, "sprint": 23, "responsable": "Marta Ríos"}]}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Estado inexistente o `sprint <= 0` o campo mal escrito (`sprnt`) | `{"ok": false, "error": "Argumentos no válidos: ..."}` | Corregir el filtro al esquema permitido y reintentar una vez |
| API caída tras agotar reintentos | `{"ok": false, "error": "ErrorAPI: 503: Servicio no disponible temporalmente"}` (o `MENSAJE_DEGRADADO` en el chequeo previo) | Informar al usuario sin inventar historias ni puntos |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal (filtro por sprint y estado) | `tests/test_e3_pmo_copilot.py::test_herramienta_listar_y_metricas_sprint` |
| Caso frontera (reintentos ante 503 intermitente) | `tests/test_e3_pmo_copilot.py::test_reintentos_http_y_modo_degradado` |
| Argumentos rechazados (`sprint=0`, campo `sprnt`) | `tests/test_e3_pmo_copilot.py::test_validacion_rechaza_filtros_invalidos_y_extra` |

---

## Herramienta: `metricas_sprint`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Calcula elementos, puntos comprometidos y completados de un sprint a partir de la instantánea actual de la API del backlog. Para el cierre oficial de un sprint pasado (como el sprint 22), consulta también leer_acta. |
| Sistema del cliente | API REST `comun/api_backlog.py` (`GET /historias?sprint=N`) vía `ClienteBacklog` |
| Efectos | Ninguno (solo lectura y cálculo determinista) |
| Nivel de permiso | lectura |
| Idempotente | Sí (`GET` + agregación determinista) |
| Timeout y reintentos | Timeout `5 s`, hasta `3` reintentos exponenciales en 429/5xx y transporte |
| Modo degradado | Comprobación previa de `GET /salud` → `MENSAJE_DEGRADADO` sin llamar al modelo |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `sprint` | `int` | Sí | `ge=1, le=200` | Número de sprint del que calcular métricas en la API del backlog. |

```python
class ArgsMetricasSprint(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sprint: int = Field(ge=1, le=200)
```

### Salida

```json
{"ok": true, "datos": {"sprint": 23, "elementos": 4, "comprometidos": 15, "completados": 0, "porcentaje": 0.0, "fuente": "API del backlog (instantánea actual)"}}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| `sprint` negativo o no entero | `{"ok": false, "error": "Argumentos no válidos: sprint: ..."}` | Corregir el número de sprint |
| Sprint sin elementos | `{"ok": true, "datos": {"sprint": 99, "elementos": 0, "comprometidos": 0, "completados": 0, "porcentaje": 0.0, ...}}` | Informar de que no constan elementos para ese sprint |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal y frontera (sprint 23 y sprint vacío) | `tests/test_e3_pmo_copilot.py::test_herramienta_listar_y_metricas_sprint` |

---

## Herramienta: `historias_no_preparadas`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Audita el backlog actual y devuelve las historias no completadas que incumplen la definición de preparado (ATL-PMO-009). |
| Sistema del cliente | API REST `comun/api_backlog.py` (`GET /historias`) + `equipos/e3_pmo_copilot/herramientas.py::problemas_preparacion` |
| Efectos | Ninguno (solo lectura y auditoría determinista) |
| Nivel de permiso | lectura |
| Idempotente | Sí (`GET` + reglas deterministas DoR) |
| Timeout y reintentos | Timeout `5 s`, hasta `3` reintentos exponenciales en 429/5xx y transporte |
| Modo degradado | Chequeo de `GET /salud` → `MENSAJE_DEGRADADO` sin llamar al modelo |

### Argumentos

Sin argumentos (`ArgsHistoriasNoPreparadas` vacío con `extra="forbid"`).

```python
class ArgsHistoriasNoPreparadas(BaseModel):
    model_config = ConfigDict(extra="forbid")
```

### Salida

```json
{"ok": true, "datos": [{"id": "FARO-138", "titulo": "Como responsable de Nortia quiero descargar un informe mensual de puntualidad", "problemas": ["Necesita al menos dos criterios de aceptación"]}, {"id": "FARO-145", "titulo": "Login tiendas", "problemas": ["El título no sigue «Como <rol> quiero <objetivo> para <beneficio>»", "Necesita al menos dos criterios de aceptación", "La estimación debe ser 1, 2, 3, 5, 8 o 13 puntos"]}]}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Argumentos extra pasados por el modelo | `{"ok": false, "error": "Argumentos no válidos: ... Extra inputs are not permitted"}` | Llamar con `{}` |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal (detecta `FARO-138`, `FARO-145`, `FARO-146`, etc.) | `tests/test_e3_pmo_copilot.py::test_herramienta_historias_no_preparadas_y_leer_acta` |

---

## Herramienta: `leer_acta`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Lee el contenido de un acta de seguimiento de Faro 2.0 (con minimización de datos personales sensibles). |
| Sistema del cliente | `equipos/e3_pmo_copilot/herramientas.py::leer_acta` + filtro `minimizar_datos_salud` (ADR-003) |
| Efectos | Ninguno (solo lectura; aplica minimización de datos de salud antes de entregar el texto al LLM) |
| Nivel de permiso | lectura |
| Idempotente | Sí |
| Timeout y reintentos | Hasta `2` reintentos con espera exponencial (`0,5 s`, `1,0 s`) ante errores transitorios de lectura |
| Modo degradado | Si el acta solicitada no está entre los valores cerrados de `ActaDisponible`, Pydantic rechaza la llamada antes de tocar disco |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `nombre` | `Literal["2026-11-03_seguimiento_faro2.md", "2026-11-10_seguimiento_faro2.md", "2026-11-17_seguimiento_faro2.md", "2026-11-24_seguimiento_faro2.md"]` | Sí | valores cerrados (impide traversal y fechas inexistentes como `2026-12-01`) | Nombre exacto del acta de seguimiento de noviembre de 2026. |

```python
class ArgsLeerActa(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: Literal[
        "2026-11-03_seguimiento_faro2.md",
        "2026-11-10_seguimiento_faro2.md",
        "2026-11-17_seguimiento_faro2.md",
        "2026-11-24_seguimiento_faro2.md",
    ]
```

### Salida

Texto del acta minimizado (`"estará ausente del 9 al 20 de diciembre [motivo personal omitido]"` en lugar del motivo médico).

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Acta inexistente (`2026-12-01_seguimiento_faro2.md`) o path traversal | `{"ok": false, "error": "Argumentos no válidos: nombre: Input should be ..."}` | Informar de que no existe acta para esa fecha y no inventar decisiones |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal y minimización ADR-003 | `tests/test_e3_pmo_copilot.py::test_herramienta_historias_no_preparadas_y_leer_acta` |
| Argumentos rechazados (acta de 1 de diciembre o `../`) | `tests/test_e3_pmo_copilot.py::test_validacion_rechaza_acta_inexistente` |

---

## Herramienta: `actualizar_estado`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Cambia el estado de un elemento del backlog vía API (PATCH). Operación idempotente. Acción con efectos: requiere confirmación humana. |
| Sistema del cliente | API REST `comun/api_backlog.py` (`PATCH /historias/<id>`) vía `ClienteBacklog` con cabecera `X-Api-Key` |
| Efectos | **Modifica el estado de una historia en el backlog de trabajo** |
| Nivel de permiso | requiere confirmación humana (`PoliticaHerramientas`) |
| Idempotente | **Sí** (establecer `estado="Hecho"` dos veces deja el elemento en el mismo estado `"Hecho"`) |
| Timeout y reintentos | Timeout `5 s`, hasta `3` reintentos exponenciales en 429/5xx y transporte (seguro por ser idempotente); nunca reintenta `401/404/422` |
| Modo degradado | Si la API está caída (`/salud` falla), responde `MENSAJE_DEGRADADO` sin invocar al modelo |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `identificador` | `str` | Sí | `pattern=r"^FARO-\d+$"` | Identificador exacto del elemento (`FARO-142`). |
| `estado` | `Literal["Por hacer", "En curso", "En revisión", "Hecho"]` | Sí | valores cerrados | Nuevo estado al que pasar el elemento. |

```python
class ArgsActualizarEstado(BaseModel):
    model_config = ConfigDict(extra="forbid")

    identificador: str = Field(pattern=r"^FARO-\d+$")
    estado: Literal["Por hacer", "En curso", "En revisión", "Hecho"]
```

### Salida

```json
{"ok": true, "datos": {"id": "FARO-142", "estado": "En curso", ...}}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Identificador mal formado (`faro-142`) o estado no permitido | `ERROR: acción no autorizada (Argumentos no válidos: ...)` | Corregir antes de solicitar confirmación |
| Historia no encontrada en la API (`FARO-999`) | `{"ok": false, "error": "ErrorAPI: 404: No existe FARO-999"}` | Informar al usuario sin inventar datos |
| Rechazo humano en `PoliticaHerramientas` | `ERROR: acción no autorizada (Rechazada por la persona responsable)` | No reintentar; confirmar al usuario que el estado no se ha modificado |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal (confirmado cambia estado en API) | `tests/test_e3_pmo_copilot.py::test_herramienta_actualizar_y_crear_historia` |
| Política de confirmación (rechazo humano bloquea PATCH) | `tests/test_e3_pmo_copilot.py::test_politica_rechaza_actualizar_estado_sin_confirmacion` |

---

## Herramienta: `crear_historia`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Crea una nueva historia de usuario en el backlog validando la definición de preparado (ATL-PMO-009). No es idempotente. Acción con efectos: requiere confirmación humana. |
| Sistema del cliente | `equipos/e3_pmo_copilot/herramientas.py::Backlog.crear_historia` |
| Efectos | **Añade una nueva historia `FARO-NNN` al backlog de trabajo** |
| Nivel de permiso | requiere confirmación humana (`PoliticaHerramientas`) |
| Idempotente | **No** (llamarla dos veces crea dos historias duplicadas con distintos identificadores `FARO-150` y `FARO-151`) |
| Timeout y reintentos | **0 reintentos automáticos** (`idempotente=False`) para evitar duplicar historias |
| Modo degradado | Si falla la persistencia, informa del error sin reintentar a ciegas ni inventar un ID `FARO-NNN` |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `titulo` | `str` | Sí | `pattern=r"(?i)^Como .+ quiero .+ para .+"` | Formato obligatorio de historia de usuario. |
| `criterios` | `list[str]` | Sí | `min_length=2` | Al menos dos criterios de aceptación comprobables. |
| `puntos` | `Literal[1, 2, 3, 5, 8, 13]` | Sí | serie Fibonacci permitida | Estimación en puntos. |
| `prioridad` | `Literal["Alta", "Media", "Baja"]` | No (`"Media"`) | valores cerrados | Prioridad de la historia. |
| `sprint` | `int \| None` | No (`None`) | `ge=1, le=200` | Sprint asignado o `null`. |

```python
class ArgsCrearHistoria(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titulo: str = Field(pattern=r"(?i)^Como .+ quiero .+ para .+")
    criterios: list[str] = Field(min_length=2)
    puntos: Literal[1, 2, 3, 5, 8, 13]
    prioridad: Literal["Alta", "Media", "Baja"] = "Media"
    sprint: int | None = Field(default=None, ge=1, le=200)
```

### Salida

```json
{"ok": true, "datos": {"id": "FARO-150", "tipo": "historia", "titulo": "Como tienda quiero recibir avisos por correo para preparar la descarga", "estado": "Por hacer", "prioridad": "Alta", "puntos": 5, "sprint": 23, "responsable": null, "criterios": ["Dado...", "Dado..."]}}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Título sin formato, menos de 2 criterios o puntos fuera de Fibonacci (p. ej. `4`) | `ERROR: acción no autorizada (Argumentos no válidos: ...)` | Corregir la historia o pedir los criterios al usuario |
| Rechazo humano en `PoliticaHerramientas` | `ERROR: acción no autorizada (Rechazada por la persona responsable)` | No reintentar; entregar la historia como borrador sin crearla |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal (crea `FARO-150` tras confirmación) | `tests/test_e3_pmo_copilot.py::test_herramienta_actualizar_y_crear_historia` |
| Argumentos rechazados (título inválido, 1 criterio, puntos=4) | `tests/test_e3_pmo_copilot.py::test_validacion_rechaza_crear_historia_invalida` |
| Política de confirmación (rechazo humano impide crear) | `tests/test_e3_pmo_copilot.py::test_politica_rechaza_crear_historia_sin_confirmacion` |
