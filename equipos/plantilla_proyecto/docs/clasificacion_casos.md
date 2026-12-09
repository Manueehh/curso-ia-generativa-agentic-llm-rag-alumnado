# Clasificación de casos de uso · R3 · PMO Copilot

Seis casos de uso de gestión de proyectos TI en Atlántica Logística, clasificados con la ficha del ejercicio 1 y contrastados con el modelo (código del ejercicio 2).

Paradigmas posibles: `reglas_optimizacion`, `ml_supervisado`, `ml_no_supervisado`, `deep_learning_vision`, `ia_generativa`, `agente`.

## Casos

| Caso | Descripción |
| --- | --- |
| P1 | Predecir qué proyectos en curso van a incumplir su próximo hito, a partir del histórico de 120 proyectos cerrados (avance, horas imputadas, cambios de alcance, rotación del equipo y si cumplieron o no). |
| P2 | Asignar las tareas del sprint a las personas del equipo respetando su disponibilidad, sus habilidades y la capacidad máxima de cada una, minimizando el retraso total. |
| P3 | Agrupar las 3.000 incidencias y riesgos registrados en los proyectos de los dos últimos años para descubrir problemas recurrentes, sin categorías definidas de antemano. |
| P4 | Redactar el informe de estado semanal de cada proyecto para dirección a partir del backlog, las actas de la semana y los indicadores de avance. |
| P5 | Digitalizar las fotos de las pizarras kanban y de los diagramas dibujados a mano en las reuniones presenciales, extrayendo las tarjetas y su columna (pendiente, en curso, hecho). |
| P6 | Tras cada reunión, leer el acta, crear las historias de usuario en el gestor de backlog, asignar responsables y fechas, y avisar por correo a cada persona de lo que tiene pendiente. |

## Ficha del equipo

| Caso | Paradigma | Tipo de modelo | Justificación (datos, coste y riesgo) | Riesgo si se equivoca | ¿Supervisión humana? |
| --- | --- | --- | --- | --- | --- |
| P1 | `ml_supervisado` | Clasificación binaria con gradient boosting | Hay histórico etiquetado (cumplió / no cumplió), así que se aprende de ejemplos. Coste bajo de entrenar y explicar con SHAP. | **Medio**: un falso negativo deja un proyecto en riesgo sin vigilar; un falso positivo solo genera una revisión de más. | **Sí**: es una alerta para el PMO, no una decisión. |
| P2 | `reglas_optimizacion` | Programación entera (solver de restricciones) | Las reglas son explícitas (disponibilidad, habilidades, capacidad) y el objetivo es claro. No hace falta aprender de datos y el resultado es óptimo y auditable. | **Medio**: un mal reparto sobrecarga a personas o retrasa el sprint, pero se ve enseguida. | **Sí**: el jefe de proyecto valida la propuesta antes de publicarla. |
| P3 | `ml_no_supervisado` | Embeddings de texto + clustering (k-means o HDBSCAN) | No hay etiquetas y se quiere descubrir grupos. Los embeddings convierten el texto libre en vectores y el clustering los agrupa con coste bajo. | **Bajo**: es análisis exploratorio; un grupo mal formado no tiene consecuencias directas. | **No** para agrupar; sí para poner nombre a los grupos e interpretarlos. |
| P4 | `ia_generativa` | LLM con RAG sobre backlog y actas | La salida es texto nuevo que resume varias fuentes; recuperar los datos reales reduce las alucinaciones. Coste moderado por llamada. | **Alto**: un dato inventado (fecha, porcentaje de avance) llega a dirección y puede provocar malas decisiones. | **Sí**: el jefe de proyecto revisa y firma el informe. |
| P5 | `deep_learning_vision` | OCR + detección de objetos (CNN) | La entrada son imágenes y hay que localizar tarjetas y leer texto manuscrito, que es el terreno de las redes de visión. | **Medio**: una tarjeta mal leída o en la columna equivocada falsea el estado del proyecto. | **Sí**: confirmación rápida del resultado antes de volcarlo al backlog. |
| P6 | `agente` | LLM con herramientas (tool calling) sobre gestor de backlog y correo | No basta con generar texto: debe encadenar pasos y actuar sobre sistemas externos (crear historias, asignar, enviar correos). | **Alto**: acciones con efectos reales; una asignación o un correo erróneo afecta a personas y es difícil de deshacer. | **Sí**: aprobación humana antes de crear historias y enviar correos. |

**Resumen:** 1 supervisado, 1 reglas y optimización, 1 no supervisado, 1 visión, 1 IA generativa y 1 agente.

## Clasificación del modelo

Modelo: `granite4:micro`, temperatura 0, con `clasificar_con_llm` del ejercicio 2 (script `clasificar_casos.py` de la sesión 1).

| Caso | Equipo | Modelo | Tipo de modelo (modelo) | ¿Coincide? |
| --- | --- | --- | --- | --- |
| P1 | `ml_supervisado` | `ml_supervisado` | regresión logística | Sí |
| P2 | `reglas_optimizacion` | `reglas_optimizacion` | algoritmo de optimización combinatoria | Sí |
| P3 | `ml_no_supervisado` | `ml_no_supervisado` | clustering | Sí |
| P4 | `ia_generativa` | `ml_no_supervisado` | clustering | **No** |
| P5 | `deep_learning_vision` | `deep_learning_vision` | clasificador de imágenes | Sí |
| P6 | `agente` | `reglas_optimizacion` | lógica regresiva | **No** |

