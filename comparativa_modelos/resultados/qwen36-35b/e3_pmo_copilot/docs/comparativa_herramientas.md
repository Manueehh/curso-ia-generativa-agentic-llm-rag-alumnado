# docs/comparativa_herramientas.md

## Parte 1: Cuadro comparativo de herramientas

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| :--- | :--- | :--- | :--- | :--- |
| **Privacidad** | Alta (servidor local) | Alta (servidor local) | Alta (servidor local) | Baja (los datos salen de la empresa) |
| **Facilidad de instalación y uso** | Media (servidor por línea de comandos) | Alta (aplicación de escritorio) | Baja (instalación más técnica) | Alta (pago por token, sin instalación local) |
| **Integración desde Python** | Alta (API compatible con OpenAI) | Alta (API compatible con OpenAI) | Alta (API compatible con OpenAI) | Alta (API estándar) |
| **Velocidad medida** | 110.0 tokens/s (granite4:micro) | Sin medir | Sin medir | Sin medir |
| **Licencia y coste** | MIT (gratuita) | Gratuita (código cerrado) | Apache 2.0 (gratuita) | Pago por token |
| **Encaje con la política de Atlántica** | Apto para Interna/Confidencial (servidores empresa) | Apto para Interna/Confidencial (servidores empresa) | Apto para Interna/Confidencial (servidores empresa) | Solo para información Pública (salvo aprobación expresa y contrato) |
| **¿Lo recomendaríais para vuestro reto?** | Sí | Sí | Sí | No (por restricción de datos confidenciales) |

## Parte 2: Cuadro de rendimiento de modelos medidos

**Criterio de calidad (1-5):**
1. **Deficiente:** Respuesta incompleta, alucinada o fuera de contexto.
2. **Bajo:** Respuesta correcta pero con errores menores o falta de precisión.
3. **Aceptable:** Respuesta correcta y útil, aunque mejorable en formato o detalle.
4. **Alto:** Respuesta correcta, precisa y bien estructurada.
5. **Excelente:** Respuesta correcta, precisa, completa y optimizada para el uso esperado.

| Modelo | Tiempo medio (s) | Tokens por segundo | Calidad (1-5) | Admite herramientas |
| :--- | :--- | :--- | :--- | :--- |
| **granite4:micro** | 1.97 | 110.0 | 4 | Sí |
| **gemma3:4b** | 3.42 | 93.2 | 5 | No |
| **qwen3:4b** | 5.1 | 98.0 | 1 | Sí |

**Justificación de la puntuación de calidad:**
*   **granite4:micro:** Calificación 4. Genera historias de usuario y criterios Gherkin correctos y bien formateados. Calcula correctamente la exposición del riesgo. Sin embargo, la respuesta sobre la diferencia entre "definición de preparado" y "definición de hecho" es conceptualmente imprecisa en el contexto de gestión de proyectos (confunde estado futuro con definición de hecho), aunque no es alucinación grave.
*   **gemma3:4b:** Calificación 5. Ofrece la mejor calidad general. La historia de usuario es específica y bien estructurada. El cálculo de riesgo es correcto. La explicación de "definición de preparado" vs "hecho" es conceptualmente sólida y diferenciada. Los criterios Gherkin son funcionales y completos.
*   **qwen3:4b:** Calificación 1. Las respuestas muestran un "pensamiento en voz alta" excesivo e innecesario que no se incluye en la salida final esperada para un asistente productivo. En la pregunta de resumen, intenta traducir al inglés en lugar de resumir en español. En la pregunta de riesgo, duda de la escala numérica en lugar de aplicar la fórmula directa. No es adecuado para producción inmediata sin ajuste fino.

## Recomendación

Se recomienda **gemma3:4b** como modelo por defecto para el reto.

**Justificación:**
Aunque **granite4:micro** es más rápido (110.0 tokens/s frente a 93.2 tokens/s), **gemma3:4b** ofrece una calidad de respuesta superior (5 frente a 4), especialmente en la precisión conceptual y la estructura de las salidas. La diferencia de velocidad es marginal en el contexto de interacción humana y no compensa la mayor fiabilidad y claridad de gemma3:4b. Además, la política de Atlántica exige supervisión humana y revisión, por lo que la velocidad extrema no es el factor crítico frente a la calidad y corrección de la información generada.