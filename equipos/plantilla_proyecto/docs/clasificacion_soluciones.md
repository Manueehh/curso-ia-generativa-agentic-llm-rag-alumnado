# Clasificación de soluciones · Práctica 7

Se elige la solución más simple que resuelve el caso; los agentes se reservan para tareas cuyo camino
depende de lo que se encuentre o de datos que falten.

| N.º | Solución | Patrón | Justificación |
| --- | --- | --- | --- |
| 1 | Chatbot con RAG | Recuperación y respuesta con citas | La política es conocimiento estable y la interacción consiste en responder preguntas; no hace falta ejecutar acciones. |
| 2 | Workflow | Encadenamiento: extraer acta → completar plantilla → validar estructura | El calendario y el formato son fijos, así que los pasos deben ser reproducibles cada viernes. |
| 3 | Agente con herramientas | ReAct de investigación con límite de pasos | La causa es desconocida y requiere alternar entre registros, cambios y documentación según los hallazgos. |
| 4 | Workflow | Enrutador de correo por categoría | La tarea se reduce a clasificar cada correo y dirigirlo por una ruta conocida; no necesita planificación abierta. |
| 5 | Agente con herramientas | ReAct con aclaraciones y validación determinista | La petición puede estar incompleta y el camino varía; cualquier registro o cambio queda sujeto a aprobación humana del CAB. |
| 6 | Workflow | Encadenamiento: cargar guía → traducir → revisar terminología | Es una transformación de un documento conocido con pasos fijos; RAG conversacional no aporta valor y un agente sería excesivo. |
| 7 | Workflow | Paralelización de revisiones (estilo, seguridad y pruebas) y síntesis | Las tres perspectivas son conocidas y pueden ejecutarse en paralelo antes de combinar observaciones. |
| 8 | Workflow | Evaluador-optimizador con criterio de salida explícito | La generación y la revisión se repiten contra una definición de preparado estable, hasta cumplirla o alcanzar un límite. |
