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
    class ModeloTransformer{
        +Modelo Transformer
    }
    class ModeloGPT{
        +Modelo GPT
    }
    class ModeloBERT{
        +Modelo BERT
    }
    class Historico1{
        +1950s: Teoría de la computación
    }
    class Historico2{
        +1980s: Redes neuronales artificiales
    }
    class Historico3{
        +2010s: Aprendizaje profundo
    }
    class Historico4{
        +2020s: LLM y IA generativa
    }
    IA --> MachineLearning
    MachineLearning --> DeepLearning
    DeepLearning --> IAGenerativa
    IAGenerativa --> LLM
    MachineLearning "1..*" -- "1..*" Supervisado: ejemplo
    MachineLearning "1..*" -- "1..*" NoSupervisado: ejemplo
    MachineLearning "1..*" -- "1..*" Refuerzo: ejemplo
    Supervisado --> ModeloLineal: ejemplo
    NoSupervisado --> RedNeuronal: ejemplo
    Refuerzo --> ModeloTransformer: ejemplo
    LLM --> ModeloGPT: ejemplo
    LLM --> ModeloBERT: ejemplo
    Historico1 --> MachineLearning
    Historico2 --> DeepLearning
    Historico3 --> IAGenerativa
    Historico4 --> LLM
    classDef reto fill:#FFD700,stroke:#FFD700
    reto --> IAGenerativa
```

El mapa conceptual muestra la evolución y jerarquía de la inteligencia artificial, desde el nivel más general hasta las tecnologías más específicas. La IA incluye el Machine Learning, que a su vez engloba el Deep Learning. El Deep Learning da lugar a la IA Generativa, que se especializa en los LLM. En cada nivel se destacan hitos históricos que impulsaron su desarrollo. El reto del equipo se encaja en la IA Generativa, destacado con un estilo distinto para resaltar su relevancia en la transformación digital de Atlántica Logística.
```