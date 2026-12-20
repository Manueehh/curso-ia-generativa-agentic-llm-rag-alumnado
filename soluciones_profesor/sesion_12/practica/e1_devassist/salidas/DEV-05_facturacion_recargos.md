# Informe de revisión de código · `entradas/facturacion_recargos.py`

## 1. Resumen de revisión

La revisión de facturación y recargos en el archivo indicó cinco incumplimientos de estilo, incluyendo comparaciones constantes, documentación, importancia de importe y longitud. Se realizaron pruebas exitosas con dos casos pasando en 0.01 segundos. Sin embargo, el estado de conformidad con ATL-DES-004 fue no conforme.

## 2. Incumplimientos de la guía de estilo (ATL-DES-004)

Se han detectado **5 incumplimientos** mediante `comprobar_estilo` sobre `documental/entradas/facturacion_recargos.py`.

| Línea | Regla | Detalle | Referencia normativa | Fuente |
| ---: | --- | --- | --- | --- |
| 5 | `float_importe` | Literal float 0.15: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `documental/entradas/facturacion_recargos.py:L5` (`comprobar_estilo`) |
| 8 | `docstring` | aplicar_recargo_entrega sin docstring | ATL-DES-004 §3 (docstring estilo Google) | `documental/entradas/facturacion_recargos.py:L8` (`comprobar_estilo`) |
| 8 | `longitud` | 110 caracteres (máximo 100) | ATL-DES-004 §1 (máx. 100 caracteres) | `documental/entradas/facturacion_recargos.py:L8` (`comprobar_estilo`) |
| 10 | `longitud` | 122 caracteres (máximo 100) | ATL-DES-004 §1 (máx. 100 caracteres) | `documental/entradas/facturacion_recargos.py:L10` (`comprobar_estilo`) |
| 14 | `comparacion_constante` | Usa «is» / «is not» o la condición directa | ATL-DES-004 §1 (ruff E711/E712) | `documental/entradas/facturacion_recargos.py:L14` (`comprobar_estilo`) |

## 3. Pruebas propuestas y resultado de ejecución

- **Estado:** `PASS` (`ejecutar_pruebas`)
- **Resumen pytest:** `2 passed in 0.01s`

```python
from decimal import Decimal
import pytest
from facturacion_recargos import aplicar_recargo_entrega

def test_recargo_nocturno_e_islas():
    assert aplicar_recargo_entrega(Decimal('100.00'), nocturno=True) == Decimal('115.00')
    assert aplicar_recargo_entrega(Decimal('100.00'), False, 'zona_islas') == Decimal('112.50')

def test_base_negativa():
    with pytest.raises(ValueError):
        aplicar_recargo_entrega(Decimal('-5.00'))
```

## 4. Propuesta de refactorización explicada

- **comparacion_constante** (ATL-DES-004 §1 (ruff E711/E712)): Reemplazar «== True» / «!= None» / «== None» por «is» / «is not» o la condición booleana directa.
- **docstring** (ATL-DES-004 §3 (docstring estilo Google)): Añadir docstrings en español con estilo Google (resumen, Args, Returns, Raises) en cada función pública.
- **float_importe** (ATL-DES-004 §4 (Decimal en importes)): Sustituir literales float usados en importes o porcentajes por Decimal y redondear al final con ROUND_HALF_UP.
- **longitud** (ATL-DES-004 §1 (máx. 100 caracteres)): Ajustar el formato con black a un máximo de 100 caracteres por línea.

**Explicación del orden de refactorización:**

El orden recomendado para aplicar la refactorización en el fichero `entradas/facturacion_recargos.py` es primero cambiar el literal float `0.15` a `Decimal('0.15')` para garantizar que se manejen importes con precisión, luego agregar una docstring al método `aplicar_recargo_entrega` siguiendo el estilo Google, y finalmente ajustar la longitud de la docstring y las líneas de código excedentes para cumplir con el límite de 100 caracteres. Las pruebas de regresión deben pasar antes de considerar el fichero conforme con ATL-DES-004.

## 5. Lista de verificación para Merge Request (ATL-DES-004 §7)

| Requisito ATL-DES-004 §7 | Estado | Detalle |
| --- | --- | --- |
| Tamaño ≤ 400 líneas | ✅ | 18 líneas en `entradas/facturacion_recargos.py` |
| Pruebas pytest en verde | ✅ | PASS · `2 passed in 0.01s` |
| Sin incumplimientos de estilo | ❌ | 5 incumplimientos (`comprobar_estilo`) |
| Aprobación humana de MR | ⏳ Pendiente | Requerida aprobación de otra persona del equipo antes de fusionar |

## 6. Trazabilidad y metadatos

- **Documento:** `DEV-05_facturacion_recargos` (R1 · DevAssist)
- **Normativa aplicable:** `datos/atlantica/documentos/04_guia_estilo_python.md (ATL-DES-004 v3.2)`
- **Modelo de redacción:** `granite4:micro`
- **Huella del prompt:** `0bf67f965e54`
- **Fecha de generación:** `2026-12-18T10:39:41`
- **Fuentes de entrada:** `documental/entradas/facturacion_recargos.py`

| Dato | Valor | Fichero / Entrada | Sección / Norma | Herramienta |
| --- | --- | --- | --- | --- |
| Tamaño del fichero | 18 líneas | `documental/entradas/facturacion_recargos.py` | ATL-DES-004 §7 | `lectura_entrada` |
| Funciones públicas | aplicar_recargo_entrega | `documental/entradas/facturacion_recargos.py` | ATL-DES-004 §3 | `ast.parse` |
| Total de incumplimientos | 5 | `documental/entradas/facturacion_recargos.py` | ATL-DES-004 §§1-5 | `comprobar_estilo` |
| Resultado de pruebas | PASS (2 passed in 0.01s) | `documental/entradas/facturacion_recargos.py` | ATL-DES-004 §6 | `ejecutar_pruebas` |
| Incumplimiento L5 (float_importe) | Literal float 0.15: revisa si es un importe (usa Decimal) | `documental/entradas/facturacion_recargos.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L8 (docstring) | aplicar_recargo_entrega sin docstring | `documental/entradas/facturacion_recargos.py` | ATL-DES-004 §3 (docstring estilo Google) | `comprobar_estilo` |
| Incumplimiento L8 (longitud) | 110 caracteres (máximo 100) | `documental/entradas/facturacion_recargos.py` | ATL-DES-004 §1 (máx. 100 caracteres) | `comprobar_estilo` |
| Incumplimiento L10 (longitud) | 122 caracteres (máximo 100) | `documental/entradas/facturacion_recargos.py` | ATL-DES-004 §1 (máx. 100 caracteres) | `comprobar_estilo` |
| Incumplimiento L14 (comparacion_constante) | Usa «is» / «is not» o la condición directa | `documental/entradas/facturacion_recargos.py` | ATL-DES-004 §1 (ruff E711/E712) | `comprobar_estilo` |
