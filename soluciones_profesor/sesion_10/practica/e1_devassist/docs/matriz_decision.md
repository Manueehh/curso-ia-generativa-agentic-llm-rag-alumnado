# DevAssist · Selección tecnológica

Aislar la revisión del código y comprobar el precio antes de proponer pruebas. Los pesos expresan prioridades propuestas para Atlántica.

| Criterio | Peso | Sin framework | LangGraph | LlamaIndex |
| --- | --- | --- | --- | --- |
| Control de pasos | 0.35 | 3 | 5 | 3 |
| Trazabilidad | 0.25 | 3 | 5 | 4 |
| Simplicidad | 0.30 | 5 | 3 | 3 |
| Recuperación documental | 0.10 | 2 | 3 | 5 |
| **Total** | 1.00 | 3.50 | 4.20 | 3.45 |

Escala de 1 a 5. La solución directa reduce dependencias, aunque obliga a programar rutas y trazas.
LangGraph explicita transiciones y estado compartido con más configuración.
LlamaIndex recibe la mayor nota en recuperación por su orientación a índices y consultas.
Es una valoración de diseño. Solo se ejecutaron las dos primeras opciones.

Recomendación de proyecto final → LangGraph (4.20/5).
