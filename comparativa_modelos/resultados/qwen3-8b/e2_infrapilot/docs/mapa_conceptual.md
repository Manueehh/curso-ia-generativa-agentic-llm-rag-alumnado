```markdown
# docs/mapa_conceptual.md

```mermaid
classDiagram
    class IA{
        +IA
    }
    class MachineLearning{
        +Machine Learning
    }
    class DeepLearning{
        +Deep Learning
    }
    class IAGenerativa{
        +IA Generativa
    }
    class LLM{
        +LLM
    }
    class Supervisado{
        +Supervisado
    }
    class NoSupervisado{
        +No Supervisado
    }
    class Refuerzo{
        +Por Refuerzo
    }
    class ModeloLineal{
        +Modelo Lineal
    }
    class RedNeuronal{
        +Red Neuronal
    }
    class ModeloArboles{
        +Modelo de Árboles
    }
    class Clustering{
        +Clustering
    }
    class RedesNeuronales{
        +Redes Neuronales
    }
    class ReinforcementLearning{
        +Reinforcement Learning
    }
    class Historia1{
        +1950: Teoría de la computación
    }
    class Historia2{
        +1980: Redes Neuronales
    }
    class Historia3{
        +2006: Deep Learning
    }
    class Historia4{
        +2023: LLM
    }
    IA --> MachineLearning
    MachineLearning --> DeepLearning
    DeepLearning --> IAGenerativa
    IAGenerativa --> LLM
    MachineLearning "1..*" -- "1" Supervisado: "Ejemplo: Predicción de entregas"
    MachineLearning "1..*" -- "1" NoSupervisado: "Ejemplo: Segmentación de clientes"
    MachineLearning "1..*" -- "1" Refuerzo: "Ejemplo: Optimización de rutas"
    Supervisado --> ModeloLineal
    Supervisado --> ModeloArboles
    NoSupervisado --> Clustering
    Refuerzo --> ReinforcementLearning
    DeepLearning --> RedesNeuronales
    IAGenerativa --> RedNeuronal
    LLM --> RedNeuronal
    Historia1 --> IA
    Historia2 --> DeepLearning
    Historia3 --> DeepLearning
    Historia4 --> LLM
    classDef reto fill:#FFD700,stroke:#FFD700
    reto --> "Reto del equipo: Asistente para la plataforma de gestión de recursos"
```

El mapa conceptual muestra la jerarquía de la inteligencia artificial, desde el nivel general hasta los modelos específicos. En el nivel de machine learning se identifican las tres familias con ejemplos aplicables en Atlántica Logística. Los hitos históricos marcan el desarrollo de cada área. El reto del equipo se sitúa en un nivel distinto, destacado con un estilo único, representando su enfoque en la automatización y gestión de recursos mediante IA generativa.
```