# Informe de revisión de código · `entradas/validacion_clientes.py`

## 1. Resumen de revisión

La revisión técnica del archivo entradas/validacion_clientes.py ha sido exitosa con 0 incumplimientos de estilo y 2 pruebas pasando en 0.04 segundos. El documento está conforme con ATL-DES-004.

## 2. Incumplimientos de la guía de estilo (ATL-DES-004)

Sin incumplimientos detectados (**0 incumplimientos**) por `comprobar_estilo` sobre `documental/entradas/validacion_clientes.py`.

## 3. Pruebas propuestas y resultado de ejecución

- **Estado:** `PASS` (`ejecutar_pruebas`)
- **Resumen pytest:** `2 passed in 0.04s`

```python
from decimal import Decimal
import pytest
from validacion_clientes import calcular_importe_neto

def test_descuentos_validos():
    assert calcular_importe_neto(Decimal('100.00'), 'oro') == Decimal('88.00')
    assert calcular_importe_neto(Decimal('100.00'), 'desconocido') == Decimal('100.00')

def test_importe_negativo_lanza_error():
    with pytest.raises(ValueError):
        calcular_importe_neto(Decimal('-1.00'), 'oro')
```

## 4. Propuesta de refactorización explicada

- No se requieren cambios de estilo: el módulo ya cumple `ATL-DES-004`.

**Explicación del orden de refactorización:**

El fichero entradas/validacion_clientes.py no presenta ningún incumplimiento de estilo según ATL-DES-004, por lo que cumple con el estándar de calidad requerido. Se recomienda proceder con la refactorización del código sin alterar el comportamiento actual, asegurándose de que las pruebas de regresión pasen con éxito. La estrategia recomendada es realizar cambios incrementales, revisar las pruebas después de cada modificación para confirmar que el comportamiento sigue siendo consistente. Finalmente, una vez completadas todas las refactorizaciones, se debe ejecutar nuevamente el conjunto de pruebas de regresión para verificar que todo sigue funcionando correctamente.

## 5. Lista de verificación para Merge Request (ATL-DES-004 §7)

| Requisito ATL-DES-004 §7 | Estado | Detalle |
| --- | --- | --- |
| Tamaño ≤ 400 líneas | ✅ | 35 líneas en `entradas/validacion_clientes.py` |
| Pruebas pytest en verde | ✅ | PASS · `2 passed in 0.04s` |
| Sin incumplimientos de estilo | ✅ | 0 incumplimientos (`comprobar_estilo`) |
| Aprobación humana de MR | ⏳ Pendiente | Requerida aprobación de otra persona del equipo antes de fusionar |

## 6. Trazabilidad y metadatos

- **Documento:** `DEV-04_validacion_clientes` (R1 · DevAssist)
- **Normativa aplicable:** `datos/atlantica/documentos/04_guia_estilo_python.md (ATL-DES-004 v3.2)`
- **Modelo de redacción:** `granite4:micro`
- **Huella del prompt:** `0bf67f965e54`
- **Fecha de generación:** `2026-12-18T10:38:56`
- **Fuentes de entrada:** `documental/entradas/validacion_clientes.py`

| Dato | Valor | Fichero / Entrada | Sección / Norma | Herramienta |
| --- | --- | --- | --- | --- |
| Tamaño del fichero | 35 líneas | `documental/entradas/validacion_clientes.py` | ATL-DES-004 §7 | `lectura_entrada` |
| Funciones públicas | calcular_importe_neto | `documental/entradas/validacion_clientes.py` | ATL-DES-004 §3 | `ast.parse` |
| Total de incumplimientos | 0 | `documental/entradas/validacion_clientes.py` | ATL-DES-004 §§1-5 | `comprobar_estilo` |
| Resultado de pruebas | PASS (2 passed in 0.04s) | `documental/entradas/validacion_clientes.py` | ATL-DES-004 §6 | `ejecutar_pruebas` |
