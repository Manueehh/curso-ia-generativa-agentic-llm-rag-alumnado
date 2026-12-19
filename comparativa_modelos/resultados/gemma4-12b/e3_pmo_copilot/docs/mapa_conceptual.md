```mermaid
graph TD
    %% Definición de estilos
    classDef IA fill:#f9f,stroke:#333,stroke-width:2px;
    classDef ML fill:#bbf,stroke:#333,stroke-width:2px;
    classDef DL fill:#dfd,stroke:#333,stroke-width:2px;
    classDef GenAI fill:#fdd,stroke:#333,stroke-width:2px;
    classDef LLM fill:#fff,stroke:#333,stroke-width:2px;
    classDef Reto fill:#fb0,stroke:#000,stroke-width:4px,stroke-dasharray: 5 5;

    %% Jerarquía de Inclusión
    IA[Inteligencia Artificial] --- ML[Machine Learning]
    ML --- DL[Deep Learning]
    DL --- GenAI[IA Generativa]
    GenAI --- LLM[LLM]

    %% Familias de Machine Learning
    ML --- Sup[Supervisado]
    ML --- NoSup[No Supervisado]
    ML --- Ref[Por Refuerzo]

    %% Ejemplos de Atlántica Logística
    Sup --- Ex1[Predicción de demanda en Vigo]
    NoSup --- Ex2[Segmentación de clientes en Valencia]
    Ref --- Ex3[Optimización de rutas de camiones]

    %% Tipos de Modelos
    Sup --- M1[Regresión Lineal]
    Sup --- M2[Árboles de Decisión]
    NoSup --- M3[K-Means]
    NoSup --- M4[PCA]
    Ref --- M5[Q-Learning]
    Ref --- M6[Policy Gradient]

    %% Hitos Históricos
    IA --- H1[Prueba de Turing 1950]
    ML --- H2[Backpropagation 1986]
    DL --- H3[AlexNet 2012]
    GenAI --- H4[Transformer 2017]

    %% Reto del Equipo
    LLM --- Reto[Asistente PMO Copilot]

    %% Aplicación de clases
    class IA IA;
    class ML ML;
    class DL DL;
    class GenAI GenAI;
    class LLM LLM;
    class Reto Reto;
```

La Inteligencia Artificial es el marco general que permite a las máquinas simular capacidades humanas, donde el Machine Learning es la técnica de aprendizaje a partir de datos. Dentro de este, el Deep Learning utiliza redes neuronales complejas para procesar información, dando paso a la IA Generativa, capaz de crear contenido nuevo. Los LLM son la tecnología específica que permite la interacción fluida en lenguaje natural. Nuestro reto, el Asistente PMO Copilot, se sitúa en la cima de esta jerarquía, utilizando modelos de lenguaje avanzados para automatizar la gestión de proyectos y la transformación de actas en acciones accionables para Atlántica Logística.