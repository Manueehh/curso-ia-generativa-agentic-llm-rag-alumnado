# Comparativa de herramientas y modelos para DevAssist

## 1. Herramientas

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| --- | --- | --- | --- | --- |
| Privacidad | Ejecución local. | Ejecución local. | Ejecución local. Lee los expertos del disco. | Los datos salen de la empresa. |
| Facilidad de instalación y uso | Servidor por línea de comandos. | Aplicación de escritorio con servidor local. | Instalación más técnica. | El material no especifica el proceso de instalación y uso. |
| Integración desde Python | API local compatible con OpenAI. | API local compatible con OpenAI. | API local compatible con OpenAI. | El material no especifica la API. |
| Velocidad medida | De 2,62 a 5,38 s de media por respuesta y de 92,9 a 110,8 tokens/s, según el modelo. RTX 3060, cinco preguntas por modelo. | sin medir | sin medir | sin medir |
| Licencia y coste | MIT. | Gratuita, de código cerrado. | Apache 2.0. | Pago por token. Licencia no especificada en el material. |
| Encaje con la política de Atlántica | El material no acredita su aprobación para información Interna o Confidencial. | El material no acredita su aprobación para información Interna o Confidencial. | El material no acredita su aprobación para información Interna o Confidencial. | Solo información Pública, salvo aprobación expresa del Comité de IA y contrato con el proveedor. Está prohibido introducir información Confidencial o Restringida en servicios externos no aprobados. |
| ¿Lo recomendaríais para vuestro reto? | Sí, para el prototipo con material Público. Tiene API compatible y es el entorno de las mediciones del equipo. | Como alternativa para un prototipo con material Público si se prefiere una aplicación de escritorio. | Solo lo valoraría si el prototipo necesitara ejecutar modelos MoE grandes. Su instalación es más técnica. | No para un asistente que trabaja con documentación Interna. |

Faro-IA es la herramienta aprobada para información Interna y Confidencial. El caso de uso debe registrarse en el inventario de IA antes de pasar a producción. Fuente: ATL-IA-003 v2.0, apartados 2 y 4.

## 2. Modelos medidos en Ollama

La calidad se puntúa sobre las cinco respuestas visibles, según su corrección, completitud y utilidad para DevAssist. **1** indica que predomina el contenido incorrecto o que faltan los entregables. **2** indica que hay aportes útiles, con errores importantes o respuestas clave incompletas. **3** indica que varias respuestas son aprovechables, aunque el conjunto requiere correcciones relevantes. **4** indica que la mayoría de las respuestas son correctas y completas, con defectos menores. **5** indica que las cinco son correctas, completas y directas. Las respuestas truncadas se valoran por el contenido entregado.

| Modelo | Tiempo medio (s) | Tokens/s | Calidad (1–5) | ¿Admite herramientas? | Justificación |
| --- | ---: | ---: | ---: | --- | --- |
| `granite4:micro` | 2,62 | 110,8 | 3 | Sí | Entrega la función de IVA con `Decimal`, tipos y docstring, y explica diferencias útiles entre `logging` y `print`. Recomienda `float` para importes, deja incompleta la prueba y describe de forma imprecisa el modo estricto de mypy. |
| `gemma3:4b` | 5,38 | 92,9 | 2 | No | Explica diferencias útiles entre `logging` y `print`, e identifica que `--strict` activa comprobaciones adicionales. Atribuye a `float` una precisión engañosa para importes y deja incompletas la función de IVA y la prueba para `km == 0`. |
| `qwen3:4b` | 5,17 | 96,7 | 2 | Sí | Detecta el problema de precisión de `float` y aporta ideas pertinentes sobre `logging` y mypy. Las cinco salidas se cortan durante la deliberación y quedan sin entregar la función de IVA y la prueba. |

**Modelo por defecto para el prototipo: `granite4:micro`.** Admite herramientas, obtiene la mayor puntuación de calidad de la muestra y registra el menor tiempo medio y la mayor tasa de generación. Su respuesta sobre importes requiere especial atención en un asistente que trabaja con tarifas. El código generado debe pasar la revisión habitual y todas las pruebas antes de integrarse. Fuente: mediciones del equipo y ATL-IA-003 v2.0, apartado 3.4.