# Mapa conceptual de la inteligencia artificial

```mermaid
flowchart TD
    IA["Inteligencia artificial (IA)"] -->|incluye| ML["Machine learning (ML)"]
    ML -->|incluye| DL["Deep learning (DL)"]
    DL -->|incluye modelos de| GEN["IA generativa basada en deep learning"]
    GEN -->|incluye| LLM["Grandes modelos de lenguaje (LLM)"]
    LLM -->|interpreta peticiones y redacta propuestas para| R2["R2 · InfraPilot"]

    ML -->|familia| SUP["Aprendizaje supervisado"]
    ML -->|familia| UNS["Aprendizaje no supervisado"]
    ML -->|familia| RL["Aprendizaje por refuerzo"]

    SUP --> REG["Regresión lineal"]
    SUP --> TREE["Árbol de decisión"]
    UNS --> KM["K-means"]
    UNS --> PCA["Análisis de componentes principales (PCA)"]
    RL --> Q["Modelo tabular de valores de acción (Q-learning)"]
    RL --> DQN["Red neuronal de valores de acción (DQN)"]
    DL -->|también se usa en| DQN

    SUP --> ES["Ejemplo propuesto en Faro<br/>Predecir la hora de llegada a partir de entregas anteriores"]
    UNS --> EU["Ejemplo propuesto en Puerto<br/>Agrupar pedidos por similitud sin categorías previas"]
    RL --> ER["Ejemplo propuesto en Coslada<br/>Aprender en simulación a ordenar paradas premiando la puntualidad"]

    classDef reto fill:#e6dcff,stroke:#5936a2,stroke-width:3px,color:#241342
    class R2 reto
```

La inteligencia artificial abarca sistemas que realizan tareas como predecir, agrupar o generar propuestas.  
El *machine learning* aprende de ejemplos con resultados conocidos, busca patrones sin etiquetas o mejora sus decisiones mediante recompensas.  
El *deep learning* usa redes neuronales de varias capas y sirve de base a los modelos generativos que muestra el diagrama.  
Los LLM son modelos de esa rama que trabajan con lenguaje, como las peticiones de entornos que recibe InfraPilot.  
InfraPilot recoge los datos que faltan, propone recursos del catálogo, valida la propuesta contra la política, estima el coste y genera Terraform.  
El asistente registra la solicitud para aprobación humana y nunca aplica cambios.  
Los cuatro hitos históricos de la IA quedan pendientes porque la presentación solo documenta la trayectoria y los proyectos de Atlántica Logística.