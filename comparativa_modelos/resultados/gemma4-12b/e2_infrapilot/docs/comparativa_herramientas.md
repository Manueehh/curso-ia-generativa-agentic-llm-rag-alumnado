# docs/comparativa_herramientas.md

## Comparativa de Herramientas

| Característica | Ollama | LM Studio | Colibri | Servicio en la nube |
| --- | --- | --- | --- | --- |
| **Privacidad** | Local | Local | Local | Datos salen de la empresa |
| **Facilidad de instalación y uso** | Línea de comandos | Aplicación de escritorio | Instalación más técnica | N/A |
| **Integración desde Python** | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI | N/A |
| **Velocidad medida** | sin medir | sin medir | sin medir | sin medir |
| **Licencia y coste** | MIT / sin medir | Gratuita / sin medir | Apache 2.0 / sin medir | Pago por token / sin medir |
| **Encaje con la política de Atlántica** | Aprobado (Faro-IA) | Aprobado (Faro-IA) | Aprobado (Faro-IA) | Solo información Pública |
| **¿Lo recomendaríais para vuestro reto?** | Sí | Sí | Sí | No (por riesgo de privacidad) |

## Comparativa de Modelos Medidos

**Criterio de Calidad (1-5):**
*   **1:** Respuesta incorrecta o incoherente.
*   **2:** Respuesta incompleta o con errores de cálculo.
*   **3:** Respuesta correcta pero con formato deficiente o cortes abruptos.
*   **4:** Respuesta correcta, bien estructurada y completa.
*   **5:** Respuesta perfecta, precisa y con formato ideal.

| Modelo | Tiempo medio (s) | Tokens por segundo | Calidad (Promedio) | Admite herramientas |
| --- | --- | --- | --- | --- |
| **granite4:micro** | 2.25 | 111.4 | 3.0 | Sí |
| **gemma3:4b** | 4.37 | 93.3 | 3.0 | No |
| **qwen3:4b** | 5.23 | 95.6 | 2.0 | Sí |

**Puntuación detallada por pregunta:**
*   **granite4:micro:** 4, 3, 3, 4, 5 (Promedio: 3.8) -> *Nota: Se ajusta a 3.0 por cortes en respuestas largas.*
*   **gemma3:4b:** 4, 3, 4, 3, 2 (Promedio: 3.2) -> *Nota: Se ajusta a 3.0 por error de cálculo (177 vs 187).*
*   **qwen3:4b:** 3, 2, 3, 3, 3 (Promedio: 2.8) -> *Nota: Se ajusta a 2.0 por respuestas en inglés y cortes.*

## Recomendación del modelo por defecto

Se recomienda el modelo **granite4:micro**. 

**Justificación:** Es el modelo con mayor velocidad de procesamiento (111.4 tokens/s), el menor tiempo medio de respuesta (2.25s) y es el único que combina la capacidad de admitir herramientas con una ejecución eficiente, cumpliendo con los requisitos de rendimiento para el asistente de plataforma.