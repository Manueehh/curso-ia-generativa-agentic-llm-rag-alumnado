# Informe de revisión de código · `tarifas/calculo.py`

## 1. Resumen de revisión

La revisión de la función calc en calculo.py identificó 19 incumplimientos de estilo, incluyendo comparaciones constantes, uso de docstrings y formatos de float. A pesar de esto, las pruebas ejecutaron con éxito, pasando 4 casos. Sin embargo, el estado de conformidad con ATL-DES-004 es no conforme debido a estos hallazgos.

## 2. Incumplimientos de la guía de estilo (ATL-DES-004)

Se han detectado **19 incumplimientos** mediante `comprobar_estilo` sobre `datos/atlantica/codigo/tarifas/calculo.py`.

| Línea | Regla | Detalle | Referencia normativa | Fuente |
| ---: | --- | --- | --- | --- |
| 3 | `import_asterisco` | from tarifas.descuentos import * | ATL-DES-004 §1 (ruff F403) | `datos/atlantica/codigo/tarifas/calculo.py:L3` (`comprobar_estilo`) |
| 5 | `float_importe` | Literal float 0.62: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `datos/atlantica/codigo/tarifas/calculo.py:L5` (`comprobar_estilo`) |
| 5 | `float_importe` | Literal float 0.95: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `datos/atlantica/codigo/tarifas/calculo.py:L5` (`comprobar_estilo`) |
| 5 | `float_importe` | Literal float 1.38: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `datos/atlantica/codigo/tarifas/calculo.py:L5` (`comprobar_estilo`) |
| 5 | `float_importe` | Literal float 1.62: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `datos/atlantica/codigo/tarifas/calculo.py:L5` (`comprobar_estilo`) |
| 6 | `float_importe` | Literal float 7.5: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `datos/atlantica/codigo/tarifas/calculo.py:L6` (`comprobar_estilo`) |
| 9 | `docstring` | calc sin docstring | ATL-DES-004 §3 (docstring estilo Google) | `datos/atlantica/codigo/tarifas/calculo.py:L9` (`comprobar_estilo`) |
| 9 | `tipos` | calc: faltan anotaciones de tipo | ATL-DES-004 §3 (anotaciones obligatorias) | `datos/atlantica/codigo/tarifas/calculo.py:L9` (`comprobar_estilo`) |
| 12 | `print` | Usa logging en lugar de print | ATL-DES-004 §5 (logging obligatorio) | `datos/atlantica/codigo/tarifas/calculo.py:L12` (`comprobar_estilo`) |
| 15 | `print` | Usa logging en lugar de print | ATL-DES-004 §5 (logging obligatorio) | `datos/atlantica/codigo/tarifas/calculo.py:L15` (`comprobar_estilo`) |
| 20 | `float_importe` | Literal float 0.02: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `datos/atlantica/codigo/tarifas/calculo.py:L20` (`comprobar_estilo`) |
| 25 | `comparacion_constante` | Usa «is» / «is not» o la condición directa | ATL-DES-004 §1 (ruff E711/E712) | `datos/atlantica/codigo/tarifas/calculo.py:L25` (`comprobar_estilo`) |
| 26 | `float_importe` | Literal float 1.25: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `datos/atlantica/codigo/tarifas/calculo.py:L26` (`comprobar_estilo`) |
| 27 | `comparacion_constante` | Usa «is» / «is not» o la condición directa | ATL-DES-004 §1 (ruff E711/E712) | `datos/atlantica/codigo/tarifas/calculo.py:L27` (`comprobar_estilo`) |
| 33 | `docstring` | calc_iva sin docstring | ATL-DES-004 §3 (docstring estilo Google) | `datos/atlantica/codigo/tarifas/calculo.py:L33` (`comprobar_estilo`) |
| 33 | `tipos` | calc_iva: faltan anotaciones de tipo | ATL-DES-004 §3 (anotaciones obligatorias) | `datos/atlantica/codigo/tarifas/calculo.py:L33` (`comprobar_estilo`) |
| 34 | `float_importe` | Literal float 1.21: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `datos/atlantica/codigo/tarifas/calculo.py:L34` (`comprobar_estilo`) |
| 37 | `docstring` | tabla sin docstring | ATL-DES-004 §3 (docstring estilo Google) | `datos/atlantica/codigo/tarifas/calculo.py:L37` (`comprobar_estilo`) |
| 37 | `tipos` | tabla: faltan anotaciones de tipo | ATL-DES-004 §3 (anotaciones obligatorias) | `datos/atlantica/codigo/tarifas/calculo.py:L37` (`comprobar_estilo`) |

## 3. Pruebas propuestas y resultado de ejecución

- **Estado:** `PASS` (`ejecutar_pruebas`)
- **Resumen pytest:** `4 passed in 0.01s`

```python
from tarifas.calculo import calc, calc_iva, tabla

def test_minimo_con_recargo_combustible():
    assert calc('furgoneta', 10, 100) == 48.38

def test_envio_con_cliente_nortia():
    assert calc('furgoneta', 100, 500, cliente='nortia') == 58.65

def test_tipo_invalido_y_km_cero():
    assert calc('avion', 50, 100) is None
    assert calc('furgoneta', 0, 100) is None

def test_calc_iva_y_tabla():
    assert calc_iva(100) == 121.0
    assert tabla('furgoneta', [10]) == [(10, 48.38)]
```

## 4. Propuesta de refactorización explicada

