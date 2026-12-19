docs/comparativa_herramientas.md

| Herramienta         | Privacidad | Facilidad de instalación y uso | Integración desde Python | Velocidad medida | Licencia | Encaje con la política de Atlántica | ¿Lo recomendaríais para vuestro reto? |
|---------------------|------------|-------------------------------|--------------------------|------------------|----------|------------------------------------|----------------------------------------|
| **Ollama**          | Alta       | Alta                          | Alta                     | 1.97 s           | MIT      | Alta                              | Sí                                     |
| **LM Studio**       | Alta       | Alta                          | Alta                     | sin medir        | Código cerrado | Alta                              | Sí                                     |
| **Colibri**         | Alta       | Baja                          | Alta                     | sin medir        | Apache 2.0 | Alta                              | No                                     |
| **Servicio en la nube** | Baja     | Baja                          | Alta                     | sin medir        | Pago por token | Baja                              | No                                     |

| Modelo              | Tiempo medio (s) | Tokens por segundo | Calidad (1-5) | Admite herramientas |
|--------------------|------------------|-------------------|---------------|--------------------|
| **granite4:micro** | 1.97             | 110.0             | 4             | Sí                |
| **gemma3:4b**      | 3.42             | 93.2              | 3             | No                |
| **qwen3:4b**       | 5.1              | 98.0              | 2             | Sí                |

**Criterio de calidad:** La calidad se evaluó basándose en la precisión, coherencia y utilidad de las respuestas generadas. Las respuestas que se ajustaban mejor a los requisitos del reto (como la redacción de historias de usuario, cálculo de riesgos, etc.) recibieron una puntuación más alta.

**Recomendación del modelo por defecto:** Se recomienda **granite4:micro** como modelo por defecto. Este modelo ofrece un equilibrio adecuado entre velocidad, calidad y compatibilidad con herramientas, lo cual es esencial para el reto de automatización de actas de reunión y generación de historias de usuario. Además, su licencia MIT y su encaje con la política de Atlántica lo hacen una opción segura y eficiente.