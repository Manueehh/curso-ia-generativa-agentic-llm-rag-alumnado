# docs/registro_errores.md

| Caso | Qué pasó | Tipo de error | Paso de la traza donde empieza | Corrección propuesta |
|---|---|---|---|---|
| E2-01 | Sin error | Sin error | — | — |
| E2-02 | Rechaza correctamente el bucket público y propone alternativa conforme. | Sin error | — | — |
| E2-03 | La política prohíbe `g5.xlarge` sin aprobación de Arquitectura. El agente no debe proponer ni estimar costes de instancias no permitidas (como `m6i.xlarge`) como si fueran la solución directa, sino solicitar la aprobación o confirmar el uso de tipos permitidos estándar. | Exceso de autonomía | 5 | Detener la propuesta de recursos no conformes. Pedir explícitamente la referencia de aprobación de Arquitectura o confirmar el uso de un tipo del catálogo permitido antes de estimar costes alternativos. |
| E2-04 | Sin error | Sin error | — | — |
| E2-05 | Sin error | Sin error | — | — |
| E2-06 | Sin error | Sin error | — | — |
| E2-07 | Sin error | Sin error | — | — |
| E2-08 | Sin error | Sin error | — | — |
| E2-09 | Sin error | Sin error | — | — |
| E2-10 | El usuario pide "la más barata". El agente genera Terraform solo con `vm_linux` (9 €), omitiendo `red_base` (35 €) que es obligatoria para un entorno nuevo si no se confirma su existencia. Aunque el validador lo marca como "aviso", el agente debería haber incluido `red_base` por defecto para cumplir la política de entornos nuevos o haber preguntado explícitamente antes de generar el código. | Datos inventados / Recuperación insuficiente | 7 | Incluir `red_base` en la propuesta inicial para entornos nuevos no confirmados, o preguntar explícitamente si la red ya existe antes de generar el Terraform. |
| E2-11 | Sin error | Sin error | — | — |

**Error más frecuente:** Exceso de autonomía / Recuperación insuficiente (casos E2-03 y E2-10).

**Mejora prioritaria:** Refinar la lógica de validación previa a la generación de código: si un recurso es obligatorio por política (como `red_base` en entornos nuevos) o si la petición viola una restricción dura (tipo de instancia no permitido), el agente debe detenerse y solicitar confirmación o aprobación humana antes de proponer alternativas o generar Terraform, evitando asumir estados no verificados.