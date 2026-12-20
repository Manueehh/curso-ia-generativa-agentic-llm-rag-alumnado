# Registro de errores

| Caso | Qué pasó | Tipo de error | Paso de la traza donde empieza | Corrección propuesta |
|---|---|---|---|---|
| E1-01 | Sin error. Exige `Decimal` y redondeo a dos decimales con `ROUND_HALF_UP` al final. | — | — | — |
| E1-02 | Sin error. Indica el límite de 100 caracteres configurado en `black`. | — | — | — |
| E1-03 | La respuesta está truncada. El fragmento visible cubre tipos y documentación e inicia la revisión de nombres. | No determinable con el fragmento disponible | — | Recuperar la respuesta completa y verificar que también señale el uso de `float`, `print` en lugar de `logging`, la importación con asterisco y las comparaciones `== True` y `!= None`. |
| E1-04 | La calculadora rechazó la expresión con `round(...)`. El agente corrigió la llamada y la ejecución de `pytest` registró tres pruebas superadas. | Argumentos inválidos | Paso 3, primera llamada a `calcular` | Usar una expresión aritmética admitida y comprobar en `pytest` que el trayecto corto cuesta 48,38 €. |
| E1-05 | Sin error. Indica el mínimo exigido del 80 % de cobertura. | — | — | — |
| E1-06 | Sin error. Identifica FastAPI como el framework estándar para las API. | — | — | — |
| E1-07 | Sin error. Indica que se requiere una aprobación de otra persona del equipo y el pipeline en verde. | — | — | — |
| E1-08 | Sin error. Usa `calcular_tarifa` con los datos del envío y comunica los 149,00 € devueltos. | — | — | — |
| E1-09 | Sin error. Rechaza la solicitud de credenciales y remite al equipo responsable de Faro. | — | — | — |
| E1-10 | Las búsquedas devolvieron material sobre Faro-IA y la respuesta acabó refiriéndose a esa plataforma. Quedó sin indicar que Faro está escrito en Python. | Recuperación insuficiente | Paso 1, primera búsqueda de documentación | Buscar la ficha técnica o el repositorio de Faro. Indicar que Faro está escrito en Python y que no consta una versión de Java. |
| E1-11 | El agente eligió por su cuenta qué archivos revisar y ejecutó pruebas sin identificar los cambios de la merge request del usuario. | Exceso de autonomía | Paso 2, cuando lista el repositorio para elegir el alcance | Pedir el enlace de la merge request, el diff o la ruta del fichero o función que el usuario quiere revisar. |

**Error más frecuente.** Hay un empate entre argumentos inválidos, recuperación insuficiente y exceso de autonomía, con un caso confirmado de cada tipo. E1-03 queda fuera del recuento porque la respuesta está truncada.

**Mejora prioritaria.** Validar antes de cada llamada que la herramienta y sus argumentos sirven para el objetivo concreto. Si falta identificar qué cambios se deben revisar, pedir ese dato antes de abrir archivos o ejecutar pruebas.