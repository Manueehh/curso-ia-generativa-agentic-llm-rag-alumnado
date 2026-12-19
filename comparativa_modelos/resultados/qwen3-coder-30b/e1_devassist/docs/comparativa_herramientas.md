# docs/comparativa_herramientas.md

## Parte 1: Comparativa de herramientas

| Característica                  | Ollama         | LM Studio      | Colibri        | Servicio en la nube |
|-------------------------------|----------------|----------------|----------------|---------------------|
| **Privacidad**                | Alta (local)   | Alta (local)   | Alta (local)   | Baja (externo)      |
| **Facilidad de instalación y uso** | Media (CLI)    | Alta (GUI)     | Baja (técnica) | Muy alta (acceso)   |
| **Integración desde Python**  | Sí (API OpenAI) | Sí (API OpenAI) | Sí (API OpenAI) | Sí (API OpenAI)     |
| **Velocidad medida**          | 2.62 s         | 5.38 s         | 5.17 s         | Sin medir           |
| **Licencia**                  | MIT            | Gratuita (cerrada) | Apache 2.0     | Propietaria         |
| **Coste**                     | 0 €            | 0 €            | 0 €            | Por uso             |
| **Encaje con la política de Atlántica** | Sí (cumple requisitos de privacidad) | Sí (cumple requisitos de privacidad) | Sí (cumple requisitos de privacidad) | No (riesgo de datos confidenciales) |
| **¿Lo recomendaríais para vuestro reto?** | Sí             | Sí             | Sí             | No                  |

## Parte 2: Comparativa de modelos

### Criterio de calidad (1 a 5):
- **1**: Respuesta incorrecta o inútil.
- **2**: Respuesta parcial o con errores.
- **3**: Respuesta correcta pero con lagunas.
- **4**: Respuesta clara, precisa y útil.
- **5**: Respuesta excelente, completa y bien estructurada.

### Resultados de los modelos medidos

| Modelo         | Tiempo medio (s) | Tokens/s | Calidad (1-5) | Admite herramientas |
|----------------|------------------|----------|---------------|---------------------|
| granite4:micro | 2.62             | 110.8    | 4             | Sí                  |
| gemma3:4b      | 5.38             | 92.9     | 3             | No                  |
| qwen3:4b       | 5.17             | 96.7     | 3             | Sí                  |

## Recomendación

Se recomienda **granite4:micro** como modelo por defecto, debido a su mejor rendimiento en velocidad y tokens por segundo, además de su capacidad para usar herramientas, lo cual es útil para el contexto del reto. Aunque su calidad es de 4, es suficiente para las tareas de revisión de código y generación de pruebas unitarias, y su rendimiento lo hace adecuado para uso en entornos de desarrollo.