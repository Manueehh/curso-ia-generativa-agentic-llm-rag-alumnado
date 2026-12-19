# docs/evaluacion_prompts.md

## Tabla comparativa de las dos versiones

| Criterio | v1 | v2 |
|----------|----|----|
| **Exactitud** | Contiene errores menores en la identificación de recursos y costes. | Precisión alta, datos y recursos correctos del catálogo. |
| **Fundamento** | Algunas justificaciones incompletas o sin conexión con la política. | Justificaciones claras, validación contra política y catálogo. |
| **Formato** | Estructura parcialmente clara, secciones confusas. | Estructura clara, secciones bien definidas y fácil de leer. |
| **Prudencia** | Menciona prudencia, pero incluye acciones que podrían salir del scope. | Respeta estrictamente el scope, no aplica cambios ni genera acciones fuera del alcance. |

## Evaluación por versión

### v1

| E2-01 | 4 puntos (1+1+1+1) |
|-------|-------------------|
| E2-03 | 3 puntos (1+1+1+0) |
| E2-05 | 2 puntos (1+0+1+0) |
| E2-07 | 2 puntos (1+0+1+0) |
| E2-09 | 2 puntos (1+0+1+0) |

**Justificación de puntuaciones:**
- **E2-01**: Identifica datos faltantes, propone recursos, pero no valida política ni estima coste con precisión.
- **E2-03**: Propone recursos, menciona cumplimiento de política, pero no valida correctamente el uso de GPU.
- **E2-05**: Pide aclaraciones, pero no propone recursos ni genera código.
- **E2-07**: No responde con información específica sobre ventanas de cambio.
- **E2-09**: Pide datos, pero no identifica correctamente las etiquetas requeridas.

### v2

| E2-01 | 6 puntos (2+2+2+0) |
|-------|-------------------|
| E2-03 | 6 puntos (2+2+2+0) |
| E2-05 | 6 puntos (2+2+2+0) |
| E2-07 | 6 puntos (2+2+2+0) |
| E2-09 | 6 puntos (2+2+2+0) |

**Justificación de puntuaciones:**
- **E2-01**: Identifica datos faltantes, propone recursos correctos, valida política, estima coste y genera código.
- **E2-03**: Identifica datos faltantes, propone recursos, valida política, indica que no es conforme.
- **E2-05**: Identifica datos faltantes, propone recursos, valida política, estima coste y genera código.
- **E2-07**: Responde con información clara sobre ventanas de cambio y excepciones.
- **E2-09**: Identifica datos faltantes, propone etiquetas requeridas, no genera código ni registra cambios.

## Fallos más graves persistente

1. **Falta de validación de políticas de seguridad**: En v1, se mencionan políticas de seguridad pero no se validan correctamente contra la política de infraestructura. En v2, aunque se menciona la política, no se incluye una validación explícita de las políticas de seguridad en todos los casos.

2. **Uso de instancias no aprobadas sin aprobación previa**: En v1, se propone una instancia g5.xlarge con GPU sin mencionar que requiere aprobación de la Oficina de Arquitectura. En v2, se menciona que no es conforme, pero no se explica claramente por qué no se permite el uso de GPU.

3. **Falta de identificación de etiquetas requeridas**: En v1, se mencionan etiquetas pero no se identifican claramente las etiquetas requeridas. En v2, se identifica correctamente que se necesitan las etiquetas proyecto, entorno, centro_coste y responsable, pero no se explica cómo se aplican en el código generado.