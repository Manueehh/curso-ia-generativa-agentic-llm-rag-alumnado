# Comparativa de Herramientas de IA

## Parte 1: Cuadro de Comparación

| Herramienta | Privacidad | Facilidad de instalación y uso | Integración desde Python | Velocidad medida | Licencia y coste | Encaje con la política de Atlántica | ¿Recomendaríais? |
|-------------|------------|-------------------------------|--------------------------|------------------|-----------------|-----------------------------------|-----------------|
| Ollama      | Alta      | Media (requiere conocimientos técnicos) | Alta | Media | Libre (MIT) | Sí | Sí |
| LM Studio   | Media     | Alta (interfaz gráfica) | Alta | Media | Libre (MIT) | Sí | Sí |
| Colibri     | Alta      | Baja (requiere instalación manual y conocimientos técnicos) | Alta | Alta | Libre (Apache 2.0) | Sí | Sí |
| Servicio en la nube | Baja (datos salen de la empresa) | Baja (solo interfaz web) | Media | Alta | Pago por token | No | No |

## Parte 2: Cuadro de Modelos Medidos

| Modelo | Tiempo medio (s) | Tokens/s | Calidad (1-5) | Admite herramientas |
|--------|-----------------|----------|--------------|--------------------|
| granite4:micro | 1.97 | 110 | 4 | Sí |
| gemma3:4b | 3.42 | 93 | 4 | No |
| qwen3:4b | 5.1 | 98 | 4 | Sí |

## Recomendación

Basándonos en la medición de tiempo medio, calidad y capacidad de admitir herramientas, **granite4:micro** es el modelo recomendado por defecto para nuestro reto. Tiene el tiempo de respuesta más rápido, una calidad de respuesta excelente y admite la ejecución de herramientas, lo cual es crucial para el proceso de redacción de acciones y historias de usuario. Además, cumple con los requisitos de privacidad y licencia establecidos en la política de Atlántica.