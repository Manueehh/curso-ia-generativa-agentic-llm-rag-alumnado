docs/comparativa_herramientas.md

# Comparativa de herramientas de IA

## Parte 1: Herramientas

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| --- | --- | --- | --- | --- |
| Privacidad | Local; los datos no salen de la máquina | Local; los datos no salen de la máquina | Local; los datos no salen de la máquina | Los datos salen de la empresa |
| Facilidad de instalación y uso | Servidor local por línea de comandos; API compatible con OpenAI | Aplicación de escritorio; servidor local compatible con OpenAI; gratuita | Motor local en C para modelos MoE grandes; lee los expertos del disco; API compatible con OpenAI; instalación más técnica | Servicio en la nube; pago por token |
| Integración desde Python | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI (no especificada en el material) |
| Velocidad medida | 2.25–5.23 s medio; 93.3–111.4 tokens/s (según modelo) | Sin medir | Sin medir | Sin medir |
| Licencia y coste | MIT; sin coste de servicio (local) | Código cerrado; gratuita | Apache 2.0; sin coste de servicio (local) | Pago por token |
| Encaje con la política de Atlántica | Encaja: herramienta local, no envía datos fuera de la empresa | Encaja: herramienta local, no envía datos fuera de la empresa | Encaja: herramienta local, no envía datos fuera de la empresa | No encaja para información Interna/Confidencial; solo Pública o con aprobación expresa del Comité de IA y contrato |
| ¿Lo recomendaríais para vuestro reto? | Sí | Sí | Sí, si se prioriza MoE grande y se acepta instalación técnica | No para datos internos; solo si el caso de uso es público o aprobado |

## Parte 2: Modelos medidos (Ollama)

Criterio de calidad (1–5): se puntúa según la corrección y utilidad de las respuestas del material, sin inventar métricas externas. 5 = respuesta correcta y completa; 4 = correcta con detalle suficiente; 3 = parcial o con errores menores; 2 = incompleta o con errores relevantes; 1 = incorrecta o inutilizable.

| Modelo | Tiempo medio (s) | Tokens/s | Calidad (1–5) | Admite herramientas |
| --- | --- | --- | --- | --- |
| granite4:micro | 2.25 | 111.4 | 4 | Sí |
| gemma3:4b | 4.37 | 93.3 | 2 | No |
| qwen3:4b | 5.23 | 95.6 | 3 | Sí |

Notas de calidad:
- granite4:micro: respuestas correctas y útiles (etiquetas, Terraform, Multi-AZ, puerto 22, suma 187 €).
- gemma3:4b: suma incorrecta (177 €), Terraform con `force_destroy = true` y política opcional, respuestas largas pero con errores relevantes.
- qwen3:4b: respuestas largas y en parte correctas, pero con razonamiento visible y sin cierre claro; suma correcta en el material (177 €) pero incompleta/truncada.

Recomendación del modelo por defecto: granite4:micro. Es el más rápido (2.25 s), con mayor throughput (111.4 tokens/s), admite herramientas y da respuestas correctas y útiles en el material. qwen3:4b es alternativa si se necesita razonamiento más largo, pero es más lento y menos claro. gemma3:4b no se recomienda por su error de suma y su falta de soporte de herramientas.