# docs/comparativa_herramientas.md

## Parte 1: Comparativa de herramientas de ejecución

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| :--- | :--- | :--- | :--- | :--- |
| **Privacidad** | Local (datos no salen de la empresa) | Local (datos no salen de la empresa) | Local (datos no salen de la empresa) | Externa (los datos salen de la empresa) |
| **Facilidad de instalación y uso** | Línea de comandos | Aplicación de escritorio (gratuita) | Instalación más técnica (motor en C) | Pago por token (gestión externa) |
| **Integración desde Python** | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI (implícito en modelo de servicio) |
| **Velocidad medida** | 111.4 tokens/s (granite4:micro)<br>93.3 tokens/s (gemma3:4b)<br>95.6 tokens/s (qwen3:4b) | sin medir | sin medir | sin medir |
| **Licencia y coste** | MIT (gratuita) | Gratuita, código cerrado | Apache 2.0 (gratuita) | Pago por token |
| **Encaje con la política de Atlántica** | **Aprobado** para uso interno. Permite cumplir la restricción de no introducir datos Confidenciales en servicios externos. Requiere certificación interna de 4h para acceso a Faro-IA si se integra como tal. | **Aprobado** para uso interno. Cumple la restricción de privacidad. Requiere certificación interna de 4h para acceso a Faro-IA si se integra como tal. | **Aprobado** para uso interno. Cumple la restricción de privacidad. La complejidad técnica puede afectar a la operatividad. Requiere certificación interna de 4h para acceso a Faro-IA si se integra como tal. | **Restringido**. Solo permitido para información **Pública** o si el Comité de IA lo aprueba expresamente con contrato. Prohibido para datos Confidenciales o Restringidos. |
| **¿Lo recomendaríais para vuestro reto?** | **Sí**. Ofrece la mejor velocidad medida, licencia permisiva y facilita la integración programática (API OpenAI) necesaria para el asistente de Plataforma. | **No prioritario**. Aunque es fácil de usar, su naturaleza de escritorio dificulta la integración automatizada en un flujo de trabajo de plataforma comparado con Ollama. | **No prioritario**. La instalación técnica y el manejo de modelos MoE grandes añaden complejidad innecesaria para el reto actual, sin ventaja de velocidad demostrada sobre Ollama. | **No**. El reto implica gestionar entornos y recursos (información Interna/Confidencial). Usar un servicio externo viola la política salvo excepciones muy específicas que no aplican al flujo general de solicitud de entornos. |

## Parte 2: Comparativa de modelos medidos (Ollama, RTX 3060)

**Criterio de calidad (1 a 5):**
*   **5:** Respuesta correcta, concisa, en español (salvo errores de idioma evidentes) y útil para el contexto técnico.
*   **4:** Respuesta correcta pero con verbosidad excesiva, cortes por límite de tokens o pequeñas imprecisiones.
*   **3:** Respuesta parcialmente correcta, con errores de idioma (inglés en contexto español) o razonamiento visible que no aporta valor final.
*   **2:** Errores factuales graves o respuesta incompleta por límite de tokens sin cierre.
*   **1:** Respuesta incorrecta o irrelevante.

| Modelo | Tiempo medio (s) | Tokens por segundo | Calidad (1-5) | Admite herramientas |
| :--- | :--- | :--- | :--- | :--- |
| **granite4:micro** | 2.25 | 111.4 | **5** | Sí |
| **gemma3:4b** | 4.37 | 93.3 | **3** | No |
| **qwen3:4b** | 5.23 | 95.6 | **2** | Sí |

**Justificación de la puntuación:**
*   **granite4:micro:** Todas las respuestas están en español, son concisas y correctas. La suma de costes es exacta (187 €). La explicación de Terraform y conceptos de nube es clara y directa.
*   **gemma3:4b:** Las respuestas están en español pero son excesivamente largas y se cortan por el límite de 500 tokens en 4 de 5 preguntas, dejando explicaciones incompletas. La suma de costes es incorrecta (177 € en lugar de 187 €).
*   **qwen3:4b:** Las respuestas están mayoritariamente en inglés (incumpliendo el requisito de idioma para el equipo español) y muestran el "pensamiento" del modelo en lugar de una respuesta final limpia. La suma de costes es incorrecta (177 €).

## Recomendación del modelo por defecto

**Modelo recomendado:** `granite4:micro`

**Justificación:**
1.  **Rendimiento:** Es el modelo más rápido medido (111.4 tokens/s y 2.25s de tiempo medio), lo que mejora la experiencia de usuario en un asistente conversacional.
2.  **Calidad:** Es el único modelo que ha respondido correctamente a todas las pruebas, incluyendo la aritmética (187 €) y manteniendo el idioma español y la concisión.
3.  **Compatibilidad:** Admite herramientas (`admite_herramientas: true`), requisito crítico para que el asistente pueda interactuar con el catálogo de recursos, validar políticas y generar Terraform de forma estructurada.
4.  **Encaje con la política:** Al ejecutarse localmente vía Ollama, cumple con la Política ATL-IA-003 al no exponer información interna a servicios externos, permitiendo su uso para datos de clasificación Interna.