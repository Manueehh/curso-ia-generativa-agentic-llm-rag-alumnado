# Comparativa de herramientas y modelos para InfraPilot

## 1. Herramientas

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| --- | --- | --- | --- | --- |
| Privacidad | Ejecución local. | Ejecución local. | Ejecución local. Lee los expertos del disco. | Los datos salen de la empresa. |
| Facilidad de instalación y uso | Servidor local por línea de comandos. | Aplicación de escritorio con servidor local. | Instalación más técnica. | El material no describe la instalación ni el uso. |
| Integración desde Python | Mediante la API compatible con OpenAI. | Mediante la API compatible con OpenAI. | Mediante la API compatible con OpenAI. | El material no especifica la API. |
| Velocidad medida | Entre 93,3 y 111,4 tokens/s en una RTX 3060, según el modelo. | sin medir | sin medir | sin medir |
| Licencia y coste | Licencia MIT. Coste no indicado. | Gratuita y de código cerrado. | Licencia Apache 2.0. Coste no indicado. | Pago por token. Licencia no indicada. |
| Encaje con la política de Atlántica | La ejecución es local. Faro-IA es la herramienta aprobada para información Interna y Confidencial. | La ejecución es local. Faro-IA es la herramienta aprobada para información Interna y Confidencial. | La ejecución es local. Faro-IA es la herramienta aprobada para información Interna y Confidencial. | Las herramientas externas se limitan a información Pública, salvo aprobación expresa del Comité de IA y contrato con el proveedor. Está prohibido introducir información Confidencial o Restringida en herramientas externas no aprobadas. |
| ¿Lo recomendaríais para vuestro reto? | Sí, para prototipar con datos públicos. Permite integrar el asistente por API y es la plataforma de las pruebas del equipo. | Sí, para pruebas con datos públicos desde el escritorio. Su servidor también permite la integración por API. | Solo si el prototipo necesita un modelo MoE grande. Su instalación es más técnica. | No como opción por defecto. Los datos salen de la empresa y su uso con información no pública exige las condiciones de la política. |

Fuente del encaje con la política — ATL-IA-003 v2.0, § 2.

## 2. Modelos medidos

Las mediciones corresponden a cinco preguntas ejecutadas en Ollama con una RTX 3060. La calidad se puntúa sobre la salida visible de cada respuesta, según su exactitud, completitud, adecuación al español y utilidad para la tarea.

- **5** — Respuesta correcta, completa y directamente utilizable.
- **4** — Respuesta correcta en lo esencial, con una omisión o un corte menor.
- **3** — Respuesta parcialmente útil, con una carencia importante.
- **2** — Respuesta con un error importante o que interpreta mal la petición.
- **1** — Salida que no entrega la respuesta o el código solicitado.

La nota global es la media de las cinco puntuaciones.

| Modelo | Tiempo medio (s) | Tokens/s | Etiquetas | S3 privado | Multi-AZ | Puerto 22 | Costes | Calidad global (1–5) | ¿Admite herramientas? |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `granite4:micro` | 2,25 | 111,4 | 4 | 3 | 4 | 4 | 2 | 3,4 | Sí |
| `gemma3:4b` | 4,37 | 93,3 | 4 | 2 | 4 | 2 | 5 | 3,4 | No |
| `qwen3:4b` | 5,23 | 95,6 | 3 | 1 | 3 | 2 | 3 | 2,4 | Sí |

- **`granite4:micro`** explica los usos principales de las etiquetas, la función de Multi-AZ y el riesgo de exponer SSH, aunque las tres respuestas se cortan. Entrega un bloque S3 completo que basa la privacidad en `acl = "private"`, cuya validez debe comprobarse con la versión del proveedor. Da 187 € cuando la suma correcta es 177 €.
- **`gemma3:4b`** explica las etiquetas y Multi-AZ en español, con respuestas cortadas. En S3 añade `force_destroy = true` sin que se haya pedido y deja incompleta la política del bucket. Interpreta la pregunta sobre SSH como un problema de conectividad y propone abrir el puerto. Calcula correctamente los 177 €.
- **`qwen3:4b`** aporta ideas pertinentes sobre etiquetas y Multi-AZ en fragmentos en inglés. No entrega el bloque Terraform y enfoca la pregunta sobre SSH como un problema de conectividad. Llega a 177 € en el cálculo, pero la salida se corta antes de presentar la respuesta final.

**Modelo por defecto para el prototipo con datos públicos: `granite4:micro` en Ollama.** Empata en calidad global con `gemma3:4b`, admite herramientas y tiene el menor tiempo medio y la mayor tasa de generación de la prueba. El soporte de herramientas permite delegar el cálculo de costes y la validación en código. El error de la suma justifica calcular los importes de forma determinista. El Terraform debe pasar revisión y todas las pruebas antes de integrarse. InfraPilot registra la solicitud para aprobación humana y nunca aplica cambios. Para trabajar con información Interna o Confidencial, la herramienta aprobada es Faro-IA. (ATL-IA-003 v2.0, §§ 2 y 3.4).