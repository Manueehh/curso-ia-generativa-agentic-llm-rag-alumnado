```mermaid
graph TD
    A[IA] --> B[Machine Learning]
    A --> C[Deep Learning]
    A --> D[IA Generativa]
    A --> E[LLM]

    B --> F[Supervisado]
    B --> G[No Supervisado]
    B --> H[Reinforcement]

    F --> I[Clasificación de Pedidos]
    F --> J[Predicción de Demanda]

    G --> K[Análisis de Series Temporales]
    G --> L[Segmentación de Almacenes]

    H --> M[Optimización de Rutas]
    H --> N[Asignación de Camiones]

    A --> O[Reproceso de Código]
    A --> P[Pruebas Unitarias]

    classDef reproceso fill:#FFDDDD,stroke:#333,stroke-width:2px;
    classDef pruebas fill:#DDFFDD,stroke:#333,stroke-width:2px;
```

El mapa conceptual de la inteligencia artificial en Atlántica Logística ilustra la jerarquía y las aplicaciones de diversas tecnologías de IA, desde el aprendizaje automático básico hasta las redes neuronales profundas y los modelos generativos. Las familias de aprendizaje supervisado, no supervisado y por refuerzo se aplican en escenarios específicos como la clasificación de pedidos, la predicción de demanda, el análisis de series temporales y la optimización de rutas. Los hitos históricos, como la migración a la nube y la implementación de plataformas de datos, han sido cruciales para impulsar la innovación en la gestión logística. El reto del equipo de DevAssist es asegurar que todas las nuevas implementaciones de IA cumplan con la guía de estilo y las pruebas unitarias, garantizando así la calidad y la seguridad de los sistemas.