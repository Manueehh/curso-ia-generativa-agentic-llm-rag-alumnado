# Mapa conceptual de la inteligencia artificial

```mermaid
flowchart TD
    IA["Inteligencia artificial (IA)"] -->|incluye| ML["Machine learning (aprendizaje automático)"]
    ML -->|incluye| DL["Deep learning (aprendizaje profundo)"]
    DL -->|incluye| GEN["IA generativa basada en aprendizaje profundo"]
    GEN -->|incluye| LLM["Grandes modelos de lenguaje (LLM)"]
    LLM -->|pueden servir de base para| R1["R1 · DevAssist en Faro-IA<br/>Responde dudas sobre estilo y arquitectura,<br/>revisa código y propone pruebas unitarias"]

    ML -->|familia| SUP["Aprendizaje supervisado"]
    ML -->|familia| NOSUP["Aprendizaje no supervisado"]
    ML -->|familia| REF["Aprendizaje por refuerzo"]

    SUP --> ARB["Árbol de decisión"]
    SUP --> REG["Regresión logística"]
    NOSUP --> KMEANS["K-means"]
    NOSUP --> PCA["Análisis de componentes principales"]
    REF --> VAL["Modelo basado en valores"]
    REF --> POL["Modelo basado en políticas"]

    SUP --> E1["Ejemplo hipotético en Faro<br/>Predecir retrasos a partir de entregas etiquetadas"]
    NOSUP --> E2["Ejemplo hipotético en Puerto<br/>Agrupar pedidos con perfiles de preparación similares"]
    REF --> E3["Ejemplo hipotético en Faro<br/>Aprender a asignar rutas en una simulación<br/>que premie las entregas puntuales"]

    classDef reto fill:#fff1cc,stroke:#8a5300,stroke-width:3px,color:#332100
    class R1 reto
```

La IA agrupa técnicas que permiten automatizar tareas como predecir retrasos o responder consultas.  
El aprendizaje automático usa datos o experiencia para aprender a resolver esas tareas.  
En Atlántica, un modelo supervisado podría anticipar retrasos usando entregas cuyo resultado ya se conoce.  
Uno no supervisado podría descubrir grupos de pedidos similares en Puerto, y uno por refuerzo podría aprender a asignar rutas en una simulación.  
El aprendizaje profundo permite construir modelos generativos, entre ellos los grandes modelos de lenguaje.  
Estos modelos encajan en el reto de Faro-IA porque pueden responder dudas sobre la guía de estilo y la arquitectura, revisar código y proponer pruebas unitarias.

El material facilitado carece de referencias históricas para identificar y situar los cuatro hitos solicitados.