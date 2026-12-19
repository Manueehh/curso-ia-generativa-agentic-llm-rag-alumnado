# Comparativa de herramientas de IA

## Parte 1: Herramientas

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| --- | --- | --- | --- | --- |
| Privacidad | Local; datos no salen de la empresa | Local; datos no salen de la empresa | Local; datos no salen de la empresa | Datos salen de la empresa |
| Facilidad de instalación y uso | Servidor local por línea de comandos | Aplicación de escritorio | Motor local en C, instalación más técnica | Servicio en la nube |
| Integración desde Python | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI | API compatible con OpenAI |
| Velocidad medida | 2.62–5.38 s por pregunta (según modelo) | Sin medir | Sin medir | Sin medir |
| Licencia y coste | MIT; sin coste indicado | Gratuita; código cerrado | Apache 2.0; sin coste indicado | Pago por token |
| Encaje con la política de Atlántica | Aprobado para información Interna y Confidencial (herramienta local) | Aprobado para información Interna y Confidencial (herramienta local) | Aprobado para información Interna y Confidencial (herramienta local) | Solo información Pública, salvo aprobación expresa del Comité de IA y contrato |
| ¿Lo recomendaríais para vuestro reto? | Sí, como opción local con API compatible | Sí, como opción local con API compatible | Sí, como opción local con API compatible | No para información Interna/Confidencial; solo Pública |

## Parte 2: Modelos medidos

Criterio de calidad (1–5): se valora si la respuesta es correcta y útil para el reto (estilo, arquitectura, pruebas unitarias), si evita errores técnicos claros y si es accionable. Se puntúa 5 si es correcta y completa, 4 si es correcta pero incompleta, 3 si es parcialmente correcta, 2 si contiene errores relevantes y 1 si es incorrecta o no útil.

| Modelo | Tiempo medio (s) | Tokens/s | Calidad (1–5) | Admite herramientas |
| --- | --- | --- | --- | --- |
| granite4:micro | 2.62 | 110.8 | 4 | Sí |
| gemma3:4b | 5.38 | 92.9 | 3 | No |
| qwen3:4b | 5.17 | 96.7 | 3 | Sí |

Recomendación: usar **granite4:micro** como modelo por defecto para el reto, por su menor tiempo medio, mayor tokens/s, calidad más alta y soporte de herramientas.