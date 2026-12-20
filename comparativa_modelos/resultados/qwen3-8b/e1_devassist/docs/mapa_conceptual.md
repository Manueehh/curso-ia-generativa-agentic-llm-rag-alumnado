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
    IA "1" -- "1" MachineLearning : incluye
    MachineLearning "1" -- "1" DeepLearning : incluye
    MachineLearning "1" -- "1" IAGenerativa : incluye
    IAGenerativa "1" -- "1" LLM : incluye

    class Supervisado{
        +Supervisado
    }
    class NoSupervisado{
        +No Supervisado
    }
    class Refuerzo{
        +Por Refuerzo
    }
    MachineLearning "1" -- "1" Supervisado : incluye
    MachineLearning "1" -- "1" NoSupervisado : incluye
    MachineLearning "1" -- "1" Refuerzo : incluye

    class RegresionLineal{
        +Regresión Lineal
    }
    class ClusteringKMeans{
        +Clustering K-Means
    }
    class RedesNeuronales{
        +Redes Neuronales
    }
    class GAN{
        +GAN
    }
    class Transformer{
        +Transformer
    }
    class ReinforcementLearning{
        +Reinforcement Learning
    }
    Supervisado "1" -- "1" RegresionLineal : ejemplo
    NoSupervisado "1" -- "1" ClusteringKMeans : ejemplo
    Refuerzo "1" -- "1" ReinforcementLearning : ejemplo

    class RegresionLineal{
        +Regresión Lineal
    }
    class ClusteringKMeans{
        +Clustering K-Means
    }
    class RedesNeuronales{
        +Redes Neuronales
    }
    class GAN{
        +GAN
    }
    class Transformer{
        +Transformer
    }
    class ReinforcementLearning{
        +Reinforcement Learning
    }
    RegresionLineal --> MachineLearning
    ClusteringKMeans --> MachineLearning
    RedesNeuronales --> DeepLearning
    GAN --> IAGenerativa
    Transformer --> IAGenerativa
    ReinforcementLearning --> MachineLearning

    class Historia{
        +1950s: Teoría de la computación
        +1980s: Redes Neuronales
        +2000s: Aprendizaje por refuerzo
        +2020s: LLM y IA Generativa
    }
    Historia --> IA
    Historia --> MachineLearning
    Historia --> DeepLearning
    Historia --> IAGenerativa
    Historia --> LLM

    class EquipoR1{
        +Equipo R1 · DevAssist
    }
    EquipoR1 --> IA
    EquipoR1 classDef "fill:#87CEEB,stroke:#000080"
```

El mapa conceptual muestra la evolución y los niveles de la inteligencia artificial, desde la más general hasta las técnicas específicas como los modelos de lenguaje. En el nivel de IA Generativa, se destacan tecnologías como GAN y Transformer, que permiten crear contenido nuevo. Los tres tipos de machine learning — supervisado, no supervisado y por refuerzo — se ilustran con ejemplos relevantes para Atlántica Logística. El reto del equipo R1 · DevAssist se enmarca en el nivel de IA Generativa, donde se apoya en modelos como LLM para asistir en el desarrollo de software, la revisión de código y la generación de pruebas unitarias.
```