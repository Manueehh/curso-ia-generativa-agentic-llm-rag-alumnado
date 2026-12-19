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

    Sup -->|Predicción de demanda| Ex1[Previsión de pedidos e-commerce]
    NoSup -->|Segmentación de clientes| Ex2[Clustering de rutas de última milla]
    Ref -->|Optimización de flota| Ex3[Planificación dinámica de camiones]

    %% Tipos de modelos conectados a familias
    Sup --> Regresión
    Sup --> Clasificación
    NoSup --> Agrupamiento
    NoSup --> Reducción dimensional
    Ref --> Q-Learning
    Ref --> Policy Gradient

    %% Hitos históricos situados en niveles
    H1[1956: Dartmouth] --> IA
    H2[1986: Backpropagation] --> DL
    H3[2012: AlexNet] --> DL
    H4[2017: Transformer] --> LLM

    %% Reto del equipo
    Reto[Reto R2 · InfraPilot] --> LLM
    Reto --> GenAI

    %% Estilos
    classDef reto fill:#f9f,stroke:#333,stroke-width:4px;
    class Reto reto;
```

La inteligencia artificial es el campo amplio que busca replicar capacidades humanas, dentro del cual el machine learning permite que los sistemas aprendan de datos sin ser programados explícitamente. El deep learning, una subcategoría del machine learning, utiliza redes neuronales profundas para procesar información compleja como imágenes o lenguaje. La IA generativa, que se apoya en el deep learning, crea contenido nuevo, y los LLM son un tipo específico de IA generativa especializada en texto. En Atlántica Logística, el machine learning supervisado predice la demanda de pedidos, el no supervisado agrupa clientes por patrones de consumo, y el por refuerzo optimiza rutas de camiones. El reto del equipo R2 · InfraPilot se sitúa en la intersección de la IA generativa y los LLM, ya que utiliza un asistente conversacional para interpretar peticiones de infraestructura en lenguaje natural, proponer recursos y generar código Terraform, actuando como un copiloto que acelera la gestión de entornos sin aplicar cambios directos.
```