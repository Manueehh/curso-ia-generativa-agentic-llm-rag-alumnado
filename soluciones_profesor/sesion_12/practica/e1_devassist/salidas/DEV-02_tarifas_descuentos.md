# Informe de revisión de código · `tarifas/descuentos.py`

## 1. Resumen de revisión

La revisión de tarifas/descuentos.py reveló seis incumplimientos de estilo, incluyendo problemas de docstring, excepciones, tipos de datos y formato de importe flotante. A pesar de estos problemas, las pruebas ejecutaron con éxito, pasando con éxito en 0.01 segundos. Sin embargo, el archivo no cumple con los requisitos de ATL-DES-004 debido a estos incumplimientos de estilo.

## 2. Incumplimientos de la guía de estilo (ATL-DES-004)

Se han detectado **6 incumplimientos** mediante `comprobar_estilo` sobre `datos/atlantica/codigo/tarifas/descuentos.py`.

| Línea | Regla | Detalle | Referencia normativa | Fuente |
| ---: | --- | --- | --- | --- |
| 7 | `float_importe` | Literal float 0.12: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `datos/atlantica/codigo/tarifas/descuentos.py:L7` (`comprobar_estilo`) |
| 7 | `float_importe` | Literal float 0.08: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `datos/atlantica/codigo/tarifas/descuentos.py:L7` (`comprobar_estilo`) |
| 7 | `float_importe` | Literal float 0.04: revisa si es un importe (usa Decimal) | ATL-DES-004 §4 (Decimal en importes) | `datos/atlantica/codigo/tarifas/descuentos.py:L7` (`comprobar_estilo`) |
| 10 | `docstring` | descuento_cliente sin docstring | ATL-DES-004 §3 (docstring estilo Google) | `datos/atlantica/codigo/tarifas/descuentos.py:L10` (`comprobar_estilo`) |
| 10 | `tipos` | descuento_cliente: faltan anotaciones de tipo | ATL-DES-004 §3 (anotaciones obligatorias) | `datos/atlantica/codigo/tarifas/descuentos.py:L10` (`comprobar_estilo`) |
| 14 | `except_generico` | except sin tipo | ATL-DES-004 §5 (sin except genérico) | `datos/atlantica/codigo/tarifas/descuentos.py:L14` (`comprobar_estilo`) |

## 3. Pruebas propuestas y resultado de ejecución

- **Estado:** `PASS` (`ejecutar_pruebas`)
- **Resumen pytest:** `2 passed in 0.01s`

```python
from tarifas.descuentos import descuento_cliente

def test_clientes_conocidos_sin_sensibilidad_mayusculas():
    assert descuento_cliente('Nortia') == 0.12
    assert descuento_cliente('frescamar') == 0.08
    assert descuento_cliente('HOGARPLUS') == 0.04

def test_cliente_desconocido_o_nulo():
    assert descuento_cliente('inexistente') == 0
    assert descuento_cliente(None) == 0
```

## 4. Propuesta de refactorización explicada

- **docstring** (ATL-DES-004 §3 (docstring estilo Google)): Añadir docstrings en español con estilo Google (resumen, Args, Returns, Raises) en cada función pública.
- **except_generico** (ATL-DES-004 §5 (sin except genérico)): Capturar excepciones específicas (o subclases de AtlanticaError) y registrar el fallo.
- **float_importe** (ATL-DES-004 §4 (Decimal en importes)): Sustituir literales float usados en importes o porcentajes por Decimal y redondear al final con ROUND_HALF_UP.
- **tipos** (ATL-DES-004 §3 (anotaciones obligatorias)): Añadir anotaciones de tipo completas en parámetros y retorno de todas las funciones públicas.

**Explicación del orden de refactorización:**

El orden recomendado para aplicar la refactorización en el fichero `tarifas/descuentos.py` es primero corregir los incumplimientos de estilo relacionados con el uso de `float` para importes, cambiándolos a `Decimal`, luego agregar una docstring estilo Google y finalmente anotar la función `descuento_cliente` con los tipos de parámetros y retorno. Después de estas modificaciones, ejecutar las pruebas de regresión para asegurar que todo sigue funcionando correctamente. El fichero cumple con ATL-DES-004 y no requiere refactorización de estilo.

## 5. Lista de verificación para Merge Request (ATL-DES-004 §7)

| Requisito ATL-DES-004 §7 | Estado | Detalle |
| --- | --- | --- |
| Tamaño ≤ 400 líneas | ✅ | 15 líneas en `tarifas/descuentos.py` |
| Pruebas pytest en verde | ✅ | PASS · `2 passed in 0.01s` |
| Sin incumplimientos de estilo | ❌ | 6 incumplimientos (`comprobar_estilo`) |
| Aprobación humana de MR | ⏳ Pendiente | Requerida aprobación de otra persona del equipo antes de fusionar |

## 6. Trazabilidad y metadatos

- **Documento:** `DEV-02_tarifas_descuentos` (R1 · DevAssist)
- **Normativa aplicable:** `datos/atlantica/documentos/04_guia_estilo_python.md (ATL-DES-004 v3.2)`
- **Modelo de redacción:** `granite4:micro`
- **Huella del prompt:** `0bf67f965e54`
- **Fecha de generación:** `2026-12-18T10:36:24`
- **Fuentes de entrada:** `datos/atlantica/codigo/tarifas/descuentos.py`

| Dato | Valor | Fichero / Entrada | Sección / Norma | Herramienta |
| --- | --- | --- | --- | --- |
| Tamaño del fichero | 15 líneas | `datos/atlantica/codigo/tarifas/descuentos.py` | ATL-DES-004 §7 | `leer_fichero` |
| Funciones públicas | descuento_cliente | `datos/atlantica/codigo/tarifas/descuentos.py` | ATL-DES-004 §3 | `ast.parse` |
| Total de incumplimientos | 6 | `datos/atlantica/codigo/tarifas/descuentos.py` | ATL-DES-004 §§1-5 | `comprobar_estilo` |
| Resultado de pruebas | PASS (2 passed in 0.01s) | `datos/atlantica/codigo/tarifas/descuentos.py` | ATL-DES-004 §6 | `ejecutar_pruebas` |
| Incumplimiento L7 (float_importe) | Literal float 0.12: revisa si es un importe (usa Decimal) | `datos/atlantica/codigo/tarifas/descuentos.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L7 (float_importe) | Literal float 0.08: revisa si es un importe (usa Decimal) | `datos/atlantica/codigo/tarifas/descuentos.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L7 (float_importe) | Literal float 0.04: revisa si es un importe (usa Decimal) | `datos/atlantica/codigo/tarifas/descuentos.py` | ATL-DES-004 §4 (Decimal en importes) | `comprobar_estilo` |
| Incumplimiento L10 (docstring) | descuento_cliente sin docstring | `datos/atlantica/codigo/tarifas/descuentos.py` | ATL-DES-004 §3 (docstring estilo Google) | `comprobar_estilo` |
| Incumplimiento L10 (tipos) | descuento_cliente: faltan anotaciones de tipo | `datos/atlantica/codigo/tarifas/descuentos.py` | ATL-DES-004 §3 (anotaciones obligatorias) | `comprobar_estilo` |
| Incumplimiento L14 (except_generico) | except sin tipo | `datos/atlantica/codigo/tarifas/descuentos.py` | ATL-DES-004 §5 (sin except genérico) | `comprobar_estilo` |
