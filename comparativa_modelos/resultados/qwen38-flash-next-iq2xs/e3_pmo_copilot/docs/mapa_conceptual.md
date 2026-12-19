```markdown
# Mapa conceptual de la IA

```mermaid
graph TD
    %% Niveles de inclusión
    IA[IA] --> ML[Machine Learning]
    ML --> DL[Deep Learning]
    DL --> GenAI[IA Generativa]
    GenAI --> LLM[LLM]

    %% Familias de ML y ejemplos Atlántica
    ML --> Sup[Supervisado]
    ML --> NoSup[No supervisado]
    ML --> Ref[Por refuerzo]

    Sup -->|Predicción de demanda| Ex1[Atlántica: Previsión de volumen de pedidos por centro]
    NoSup -->|Segmentación de clientes| Ex2[Atlántica: Agrupación de rutas de última milla]
    Ref -->|Optimización de flotas| Ex3[Atlántica: Ajuste dinámico de rutas de camiones]

    %% Tipos de modelos conectados a familias
    Sup --> Regresión
    Sup --> Clasificación
    NoSup --> Clustering
    NoSup --> ReducciónDimensionalidad
    Ref --> QLearning
    Ref --> PolicyGradient

    %% Hitos históricos situados en el nivel que impulsaron
    H1[1956: Dartmouth Conference] --> IA
    H2[1986: Backpropagation] --> DL
    H3[2012: AlexNet en ImageNet] --> DL
    H4[2017: Transformer] --> LLM

    %% Reto del equipo
    Reto[Reto: Asistente PMO Copilot] --> LLM
    Reto --> GenAI

    %% Estilos
    classDef reto fill:#f9f,stroke:#333,stroke-width:4px;
    class Reto reto;
```

La inteligencia artificial es el campo amplio que busca replicar capacidades humanas, dentro del cual el machine learning permite que los sistemas aprendan de datos sin ser programados explícitamente. El deep learning, una subcategoría del machine learning, utiliza redes neuronales profundas para procesar información compleja como imágenes o lenguaje. La IA generativa, que surge del deep learning, crea contenido nuevo, y los LLM son un tipo específico de IA generativa especializada en texto. En Atlántica Logística, el machine learning supervisado predice la demanda de pedidos, el no supervisado agrupa rutas similares, y el por refuerzo optimiza las rutas de los camiones en tiempo real. El reto del equipo, el Asistente PMO Copilot, se sitúa en la intersección de la IA generativa y los LLM, ya que utiliza modelos de lenguaje para transformar actas de reunión en acciones estructuradas y generar informes de estado, automatizando tareas cognitivas de la oficina de proyectos.
```