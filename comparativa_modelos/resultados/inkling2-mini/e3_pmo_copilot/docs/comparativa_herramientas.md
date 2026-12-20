# Comparativa de herramientas de IA

## Parte 1: Herramientas

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
|---|---|---|---|---|
| Privacidad | Local | Local | Local | Datos salen de la empresa |
| Facilidad de instalación y uso | Servidor local por línea de comandos | Aplicación de escritorio | Instalación más técnica | Servicio en la nube |
| Integración desde Python | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI |
| Velocidad medida | 1.97–5.1 s medio (según modelo) | sin medir | sin medir | sin medir |
| Licencia y coste | MIT, local | Gratuita, código cerrado | Apache 2.0 | Pago por token |
| Encaje con la política de Atlántica | Encaja: local, no sale de la empresa | Encaja: local, no sale de la empresa | Encaja: local, no sale de la empresa | Solo con información Pública o aprobación expresa del Comité de IA |
| ¿Lo recomendaríais para vuestro reto? | Sí | Sí | Sí | No para datos Internos/Confidenciales |

## Parte 2: Modelos medidos

Criterio de calidad (1–5): se puntúa la utilidad y corrección de la respuesta según el material, considerando si responde en español, si es coherente con la pregunta, si evita errores factuales y si cumple el formato pedido.

| Modelo | Tiempo medio | Tokens/s | Calidad (1–5) | Admite herramientas |
|---|---|---|---|---|
| granite4:micro | 1.97 s | 110.0 | 3 | Sí |
| gemma3:4b | 3.42 s | 93.2 | 3 | No |
| qwen3:4b | 5.1 s | 98.0 | 2 | Sí |

Recomendación: granite4:micro como modelo por defecto. Es el más rápido (1.97 s), genera más tokens por segundo (110.0), admite herramientas y sus respuestas son coherentes y útiles, aunque algunas quedan truncadas o imprecisas (p. ej., la historia de usuario usa un nombre genérico y la definición de preparado/hecho es incompleta). gemma3:4b es una alternativa razonable pero más lenta y sin soporte de herramientas; qwen3:4b es el más lento y sus respuestas son más largas y menos directas.