Coincidencias: **4 de 6 (66,7 %)**. Discrepancias en P4 y P6.

## Discrepancias con el modelo

### P4 · Informe de estado semanal: `ia_generativa` (equipo) frente a `ml_no_supervisado` (modelo)

- **Qué dice cada uno:** nosotros, un LLM con RAG que redacta el informe; el modelo, clustering para «agrupar las tareas de cada proyecto e identificar patrones de avance».
- **Por qué creemos que el modelo eligió eso:** su justificación describe otra tarea. Se quedó con la parte de los datos de entrada (backlog, actas, indicadores) y la convirtió en un problema de análisis, ignorando el verbo principal, «redactar». La salida pedida es un texto para dirección, y un clustering no produce texto: como mucho daría grupos de tareas que alguien tendría que seguir resumiendo a mano.
- **Qué dato decide entre los dos:** el tipo de salida. Si es texto libre nuevo, es IA generativa; si fueran grupos o categorías, sería no supervisado.
- **Coste y riesgo de cada opción:** el clustering es barato, pero no resuelve el caso. El LLM resuelve el caso con un coste moderado por llamada, a cambio de un riesgo alto de alucinación (fechas o porcentajes inventados), que mitigamos con RAG sobre los datos reales y la revisión del jefe de proyecto.
- **Decisión final:** **mantenemos `ia_generativa`**. Del modelo rescatamos una idea: agrupar las tareas por estado antes de pasárselas al LLM puede dar un contexto más ordenado y un informe mejor estructurado.

### P6 · Acta a historias, asignación y correos: `agente` (equipo) frente a `reglas_optimizacion` (modelo)

- **Qué dice cada uno:** nosotros, un agente (LLM con herramientas); el modelo, reglas y optimización, con un tipo de modelo, «lógica regresiva», que no existe.
- **Por qué creemos que el modelo eligió eso:** se fijó en «asignar responsables», que se parece a P2, y pasó por alto dos cosas. La entrada es un acta en texto libre, que unas reglas fijas no saben interpretar. Y el caso exige actuar sobre otros sistemas: crear historias, asignar y enviar correos. Además, el término inventado es en sí una alucinación: el modelo rellena con una etiqueta plausible cuando no sabe, justo el riesgo de la categoría `alucinacion` de nuestra matriz.
- **Qué dato decide entre los dos:** si el sistema solo decide o también actúa. Encadenar pasos y ejecutar acciones en herramientas externas es lo que define un agente.
- **Coste y riesgo de cada opción:** las reglas son baratas y deterministas, pero no entienden el acta. El agente cubre el caso entero, con un coste mayor y un riesgo alto por tener efectos reales, que obliga a pedir aprobación humana antes de cada acción.
- **Decisión final:** **mantenemos `agente`**, pero el modelo tiene parte de razón en el paso de asignar. Lo diseñaremos como híbrido: el agente extrae las tareas del acta y llama a una herramienta de asignación basada en reglas (disponibilidad y responsable por área), que es más predecible y auditable que dejar que el LLM decida a quién asignar.

### Diferencias en el tipo de modelo, aunque coincida el paradigma

- **P1:** el modelo propone regresión logística y nosotros gradient boosting. Ambos son válidos: la regresión logística es más explicable y sirve de modelo base; el gradient boosting suele captar mejor las interacciones entre variables (rotación del equipo junto con cambios de alcance). Empezaríamos por la logística y compararíamos.
- **P5:** el modelo dice «clasificador de imágenes», pero clasificar la foto entera no basta: hay que localizar cada tarjeta, leer su texto y saber en qué columna está. Hace falta detección de objetos más OCR. Coincide el paradigma, pero el tipo de modelo propuesto no resolvería el caso.

### Patrón de los fallos

Los dos errores del modelo tienen la misma forma: se agarró a un verbo secundario del enunciado («agrupar» en P4, «asignar» en P6) en lugar de mirar qué salida se pide, y en los dos casos descartó los paradigmas más recientes (IA generativa y agente) a favor de técnicas clásicas. Con un modelo pequeño como `granite4:micro` es esperable. Para mejorarlo, añadiríamos al prompt una definición de cada paradigma con su criterio de decisión (qué entra, qué sale, si actúa sobre sistemas) y uno o dos ejemplos resueltos, y probaríamos con un modelo mayor.

## Conclusiones

- El modelo acierta en los paradigmas clásicos con señales claras en el enunciado: histórico etiquetado (P1), restricciones y objetivo (P2), agrupar sin etiquetas (P3) e imágenes (P5).
- Falla de forma sistemática al distinguir IA generativa y agentes de las técnicas clásicas, y llega a inventar nombres de técnicas. Su clasificación sirve como segunda opinión, no como decisión.
- Aunque coincida el paradigma, el tipo de modelo hay que revisarlo (P5).
- Los casos con acciones sobre sistemas o información para dirección (P4, P6) nunca deberían funcionar sin supervisión humana; P3 sí puede automatizarse.
