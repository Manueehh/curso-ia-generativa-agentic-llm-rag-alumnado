# docs/comparativa_herramientas.md

## Parte 1: Comparativa de herramientas

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| --- | --- | --- | --- | --- |
| **Privacidad** | Alta (local) | Alta (local) | Alta (local) | Baja (externo, datos salen de la empresa) |
| **Facilidad de instalación y uso** | Media (CLI) | Alta (interfaz gráfica) | Baja (instalación técnica) | Alta (acceso inmediato) |
| **Integración desde Python** | Sí (API OpenAI compatible) | Sí (API OpenAI compatible) | Sí (API OpenAI compatible) | Sí (API OpenAI compatible) |
| **Velocidad medida** | 2.25 s (promedio) | 4.37 s (promedio) | 5.23 s (promedio) | Sin medir |
| **Licencia** | MIT | Gratuita (código cerrado) | Apache 2.0 | Propietaria (pago por uso) |
| **Coste** | 0 € | 0 € | 0 € | Variable por uso |
| **Encaje con la política de Atlántica** | Sí (uso local, sin datos confidenciales) | Sí (uso local, sin datos confidenciales) | Sí (uso local, sin datos confidenciales) | No (uso externo, datos salen de la empresa) |
| **¿Lo recomendaríais para vuestro reto?** | Sí | Sí | Sí | No |

## Parte 2: Comparativa de modelos

### Criterios de calidad

- **1**: Muy pobre. Respuesta incorrecta o inútil.
- **2**: Pobre. Respuesta incompleta o con errores graves.
- **3**: Aceptable. Respuesta correcta pero con lagunas o poco detallada.
- **4**: Buena. Respuesta correcta y clara, con buen nivel de detalle.
- **5**: Excelente. Respuesta correcta, clara, detallada y con buenas prácticas.

### Resultados de los modelos

| Modelo | Tiempo medio (s) | Tokens/s | Calidad (1-5) | Admite herramientas |
| --- | --- | --- | --- | --- |
| granite4:micro | 2.25 | 111.4 | 4 | Sí |
| gemma3:4b | 4.37 | 93.3 | 3 | No |
| qwen3:4b | 5.23 | 95.6 | 3 | Sí |

## Recomendación

**Modelo por defecto: granite4:micro**

Se recomienda `granite4:micro` como modelo por defecto para el reto, ya que cumple con los requisitos de la política de Atlántica Logística:

- Es compatible con la herramienta aprobada Ollama, que se ejecuta en servidores locales.
- Tiene soporte para herramientas, lo cual es necesario para la validación de la propuesta contra la política.
- Ofrece una buena calidad de respuesta (puntuación 4) y un buen rendimiento en velocidad (2.25 s promedio).
- No requiere acceso a Internet ni manejo de datos confidenciales, cumpliendo con la política de uso responsable de IA.

La opción `qwen3:4b` también admite herramientas, pero tiene menor calidad de respuesta (3/5) y es más lento. `gemma3:4b` tiene la mejor calidad de respuesta (3/5) pero no admite herramientas, lo cual es un requisito clave para el funcionamiento del asistente.