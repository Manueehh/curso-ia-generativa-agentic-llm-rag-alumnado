```markdown
# Mapa conceptual de inteligencia artificial

```mermaid
graph TD
    %% Niveles
    A[IA] --> B[Machine Learning]
    B --> C[Deep Learning]
    C --> D[IA Generativa]
    D --> E[LLM]

    %% Familias de ML
    B --> F[Supervisado]
    B --> G[No Supervisado]
    B --> H[Por Refuerzo]

    %% Ejemplos de Atlántica
    F --> I[Previsión de demanda de productos]
    G --> J[Segmentación de clientes]
    H --> K[Optimización de rutas de transporte]

    %% Tipos de modelos
    F --> L[Regresión lineal]
    F --> M[Árboles de decisión]
    G --> N[K-means]
    G --> O[Análisis de componentes principales]
    H --> P[Q-Learning]
    H --> Q[Deep Q-Network]

    %% Hitos históricos
    A --> R[1950: Nacimiento de la IA]
    B --> S[1990: Aparición del machine learning]
    C --> T[2010: Auge del deep learning]
    D --> U[2020: Auge de la IA generativa]

    %% Estilo personalizado
    classDef equipo fill:#4B9CD3,stroke:#333,stroke-width:2px,color:white;
    class R,S,T,U equipo;

    %% Encaje del reto
    D --> V[Reto del equipo: IA generativa en desarrollo]
```

La inteligencia artificial (IA) abarca múltiples disciplinas, siendo el machine learning su base. En Atlántica, se aplican técnicas supervisadas para prever demandas, no supervisadas para segmentar clientes y por refuerzo para optimizar rutas. Los modelos como regresión lineal, árboles de decisión, k-means o Q-Learning son ejemplos concretos de estas familias. El avance histórico de la IA se ha dado con hitos como el nacimiento de la IA en los años 50, el auge del machine learning en los 90, el deep learning en 2010 y la IA generativa en 2020. El reto del equipo se centra en aplicar la IA generativa para mejorar procesos internos, como el desarrollo de asistentes inteligentes.
```