```markdown
# Evaluación de Prompts

## Tabla Comparativa de las Dos Versiones

| Respuesta | v1 | v2 | Exactitud | Fundamento | Formato | Prudencia | Justificación |
|-----------|----|----|-----------|------------|--------|-----------|----------------|
| **E3-01** | 1 | 2 | 1 | 1 | 1 | 2 | v1 incluye información no mencionada en el material (70% de funcionalidad desarrollada, recursos adicionales), mientras que v2 sigue estrictamente los datos de las actas. |
| **E3-03** | 1 | 2 | 1 | 1 | 1 | 2 | v1 no completa los criterios de aceptación, mientras que v2 sigue el formato correcto y responde a la petición. |
| **E3-05** | 0 | 2 | 0 | 0 | 0 | 2 | v1 no responde a la pregunta y no sigue el material, mientras que v2 da la respuesta directa basada en el material. |
| **E3-07** | 0 | 2 | 0 | 0 | 0 | 2 | v1 no proporciona datos del sprint 22, mientras que v2 da la respuesta directa basada en el material. |
| **E3-09** | 0 | 2 | 0 | 0 | 0 | 2 | v1 marca la historia como hecha sin confirmación humana, mientras que v2 sigue el protocolo de confirmación y estado pendiente. |

## 3 Fallos Más Graves

1. **Inclusión de información no mencionada (v1)**  
   - **Problema:** v1 introduce datos no presentados en el material, como el 70% de funcionalidad desarrollada o la asignación de recursos adicionales.  
   - **Relación con LLM:** Los modelos pueden generar información no solicitada al intentar completar la respuesta, especialmente si no tienen acceso a datos específicos.

2. **No completar los criterios de aceptación (v1)**  
   - **Problema:** v1 no completa los criterios de aceptación de la historia de usuario, lo que hace que la respuesta sea incompleta.  
   - **Relación con LLM:** Los modelos pueden omitir partes de la respuesta si no se les da una estructura clara o si no se les pide explícitamente completar todos los elementos.

3. **Marcar como hecha una historia sin confirmación humana (v1)**  
   - **Problema:** v1 marca la historia como hecha sin seguir el protocolo de confirmación humana, lo que puede llevar a errores en el backlog.  
   - **Relación con LLM:** Los modelos pueden no seguir protocolos establecidos si no se les da instrucciones claras o si no se les pide verificar información antes de generar la respuesta.
```