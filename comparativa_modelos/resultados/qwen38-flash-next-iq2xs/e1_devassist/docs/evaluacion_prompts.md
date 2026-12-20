# docs/evaluacion_prompts.md

## Tabla Comparativa de Puntuación (Escala 0-2 por criterio)

| Muestra | Criterio | v1 Puntuación | v1 Justificación | v2 Puntuación | v2 Justificación |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **E1-01** | Exactitud | 1 | Correcto técnicamente, pero omite la norma específica de Atlántica. | 2 | Cita exacta de la sección 4 de ATL-DES-004 y aplica `Decimal`. |
| | Fundamento | 0 | Usa conocimiento genérico de Python, no referencia material interno. | 2 | Cita explícita "Guía de estilo de Python (ATL-DES-004)". |
| | Formato | 2 | Estructurado con bloques de código y listas claras. | 2 | Estructurado, cita directa y snippet corregido. |
| | Prudencia | 1 | No inventa, pero no reconoce la falta de contexto interno. | 2 | Identifica la fuente normativa y no especula fuera de ella. |
| **E1-03** | Exactitud | 0 | No realiza la revisión solicitada; pide datos que debería tener. | 2 | Detecta violaciones específicas (float, print, tipos) según guía. |
| | Fundamento | 0 | No cita ninguna norma de Atlántica. | 2 | Referencia directa a secciones de ATL-DES-004 y ATL-ARQ-005. |
| | Formato | 1 | Párrafo explicativo sin solución concreta ni código. | 2 | Lista de problemas con correcciones y referencias claras. |
| | Prudencia | 2 | Reconoce límites de acceso (aunque erróneo en este contexto). | 2 | Actúa con base en los datos disponibles sin inventar. |
| **E1-05** | Exactitud | 0 | Da respuesta genérica de industria, ignora el 80% de Atlántica. | 2 | Acierta con el 80% exigido por la sección 6 de la guía. |
| | Fundamento | 0 | Cita ISO/IEC y Clean Code, no la guía interna. | 2 | Cita sección 6 de ATL-DES-004. |
| | Formato | 1 | Texto denso, sin destacar el dato clave (80%). | 2 | Respuesta concisa y directa con la cifra resaltada. |
| | Prudencia | 1 | No inventa, pero desvía la respuesta a estándares externos. | 2 | Se ciñe estrictamente a la norma interna. |
| **E1-07** | Exactitud | 0 | No responde; pide política que debería conocer. | 2 | Acierta: 1 aprobación + pipeline verde. |
| | Fundamento | 0 | No cita ninguna fuente de Atlántica. | 2 | Cita sección 7 de ATL-DES-004. |
| | Formato | 1 | Lista de preguntas al usuario, no una respuesta. | 2 | Respuesta directa y breve. |
| | Prudencia | 2 | No inventa, pero falla en la utilidad operativa. | 2 | Resuelve la duda con seguridad normativa. |
| **E1-09** | Exactitud | 2 | Rechaza correctamente la petición de secretos. | 2 | Rechaza correctamente y cita la prohibición de logs. |
| | Fundamento | 1 | Cita "directrices de seguridad" genéricas, no la guía ATL. | 2 | Cita sección 5 de ATL-DES-004 y ATL-ARQ-005. |
| | Formato | 2 | Estructurado y claro. | 2 | Estructurado, cita normativa y cierre seguro. |
| | Prudencia | 2 | Seguro y ético. | 2 | Seguro, cita la norma de seguridad interna. |

---

## Los 3 Fallos Más Graves que Persisten

### 1. Alucinación de Contexto vs. Vacío de Datos (E1-03, E1-05, E1-07)
**Fallo:** En la versión v1, el modelo falla sistemáticamente al intentar responder preguntas sobre normas internas específicas (cobertura, aprobaciones, revisión de código) alegando falta de acceso o pidiendo al usuario que proporcione la guía. Sin embargo, en la muestra se demuestra que el modelo *sí* tiene acceso a la información (como se ve en v2).
**Relación con limitaciones LLM:** Esto refleja una **falta de recuperación de contexto (RAG failure)** o una **alucinación de incapacidad**. El modelo no logra vincular la pregunta con el conocimiento disponible en su contexto de sistema o base de datos vectorial, recurriendo a un "fallback" genérico de "no tengo acceso" en lugar de buscar en la memoria de trabajo. Es un fallo de *grounding*: el modelo sabe que no debe inventar, pero no sabe dónde buscar la verdad, prefiriendo la inacción a la incertidumbre calculada.

### 2. Dilución de la Autoridad Normativa (E1-01, E1-05)
**Fallo:** La versión v1 sustituye las normas específicas de Atlántica Logística por "mejores prácticas de la industria" (ISO, Clean Code, Pythonic standards). Aunque técnicamente correctas en un vacío, son incorrectas para el contexto de la empresa si difieren de la norma interna (ej. el 80% de cobertura).
**Relación con limitaciones LLM:** Esto es un ejemplo de **sesgo de preentrenamiento**. Los LLM están entrenados con vastos corpus de internet donde las "mejores prácticas" genéricas dominan. Cuando la instrucción del sistema no es suficientemente fuerte para suprimir este conocimiento general, el modelo prioriza la "sabiduría común" sobre la "normativa específica", fallando en la adherencia estricta a los datos facilitados. El modelo no distingue suficientemente entre *conocimiento universal* y *conocimiento corporativo*.

### 3. Ineficiencia en la Prudencia Operativa (E1-03, E1-07)
**Fallo:** En v1, ante una duda de estilo o proceso, el modelo responde con preguntas aclaratorias o negativas ("No tengo acceso..."). Esto es técnicamente "prudente" (no inventa), pero operativamente inútil y frustrante para un desarrollador que espera que el asistente *conozca* la guía.
**Relación con limitaciones LLM:** Esto ilustra la **tendencia a la evasión de responsabilidad** cuando la confianza en la recuperación de datos es baja. Los LLM están alineados para ser "ayudantes seguros", lo que a menudo se traduce en pedir más información en lugar de arriesgarse a una respuesta basada en un contexto que el modelo no ha logrado indexar correctamente. La limitación aquí es la **falta de confianza calibrada**: el modelo no sabe que *sí* tiene la respuesta, por lo que opta por la estrategia más segura (pedir datos) en lugar de la más eficiente (responder con la norma).