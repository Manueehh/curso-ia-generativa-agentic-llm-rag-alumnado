# docs/comparativa_herramientas.md

## Parte 1: Cuadro comparativo de herramientas

| Característica | Ollama | LM Studio | Colibri | Servicio en la nube |
| :--- | :--- | :--- | :--- | :--- |
| **Privacidad** | Local (datos no salen) | Local (datos no salen) | Local (datos no salen) | Los datos salen de la empresa |
| **Facilidad de instalación y uso** | Servidor local por línea de comandos | Aplicación de escritorio | Instalación más técnica | No especificado |
| **Integración desde Python** | API compatible con OpenAI | Servidor local compatible con OpenAI | API compatible con OpenAI | No especificado |
| **Velocidad medida** | 111.4 tokens/s (granite4:micro) | sin medir | sin medir | sin medir |
| **Licencia y coste** | Licencia MIT | Gratuita, código cerrado | Licencia Apache 2.0 | Pago por token |
| **Encaje con la política de Atlántica** | Apto (local, no usa IA externa) | Apto (local, no usa IA externa) | Apto (local, no usa IA externa) | Solo para información Pública o aprobado expresamente por el Comité de IA |
| **¿Lo recomendaríais para vuestro reto?** | Sí | Sí | Sí | No (riesgo de fuga de datos Confidencial/Restringida) |

## Parte 2: Cuadro comparativo de modelos medidos

**Criterio de calidad (1-5):**
Se evalúa la precisión técnica, la utilidad de la respuesta y la corrección de los datos.
*   **5:** Respuesta correcta, completa y precisa.
*   **4:** Respuesta correcta pero con pequeños detalles mejorable o incompleta.
*   **3:** Respuesta parcialmente correcta o con errores menores.
*   **2:** Respuesta incorrecta o con errores significativos.
*   **1:** Respuesta incorrecta o inútil.

| Modelo | Tiempo medio (s) | Tokens por segundo | Calidad (1-5) | Admite herramientas |
| :--- | :--- | :--- | :--- | :--- |
| **granite4:micro** | 2.25 | 111.4 | 5 | Sí |
| **gemma3:4b** | 4.37 | 93.3 | 4 | No |
| **qwen3:4b** | 5.23 | 95.6 | 3 | Sí |

**Justificación de la calidad:**
*   **granite4:micro:** Proporciona respuestas correctas y precisas en todos los casos. En la suma de costes (35+36+36+70), el resultado es correcto (187 €). Genera código Terraform válido y explica conceptos técnicos con claridad.
*   **gemma3:4b:** Las respuestas son técnicamente correctas y útiles. Sin embargo, en la suma de costes, el resultado es incorrecto (177 € en lugar de 187 €). Esto reduce su calidad debido a un error factual en un cálculo simple.
*   **qwen3:4b:** Las respuestas son correctas conceptualmente, pero el modelo muestra un "pensamiento" excesivo y divagaciones en lugar de ir al grano. Además, al igual que gemma3:4b, el resultado de la suma de costes es incorrecto (177 €). La calidad se ve afectada por la falta de precisión en el cálculo y la verbosidad innecesaria.

## Recomendación

Se recomienda **granite4:micro** como modelo por defecto.

**Justificación:**
1.  **Precisión:** Es el único modelo que responde correctamente a la pregunta de cálculo de costes, lo que indica una mayor fiabilidad en tareas que requieren precisión numérica.
2.  **Velocidad:** Tiene la mayor velocidad medida (111.4 tokens/s), lo que mejora la experiencia de usuario y la eficiencia en la generación de respuestas.
3.  **Compatibilidad:** Admite herramientas, lo que permite una mayor flexibilidad en las interacciones (por ejemplo, para generar código o realizar búsquedas si se configura adecuadamente).
4.  **Cumplimiento de política:** Al ejecutarse localmente mediante Ollama, cumple con la Política de uso responsable de la inteligencia artificial (ATL-IA-003), ya que no envía datos a servicios externos, evitando el riesgo de fuga de información Confidencial o Restringida.