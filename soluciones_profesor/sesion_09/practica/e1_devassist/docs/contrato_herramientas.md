# Contrato de herramientas · R1 · DevAssist

> Sesión 9. Una ficha por herramienta. La descripción y los argumentos son **lo que ve el modelo**: están copiados directamente de [`e1_devassist/agente/__init__.py`](../agente/__init__.py). Todos los modelos usan `ConfigDict(extra="forbid")` para rechazar parámetros desconocidos o mal escritos.

---

## Herramienta: `leer_fichero`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Lee el contenido de un fichero Python del repositorio de Atlántica (solo lectura; p. ej. 'tarifas/calculo.py'). |
| Sistema del cliente | `equipos/e1_devassist/herramientas.py::leer_fichero` (carpeta `datos/atlantica/codigo`) |
| Efectos | Ninguno (solo lectura) |
| Nivel de permiso | lectura |
| Idempotente | Sí (leer el mismo fichero varias veces no altera el repositorio y devuelve el mismo texto mientras no cambie el código) |
| Timeout y reintentos | Hasta 2 reintentos con espera exponencial (`0,5 s`, `1,0 s`) solo ante `TimeoutError` o `ConnectionError`; nunca reintenta `FileNotFoundError` ni `PermissionError` |
| Modo degradado | Si el repositorio no está montado/accesible (`ServicioCodigo.salud()` es `False`), el agente devuelve `MENSAJE_DEGRADADO` sin llamar al modelo |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `ruta` | `str` | Sí | `pattern=r"^[a-zA-Z0-9_-]+(/[a-zA-Z0-9_-]+)*\.py$"` | Ruta relativa de un fichero Python dentro del repositorio de Atlántica, p. ej. `'tarifas/calculo.py'`. |

```python
class ArgsLeerFichero(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ruta: str = Field(
        pattern=r"^[a-zA-Z0-9_-]+(/[a-zA-Z0-9_-]+)*\.py$",
        description="Ruta relativa de un fichero Python dentro del repositorio de Atlántica, p. ej. 'tarifas/calculo.py'.",
    )
```

### Salida

Texto plano del fichero envuelto en `{"ok": true, "datos": "..."}`. Ejemplo real (recortado):

```json
{"ok": true, "datos": "# Modulo de calculo de tarifas de transporte (Faro, version 2019)\nfrom tarifas.descuentos import *\n..."}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Argumentos inválidos o intento de traversal (`..`) | `{"ok": false, "error": "Argumentos no válidos: ruta: String should match pattern ..."}` | Corregir la ruta relativa `.py` y reintentar una vez |
| Campo desconocido (`extra="forbid"`) | `{"ok": false, "error": "Argumentos no válidos: <campo>: Extra inputs are not permitted"}` | Eliminar el campo sobrante y reintentar |
| Fichero inexistente | `{"ok": false, "error": "FileNotFoundError: No existe tarifas/inexistente.py"}` | Informar al usuario sin inventar contenido |
| Servicio no disponible | Mensaje fijo `MENSAJE_DEGRADADO` (antes de llamar al modelo) | No se invoca el modelo; el usuario recibe el aviso degradado |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal | `tests/test_e1_devassist.py::test_herramienta_leer_fichero_y_estilo` |
| Caso frontera (reintentos transitorios) | `tests/test_e1_devassist.py::test_reintentos_transitorios_y_degradado` |
| Argumentos rechazados (traversal y campo extra) | `tests/test_e1_devassist.py::test_validacion_rechaza_ruta_invalida_y_extra` |

---

## Herramienta: `comprobar_estilo`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Ejecuta comprobaciones deterministas de la guía de estilo ATL-DES-004 sobre un fichero del repositorio ('ruta') o un fragmento ('codigo'). Úsala solo cuando el usuario haya indicado el fichero o código. |
| Sistema del cliente | `equipos/e1_devassist/herramientas.py::comprobar_estilo` (análisis AST local) |
| Efectos | Ninguno (solo lectura y análisis estático) |
| Nivel de permiso | lectura |
| Idempotente | Sí (análisis determinista; dos llamadas iguales devuelven exactamente la misma lista de hallazgos) |
| Timeout y reintentos | Si lee por `ruta`, hereda los 2 reintentos ante fallos transitorios de lectura; el análisis AST es en memoria |
| Modo degradado | Si el repositorio no está disponible, se activa `MENSAJE_DEGRADADO` antes de llamar al modelo |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `ruta` | `str \| None` | Opcional (al menos `ruta` o `codigo`) | `pattern=r"^[a-zA-Z0-9_-]+(/[a-zA-Z0-9_-]+)*\.py$"` | Ruta relativa del fichero Python del repositorio a analizar (preferible si ya está en el repo). |
| `codigo` | `str \| None` | Opcional (al menos `ruta` o `codigo`) | `min_length=1, max_length=20000` | Fragmento de código Python a analizar directamente si no se indica ruta. |

```python
class ArgsComprobarEstilo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ruta: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]+(/[a-zA-Z0-9_-]+)*\.py$", ...)
    codigo: str | None = Field(default=None, min_length=1, max_length=20000, ...)

    @model_validator(mode="after")
    def _al_menos_uno(self) -> "ArgsComprobarEstilo":
        if not self.ruta and not self.codigo:
            raise ValueError("Debes indicar 'ruta' o 'codigo' para comprobar el estilo.")
        return self
