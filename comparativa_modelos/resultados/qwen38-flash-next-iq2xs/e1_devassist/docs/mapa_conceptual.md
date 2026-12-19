```markdown
# Mapa conceptual de la Inteligencia Artificial

```mermaid
graph TD
    %% Niveles de inclusión
    IA[IA] --> ML[Machine Learning]
    ML --> DL[Deep Learning]
    DL --> GenAI[IA Generativa]
    GenAI --> LLM[LLM]

    %% Familias de Machine Learning
    ML --> Supervisado[Supervisado]
    ML --> NoSupervisado[No Supervisado]
    ML --> Refuerzo[Por Refuerzo]

    %% Ejemplos Atlántica Logística
    Supervisado -->|Predicción de demanda| Ex1[Modelo de predicción de demanda]
    NoSupervisado -->|Segmentación de clientes| Ex2[Clustering de clientes]
    Refuerzo -->|Optimización de rutas| Ex3[Optimización de rutas]

    %% Tipos de modelos conectados a sus familias
    Supervisado --> Regresión[Regresión]
    Supervisado --> Clasificación[Clasificación]
    NoSupervisado --> Clustering[Clustering]
    NoSupervisado --> ReducciónDimensiones[Reducción de Dimensiones]
    Refuerzo --> QLearning[Q-Learning]
    Refuerzo --> PolicyGradient[Policy Gradient]

    %% Hitos históricos
    IA -->|1956: Conferencia Dartmouth| H1[Hito: Nacimiento de la IA]
    ML -->|1997: Deep Blue vence a Kasparov| H2[Hito: Éxito en juegos]
    DL -->|2012: AlexNet en ImageNet| H3[Hito: Revolución en visión]
    GenAI -->|2020: GPT-3| H4[Hito: Modelos de lenguaje grandes]

    %% Reto del equipo
    LLM --> Reto[Ret