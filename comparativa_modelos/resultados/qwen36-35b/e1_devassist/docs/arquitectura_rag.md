# docs/arquitectura_rag.md

## 1. Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | --- | --- | --- | --- |
| Guía de estilo de Python (04_guia_estilo_python.md) | Markdown | 765 | Baja (versiones puntuales) | Interno | Contexto fijo (normativa estricta) |
| Arquitectura de referencia (05_arquitectura_referencia.md) | Markdown | 581 | Baja (decisiones estructurales) | Interno | Contexto fijo (diseño de sistemas) |
| Procedimiento de gestión de cambios (08_procedimiento_gestion_cambios.md) | Markdown | 472 | Media (ajustes operativos) | Interno | Contexto fijo (procesos) |
| Código `codigo/tarifas/calculo.py` | Python | Variable | Alta (evolución del producto) | Interno | Herramienta (ejecución y análisis estático) |
| Código `codigo/tarifas/descuentos.py` | Python | Variable | Media | Interno | Herramienta (ejecución y análisis estático) |

## 2. Diagrama de flujos

```mermaid
graph TD
    subgraph Ingesta
        A[Documentación Markdown] --> B[Vectorización y Embedding]
        C[Código Python] --> D[Análisis Estático y Ejecución]
        B --> E[(Base de Conocimiento)]
        D --> F[Estado del Código]
    end

    subgraph Consulta
        G[Usuario / Agente IA] --> H{Tipo de Pregunta}
        H -->|Normas y Arquitectura| I[Recuperación RAG]
        H -->|Revisión de Código| J[Análisis Estático]
        H -->|Cálculos| K[Ejecución de Código]
        
        I --> E
        J --> C
        K --> C
    end

    subgraph Intervención Humana
        L[Pipeline CI/CD] --> M{Aprobación}
        J --> L
        K --> L
        M -->|Rechazo| N[Feedback al Agente]
        M -->|Aprobación| O[Despliegue]
    end

    E --> H
    F --> H
```

## 3. Resultados de la prueba de concepto

**E1-01 · ¿Puedo usar float para calcular el precio de un envío?**
*   **Recupera:** La sección 4 de la Guía de estilo prohíbe explícitamente el uso de `float` para importes, exigiendo `decimal.Decimal`. El ejemplo de código valida el uso de `ROUND_HALF_UP`.
*   **Estado:** Correcto. La recuperación es precisa y la norma es clara.

**E1-02 · ¿Qué longitud máxima de línea usamos?**
*   **Recupera:** La sección 1 de la Guía de estilo indica una longitud de línea de 100 caracteres para `black`.
*   **Estado:** Correcto. La información es explícita en la sección de herramientas.

**E1-03 · Revisa la función calc de tarifas/calculo.py según la guía de estilo.**
*   **Recupera:** Normas sobre nombres (`snake_case`), anotaciones de tipo obligatorias, docstrings en español y prohibición de `print`.
*   **Falla:** El código heredado `calc` viola múltiples normas:
    1.  Usa `float` para cálculos monetarios (violación grave de la sección 4).
    2.  Usa `print` en lugar de `logging` (violación de la sección 5).
    3.  Falta anotación de tipos en la firma de la función (violación de la sección 3).
    4.  Falta docstring en español (violación de la sección 3).
    5.  Usa `== True` y `!= None` en lugar de pruebas de identidad/veracidad recomendadas (buenas prácticas, aunque no explícitas en la guía, sí en el análisis estático `ruff`).
    6.  Importa con `from tarifas.descuentos import *` (violación de buenas prácticas de importación, detectable por `ruff` reglas `F403`).

**E1-04 · Escribe pruebas pytest para el precio mínimo de 45 € de calc.**
*   **Recupera:** La sección 6 de la Guía de estilo exige `pytest`, cobertura del 80% y dobles de prueba.
*   **Falla:** El código actual no tiene tests. Para implementar esta prueba, es necesario primero refactorizar `calc` para inyectar las dependencias (como `descuento_cliente`) y separar la lógica de cálculo de la de E/S (logging/print), ya que las pruebas unitarias no deben depender de efectos secundarios como `print` ni de estado global difícil de mockear en la versión actual.

**E1-05 · ¿Qué cobertura de pruebas necesita un módulo nuevo?**
*   **Recupera:** La sección 6 de la Guía de estilo establece una cobertura mínima del 80% en módulos nuevos o modificados.
*   **Estado:** Correcto. La norma es cuantitativa y clara.