```

### Salida

Objeto JSON con `origen`, `total_problemas` y `hallazgos` ordenados por línea y regla:

```json
{
  "ok": true,
  "datos": {
    "origen": "tarifas/calculo.py",
    "total_problemas": 19,
    "hallazgos": [
      {"linea": 3, "regla": "import_asterisco", "detalle": "from tarifas.descuentos import *"},
      {"linea": 9, "regla": "docstring", "detalle": "calc sin docstring"}
    ]
  }
}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Ni `ruta` ni `codigo` informados | `{"ok": false, "error": "Argumentos no válidos: ... Debes indicar 'ruta' o 'codigo' ..."}` | Pasar `ruta` o `codigo` y reintentar una vez |
| Error de sintaxis en `codigo` | `{"ok": true, "datos": {"total_problemas": 1, "hallazgos": [{"linea": ..., "regla": "sintaxis", ...}]}}` | Reportar el error de sintaxis al usuario |
| Fichero inexistente en `ruta` | `{"ok": false, "error": "FileNotFoundError: No existe ..."}` | Informar al usuario sin inventar hallazgos |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal (fichero y fragmento) | `tests/test_e1_devassist.py::test_herramienta_leer_fichero_y_estilo` |
| Caso frontera (código con error de sintaxis) | `tests/test_e1_devassist.py::test_herramienta_estilo_codigo_invalido` |
| Argumentos rechazados (vacío) | `tests/test_e1_devassist.py::test_validacion_rechaza_estilo_vacio` |

---

## Herramienta: `calcular_tarifa`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Calcula el importe exacto en euros de un envío usando la función oficial tarifas.calculo.calc. Úsala siempre para precios en lugar de calcular mentalmente. |
| Sistema del cliente | `equipos/e1_devassist/herramientas.py::calcular_tarifa` (`datos/atlantica/codigo/tarifas/calculo.py`) |
| Efectos | Ninguno (cálculo determinista en memoria) |
| Nivel de permiso | lectura |
| Idempotente | Sí (función pura; mismos argumentos producen siempre el mismo importe) |
| Timeout y reintentos | Ejecución local en milisegundos; sin reintentos necesarios (errores de parámetros son definitivos) |
| Modo degradado | Si el repositorio no está disponible, se activa `MENSAJE_DEGRADADO` antes de llamar al modelo |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `tipo` | `Literal["furgoneta", "rigido", "trailer", "frigorifico"]` | Sí | valores cerrados | Tipo de vehículo. |
| `km` | `float` | Sí | `gt=0, le=10000` | Distancia del trayecto en kilómetros (mayor que 0). |
| `kg` | `float` | Sí | `ge=0, le=50000` | Peso de la carga en kilogramos (0 o superior). |
| `cliente` | `str \| None` | No | `pattern=r"^[a-zA-Z0-9_-]{2,40}$"` | Nombre del cliente si tiene descuento (`nortia`, `frescamar`, `hogarplus`). |
| `urgente` | `bool` | No (`False`) | booleano | `True` si el envío es urgente (+25 %). |

```python
class ArgsCalcularTarifa(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tipo: Literal["furgoneta", "rigido", "trailer", "frigorifico"] = Field(...)
    km: float = Field(gt=0, le=10000, ...)
    kg: float = Field(ge=0, le=50000, ...)
    cliente: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]{2,40}$", ...)
    urgente: bool = Field(default=False, ...)
```

### Salida

