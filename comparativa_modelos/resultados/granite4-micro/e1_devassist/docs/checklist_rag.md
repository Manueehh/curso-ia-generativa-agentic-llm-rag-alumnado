# Criterio, Valor, Umbral y ¿Cumple?

| Criterio               | Valor | Umbral | ¿Cumple? | Justificación                                                                 | Causa y Acción Prevista |
|------------------------|-------|--------|---------|-----------------------------------------------------------------------------|------------------------|
| Recuperación de Preguntas | 92.9% | ≥ 85%  | Sí      | La recuperación de preguntas es un indicador de eficiencia en la búsqueda de información, superando el umbral requerido. | No aplicable. |
| Respuesta Correcta      | 57.1% | ≥ 80%  | No     | La tasa de respuesta correcta está por debajo del umbral establecido, lo que indica una necesidad de mejorar la precisión en las respuestas. | Mejorar la precisión en las respuestas mediante actualización de conocimientos y revisión de documentación. |
| Cita Correcta          | 50.0% | ≥ 80%  | No     | La tasa de citas correctas es inferior al umbral, lo que sugiere que las respuestas pueden no estar completamente fundamentadas en la documentación. | Asegurar que las respuestas estén respaldadas por la documentación y guías disponibles. |
| Abstención Correcta    | 80.0% | 100%   | No     | Aunque la abstención correcta está cerca del umbral máximo, no alcanza el 100%, lo que indica que hay espacio para mejorar en la precisión de las respuestas en casos específicos. | Aumentar la precisión en las respuestas de abstención mediante revisión de casos específicos y actualización de conocimientos. |
| Fallos                 | -     | -      | -       | Las preguntas sin respuesta correcta o con respuestas incorrectas indican áreas críticas que requieren atención. | - |

### Detalles de las Fallos

1. **¿Puedo guardar un precio en un número con decimales normal de Python?**
   - **Esperada:** No: los importes nunca se representan con float, se usa decimal.Decimal
   - **Obtenida:** No consta en la documentación.
   - **Causa:** Falta de documentación oficial que acredite la recomendación.
   - **Acción Prevista:** Actualizar la documentación para incluir la recomendación de usar `decimal.Decimal` para representar importes.

2. **¿Cómo dejo trazas en lugar de sacar mensajes por pantalla en producción?**
   - **Esperada:** Con logging y logger = logging.getLogger(__name__); print está prohibido
   - **Obtenida:** No consta en la documentación.
   - **Causa:** No hay una guía oficial que especifique el uso de logging en lugar de `print`.
   - **Acción Prevista:** Crear una guía que explique el uso de logging para la gestión de trazas en producción.

3. **¿Mi servicio puede conectarse directamente a la API de un proveedor de modelos de lenguaje?**
   - **Esperada:** No: solo a través de la pasarela de Faro-IA
   - **Obtenida:** No consta en la documentación.
   - **Causa:** No hay una referencia oficial que indique la restricción de conectarse directamente a la API.
   - **Acción Prevista:** Actualizar la documentación para incluir la restricción de conectarse solo a través de la pasarela de Faro-IA.

4. **Se me ha colado un token en un commit, ¿qué hago?**
   - **Esperada:** Revocarlo de inmediato; los secretos van en el gestor de secretos
   - **Obtenida:** No consta en la documentación.
   - **Causa:** No hay una guía oficial que describa el procedimiento de revocación de tokens colados.
   - **Acción Prevista:** Crear una guía que detalle el proceso de revocación y almacenamiento seguro de secretos.

5. **¿Qué reglas de ruff exige ATL-DES-004?**
   - **Esperada:** E, F, I, B y UP
   - **Obtenida:** No consta en la documentación.
   - **Causa:** No hay una referencia oficial que especifique las reglas requeridas por ATL-DES-004.
   - **Acción Prevista:** Investigar y documentar las reglas específicas exigidas por ATL-DES-004.

6. **¿Se redondea con ROUND_HALF_UP o con ROUND_HALF_EVEN?**
   - **Esperada:** ROUND_HALF_UP, a 2 decimales y solo al final del cálculo
   - **Obtenida:** Se redondea con `ROUND_HALF_UP`. [1]
   - **Causa:** No hay una discrepancia en la documentación, pero es importante confirmar la práctica.
   - **Acción Prevista:** Asegurar que se siga el redondeo `ROUND_HALF_UP` en todos los casos.

7. **¿Cuál es el ORM estándar, SQLAlchemy o el de Django?**
   - **Esperada:** Null
   - **Obtenida:** [1] El ORM estándar es FastAPI.
   - **Causa:** La información no estaba clara en la documentación.
   - **Acción Prevista:** Actualizar la documentación para aclarar que el ORM estándar es FastAPI.