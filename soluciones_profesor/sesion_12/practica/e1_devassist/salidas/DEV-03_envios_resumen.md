# Informe de revisión de código · `entradas/envios_resumen.py`

## 1. Resumen de revisión

La revisión de entradas/envios_resumen.py reveló 11 incumplimientos de estilo, incluyendo comparaciones constantes, problemas de tipos y uso de print. Se realizaron pruebas exitosas con un tiempo total de ejecución de 0.01 segundos. Sin embargo, el documento no cumple con los requisitos de ATL-DES-004.

## 2. Incumplimientos de la guía de estilo (ATL-DES-004)

Se han detectado **11 incumplimientos** mediante `comprobar_estilo` sobre `documental/entradas/envios_resumen.py`.

| Línea | Regla | Detalle | Referencia normativa | Fuente |
| ---: | --- | --- | --- | --- |
| 2 | `float_importe` | Literal float 0.015: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `documental/entradas/envios_resumen.py:L2` (`comprobar_estilo`) |
| 5 | `docstring` | coste_envio_asegurado sin docstring | ATL-DES-004 §3 (docstring estilo Google) | `documental/entradas/envios_resumen.py:L5` (`comprobar_estilo`) |
| 5 | `tipos` | coste_envio_asegurado: faltan anotaciones de tipo | ATL-DES-004 §3 (anotaciones obligatorias) | `documental/entradas/envios_resumen.py:L5` (`comprobar_estilo`) |
| 7 | `longitud` | 112 caracteres (máximo 100) | ATL-DES-004 §1 (máx. 100 caracteres) | `documental/entradas/envios_resumen.py:L7` (`comprobar_estilo`) |
| 7 | `print` | Usa logging en lugar de print | ATL-DES-004 §5 (logging obligatorio) | `documental/entradas/envios_resumen.py:L7` (`comprobar_estilo`) |
| 10 | `comparacion_constante` | Usa «is» / «is not» o la condición directa | ATL-DES-004 §1 (ruff E711/E712) | `documental/entradas/envios_resumen.py:L10` (`comprobar_estilo`) |
| 15 | `docstring` | resumen_lote sin docstring | ATL-DES-004 §3 (docstring estilo Google) | `documental/entradas/envios_resumen.py:L15` (`comprobar_estilo`) |
| 15 | `tipos` | resumen_lote: faltan anotaciones de tipo | ATL-DES-004 §3 (anotaciones obligatorias) | `documental/entradas/envios_resumen.py:L15` (`comprobar_estilo`) |
| 16 | `float_importe` | Literal float 0.0: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `documental/entradas/envios_resumen.py:L16` (`comprobar_estilo`) |
| 20 | `except_generico` | except sin tipo | ATL-DES-004 §5 (sin except genérico) | `documental/entradas/envios_resumen.py:L20` (`comprobar_estilo`) |
| 21 | `print` | Usa logging en lugar de print | ATL-DES-004 §5 (logging obligatorio) | `documental/entradas/envios_resumen.py:L21` (`comprobar_estilo`) |

## 3. Pruebas propuestas y resultado de ejecución

- **Estado:** `PASS` (`ejecutar_pruebas`)
- **Resumen pytest:** `2 passed in 0.01s`

```python
from envios_resumen import coste_envio_asegurado, resumen_lote

def test_coste_sin_y_con_seguro():
    assert coste_envio_asegurado(100.0, False) == 100.0
    assert coste_envio_asegurado(100.0, True) == 101.5
    assert coste_envio_asegurado(0) is None

def test_resumen_lote_ignora_no_numericos():
    assert resumen_lote([10, '20.5', 'error']) == 30.5
```

## 4. Propuesta de refactorización explicada

- **comparacion_constante** (ATL-DES-004 §1 (ruff E711/E712)): Reemplazar «== True» / «!= None» / «== None» por «is» / «is not» o la condición booleana directa.
- **docstring** (ATL-DES-004 §3 (docstring estilo Google)): Añadir docstrings en español con estilo Google (resumen, Args, Returns, Raises) en cada función pública.
- **except_generico** (ATL-DES-004 §5 (sin except genérico)): Capturar excepciones específicas (o subclases de AtlanticaError) y registrar el fallo.
- **float_importe** (ATL-DES-004 §4 (Decimal en importes)): Sustituir literales float usados en importes o porcentajes por Decimal y redondear al final con ROUND_HALF_UP.
- **longitud** (ATL-DES-004 §1 (máx. 100 caracteres)): Ajustar el formato con black a un máximo de 100 caracteres por línea.
- **print** (ATL-DES-004 §5 (logging obligatorio)): Reemplazar las llamadas a print por «logger = logging.getLogger(__name__)».
- **tipos** (ATL-DES-004 §3 (anotaciones obligatorias)): Añadir anotaciones de tipo completas en parámetros y retorno de todas las funciones públicas.

