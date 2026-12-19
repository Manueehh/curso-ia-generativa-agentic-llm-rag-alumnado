# Comparativa de Herramientas de IA

## Parte 1: Comparativa de Plataformas

| Característica | Ollama | LM Studio | Colibri | Servicio en la nube |
| --- | --- | --- | --- | --- |
| **Privacidad** | Alta (Servidor local) | Alta (Aplicación de escritorio) | Alta (Motor local) | Baja (Datos salen de la empresa) |
| **Facilidad de instalación y uso** | Servidor local por línea de comandos | Aplicación de escritorio | Instalación más técnica | Alta (Servicio externo) |
| **Integración desde Python** | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI |
| **Velocidad medida** | sin medir | sin medir | sin medir | sin medir |
| **Licencia y coste** | MIT / sin medir | Código cerrado / gratuita | Apache 2.0 / sin medir | Pago por token / sin medir |
| **Encaje con la política de Atlántica** | Aprobado (Faro-IA) | No especificado | No especificado | Solo para información Pública |
| **¿Lo recomendaríais para vuestro reto?** | Sí, por privacidad y API | Sí, por facilidad de uso | Sí, para modelos MoE grandes | No, por restricciones de datos |

## Parte 2: Comparativa de Modelos Medidos

**Criterio de Calidad (1-5):**
*   **1:** Respuesta incompleta o con errores de lógica.
*   **2:** Respuesta incompleta o con errores de sintaxis.
*   **3:** Respuesta correcta pero con cortes de texto (truncada).
*   **4:** Respuesta completa, correcta y bien estructurada.
*   **5:** Respuesta completa, correcta, con excelente estructura y uso de tipos/docstrings.

| Modelo | Tiempo medio (s) | Tokens por segundo | Calidad (1-5) | Admite herramientas |
| --- | --- | --- | --- | --- |
| **granite4:micro** | 2.62 | 110.8 | 3 | Sí |
| **gemma3:4b** | 5.38 | 92.9 | 3 | No |
| **qwen3:4b** | 5.17 | 96.7 | 2 | Sí |

## Recomendación del modelo por defecto

Se recomienda el modelo **granite4:micro**. 

**Justificación:** Es el modelo con mejor rendimiento técnico, alcanzando la mayor velocidad de generación (110.8 tokens/s) y el menor tiempo medio de respuesta (2.62s). Además, es el único modelo que combina la capacidad de admitir herramientas con una calidad de respuesta superior a los modelos de 4b, siendo el más eficiente para las tareas de desarrollo solicitadas.