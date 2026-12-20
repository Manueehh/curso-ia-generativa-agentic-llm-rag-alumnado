Encargo: tres ADR seguidos (ADR-001, ADR-002 y ADR-003), cada uno con Estado, Fecha (2026-12-15), Decisores, Contexto, Opciones consideradas (tabla con al menos dos, a favor, en contra y evidencia), Decisión y Consecuencias (positivas, negativas y qué haría revisarla).

**ADR-001 · Estrategia de troceado**
- Estado: Propuesto
- Fecha: 2026-12-15
- Decisores: Equipo R1 · DevAssist
- Contexto: El sistema de recuperación (embeddinggemma, troceado por secciones, k=3) debe decidir cómo dividir los 12 documentos en trozos. Los datos disponibles: 76 trozos por secciones (máximo ~1.000 caracteres) frente a 44 por caracteres (800 con solape de 100), que cortan tablas y apartados por la mitad.
- Opciones consideradas:
  | Opción | A favor | En contra | Evidencia |
  | --- | --- | --- | --- |
  | Por secciones (~1.000 caracteres) | Preserva la estructura lógica; no corta tablas ni apartados | 76 trozos; puede generar trozos de tamaño desigual | 12 documentos → 76 trozos |
  | Por caracteres (800 + solape 100) | Tamaño uniforme; solape reduce pérdida de contexto en bordes | Corta tablas y apartados por la mitad | 12 documentos → 44 trozos |
- Decisión: Troceado por secciones con máximo ~1.000 caracteres.
- Consecuencias:
  - Positivas: mantiene la coherencia de tablas y apartados; mejor calidad de recuperación para preguntas sobre secciones concretas.
  - Negativas: más trozos (76) y tamaños desiguales; requiere validar que ningún trozo supere el límite de contexto del modelo.
  - Revisar si: los trozos por secciones superan el límite de contexto o si la calidad de recuperación empeora respecto a la línea base.

**ADR-002 · Fuentes por RAG, contexto fijo o herramienta**
- Estado: Propuesto
- Fecha: 2026-12-15
- Decisores: Equipo R1 · DevAssist
- Contexto: El asistente debe decidir qué fuentes se recuperan por RAG, cuáles van como contexto fijo y cuáles se consultan mediante herramienta. El material disponible incluye guías de estilo, arquitectura, procedimiento de cambios y código de tarifas.
- Opciones consideradas:
  | Opción | A favor | En contra | Evidencia |
  | --- | --- | --- | --- |
  | Todo por RAG | Un único mecanismo; fácil de mantener | Contexto fijo no garantiza presencia; RAG puede omitir fuentes críticas | Prueba de concepto: k=3 recupera secciones relevantes |
  | Contexto fijo para fuentes críticas + RAG para el resto | Garantiza presencia de reglas críticas; RAG cubre el resto | Más complejo de mantener; riesgo de duplicación | Guía de estilo y arquitectura son fuentes críticas |
  | Herramienta para datos dinámicos | Consulta en tiempo real; evita desactualización | Requiere integración y permisos; no apto para reglas estáticas | Código de tarifas y tarifas calculadas son datos dinámicos |
  | Híbrido: contexto fijo para reglas, RAG para documentación, herramienta para datos dinámicos | Cubre cada tipo de fuente con el mecanismo adecuado | Mayor complejidad operativa | Material disponible: guías estáticas, código dinámico |
  | Herramienta para todo | Consulta en tiempo real | No apto para reglas estáticas; sobrecarga | No hay herramienta para reglas de estilo |
- Decisión: Híbrido: contexto fijo para reglas críticas (guía de estilo, arquitectura), RAG para documentación de referencia, herramienta para datos dinámicos (código, tarifas).
- Consecuencias:
  - Positivas: garantiza presencia de reglas críticas; RAG cubre documentación; herramienta evita desactualización de datos dinámicos.
  - Negativas: mayor complejidad operativa; riesgo de duplicación entre contexto fijo y RAG.
  - Revisar si: la calidad de recuperación por RAG empeora o si la herramienta no está disponible para datos dinámicos.

**ADR-003 · Política de abstención o permisos de los documentos**
- Estado: Propuesto
- Fecha: 2026-12-15
- Decisores: Equipo R1 · DevAssist
- Contexto: El asistente debe decidir cuándo abstenerse y qué permisos tienen los documentos. El material incluye documentos clasificados como Interno (guía de estilo, arquitectura, procedimiento de cambios) y código heredado.
- Opciones consideradas:
  | Opción | A favor | En contra | Evidencia |
  | --- | --- | --- | --- |
  | Abstención estricta: no responder si la fuente no está disponible | Evita inventar datos; respeta la clasificación | Puede ser excesivamente conservador; reduce utilidad | Material: solo datos facilitados; no inventar cifras |
  | Permisos por clasificación: solo documentos Interno accesibles | Respeta la clasificación; limita exposición | Puede excluir fuentes necesarias | Guía de estilo, arquitectura y procedimiento de cambios son Interno |
  | Abstención + permisos por clasificación | Combina abstención estricta con control de acceso | Más complejo de implementar | Material: clasificación Interno en todos los documentos |
  | Sin abstención: responder con lo que haya | Máxima utilidad | Riesgo de inventar datos; viola la clasificación | Material: no inventar cifras, mediciones ni normas |
- Decisión: Abstención estricta + permisos por clasificación: solo documentos Interno accesibles; abstenerse si la fuente no está disponible o no está autorizada.
- Consecuencias:
  - Positivas: evita inventar datos; respeta la clasificación; limita exposición.
  - Negativas: puede ser excesivamente conservador; reduce utilidad en casos ambiguos.
  - Revisar si: la abstención estricta bloquea respuestas válidas o si la clasificación de documentos cambia.