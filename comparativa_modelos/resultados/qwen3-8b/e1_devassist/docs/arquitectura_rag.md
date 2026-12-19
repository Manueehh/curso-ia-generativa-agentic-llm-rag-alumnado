# docs/arquitectura_rag.md

## Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
|--------|--------|----------------|---------------------|---------------|-------------------------------------|
| 04_guia_estilo_python.md | Markdown | 765 | Rara | Interno | Contexto fijo |
| 05_arquitectura_referencia.md | Markdown | 581 | Rara | Interno | Contexto fijo |
| 08_procedimiento_gestion_cambios.md | Markdown | 472 | Rara | Interno | Contexto fijo |
| codigo/tarifas/calculo.py | Python | - | Frecuente | Interno | Herramienta |
| codigo/tarifas/descuentos.py | Python | - | Frecuente | Interno | Herramienta |

## Diagrama Mermaid

```mermaid
graph TD
    A[Usuario] --> B[Interfaz de consulta]
    B --> C[Motor de búsqueda]
    C --> D[Base de datos de fuentes]
    D --> E[Guía de estilo]
    D --> F[Arquitectura de referencia]
    D --> G[Código de tarifas]
    D --> H[Procedimiento de cambios]
    E --> I[Consulta de normas]
    F --> J[Consulta de arquitectura]
    G --> K[Consulta de cálculos]
    H --> L[Consulta de procedimientos]
    I --> M[Respuesta]
    J --> M
    K --> M
    L --> M
```

## Resultados de la prueba de concepto

### E1-01 · ¿Puedo usar float para calcular el precio de un envío?
**Recupera:**  
- 04_guia_estilo_python.md › 4. Importes y cálculos monetarios  
- 04_guia_estilo_python.md › 8. Ejemplo  
- 06_politica_infraestructura_cloud.md › 8. Costes  

**Respuesta:**  
No. Los importes nunca se representan con `float`. Se usa `decimal.Decimal`.

### E1-02 · ¿Qué longitud máxima de línea usamos?
**Recupera:**  
- 04_guia_estilo_python.md › 1. Versión y herramientas  
- 04_guia_estilo_python.md › 7. Control de versiones y revisión  
- 06_politica_infraestructura_cloud.md › 8. Costes  

**Respuesta:**  
Longitud máxima de línea: 100.

### E1-03 · Revisa la función calc de tarifas/calculo.py según la guía de estilo.
**Recupera:**  
- 04_guia_estilo_python.md › 3. Tipos y documentación  
- 04_guia_estilo_python.md › Introducción  
- 04_guia_estilo_python.md › 2. Nombres  

**Resultado:**  
- Falta documentación en español con estilo Google.  
- Falta anotación de tipo en los parámetros y retorno.  
- Los nombres de variables y funciones no siguen el estilo `snake_case`.  
- Se usan `print` en lugar de `logging`.  
- Se usan `float` en lugar de `Decimal`.

### E1-04 · Escribe pruebas pytest para el precio mínimo de 45 € de calc.
**Recupera:**  
- 04_guia_estilo_python.md › 6. Pruebas  
- 06_politica_infraestructura_cloud.md › 8. Costes  
- 04_guia_estilo_python.md › 1. Versión y herramientas  

**Prueba sugerida:**
```python
def test_precio_minimo():
    assert calc("furgoneta", 10, 500) == 45
```

### E1-05 · ¿Qué cobertura de pruebas necesita un módulo nuevo?
**Recupera:**  
- 04_guia_estilo_python.md › 6. Pruebas  
- 07_catalogo_modulos_terraform.md › Introducción  
- 07_catalogo_modulos_terraform.md › Etiquetas  

**Respuesta:**  
Cobertura mínima del 80 % en los módulos nuevos o modificados.