# Mapa conceptual de la inteligencia artificial

```mermaid
flowchart TD
    IA["Inteligencia artificial (IA)"] -->|incluye| ML["Machine learning (ML)"]
    ML -->|incluye| DL["Deep learning"]
    IA -->|incluye| GEN["IA generativa"]
    DL -->|se solapa con| GEN
    DL -->|incluye| LLM["Grandes modelos de lenguaje (LLM)"]
    GEN -->|incluye LLM de uso generativo| LLM

    ML -->|familia| SUP["Aprendizaje supervisado"]
    ML -->|familia| NS["Aprendizaje no supervisado"]
    ML -->|familia| REF["Aprendizaje por refuerzo"]

    SUP --> REG["Regresión logística"]
    SUP --> ARB["Árboles de decisión"]
    NS --> KM["K-means"]
    NS --> GMM["Modelos de mezclas gaussianas"]
    REF --> Q["Redes Q profundas"]
    REF --> AC["Modelos actor-crítico"]

    SUP --> ES["Ejemplo hipotético<br/>Predecir si un envío de Faro 2.0 llegará tarde"]
    NS --> EU["Ejemplo hipotético<br/>Agrupar pedidos de Coslada por similitud"]
    REF --> ER["Ejemplo hipotético<br/>Aprender a asignar camiones a rutas según la puntualidad"]

    IA -.-> H1["Hito histórico de IA<br/>Pendiente de fuente"]
    ML -.-> H2["Hito histórico de ML<br/>Pendiente de fuente"]
    DL -.-> H3["Hito histórico de deep learning<br/>Pendiente de fuente"]
    LLM -.-> H4["Hito histórico de LLM<br/>Pendiente de fuente"]

    LLM -->|aplicación en Faro-IA| PMO["R3 · PMO Copilot<br/>Convierte actas en acciones e historias de usuario<br/>Actualiza el backlog con confirmación humana<br/>Detecta riesgos a escalar y redacta el informe semanal con fuentes"]

    classDef reto fill:#e0f2fe,stroke:#0369a1,stroke-width:3px,color:#0c4a6e
    class PMO reto
```

La inteligencia artificial abarca técnicas que ayudan a resolver tareas como predecir retrasos o redactar informes.  
El *machine learning* aprende patrones a partir de datos, y el *deep learning* lo hace con redes neuronales de varias capas.  
El aprendizaje supervisado usa resultados conocidos, el no supervisado descubre patrones y el aprendizaje por refuerzo aprende de las recompensas asociadas a sus decisiones.  
La IA generativa produce contenido y se solapa con el *deep learning* en aplicaciones como los LLM que redactan texto.  
En Faro-IA, el reto de la PMO aplica esa capacidad a las actas, los riesgos y el informe semanal con fuentes, con confirmación humana para los cambios en el backlog.  
Los ejemplos logísticos son hipotéticos y los cuatro hitos quedan pendientes porque la presentación no documenta la historia de la IA.