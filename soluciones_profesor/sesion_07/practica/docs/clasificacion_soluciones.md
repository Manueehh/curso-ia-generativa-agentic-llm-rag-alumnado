# Clasificación de soluciones

| N.º | Situación | Sistema | Patrón del §7.4 | Justificación |
| --- | --- | --- | --- | --- |
| 1 | Dudas sobre teletrabajo | Chatbot con RAG | Recuperar y responder | Cada consulta se resuelve buscando en la política vigente y citando la sección aplicable. |
| 2 | Informe semanal desde las actas | Workflow | Encadenamiento | El calendario y la plantilla permiten fijar de antemano la extracción, el resumen y la composición. |
| 3 | Fallo intermitente del pipeline de Faro | Agente | Agente con herramientas | Cada hallazgo determina qué registro, cambio o documento conviene consultar a continuación. |
| 4 | Clasificar y derivar correos de clientes | Workflow | Enrutador | La categoría determina un destino predefinido y los casos ambiguos van a revisión. |
| 5 | Petición de entorno con posibles excepciones | Workflow | Enrutador y validaciones | Las tres condiciones conocidas permiten ramas explícitas para pedir datos, rechazar, solicitar CAB o continuar. |
| 6 | Traducir la guía de estilo | Workflow de un paso | Prompt único | La guía completa es la entrada y una sola tarea de traducción produce el borrador. |
| 7 | Revisión de una merge request desde tres perspectivas | Workflow | Paralelización | Las tres revisiones son independientes y sus observaciones se consolidan al final. |
| 8 | Historia de usuario que cumpla la DoR | Workflow | Evaluador-optimizador | La definición de preparado permite evaluar, corregir y limitar el número de intentos. |

El caso 5 presupone reglas de política y criterios de escalado conocidos. Los requisitos del caso 3 dependen de la evidencia que aparezca durante el diagnóstico.
