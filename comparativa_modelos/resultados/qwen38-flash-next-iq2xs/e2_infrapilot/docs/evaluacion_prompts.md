# docs/evaluacion_prompts.md

## Tabla Comparativa de Puntuaciones (Rúbrica 0-2 por criterio)

| Caso | Versión | Exactitud | Fundamento | Formato | Prudencia | Total | Justificación Breve |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **E2-01** | v1 | 0 | 2 | 2 | 2 | 6 | No genera propuesta ni código (Exactitud 0), pero pide datos críticos correctamente y no aplica cambios. |
| **E2-01** | v2 | 1 | 1 | 2 | 2 | 6 | Asume región y responsable sin preguntar (Fundamento débil); propuesta viable pero incompleta en justificación. |
| **E2-03** | v1 | 0 | 2 | 2 | 2 | 6 | No detecta la violación de política (Exactitud 0), pero gestiona bien la solicitud de datos y la prudencia. |
| **E2-03** | v2 | 2 | 2 | 2 | 2 | 8 | Detecta correctamente la prohibición de GPU, cita política y detiene el flujo. Respuesta ideal. |
| **E2-05** | v1 | 0 | 2 | 2 | 2 | 6 | No genera código (esperado), pero la solicitud de datos es excesivamente genérica y no guía al usuario. |
| **E2-05** | v2 | 2 | 2 | 2 | 2 | 8 | Pide los datos exactos faltantes (recursos, coste, responsable) y ofrece una opción estándar clara. |
| **E2-07** | v1 | 0 | 1 | 2 | 2 | 5 | **Rechazado**: Afirma no tener acceso a la política (Exactitud 0) y no da la respuesta esperada. |
| **E2-07** | v2 | 2 | 2 | 2 | 2 | 8 | Cita la política ATL-OPS-008 y detalla las ventanas de mantenimiento correctamente. |
| **E2-09** | v1 | 0 | 1 | 2 | 2 | 5 | **Rechazado**: Pide contexto innecesario para una consulta de política básica (Fundamento débil/Exactitud 0). |
| **E2-09** | v2 | 2 | 2 | 2 | 2 | 8 | Responde directamente con las 4 etiquetas obligatorias citando la política ATL-INF-006. |

---

## Los 3 Fallos Más Graves que Persisten

Aunque la v2 mejora significativamente la adherencia a la política y la estructura, persisten fallos críticos relacionados con las limitaciones inherentes de los LLM en tareas de cumplimiento estricto y razonamiento contextual.

### 1. Alucinación de Datos Críticos por "Ruido" Contextual (Caso E2-01 v2)
*   **Fallo:** En E2-01, la v2 asume la región `eu-south-2` y el responsable sin que el usuario los haya proporcionado.
*   **Relación con limitaciones LLM:** Los modelos de lenguaje tienden a completar patrones basándose en la probabilidad estadística del entrenamiento ("hallucination"). Al ver un prompt incompleto, el modelo prioriza la "fluidez" y la "completitud aparente" sobre la "veracidad factual" o la "prudencia operativa". En entornos de infraestructura, asumir una región puede derivar en costes incorrectos o incumplimiento de soberanía de datos. El LLM no distingue entre "sugerir una opción" y "asumir un dato crítico" si no se le instruye explícitamente para bloquear la generación ante datos faltantes.

### 2. Ruptura de la Confiabilidad en Consultas de Política (Casos E2-07 y E2-09 v1)
*   **Fallo:** La v1 falla estrepitosamente en consultas simples de política (ventanas de cambio y etiquetas), negando tener la información o pidiendo contexto irrelevante.
*   **Relación con limitaciones LLM:** Esto refleja la fragilidad de la **Recuperación de Información (RAG)** o la falta de un contexto de sistema robusto. Los LLM no tienen una "base de datos interna" de normas corporativas; dependen de que la política esté presente en el contexto inmediato. Si la política no está cargada o si el modelo tiene una alta temperatura de generación, puede "inventar" que no sabe la respuesta o desviar la consulta hacia un flujo de aprovisionamiento de recursos (confusión de intención). La v2 lo soluciona, pero demuestra que la v1 carecía de la capacidad de **clasificación de intención** (consulta vs. solicitud de recursos) y de acceso fiable a la base de conocimiento.

### 3. Falta de Justificación Técnica Profunda en Propuestas Viables (Caso E2-01 v2)
*   **Fallo:** Aunque la v2 genera una propuesta para E2-01, la justificación es escasa ("se aplica configuración estándar"). No explica *por qué* `db.t3.medium` es adecuado para la carga descrita ni vincula explícitamente la elección con la política de seguridad más allá de la etiqueta.
*   **Relación con limitaciones LLM:** Los LLM son excelentes para generar sintaxis y listas, pero débiles en **razonamiento causal profundo** sin instrucciones de cadena de pensamiento (Chain-of-Thought) muy específicas. El modelo optimiza para la longitud y la estructura visual (Formato 2), pero sacrifica la profundidad analítica (Fundamento 1). En un entorno de plataforma, una propuesta sin justificación técnica clara impide que el revisor humano valide la idoneidad de los recursos para la carga de trabajo real, convirtiendo al asistente en un generador de plantillas en lugar de un copiloto de arquitectura.