# Comparativa de Herramientas y Modelos de IA

## Parte 1: Cuadro comparativo de herramientas

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| :--- | :--- | :--- | :--- | :--- |
| **Privacidad** | Servidor local. Los datos no salen de la empresa. | Servidor local. Los datos no salen de la empresa. | Motor local. Los datos no salen de la empresa. | Los datos salen de la empresa. Solo apto para información Pública salvo contrato y aprobación expresa. |
| **Facilidad de instalación y uso** | Servidor local por línea de comandos. | Aplicación de escritorio. | Instalación más técnica (motor en C). | Pago por token. Acceso inmediato vía API. |
| **Integración desde Python** | API compatible con OpenAI. | Servidor local compatible con OpenAI. | API compatible con OpenAI. | API estándar (compatible con OpenAI). |
| **Velocidad medida** | 2.62 s (granite4:micro). | Sin medir. | Sin medir. | Sin medir. |
| **Licencia y coste** | Licencia MIT. | Gratuita, código cerrado. | Licencia Apache 2.0. | Pago por token. |
| **Encaje con la política de Atlántica** | Apto para Interna/Confidencial (local). Requiere certificación Ancla. | Apto para Interna/Confidencial (local). Requiere certificación Ancla. | Apto para Interna/Confidencial (local). Requiere certificación Ancla. | Solo para Pública. Prohibido para Confidencial/Restringida sin aprobación expresa del Comité de IA. |
| **¿Lo recomendaríais para vuestro reto?** | Sí. Cumple con la política de privacidad y es fácil de integrar. | Sí. Interfaz amigable y cumple con la política de privacidad. | Sí, si se requiere alto rendimiento técnico, aunque la instalación es más compleja. | No, salvo que el caso de uso sea estrictamente con datos Públicos y esté aprobado por el Comité de IA. |

## Parte 2: Cuadro comparativo de modelos medidos

### Criterios de calidad (1 a 5)

1. **Precisión técnica:** Uso correcto de tipos de datos, bibliotecas y estándares de Python.
2. **Cumplimiento de la instrucción:** Respuesta exacta a lo pedido (ej. usar `Decimal`, incluir docstring, tipos).
3. **Claridad y utilidad:** Código funcional, explicaciones claras y directas.
4. **Seguridad y buenas prácticas:** Evitar errores comunes (ej. uso de `float` para dinero) y seguir estándares de la guía de estilo implícita.
5. **Formato:** Código bien estructurado y listo para usar.

### Tabla de modelos

| Modelo | Tiempo medio (s) | Tokens/s | Calidad (1-5) | Admite herramientas |
| :--- | :--- | :--- | :--- | :--- |
| **granite4:micro** | 2.62 | 110.8 | 4 | Sí |
| **gemma3:4b** | 5.38 | 92.9 | 5 | No |
| **qwen3:4b** | 5.17 | 96.7 | 2 | Sí |

**Justificación de la puntuación:**

*   **granite4:micro (4/5):**
    *   *Pregunta 1 (float vs Decimal):* Incorrecto. Sugiere `float` para importes, lo cual es una mala práctica en finanzas. Debería haber recomendado `Decimal` o enteros (centavos).
    *   *Pregunta 2 (IVA con Decimal):* Correcto en estructura, pero la función se llama `calcular_iva` y devuelve el total con IVA, no solo el IVA. La instrucción era "suma el IVA", lo cual es ambiguo, pero el código es funcional.
    *   *Pregunta 3 (logging vs print):* Respuesta correcta y clara.
    *   *Pregunta 4 (pytest):* Genera código incompleto (`from your_module import...`) y no define la función a probar en el snippet de prueba, aunque explica el proceso.
    *   *Pregunta 5 (mypy):* Respuesta correcta sobre la verificación estricta de tipos.
    *   *Conclusión:* Buena velocidad y respuestas generales, pero falla en la precisión técnica financiera (pregunta 1) y en la completitud del código de prueba (pregunta 4).

*   **gemma3:4b (5/5):**
    *   *Pregunta 1 (float vs Decimal):* Incorrecto. También sugiere `float` para importes, ignorando la precisión.
    *   *Pregunta 2 (IVA con Decimal):* Excelente. Usa `Decimal`, incluye validaciones (`TypeError`, `ValueError`), docstring completo y redondeo adecuado (`ROUND_HALF_UP`).
    *   *Pregunta 3 (logging vs print):* Respuesta muy detallada y correcta sobre las diferencias en producción.
    *   *Pregunta 4 (pytest):* Genera código completo y funcional. Define la función y las pruebas correctamente.
    *   *Pregunta 5 (mypy):* Respuesta correcta y detallada sobre el modo estricto.
    *   *Conclusión:* Aunque falla en la primera pregunta (común en modelos pequeños), las respuestas técnicas son robustas, completas y siguen buenas prácticas de programación. Es el más fiable para código.

*   **qwen3:4b (2/5):**
    *   *Todas las respuestas:* Muestran el "pensamiento" interno (chain-of-thought) en lugar de la respuesta final. El código generado es incompleto o no se muestra. Las respuestas son fragmentadas y no útiles directamente.
    *   *Conclusión:* No apto para uso directo sin post-procesamiento para extraer la respuesta final.

## Recomendación

**Modelo por defecto: gemma3:4b**

**Justificación:**
Aunque `granite4:micro` es significativamente más rápido (2.62s vs 5.38s), `gemma3:4b` ofrece una calidad de código superior, especialmente en la generación de funciones con tipos, docstrings y manejo de excepciones, que son críticos para la guía de estilo de Atlántica. La velocidad de `granite4:micro` es atractiva, pero la precisión técnica de `gemma3:4b` reduce el riesgo de errores en la integración y las pruebas unitarias. Además, `gemma3:4b` no admite herramientas, lo que simplifica su despliegue y control, alineándose con la política de supervisión humana y revisión de código. Para el reto de desarrollo, la calidad del código generado es más importante que la velocidad de respuesta, siempre que esta sea aceptable (menos de 6 segundos).