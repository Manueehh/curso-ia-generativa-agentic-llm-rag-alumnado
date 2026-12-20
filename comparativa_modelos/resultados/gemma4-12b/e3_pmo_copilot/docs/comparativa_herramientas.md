# docs/comparativa_herramientas.md

## Comparativa de Herramientas de IA

| Característica | Ollama | LM Studio | Colibri | Servicio en la nube |
| --- | --- | --- | --- | --- |
| **Privacidad** | Alta (Servidor local) | Alta (Aplicación de escritorio) | Alta (Motor local) | Baja (Datos salen de la empresa) |
| **Facilidad de instalación y uso** | Servidor local por línea de comandos | Aplicación de escritorio | Instalación más técnica | Alta (SaaS) |
| **Integración desde Python** | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI |
| **Velocidad medida** | sin medir | sin medir | sin medir | sin medir |
| **Licencia y coste** | MIT / sin medir | Gratuita / código cerrado | Apache 2.0 / sin medir | Pago por token |
| **Encaje con la política de Atlántica** | Conforme (Información Interna/Confidencial) | Conforme (Información Interna/Confidencial) | Conforme (Información Interna/Confidencial) | Solo para información Pública |
| **¿Lo recomendaríais para vuestro reto?** | Sí | Sí | Sí | No (por restricciones de privacidad) |

## Comparativa de Modelos Medidos

**Criterio de Calidad (1-5):** Se puntúa la capacidad del modelo para seguir instrucciones, coherencia en el idioma (español), precisión en cálculos y cumplimiento del formato solicitado (ej. Gherkin, Historias de Usuario).

| Modelo | Tiempo medio (s) | Tokens por segundo | Calidad (1-5) | Admite herramientas |
| --- | --- | --- | --- | --- |
| **granite4:micro** | 1.97 | 110.0 | 4 | Sí |
| **gemma3:4b** | 3.42 | 93.2 | 5 | No |
| **qwen3:4b** | 5.1 | 98.0 | 2 | Sí |

**Puntuación de Calidad detallada:**
- **granite4:micro (4):** Buen rendimiento en cálculos y resúmenes, aunque la historia de usuario quedó incompleta.
- **gemma3:4b (5):** Excelente calidad en español, estructura de criterios Gherkin correcta y definiciones precisas.
- **qwen3:4b (2):** Falló en la coherencia del idioma (respondió en inglés a preguntas en español) y no completó las tareas.

## Recomendación del modelo por defecto

**Modelo recomendado: gemma3:4b**

**Justificación:** Es el modelo que ofrece la mayor calidad en la generación de contenido en español, cumpliendo con precisión los formatos solicitados (Gherkin, Historias de Usuario) y proporcionando definiciones claras. Aunque no admite herramientas, su capacidad de respuesta supera significativamente a los otros modelos medidos, siendo el más fiable para la redacción de documentos y acciones de la PMO.