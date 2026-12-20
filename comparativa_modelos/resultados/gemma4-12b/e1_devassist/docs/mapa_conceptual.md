```mermaid
graph TD
    %% Definición de estilos
    classDef nivel fill:#f9f,stroke:#333,stroke-width:2px;
    classDef reto fill:#ffcc00,stroke:#333,stroke-width:4px,stroke-dasharray: 5 5;

    %% Estructura de niveles
    IA[Inteligencia Artificial] --- ML[Machine Learning]
    ML --- DL[Deep Learning]
    DL --- GenAI[IA Generativa]
    GenAI --- LLM[LLM]

    %% Familias de Machine Learning
    ML --- Sup[Supervisado]
    ML --- NoSup[No Supervisado]
    ML --- Ref[Por Refuerzo]

    %% Ejemplos de Atlántica Logística
    Sup --- Ex1[Predicción de demanda de transporte]
    NoSup --- Ex2[Segmentación de clientes de comercio electrónico]
    Ref --- Ex3[Optimización de rutas de entrega]

    %% Tipos de modelos
    Sup --- M1[Regresión Lineal]
    Sup --- M2[Árboles de Decisión]
    NoSup --- M3[K-Means]
    NoSup --- M4[PCA]
    Ref --- M5[Q-Learning]
    Ref --- M6[Policy Gradient]

    %% Hitos históricos
    IA --- H1[Prueba de Turing - 1950]
    ML --- H2[Backpropagation - 1986]
    DL --- H3[AlexNet - 2012]
    GenAI --- H4[Transformer - 2017]

    %% Reto del equipo
    LLM --- Reto[Asistente DevAssist Atlántica]
    class Reto reto;
    class IA,ML,DL,GenAI,LLM nivel;
```

La inteligencia artificial es una tecnología que permite a las máquinas simular capacidades humanas como el aprendizaje y la resolución de problemas. En Atlántica Logística, esta tecnología se organiza en niveles de complejidad, desde el aprendizaje automático básico hasta los modelos de lenguaje de gran tamaño (LLM). Estos sistemas permiten automatizar tareas, optimizar rutas de transporte y mejorar la gestión de almacenes mediante el análisis de datos. El objetivo es integrar estas capacidades para mejorar la eficiencia operativa y la toma de decisiones estratégicas. Nuestro equipo trabaja específicamente en la implementación de asistentes basados en modelos locales para potenciar el desarrollo y la gestión interna.