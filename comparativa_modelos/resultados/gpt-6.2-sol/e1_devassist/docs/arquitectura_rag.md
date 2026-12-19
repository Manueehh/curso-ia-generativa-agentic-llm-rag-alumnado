# Arquitectura RAG de R1 · DevAssist

## Inventario de fuentes

| Fuente | Formato | Tamaño (tokens) | Frecuencia de cambio | Clasificación | ¿RAG, contexto fijo o herramienta? |
| --- | --- | ---: | --- | --- | --- |
| `04_guia_estilo_python.md` · Guía de estilo de Python | Markdown | ~765 | No indicada | Interno | RAG por secciones para consultar normas de estilo y pruebas. |
| `05_arquitectura_referencia.md` · Arquitectura de referencia | Markdown | ~581 | No indicada | Interno | Contexto fijo para las reglas transversales de la solución, como el uso de Faro-IA, pgvector y la cita de fuentes. RAG por secciones para responder consultas de arquitectura. |
| `codigo/tarifas/` · `calculo.py` y `descuentos.py` | Código Python | No facilitado | No indicada | No indicada | Herramientas para leer el código vigente, comprobar el estilo, ejecutar pruebas en un directorio aislado y calcular tarifas. Los precios por kilómetro, los clientes y los descuentos se consultan mediante herramientas. |
| `08_procedimiento_gestion_cambios.md` · Procedimiento de gestión de cambios | Markdown | ~472 | No indicada | Interno | RAG por secciones para consultar tipos de cambio, ventanas y aprobaciones. |

## Flujos de ingesta y consulta

```mermaid
flowchart TD
    subgraph Ingesta
        A["Guía de estilo, arquitectura de referencia y procedimiento de cambios"]
        B["Troceado por secciones con referencia al documento y a la sección"]
        C["Embeddings con embeddinggemma en la prueba de concepto"]
        D["Base vectorial corporativa · PostgreSQL con pgvector"]
        A --> B --> C --> D
    end

    subgraph Consulta
        Q["Consulta de Desarrollo"] --> R["DevAssist"]
        F["Contexto fijo · reglas transversales de arquitectura"] --> R
        R -->|"Consulta documental"| S["Búsqueda vectorial · k=3 en la prueba de concepto"]
        D --> S
        S --> P["Secciones recuperadas con su fuente"]
        R -->|"Consulta o revisión de código"| T["Lectura del repositorio · solo lectura"]
        R -->|"Verificación o cálculo"| U["Comprobar estilo · ejecutar pruebas aisladas · calcular tarifas"]
        T --> V["Evidencia del repositorio"]
        U --> V
        P --> M["Modelo de lenguaje a través de la pasarela Faro-IA"]
        V --> M
        R --> M
        M --> X["Respuesta con fuentes y, cuando proceda, propuesta de código o pruebas"]
        X -->|"Si se tramita una merge request"| H["Revisión y aprobación de otra persona del equipo"]
        H --> J["Merge request con aprobación y pipeline en verde"]
    end
```

## Resultados de la prueba de concepto

La prueba usó `embeddinggemma`, troceado por secciones y `k=3`. Los resultados muestran qué secciones llegaron a cada consulta. El material facilitado recoge la recuperación, sin incluir respuestas generadas ni resultados de ejecución de herramientas.

| Caso | Qué recupera | Qué acierta y qué falla |
| --- | --- | --- |
| **E1-01** · ¿Puedo usar `float` para calcular el precio de un envío? | Guía de estilo §4 «Importes y cálculos monetarios» y §8 «Ejemplo» · Política de infraestructura cloud §8 «Costes». | La §4 contiene la prohibición de `float` para importes y el requisito de usar `Decimal`. La §8 muestra el patrón de cálculo. La sección de costes no aporta una regla de estilo para este caso. |
| **E1-02** · ¿Qué longitud máxima de línea usamos? | Guía de estilo §1 «Versión y herramientas» y §7 «Control de versiones y revisión» · Política de infraestructura cloud §8 «Costes». | La §1 da el límite de 100 caracteres. La §7 trata el tamaño de las merge requests y la sección de costes no aporta el límite de línea. |
| **E1-03** · Revisa `calc` según la guía de estilo. | Guía de estilo §3 «Tipos y documentación», introducción y §2 «Nombres». | Recupera las reglas sobre anotaciones, docstrings, nombres y adaptación del código heredado al modificarlo. Omite la §4, necesaria para señalar el uso de `float` en importes y el redondeo con `round`, y la §5, que prohíbe `print` en producción. La revisión también requiere leer `codigo/tarifas/calculo.py` con la herramienta del repositorio. |
| **E1-04** · Escribe pruebas `pytest` para el mínimo de 45 € de `calc`. | Guía de estilo §6 «Pruebas» y §1 «Versión y herramientas» · Política de infraestructura cloud §8 «Costes». | La §6 establece `pytest` y la ubicación en `tests/`. La recuperación no aporta el comportamiento de `calc`. Al leer el código se ve que los 45 € son el mínimo antes del recargo de combustible, la urgencia y el descuento. Con el mínimo aplicado, sin urgencia ni cliente, el resultado esperado del código actual es 48,38 €. La sección de costes no aporta evidencia para la prueba. |
| **E1-05** · ¿Qué cobertura de pruebas necesita un módulo nuevo? | Guía de estilo §6 «Pruebas» · Catálogo de módulos Terraform «Introducción» y «Etiquetas». | La §6 da el mínimo del 80 % para módulos nuevos o modificados. Los dos fragmentos del catálogo no aportan requisitos de cobertura para módulos Python. |

La prueba recuperó la regla necesaria en las tres consultas directas de estilo (E1-01, E1-02 y E1-05), aunque también trajo fragmentos ajenos a esas preguntas. En la revisión de `calc` dejó fuera normas aplicables y, para las pruebas del mínimo, recuperó la guía de pruebas pero no la lógica que determina el resultado esperado. Ninguno de los cinco casos evalúa consultas sobre la arquitectura de referencia o el procedimiento de cambios.