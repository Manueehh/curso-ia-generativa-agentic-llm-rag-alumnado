# docs/comparativa_herramientas.md

## Parte 1: Comparativa de herramientas

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| :--- | :--- | :--- | :--- | :--- |
| **Privacidad** | Local (datos no salen de la empresa) | Local (datos no salen de la empresa) | Local (datos no salen de la empresa) | Datos salen de la empresa |
| **Facilidad de instalación y uso** | Línea de comandos | Aplicación de escritorio (gratuita) | Instalación más técnica (motor en C) | Pago por token (gestión externa) |
| **Integración desde Python** | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI |
| **Velocidad medida** | 2.62 s (granite4:micro)<br>5.38 s (gemma3:4b)<br>5.17 s (qwen3:4b) | sin medir | sin medir | sin medir |
| **Licencia y coste** | MIT | Gratuita, código cerrado | Apache 2.0 | Pago por token |
| **Encaje con la política de Atlántica** | Aprobado para uso interno si se usa Faro-IA o cumple requisitos de seguridad. Al ser local, permite trabajar con información Interna/Confidencial según la política ATL-IA-003. | Aprobado para uso interno si se usa Faro-IA o cumple requisitos de seguridad. Al ser local, permite trabajar con información Interna/Confidencial según la política ATL-IA-003. | Aprobado para uso interno si se usa Faro-IA o cumple requisitos de seguridad. Al ser local, permite trabajar con información Interna/Confidencial según la política ATL-IA-003. | **Prohibido** para información Confidencial o Restringida. Solo permitido para información Pública o si el Comité de IA lo aprueba expresamente con contrato. |
| **¿Lo recomendaríais para vuestro reto?** | **Sí**. Es la opción más equilibrada para el reto DevAssist: local (seguridad), API estándar (integración fácil) y velocidad aceptable. | **Sí**, como alternativa gráfica para prototipado rápido, pero Ollama es más fácil de automatizar en pipelines. | **No** para el reto actual. La instalación técnica y el enfoque en MoE grandes no aportan ventaja clara frente a Ollama para tareas de código unitario. | **No**. Viola la política si se introducen datos internos del repositorio o clientes. Solo útil para tareas con datos públicos. |

## Parte 2: Comparativa de modelos medidos

**Criterio de calidad (1 a 5):**
*   **5:** Respuesta correcta, completa, con código funcional, tipos/docstrings correctos y sin errores conceptuales.
*   **4:** Respuesta correcta pero con omisiones menores (ej. falta de validación de tipos) o explicación menos clara.
*   **3:** Respuesta parcialmente correcta, con errores menores de lógica o estilo, o falta de contexto crítico.
*   **2:** Respuesta incorrecta en aspectos clave o código que no funciona.
*   **1:** Respuesta irrelevante o peligrosa.

| Modelo | Tiempo medio (s) | Tokens/s | Calidad (1-5) | Admite herramientas |
| :--- | :--- | :--- | :--- | :--- |
| **granite4:micro** | 2.62 | 110.8 | 4 | Sí |
| **gemma3:4b** | 5.38 | 92.9 | 5 | No |
| **qwen3:4b** | 5.17 | 96.7 | 3 | Sí |

**Justificación de la puntuación:**
*   **granite4:micro (4):** Responde correctamente a todas las preguntas. En la pregunta de `float` para importes, sugiere usar `float` sin advertir explícitamente sobre los problemas de precisión en dinero (aunque luego usa `Decimal` en la siguiente pregunta, lo que muestra inconsistencia conceptual). El código es limpio y tipado.
*   **gemma3:4b (5):** Ofrece la mejor calidad técnica. En la pregunta de `float`, explica bien la precisión. En la función de IVA, añade validaciones de tipo (`isinstance`) y valor (`> 0`), y usa `ROUND_HALF_UP`, lo cual es una práctica excelente para importes. Las pruebas pytest son robustas.
*   **qwen3:4b (3):** Las respuestas incluyen el "pensamiento" del modelo en el texto final (ej. "Okay, the user is asking..."), lo cual es ruido innecesario para un asistente de desarrollo. Aunque la lógica técnica es correcta (recomienda enteros para dinero), la presentación es deficiente y el código no está tan pulido como en gemma3.

## Recomendación del modelo por defecto

**Modelo recomendado:** `gemma3:4b`

**Justificación:**
Para el reto de **DevAssist**, la calidad del código generado y la precisión en las explicaciones son prioritarias sobre la velocidad bruta. `gemma3:4b` demuestra una comprensión superior de las buenas prácticas de desarrollo (uso de `Decimal` con redondeo adecuado, validaciones de entrada, docstrings completas) y genera código listo para producción con menos intervención humana.

Aunque `granite4:micro` es significativamente más rápido (2.62s vs 5.38s) y admite herramientas, su calidad técnica es ligeramente inferior (puntuación 4 vs 5) y presenta inconsistencias conceptuales (sugerir `float` para importes sin matices). `qwen3:4b` queda descartado por la baja calidad de la salida (ruido de razonamiento visible).

Dado que el reto implica revisar código y proponer pruebas, la precisión de `gemma3:4b` reduce el riesgo de errores en la guía de estilo y las pruebas unitarias, justificando el mayor tiempo de respuesta. Si la latencia fuera un cuello de botella crítico, se evaluaría `granite4:micro` como alternativa rápida, aceptando una revisión humana más exhaustiva.