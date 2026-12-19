# Comparativa de Herramientas

## Opciones Disponibles

| Herramienta       | Privacidad | Facilidad de instalación y uso | Integración desde Python | Velocidad medida | Licencia y coste | Encaje con la política de Atlántica | ¿Recomendaríais? |
|-------------------|------------|------------------------------|--------------------------|------------------|-----------------|-----------------------------------|-----------------|
| Ollama            | Privacidad  | Fácil (CLI)                  | API                      | Sin medir       | MIT             | Sí                                | Sí             |
| LM Studio         | Privacidad  | Fácil (GUI)                  | API                      | Sin medir       | Libre           | Sí                                | Sí             |
| Colibri           | Privacidad  | Más técnica (instalación)     | API                      | Sin medir       | Apache 2.0      | Sí                                | Sí             |
| Servicio en la nube | Privacidad | Fácil (web)                  | API                      | Sin medir       | Pago por token  | Sí                                | Depende        |

## Evaluación de Modelos

| Modelo       | Tiempo medio (s) | Tokens/s | Calidad (1-5) | Admite herramientas | Recomendación |
|--------------|-----------------|----------|---------------|--------------------|---------------|
| granite4:micro | 2.62           | 110.8   | 4             | Sí                 | Útil para tareas rápidas y precisas |
| gemma3:4b     | 5.38           | 92.9    | 4             | No                 | Bueno para tareas más complejas, pero más lento |
| qwen3:4b      | 5.17           | 96.7    | 4             | Sí                 | Óptimo para necesidades avanzadas de precisión |

## Recomendación

Para el reto, **recomendaría usar el modelo `granite4:micro`** por su buen equilibrio entre velocidad y calidad, y su capacidad de admitir herramientas, lo cual es crucial para la integración con la política de Atlántica. Aunque los modelos `gemma3:4b` y `qwen3:4b` también ofrecen buenas calidades, son más lentos y `qwen3:4b` no admite herramientas, lo que podría limitar su utilidad en el contexto del reto.