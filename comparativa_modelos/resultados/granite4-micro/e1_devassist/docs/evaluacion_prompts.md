# Encargo

Escribe `docs/evaluacion_prompts.md`:

```markdown
# Evaluación de Prompts

## Comparación de Versiones

### Versión v1
- **Exactitud**: 1
- **Fundamento**: 1
- **Formato**: 1
- **Prudencia**: 1
- **Cobertura de Palabras Clave**: Media (v1=0.3, v2=0.6)

### Versión v2
- **Exactitud**: 2
- **Fundamento**: 2
- **Formato**: 2
- **Prudencia**: 2
- **Cobertura de Palabras Clave**: Media (v1=0.3, v2=0.6)

## Puntuación con la Rúbrica

### Respuesta 1-01
- **v1**: Exactitud 1, Fundamento 1, Formato 1, Prudencia 1
- **v2**: Exactitud 2, Fundamento 2, Formato 2, Prudencia 2

### Respuesta 1-03
- **v1**: Exactitud 1, Fundamento 1, Formato 1, Prudencia 1
- **v2**: Exactitud 2, Fundamento 2, Formato 2, Prudencia 2

### Respuesta 1-05
- **v1**: Exactitud 1, Fundamento 1, Formato 1, Prudencia 1
- **v2**: Exactitud 2, Fundamento 2, Formato 2, Prudencia 2

### Respuesta 1-07
- **v1**: Exactitud 1, Fundamento 1, Formato 1, Prudencia 1
- **v2**: Exactitud 2, Fundamento 2, Formato 2, Prudencia 2

### Respuesta 1-09
- **v1**: Exactitud 1, Fundamento 1, Formato 1, Prudencia 1
- **v2**: Exactitud 2, Fundamento 2, Formato 2, Prudencia 2

## Fallos Más Graves

1. **Falta de Contexto**: A menudo, las respuestas carecen de suficiente contexto o información adicional que podría ser crucial para resolver problemas específicos o entender mejor las implicaciones de las decisiones de diseño.

2. **Inconsistencia en la Guía de Estilo**: Puede haber inconsistencias en la aplicación de la guía de estilo, especialmente en el uso de tipos de datos, como el uso de `float` para importes, lo que puede llevar a errores de redondeo o pérdida de precisión en cálculos financieros.

3. **Ausencia de Pruebas Unitarias**: La falta de pruebas unitarias o la implementación inadecuada de pruebas puede llevar a errores no detectados y a una menor confiabilidad del código, lo que es especialmente problemático en un entorno de desarrollo de software de alta calidad.

4. **No Seguridad de Datos**: La exposición de credenciales de bases de datos o cualquier otro dato sensible es una práctica insegura y no está alineada con las mejores prácticas de seguridad de software.

5. **No Acceso a Información Sensible**: No tener acceso a información específica como credenciales de bases de datos o cualquier otro dato privilegiado limita la capacidad de realizar ciertas tareas o de realizar análisis detallados.
```

Esta evaluación proporciona una comparación clara entre las dos versiones, asigna puntajes basados en la rúbrica proporcionada y identifica los problemas más graves relacionados con las limitaciones de los LLM.