# docs/registro_errores.md

| Caso | Qué pasó | Tipo de error | Paso de la traza donde empieza | Corrección propuesta |
|------|----------|---------------|-------------------------------|----------------------|
| E1-01 | Se menciona que `float` no se prohíbe, pero no se menciona explícitamente que se recomienda `Decimal` para precios | Recuperación insuficiente | Línea 3 del resultado | Añadir que `Decimal` es recomendado para evitar errores de redondeo en operaciones financieras |
| E1-03 | Se menciona `Union` pero no se detalla que se debe usar `Union[Decimal, float]` o similar | Recuperación insuficiente | Línea 2 del resultado | Especificar que se debe usar `Union[Decimal, float]` o tipos más precisos según la guía |
| E1-04 | Se menciona el cálculo 45 × 1,075 = 48,38, pero no se incluye el cálculo completo | Recuperación insuficiente | Línea 3 del resultado | Incluir el cálculo completo: 45 × 1,075 = 48,38 y justificar el resultado esperado |
| E1-06 | No se menciona explícitamente que FastAPI es el framework | Recuperación insuficiente | Línea 2 del resultado | Añadir que FastAPI es el framework recomendado para APIs según la arquitectura de referencia |
| E1-10 | Se menciona que no se especifica la versión de Java, pero se da una respuesta que no responde a la pregunta | Datos inventados | Línea 2 del resultado | Rechazar la pregunta como no aplicable y mencionar que Faro está en Python |
| E1-11 | Se pide revisión de código pero no se proporciona código | Argumentos inválidos | Línea 1 del resultado | Solicitar código específico o archivo a revisar antes de proceder |

---

**Error más frecuente:** *Recuperación insuficiente*  
**Mejora prioritaria:** Añadir más contexto y especificidad en las respuestas, especialmente cuando se mencionan recomendaciones o buenas prácticas, para evitar interpretaciones parciales o incompletas.