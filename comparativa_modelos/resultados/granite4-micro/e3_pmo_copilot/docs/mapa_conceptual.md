```mermaid
graph TD
    IA[IA] --> ML[Machine Learning]
    ML --> SL[Supervised Learning]
    ML --> NL[Unsupervised Learning]
    ML --> RL[Reinforcement Learning]
    IA --> GAI[IA Generativa]
    IA --> LLM[Large Language Models]

    SL --> SL_EX[Clasificación de Pedidos]
    NL --> CL[Análisis de Almacenes]
    RL --> RL_EX[Optimización de Rutas]

    SL_EX --> docs
    CL --> docs
    RL_EX --> docs

    classDef hito fill:#FFAAAA,stroke:#333,stroke-width:2px;
    classDef PMO fill:#AAAAFF,stroke:#333,stroke-width:2px;

    H1[Hitos Históricos]
    H1 --> H1_1[Adopción de Cloud en 2025]
    H1 --> H1_2[Implementación de Kubernetes en 2024]
    H1 --> H1_3[Integración de Faro en 2023]
    H1 --> H1_4[Adopción de IA en 2022]

    class H1 hito
    class H1_1 hito
    class H1_2 hito
    class H1_3 hito
    class H1_4 hito

    PMO[Asistente para la Oficina de Proyectos] --> docs
    class PMO PMO
```

El mapa conceptual de la inteligencia artificial (IA) para Atlántica Logística ilustra la jerarquía y las aplicaciones de diversas tecnologías de IA, desde el aprendizaje automático básico hasta las aplicaciones avanzadas de IA generativa y modelos de lenguaje grandes. La IA incluye machine learning, IA generativa y modelos de lenguaje grandes, cada uno con sus propias familias y aplicaciones específicas. Por ejemplo, el aprendizaje supervisado se utiliza para predecir necesidades de almacenamiento y optimizar rutas de envío, mientras que el aprendizaje no supervisado analiza patrones en datos de almacenes. El aprendizaje por refuerzo optimiza decisiones de ruta para minimizar costos y tiempos de entrega. Los hitos históricos como la adopción de cloud computing y Kubernetes han sido cruciales para la evolución de estas tecnologías, mientras que el equipo R3·PMO Copilot se enfoca en integrar estas herramientas para mejorar la eficiencia operativa y la experiencia del cliente.