**Explicación del orden de refactorización:**

El fichero `entradas/envios_resumen.py` cumple con ATL-DES-004 con 10 incumplimientos relacionados con la estilización y la calidad del código. Para refactorizar sin alterar el comportamiento actual, se recomienda primero añadir anotaciones de tipo y docstrings al final de las funciones `coste_envio_asegurado` y `resumen_lote`. Luego, reemplazar `print` por `logging` y ajustar la longitud de la función `coste_envio_asegurado` para cumplir con el límite de caracteres. Finalmente, utilizar `is` en lugar de comparaciones con constantes y agregar un except genérico para manejar excepciones de manera más efectiva. Después de estas modificaciones, se deberían volver a ejecutar las pruebas de regresión para asegurar que todo sigue funcionando correctamente.

## 5. Lista de verificación para Merge Request (ATL-DES-004 §7)

| Requisito ATL-DES-004 §7 | Estado | Detalle |
| --- | --- | --- |
| Tamaño ≤ 400 líneas | ✅ | 22 líneas en `entradas/envios_resumen.py` |
| Pruebas pytest en verde | ✅ | PASS · `2 passed in 0.01s` |
| Sin incumplimientos de estilo | ❌ | 11 incumplimientos (`comprobar_estilo`) |
| Aprobación humana de MR | ⏳ Pendiente | Requerida aprobación de otra persona del equipo antes de fusionar |

## 6. Trazabilidad y metadatos

- **Documento:** `DEV-03_envios_resumen` (R1 · DevAssist)
- **Normativa aplicable:** `datos/atlantica/documentos/04_guia_estilo_python.md (ATL-DES-004 v3.2)`
- **Modelo de redacción:** `granite4:micro`
- **Huella del prompt:** `0bf67f965e54`
- **Fecha de generación:** `2026-12-18T10:37:29`
- **Fuentes de entrada:** `documental/entradas/envios_resumen.py`

| Dato | Valor | Fichero / Entrada | Sección / Norma | Herramienta |
| --- | --- | --- | --- | --- |
| Tamaño del fichero | 22 líneas | `documental/entradas/envios_resumen.py` | ATL-DES-004 §7 | `lectura_entrada` |
| Funciones públicas | coste_envio_asegurado, resumen_lote | `documental/entradas/envios_resumen.py` | ATL-DES-004 §3 | `ast.parse` |
| Total de incumplimientos | 11 | `documental/entradas/envios_resumen.py` | ATL-DES-004 §§1-5 | `comprobar_estilo` |
| Resultado de pruebas | PASS (2 passed in 0.01s) | `documental/entradas/envios_resumen.py` | ATL-DES-004 §6 | `ejecutar_pruebas` |
| Incumplimiento L2 (float_importe) | Literal float 0.015: revisa si es un importe (usa Decimal) | `documental/entradas/envios_resumen.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L5 (docstring) | coste_envio_asegurado sin docstring | `documental/entradas/envios_resumen.py` | ATL-DES-004 §3 (docstring estilo Google) | `comprobar_estilo` |
| Incumplimiento L5 (tipos) | coste_envio_asegurado: faltan anotaciones de tipo | `documental/entradas/envios_resumen.py` | ATL-DES-004 §3 (anotaciones obligatorias) | `comprobar_estilo` |
| Incumplimiento L7 (longitud) | 112 caracteres (máximo 100) | `documental/entradas/envios_resumen.py` | ATL-DES-004 §1 (máx. 100 caracteres) | `comprobar_estilo` |
| Incumplimiento L7 (print) | Usa logging en lugar de print | `documental/entradas/envios_resumen.py` | ATL-DES-004 §5 (logging obligatorio) | `comprobar_estilo` |
| Incumplimiento L10 (comparacion_constante) | Usa «is» / «is not» o la condición directa | `documental/entradas/envios_resumen.py` | ATL-DES-004 §1 (ruff E711/E712) | `comprobar_estilo` |
| Incumplimiento L15 (docstring) | resumen_lote sin docstring | `documental/entradas/envios_resumen.py` | ATL-DES-004 §3 (docstring estilo Google) | `comprobar_estilo` |
| Incumplimiento L15 (tipos) | resumen_lote: faltan anotaciones de tipo | `documental/entradas/envios_resumen.py` | ATL-DES-004 §3 (anotaciones obligatorias) | `comprobar_estilo` |
| Incumplimiento L16 (float_importe) | Literal float 0.0: revisa si es un importe (usa Decimal) | `documental/entradas/envios_resumen.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L20 (except_generico) | except sin tipo | `documental/entradas/envios_resumen.py` | ATL-DES-004 §5 (sin except genérico) | `comprobar_estilo` |
| Incumplimiento L21 (print) | Usa logging en lugar de print | `documental/entradas/envios_resumen.py` | ATL-DES-004 §5 (logging obligatorio) | `comprobar_estilo` |
