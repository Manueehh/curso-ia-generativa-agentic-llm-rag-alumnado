# Arquitectura RAG

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | RAG |
| --- | --- | --- | --- | --- | --- |
| 04_guia_estilo_python.md | Markdown | 765 | Menor que mensual | Interno | Fijo |
| 05_arquitectura_referencia.md | Markdown | 581 | Mensual | Interno | Fijo |
| 08_procedimiento_gestion_cambios.md | Markdown | 472 | Mensual | Interno | Fijo |
| tarifas/calculo.py | Python | - | Mensual | Fuente | Fijo |
| tarifas/descuentos.py | Python | - | Mensual | Fuente | Fijo |

### Diagrama Mermaid

```mermaid
graph LR
A[Fuente: 04_guia_estilo_python.md] --> B[Formato: Markdown]
A --> C[Tamaño: 765 tokens]
A --> D[Frecuencia: Menor que mensual]
A --> E[Clasificación: Interno]
A --> F[RAG: Fijo]

G[Fuente: 05_arquitectura_referencia.md] --> H[Formato: Markdown]
G --> I[Tamaño: 581 tokens]
G --> J[Frecuencia: Mensual]
G --> K[Clasificación: Interno]
G --> L[RAG: Fijo]

N[Fuente: 08_procedimiento_gestion_cambios.md] --> O[Formato: Markdown]
N --> P[Tamaño: 472 tokens]
N --> Q[Frecuencia: Mensual]
N --> R[Clasificación: Interno]
N --> S[RAG: Fijo]

B --> T[Procedimiento de gestión de cambios]
I --> T
P --> T

B --> U[Procedimiento de gestión de cambios]
I --> U
P --> U

B --> V[Procedimiento de gestión de cambios]
I --> V
P --> V
```

### Prueba de concepto

- **E1-01**: Usar `float` para calcular el precio de un envío. **Resultado**: No, se debe usar `decimal.Decimal` según la guía de estilo (04_guia_estilo_python.md, 4. Importes y cálculos monetarios).
- **E1-02**: Longitud máxima de línea. **Resultado**: 100 caracteres según la guía de estilo (04_guia_estilo_python.md, 1. Versión y herramientas).
- **E1-03**: Revisar la función `calc` de `tarifas/calculo.py`. **Resultado**: La función debe cumplir con la guía de estilo (04_guia_estilo_python.md, 3. Tipos y documentación, 6. Pruebas).
- **E1-04**: Pruebas para el precio mínimo de 45 €. **Resultado**: Se deben escribir pruebas unitarias que verifiquen este caso (04_guia_estilo_python.md, 6. Pruebas).
- **E1-05**: Cobertura de pruebas para un módulo nuevo. **Resultado**: Se requiere una cobertura mínima del 80% según la guía de estilo (04_guia_estilo_python.md, 6. Pruebas).
- **E1-05**: Falla en la prueba de concepto. **Resultado**: No se pudo ejecutar la prueba debido a la falta de un registrador de logging en el código fuente (tarifas/calculo.py).