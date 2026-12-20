# Comparativa de herramientas y modelos para R3 · PMO Copilot

## Parte 1. Herramientas

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| --- | --- | --- | --- | --- |
| Privacidad | Procesamiento local. | Procesamiento local. | Procesamiento local. Lee los expertos del disco. | Los datos salen de la empresa. |
| Facilidad de instalación y uso | Servidor local que se usa desde la línea de comandos. | Aplicación de escritorio con servidor local. | Instalación más técnica. | Depende del proveedor. El material solo indica que se ofrece como servicio. |
| Integración desde Python | API local compatible con OpenAI. | API local compatible con OpenAI. | API local compatible con OpenAI. | Depende de la API del proveedor. El material no especifica ninguna. |
| Velocidad medida | En RTX 3060, entre 1,97 y 5,10 s de tiempo medio y entre 93,2 y 110,0 tokens/s, según el modelo. | sin medir | sin medir | sin medir |
| Licencia y coste | Licencia MIT. | Gratuita, de código cerrado. | Licencia Apache 2.0. | Pago por token. Licencia sin especificar. |
| Encaje con la política de Atlántica | La ejecución local mantiene los datos en el equipo. ATL-IA-003 identifica Faro-IA como herramienta aprobada para información Interna y Confidencial. | La ejecución local mantiene los datos en el equipo. ATL-IA-003 identifica Faro-IA como herramienta aprobada para información Interna y Confidencial. | La ejecución local mantiene los datos en el equipo. ATL-IA-003 identifica Faro-IA como herramienta aprobada para información Interna y Confidencial. | Uso limitado a información Pública, salvo aprobación expresa del Comité de IA y contrato con el proveedor. Se prohíbe introducir información Confidencial o Restringida en herramientas externas no aprobadas. |
| ¿Lo recomendaríais para vuestro reto? | Sí, para prototipar con material Público. Su API facilita la integración desde Python y permite repetir las pruebas del equipo. | Sí, para pruebas manuales con material Público cuando interese una aplicación de escritorio. | Solo si el prototipo necesita ejecutar modelos MoE grandes. La instalación es más técnica y su velocidad está sin medir. | Solo para pruebas con material Público bajo la regla general. Para actas y backlog con información Interna o Confidencial, la política identifica Faro-IA como herramienta aprobada. |

Fuentes: información de las herramientas, mediciones del equipo y política ATL-IA-003 v2.0, § 2.

## Parte 2. Modelos medidos

La calidad se puntúa sobre la salida visible de cada pregunta. La nota del modelo es la media de las cinco puntuaciones, con el mismo peso para cada una.

- **5** — Respuesta correcta, completa, fiel al enunciado y en el idioma y formato solicitados.
- **4** — Respuesta utilizable con un defecto menor.
- **3** — Respuesta parcialmente utilizable que requiere completar o corregir una parte importante.
- **2** — Respuesta relacionada con la tarea, con un error central o una omisión que impide usarla.
- **1** — Sin respuesta utilizable a la pregunta.

| Modelo | Tiempo medio (s) | Tokens/s | Calidad (1–5) | ¿Admite herramientas? |
| --- | ---: | ---: | ---: | --- |
| `granite4:micro` | 1,97 | 110,0 | 2,8 | Sí |
| `gemma3:4b` | 3,42 | 93,2 | 2,6 | No |
| `qwen3:4b` | 5,10 | 98,0 | 1,0 | Sí |

| Pregunta | `granite4:micro` | `gemma3:4b` | `qwen3:4b` |
| --- | --- | --- | --- |
| Historia de aviso de entrega | **3.** Mantiene el aviso 30 minutos antes de la entrega. Añade un nombre sin base y deja el escenario incompleto. | **2.** Cambia el momento de referencia a la confirmación del cliente y deja los criterios incompletos. | **1.** Explora posibles roles en inglés y se corta antes de entregar la historia. |
| Exposición al riesgo | **5.** Calcula correctamente 4 × 4 = 16. | **5.** Calcula correctamente 4 × 4 = 16. | **1.** Menciona la fórmula y se corta sin dar el resultado. |
| Definición de preparado y de hecho | **1.** Confunde la distinción con la de sucesos futuros y pasados. | **1.** Interpreta «hecho» como un dato verificable en vez de explicar el concepto de gestión de proyectos. | **1.** Se queda explorando interpretaciones en inglés. |
| Resumen del sprint | **2.** Conserva los 30 de 34 puntos, pero convierte el traslado de FARO-142 al sprint 23 en una calificación. | **2.** Sustituye los 30 de 34 puntos por un 91 % incorrecto y llama «fase» al sprint 23. | **1.** Reconoce parte del contenido, pero se corta sin entregar el resumen. |
| Dos criterios Gherkin de inicio de sesión | **3.** Entrega un escenario completo y parte del segundo, en inglés. | **3.** Entrega en español un escenario con resultado verificable y se corta antes del segundo. | **1.** Describe posibles escenarios en inglés y se corta antes de escribirlos. |

Fuente: cinco preguntas del equipo ejecutadas en Ollama con una RTX 3060.

**Modelo por defecto para el prototipo:** `granite4:micro`. Obtuvo la mayor nota media de la muestra (2,8/5), registró el menor tiempo medio (1,97 s) y admite herramientas. Su error con FARO-142 y su confusión sobre la metodología justifican cotejar los borradores con las actas y las fuentes antes de incorporarlos al informe semanal. Los cambios del backlog requieren confirmación humana. Para trabajar con actas Internas o Confidenciales, la plataforma aprobada es Faro-IA. La disponibilidad y el rendimiento de este modelo en Faro-IA están sin medir en el material facilitado. Fuentes: mediciones del equipo, encargo de R3 y política ATL-IA-003 v2.0, § 2.