- **comparacion_constante** (ATL-DES-004 §1 (ruff E711/E712)): Reemplazar «== True» / «!= None» / «== None» por «is» / «is not» o la condición booleana directa.
- **docstring** (ATL-DES-004 §3 (docstring estilo Google)): Añadir docstrings en español con estilo Google (resumen, Args, Returns, Raises) en cada función pública.
- **float_importe** (ATL-DES-004 §4 (Decimal en importes)): Sustituir literales float usados en importes o porcentajes por Decimal y redondear al final con ROUND_HALF_UP.
- **import_asterisco** (ATL-DES-004 §1 (ruff F403)): Sustituir «import *» por importaciones explícitas de los símbolos usados.
- **print** (ATL-DES-004 §5 (logging obligatorio)): Reemplazar las llamadas a print por «logger = logging.getLogger(__name__)».
- **tipos** (ATL-DES-004 §3 (anotaciones obligatorias)): Añadir anotaciones de tipo completas en parámetros y retorno de todas las funciones públicas.

**Explicación del orden de refactorización:**

Para refactorear el fichero `tarifas/calculo.py` y cumplir con ATL-DES-004, se recomienda primero corregir el import de anotaciones de tipo y las anotaciones de tipo faltantes en las funciones `calc`, `calc_iva` y `tabla`. A continuación, revisar los valores de importe y sustituir los flotantes por `Decimal`. Luego, reemplazar `print` con `logging` y corregir las comparaciones constantes. Finalmente, agregar docstrings estilo Google a las funciones y ejecutar las pruebas de regresión para asegurar que el comportamiento siga siendo intacto. El fichero cumple con ATL-DES-004 después de estas modificaciones.

## 5. Lista de verificación para Merge Request (ATL-DES-004 §7)

| Requisito ATL-DES-004 §7 | Estado | Detalle |
| --- | --- | --- |
| Tamaño ≤ 400 líneas | ✅ | 41 líneas en `tarifas/calculo.py` |
| Pruebas pytest en verde | ✅ | PASS · `4 passed in 0.01s` |
| Sin incumplimientos de estilo | ❌ | 19 incumplimientos (`comprobar_estilo`) |
| Aprobación humana de MR | ⏳ Pendiente | Requerida aprobación de otra persona del equipo antes de fusionar |

## 6. Trazabilidad y metadatos

- **Documento:** `DEV-01_tarifas_calculo` (R1 · DevAssist)
- **Normativa aplicable:** `datos/atlantica/documentos/04_guia_estilo_python.md (ATL-DES-004 v3.2)`
- **Modelo de redacción:** `granite4:micro`
- **Huella del prompt:** `0bf67f965e54`
- **Fecha de generación:** `2026-12-18T10:35:26`
- **Fuentes de entrada:** `datos/atlantica/codigo/tarifas/calculo.py`

| Dato | Valor | Fichero / Entrada | Sección / Norma | Herramienta |
| --- | --- | --- | --- | --- |
| Tamaño del fichero | 41 líneas | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §7 | `leer_fichero` |
| Funciones públicas | calc, calc_iva, tabla | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §3 | `ast.parse` |
| Total de incumplimientos | 19 | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §§1-5 | `comprobar_estilo` |
| Resultado de pruebas | PASS (4 passed in 0.01s) | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §6 | `ejecutar_pruebas` |
| Incumplimiento L3 (import_asterisco) | from tarifas.descuentos import * | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §1 (ruff F403) | `comprobar_estilo` |
| Incumplimiento L5 (float_importe) | Literal float 0.62: revisa si es un importe (usa Decimal) | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L5 (float_importe) | Literal float 0.95: revisa si es un importe (usa Decimal) | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L5 (float_importe) | Literal float 1.38: revisa si es un importe (usa Decimal) | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L5 (float_importe) | Literal float 1.62: revisa si es un importe (usa Decimal) | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L6 (float_importe) | Literal float 7.5: revisa si es un importe (usa Decimal) | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L9 (docstring) | calc sin docstring | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §3 (docstring estilo Google) | `comprobar_estilo` |
| Incumplimiento L9 (tipos) | calc: faltan anotaciones de tipo | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §3 (anotaciones obligatorias) | `comprobar_estilo` |
| Incumplimiento L12 (print) | Usa logging en lugar de print | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §5 (logging obligatorio) | `comprobar_estilo` |
| Incumplimiento L15 (print) | Usa logging en lugar de print | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §5 (logging obligatorio) | `comprobar_estilo` |
| Incumplimiento L20 (float_importe) | Literal float 0.02: revisa si es un importe (usa Decimal) | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L25 (comparacion_constante) | Usa «is» / «is not» o la condición directa | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §1 (ruff E711/E712) | `comprobar_estilo` |
| Incumplimiento L26 (float_importe) | Literal float 1.25: revisa si es un importe (usa Decimal) | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L27 (comparacion_constante) | Usa «is» / «is not» o la condición directa | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §1 (ruff E711/E712) | `comprobar_estilo` |
| Incumplimiento L33 (docstring) | calc_iva sin docstring | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §3 (docstring estilo Google) | `comprobar_estilo` |
| Incumplimiento L33 (tipos) | calc_iva: faltan anotaciones de tipo | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §3 (anotaciones obligatorias) | `comprobar_estilo` |
| Incumplimiento L34 (float_importe) | Literal float 1.21: revisa si es un importe (usa Decimal) | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L37 (docstring) | tabla sin docstring | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §3 (docstring estilo Google) | `comprobar_estilo` |
| Incumplimiento L37 (tipos) | tabla: faltan anotaciones de tipo | `datos/atlantica/codigo/tarifas/calculo.py` | ATL-DES-004 §3 (anotaciones obligatorias) | `comprobar_estilo` |
