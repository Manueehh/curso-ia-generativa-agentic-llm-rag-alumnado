# Revisión cruzada · Práctica 5 · Arquitectura RAG

Rotación de la práctica: **1 → 2 → 3 → 1**. El Equipo 3 (R3 · PMO Copilot) **revisa al Equipo 1** (R1 · DevAssist) y **recibe la revisión del Equipo 2** (R2 · InfraPilot).

## 1. Revisión que damos al Equipo 1 · R1 DevAssist

> Borrador preparado antes de la sesión con lo que sabemos del reto R1 (fuentes: guía de estilo, arquitectura de referencia, código de `tarifas/` y procedimiento de cambios). **Antes de publicarlo hay que contrastar cada punto con su `docs/arquitectura_rag.md` y sus ADR**, y corregir o quitar lo que no aplique. Se publica también como *issue* en su repositorio.

| Tipo | Comentario |
| --- | --- |
| ✅ Acierto | *(Rellenar tras leer su arquitectura.)* Candidato: si trocean la guía de estilo y la arquitectura por secciones `##` con el título en cada trozo, las citas serán legibles y cumplirán el §3.6 de ATL-IA-003. A nosotros nos dio hit@3 = 0,73 con el troceado híbrido frente a 0,64 con trozos de tamaño fijo. |
| ⚠️ Riesgo | Candidato: **el código de `tarifas/` es información Confidencial** según la tabla de ATL-SEG-002, §2 («código fuente»). Si lo indexan, el índice hereda esa clasificación: tiene que quedarse en Faro-IA y en pgvector corporativo (ATL-ARQ-005, §4) y no puede ir a ninguna herramienta externa. Además, trocear código por caracteres o por `##` rompe las funciones; conviene trocear por función o clase, o servir el código con una herramienta de lectura de ficheros en vez de RAG. |
| ❓ Pregunta | Candidato: ¿cómo evitan que el asistente responda con una versión desfasada de la guía de estilo o del código cuando cambian? ¿Reindexan en cada commit o guardan la versión y la fecha en los metadatos de cada trozo? |

## 2. Revisión recibida del Equipo 2 · R2 InfraPilot y nuestra respuesta

> Copiad aquí literalmente los tres comentarios del Equipo 2 (o el enlace a su *issue*) y responded a cada uno con lo que cambiamos o por qué no lo cambiamos.

| Tipo | Comentario del Equipo 2 | Nuestra respuesta | Cambio realizado |
| --- | --- | --- | --- |
| ✅ Acierto | *(pendiente)* | | |
| ⚠️ Riesgo | *(pendiente)* | | |
| ❓ Pregunta | *(pendiente)* | | |

### Puntos débiles que ya conocemos

Por si el Equipo 2 los señala, o para responder si no lo hace:

1. **Conflicto temporal entre fuentes.** El informe del 20/11 dice que el sprint 22 lleva 18 de 34 puntos, y el acta del 24/11 dice 30 de 34. La recuperación prefiere el informe (E3-07 falla en las cuatro estrategias). Respuesta: el dato vivo sale de la herramienta del backlog ([ADR-002](adr/ADR-002.md)), y en la sesión 6 añadiremos preferencia por lo más reciente usando el metadato `fecha`.
2. **Dato de salud en el acta del 24/11** (motivo de la baja de la diseñadora). Es información Restringida según ATL-SEG-002, así que se sanea en la ingesta y solo se indexa «no disponible del 9 al 20 de diciembre», como ya hicimos en la práctica 3.
3. **No hay umbral de similitud fiable para abstenerse** ([ADR-003](adr/ADR-003.md)). La abstención depende del prompt y de la comprobación de citas, y se mide en cada cambio con el conjunto dorado.