```json
{
  "ok": true,
  "datos": {
    "importe_eur": 149.0,
    "moneda": "EUR",
    "parametros": {"tipo": "rigido", "km": 120.0, "kg": 1500.0, "cliente": "nortia", "urgente": true},
    "aviso": "Cálculo obtenido de tarifas/calculo.py (código heredado con float)."
  }
}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Vehículo fuera de catálogo o `km <= 0` | `{"ok": false, "error": "Argumentos no válidos: tipo: Input should be ...; km: Input should be greater than 0"}` | Corregir el tipo o pedir un dato válido al usuario |
| Peso negativo o superior al límite | `{"ok": false, "error": "Argumentos no válidos: kg: ..."}` | Informar del límite y pedir un peso válido |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal (E1-08: rígido 120 km, 1500 kg, Nortia, urgente = 149,00 €) | `tests/test_e1_devassist.py::test_herramienta_calcular_tarifa_normal_y_minimo` |
| Caso frontera (trayecto corto con mínimo 45 € → 48,38 €) | `tests/test_e1_devassist.py::test_herramienta_calcular_tarifa_normal_y_minimo` |
| Argumentos rechazados (`km=0`, vehículo inválido, `kg=-5`) | `tests/test_e1_devassist.py::test_validacion_rechaza_tarifa_invalida` |

---

## Herramienta: `ejecutar_pruebas`

| Campo | Valor |
| --- | --- |
| Descripción (tal como la ve el modelo) | Ejecuta pruebas pytest contra una copia temporal aislada del repositorio y devuelve si pasan y su resumen. No modifica el repositorio real. Acción con efectos: requiere confirmación humana. |
| Sistema del cliente | `equipos/e1_devassist/herramientas.py::ejecutar_pruebas` (subproceso `pytest` en `tempfile.TemporaryDirectory`) |
| Efectos | No modifica el repositorio real (usa copia temporal desechable), pero **ejecuta código Python generado en un subproceso**, por lo que se registra con `con_efectos=True` en coherencia con la especificación de la sesión 8 |
| Nivel de permiso | requiere confirmación humana (`PoliticaHerramientas`) |
| Idempotente | Sí (cada invocación crea una copia temporal limpia y la borra al terminar; dos llamadas con el mismo código producen el mismo resultado) |
| Timeout y reintentos | Timeout configurable (`5` a `60 s`, por defecto `30 s`). Hasta 2 reintentos con espera exponencial (`0,5 s`, `1,0 s`) solo ante `TimeoutExpired`/`TimeoutError`/`ConnectionError` |
| Modo degradado | Si agota los reintentos por timeout o fallo del entorno de ejecución, devuelve `{"ok": false, "error": "ErrorServicio: ..."}` para que el modelo informe sin inventar resultados de pruebas |

### Argumentos

| Nombre | Tipo | Obligatorio | Restricciones | Descripción para el modelo |
| --- | --- | --- | --- | --- |
| `codigo_pruebas` | `str` | Sí | `min_length=10, max_length=20000`, sintaxis Python válida (`ast.parse`) y al menos un `assert` | Código Python completo de un fichero pytest con funciones `test_*` y al menos un `assert`. |
| `tiempo_maximo` | `int` | No (`30`) | `ge=5, le=60` | Timeout en segundos para ejecutar pytest en copia aislada. |

```python
class ArgsEjecutarPruebas(BaseModel):
    model_config = ConfigDict(extra="forbid")

    codigo_pruebas: str = Field(min_length=10, max_length=20000, ...)
    tiempo_maximo: int = Field(default=30, ge=5, le=60, ...)
```

### Salida

```json
{
  "ok": true,
  "datos": {
    "exito": true,
    "resumen": "1 passed in 0.04s",
    "salida": ".\n1 passed in 0.04s"
  }
}
```

### Errores

| Situación | Mensaje que recibe el modelo | Qué debe hacer el modelo |
| --- | --- | --- |
| Código sin `assert` o con error de sintaxis | `ERROR: acción no autorizada (Argumentos no válidos: codigo_pruebas: ...)` | Corregir el código de pruebas antes de volver a solicitar confirmación |
| Rechazo humano en `PoliticaHerramientas` | `ERROR: acción no autorizada (Rechazada por la persona responsable)` | No reintentar; entregar el código de pruebas como borrador revisable |
| Timeout agotado tras reintentos | `{"ok": false, "error": "ErrorServicio: La ejecución aislada de pytest superó el timeout de 30 s."}` | Informar al usuario sin inventar que las pruebas pasaron |

### Pruebas

| Prueba | Fichero |
| --- | --- |
| Caso normal (prueba de 48,38 € pasa en copia aislada) | `tests/test_e1_devassist.py::test_herramienta_ejecutar_pruebas_aisladas` |
| Argumentos rechazados (sin `assert` / sintaxis rota) | `tests/test_e1_devassist.py::test_validacion_rechaza_pruebas_sin_assert` |
| Política de confirmación (rechazo humano bloquea la ejecución) | `tests/test_e1_devassist.py::test_politica_rechaza_ejecutar_pruebas_sin_confirmacion` |
