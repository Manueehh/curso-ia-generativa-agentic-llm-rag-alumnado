```markdown
# Mapa Conceptual de Inteligencia Artificial

```mermaid
graph TD
    %% Definición de estilos
    classDef main fill:#f9f,stroke:#333,stroke-width:2px;
    classDef family fill:#bbf,stroke:#333,stroke-width:1px;
    classDef model fill:#dfd,stroke:#333,stroke-width:1px;
    classDef milestone fill:#ff9,stroke:#333,stroke-width:1px;
    classDef team fill:#f96,stroke:#333,stroke-width:2px,stroke-dasharray: 5 5;

    %% Niveles de inclusión
    IA((Inteligencia Artificial)):::main --> ML(Machine Learning):::main
    ML --> DL(Deep Learning):::main
    DL --> GenAI(IA Generativa):::main
    GenAI --> LLM(LLM):::main

    %% Familias de Machine Learning y ejemplos Atlántica
    ML --> Supervised[Supervisado]:::family
    ML --> Unsupervised[No supervisado]:::family
    ML --> Reinforcement[Por refuerzo]:::family

    Supervised --> ModeloPrediccion[Modelo de predicción de demanda]:::model
    Unsupervised --> ModeloSegmentacion[Segmentación de clientes]:::model
    Reinforcement --> ModeloRutas[Optimización de rutas de flota]:::model

    %% Tipos de modelos conectados a familias
    Supervised --> Regresion[Regresión]:::model
    Supervised --> Clasificacion[Clasificación]:::model
    Unsupervised --> Clustering[Clustering]:::model
    Unsupervised --> Asociacion[Asociación]:::model
    Reinforcement --> QLearning[Q-Learning]:::model
    GenAI --> LLM[Modelos de Lenguaje]:::model

    %% Hitos históricos
    Milestone1[1956: Conferencia de Dartmouth]:::milestone --> IA
    Milestone2[1997: Deep Blue vence a Kasparov]:::milestone --> ML
    Milestone3[2012: AlexNet en ImageNet]:::milestone --> DL
    Milestone4[2023: Explosión de LLMs]:::milestone --> GenAI

    %% Equipo R3
    Equipo[Equipo R3 · PMO Copilot]:::team -.-> LLM
```

La inteligencia artificial abarca desde la simulación general de procesos cognitivos hasta sistemas especializados. El *machine learning* permite a las máquinas aprender de datos, clasificándose en supervisado (como predecir la demanda de transporte), no supervisado (para segmentar clientes sin etiquetas previas) y por refuerzo (optimizando rutas de flota mediante recompensas). El *deep learning*, basado en redes neuronales profundas, es la base de la *IA generativa*, que crea nuevo contenido. Los *LLMs* son el tipo de modelo más destacado actualmente en esta categoría. Este reto del equipo R3 se sitúa en la intersección de la IA generativa y los LLMs, aplicando asistentes locales para mejorar la gestión de proyectos en Atlántica Logística.
```