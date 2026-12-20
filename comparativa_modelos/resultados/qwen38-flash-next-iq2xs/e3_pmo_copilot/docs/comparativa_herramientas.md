# docs/comparativa_herramientas.md

## Parte 1: Comparativa de herramientas de ejecución

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| :--- | :--- | :--- | :--- | :--- |
| **Privacidad** | Local (datos no salen de la empresa) | Local (datos no salen de la empresa) | Local (datos no salen de la empresa) | Externa (los datos salen de la empresa) |
| **Facilidad de instalación y uso** | Línea de comandos | Aplicación de escritorio | Instalación más técnica | Sin instalación local (API) |
| **Integración desde Python** | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI |
| **Velocidad medida** | 1.97 s (media granite4:micro) | sin medir | sin medir | sin medir |
| **Licencia y coste** | MIT (gratuita) | Gratuita (código cerrado) | Apache 2.0 (gratuita) | Pago por token |
| **Encaje con la política de Atlántica** | Aprobado para Interna/Confidencial (servidores locales) | Aprobado para Interna/Confidencial (servidores locales) | Aprobado para Interna/Confidencial (servidores locales) | Solo para información Pública, salvo aprobación expresa del Comité de IA |
| **¿Lo recomendaríais para vuestro reto?** | Sí | Sí | Sí (si se dispone de recursos técnicos) | No (riesgo de fuga de datos confidenciales del backlog) |

## Parte 2: Evaluación de modelos locales (Ollama)

**Criterio de calidad (1-5):**
*   **5:** Respuesta correcta, completa, en español y sin alucinaciones.
*   **4:** Respuesta correcta pero con errores menores de formato, truncamiento o lenguaje (ej. inglés).
*   **3:** Respuesta parcialmente correcta o con razonamiento visible pero resultado final impreciso.
*   **2:** Respuesta incorrecta o incoherente.
*   **1:** Fallo total o no responde.

| Modelo | Tiempo medio (s) | Tokens/s | Calidad (1-5) | Admite herramientas |
| :--- | :--- | :--- | :--- | :--- |
| **granite4:micro** | 1.97 | 110.0 | 4 | Sí |
| **gemma3:4b** | 3.42 | 93.2 | 4 | No |
| **qwen3:4b** | 5.10 | 98.0 | 2 | Sí |

### Justificación de la puntuación

*   **granite4:micro (4/5):**
    *   *Historia de usuario:* Correcta, pero truncada al final.
    *   *Riesgo:* Correcta.
    *   *Definiciones:* Explicación conceptual correcta aunque algo genérica.
    *   *Resumen:* **Error grave**. Interpreta "FARO-142 pasa al 23" como una calificación, cuando en contexto PMO es un ID de historia que pasa al siguiente sprint.
    *   *Gherkin:* Correcto, pero responde en inglés.
*   **gemma3:4b (4/5):**
    *   *Historia de usuario:* Correcta y bien estructurada.
    *   *Riesgo:* Correcta.
    *   *Definiciones:* Buena explicación, aunque el ejemplo final está truncado.
    *   *Resumen:* **Error**. Interpreta "pasa al 23" como "avanzó a la fase 23" o porcentaje, perdiendo el sentido de backlog.
    *   *Gherkin:* Correcto y en español.
*   **qwen3:4b (2/5):**
    *   *Historia de usuario:* Muestra el "pensamiento" (Chain of Thought) en lugar de la respuesta final limpia.
    *   *Riesgo:* Duda de la escala (4x4) y no da resultado claro.
    *   *Definiciones:* Confunde términos legales con ágiles, no responde a la pregunta.
    *   *Resumen:* Intenta traducir al inglés y se pierde en la interpretación.
    *   *Gherkin:* Muestra el "pensamiento" en lugar de los criterios.

## Recomendación del modelo por defecto

**Modelo recomendado:** `granite4:micro`

**Justificación:**
1.  **Velocidad:** Es el modelo más rápido medido (1.97 s de media frente a 3.42 s de Gemma y 5.10 s de Qwen), lo cual es crítico para un asistente interactivo en el PMO.
2.  **Capacidad de herramientas:** Admite herramientas (`admite_herramientas: true`), requisito indispensable para que el Copilot pueda leer/escribir en el backlog o consultar fuentes documentales automáticamente.
3.  **Calidad aceptable:** Aunque comete un error de interpretación en el resumen de IDs (común en modelos pequeños), su capacidad para generar historias de usuario, cálculos de riesgo y sintaxis Gherkin es funcional. El error de idioma en Gherkin es subsanable con un prompt de sistema estricto.
4.  **Contra Gemma3:** Gemma es más lento y no admite herramientas, lo que limita su utilidad como "Copilot" activo.
5.  **Contra Qwen3:** Qwen es demasiado lento y su calidad es baja (muestra razonamiento interno en lugar de respuestas finales), lo que lo hace inadecuado para producción.

**Nota de cumplimiento:** El uso de `granite4:micro` vía Ollama cumple con la política ATL-IA-003 al ejecutarse en servidores locales (privacidad) y requiere la certificación interna de 4 horas para el acceso.