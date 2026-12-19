# docs/comparativa_herramientas.md

## Parte 1: Comparativa de herramientas

| Característica                  | Ollama         | LM Studio      | Colibri        | Servicio en la nube |
|-------------------------------|----------------|----------------|----------------|---------------------|
| **Privacidad**                | Alta (local)   | Alta (local)   | Alta (local)   | Baja (externo)      |
| **Facilidad de instalación y uso** | Media          | Alta           | Baja (técnica) | Muy alta (sin instalar) |
| **Integración desde Python**  | Sí (API OpenAI) | Sí (API OpenAI) | Sí (API OpenAI) | Sí (API OpenAI)     |
| **Velocidad medida**          | 1.97 s         | 3.42 s         | 5.10 s         | Sin medir           |
| **Licencia**                  | MIT            | Propietaria    | Apache 2.0     | Propietaria         |
| **Coste**                     | 0              | 0              | 0              | Variable (por token) |
| **Encaje con la política de Atlántica** | Alto           | Alto           | Alto           | Bajo                |
| **¿Lo recomendaríais para vuestro reto?** | Sí             | Sí             | No             | No                  |

## Parte 2: Comparativa de modelos

### Criterio de calidad (1 a 5):
- **1**: Respuesta incorrecta o inútil
- **2**: Respuesta parcial o con errores
- **3**: Respuesta correcta pero con lagunas
- **4**: Respuesta correcta y clara
- **5**: Respuesta correcta, clara y completa

| Modelo         | Tiempo medio (s) | Tokens/s | Calidad (1-5) | Admite herramientas |
|----------------|------------------|----------|---------------|---------------------|
| granite4:micro | 1.97             | 110.0    | 4             | Sí                  |
| gemma3:4b      | 3.42             | 93.2     | 4             | No                  |
| qwen3:4b       | 5.10             | 98.0     | 3             | Sí                  |

## Recomendación

**Modelo por defecto: granite4:micro**

**Justificación:** Este modelo ofrece el mejor equilibrio entre velocidad, calidad y compatibilidad con las herramientas. Cumple con los requisitos de privacidad establecidos en la política de Atlántica, es compatible con herramientas y presenta una calidad de respuesta alta. Aunque tiene un tiempo medio ligeramente superior al de gemma3:4b, su capacidad de integración con herramientas y su rendimiento en tokens por segundo lo convierten en la opción más adecuada para el reto planteado.