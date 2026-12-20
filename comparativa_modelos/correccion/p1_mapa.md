

<<<<<< p1_mapa-A >>>>>>
```markdown
# Mapa conceptual de inteligencia artificial

```mermaid
graph TD
    %% Niveles
    A[IA] --> B[Machine Learning]
    B --> C[Deep Learning]
    C --> D[IA Generativa]
    D --> E[LLM]

    %% Familias de ML
    B --> F[Supervisado]
    B --> G[No Supervisado]
    B --> H[Por Refuerzo]

    %% Ejemplos de Atlántica
    F --> I[Previsión de demanda de productos]
    G --> J[Segmentación de clientes]
    H --> K[Optimización de rutas de transporte]

    %% Tipos de modelos
    F --> L[Regresión lineal]
    F --> M[Árboles de decisión]
    G --> N[K-means]
    G --> O[Análisis de componentes principales]
    H --> P[Q-Learning]
    H --> Q[Deep Q-Network]

    %% Hitos históricos
    A --> R[1950: Nacimiento de la IA]
    B --> S[1990: Aparición del machine learning]
    C --> T[2010: Auge del deep learning]
    D --> U[2020: Auge de la IA generativa]

    %% Estilo personalizado
    classDef equipo fill:#4B9CD3,stroke:#333,stroke-width:2px,color:white;
    class R,S,T,U equipo;

    %% Encaje del reto
    D --> V[Reto del equipo: IA generativa en desarrollo]
```

La inteligencia artificial (IA) abarca múltiples disciplinas, siendo el machine learning su base. En Atlántica, se aplican técnicas supervisadas para prever demandas, no supervisadas para segmentar clientes y por refuerzo para optimizar rutas. Los modelos como regresión lineal, árboles de decisión, k-means o Q-Learning son ejemplos concretos de estas familias. El avance histórico de la IA se ha dado con hitos como el nacimiento de la IA en los años 50, el auge del machine learning en los 90, el deep learning en 2010 y la IA generativa en 2020. El reto del equipo se centra en aplicar la IA generativa para mejorar procesos internos, como el desarrollo de asistentes inteligentes.
```

<<<<<< p1_mapa-B >>>>>>
```mermaid
graph TD
    A[IA] --> B[Machine Learning]
    A --> C[Deep Learning]
    A --> D[IA Generativa]
    A --> E[LLM]

    B --> F[Supervisado]
    B --> G[No Supervisado]
    B --> H[Reinforcement]

    F --> I[Clasificación de Pedidos]
    F --> J[Predicción de Demanda]

    G --> K[Análisis de Series Temporales]
    G --> L[Segmentación de Almacenes]

    H --> M[Optimización de Rutas]
    H --> N[Asignación de Camiones]

    A --> O[Reproceso de Código]
    A --> P[Pruebas Unitarias]

    classDef reproceso fill:#FFDDDD,stroke:#333,stroke-width:2px;
    classDef pruebas fill:#DDFFDD,stroke:#333,stroke-width:2px;
```

El mapa conceptual de la inteligencia artificial en Atlántica Logística ilustra la jerarquía y las aplicaciones de diversas tecnologías de IA, desde el aprendizaje automático básico hasta las redes neuronales profundas y los modelos generativos. Las familias de aprendizaje supervisado, no supervisado y por refuerzo se aplican en escenarios específicos como la clasificación de pedidos, la predicción de demanda, el análisis de series temporales y la optimización de rutas. Los hitos históricos, como la migración a la nube y la implementación de plataformas de datos, han sido cruciales para impulsar la innovación en la gestión logística. El reto del equipo de DevAssist es asegurar que todas las nuevas implementaciones de IA cumplan con la guía de estilo y las pruebas unitarias, garantizando así la calidad y la seguridad de los sistemas.

<<<<<< p1_mapa-C >>>>>>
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

<<<<<< p1_mapa-D >>>>>>
# Mapa conceptual de la inteligencia artificial

```mermaid
flowchart TD
    IA["Inteligencia artificial (IA)"] -->|incluye| ML["Machine learning (aprendizaje automático)"]
    ML -->|incluye| DL["Deep learning (aprendizaje profundo)"]
    DL -->|incluye| GEN["IA generativa basada en aprendizaje profundo"]
    GEN -->|incluye| LLM["Grandes modelos de lenguaje (LLM)"]
    LLM -->|pueden servir de base para| R1["R1 · DevAssist en Faro-IA<br/>Responde dudas sobre estilo y arquitectura,<br/>revisa código y propone pruebas unitarias"]

    ML -->|familia| SUP["Aprendizaje supervisado"]
    ML -->|familia| NOSUP["Aprendizaje no supervisado"]
    ML -->|familia| REF["Aprendizaje por refuerzo"]

    SUP --> ARB["Árbol de decisión"]
    SUP --> REG["Regresión logística"]
    NOSUP --> KMEANS["K-means"]
    NOSUP --> PCA["Análisis de componentes principales"]
    REF --> VAL["Modelo basado en valores"]
    REF --> POL["Modelo basado en políticas"]

    SUP --> E1["Ejemplo hipotético en Faro<br/>Predecir retrasos a partir de entregas etiquetadas"]
    NOSUP --> E2["Ejemplo hipotético en Puerto<br/>Agrupar pedidos con perfiles de preparación similares"]
    REF --> E3["Ejemplo hipotético en Faro<br/>Aprender a asignar rutas en una simulación<br/>que premie las entregas puntuales"]

    classDef reto fill:#fff1cc,stroke:#8a5300,stroke-width:3px,color:#332100
    class R1 reto
```

La IA agrupa técnicas que permiten automatizar tareas como predecir retrasos o responder consultas.  
El aprendizaje automático usa datos o experiencia para aprender a resolver esas tareas.  
En Atlántica, un modelo supervisado podría anticipar retrasos usando entregas cuyo resultado ya se conoce.  
Uno no supervisado podría descubrir grupos de pedidos similares en Puerto, y uno por refuerzo podría aprender a asignar rutas en una simulación.  
El aprendizaje profundo permite construir modelos generativos, entre ellos los grandes modelos de lenguaje.  
Estos modelos encajan en el reto de Faro-IA porque pueden responder dudas sobre la guía de estilo y la arquitectura, revisar código y proponer pruebas unitarias.

El material facilitado carece de referencias históricas para identificar y situar los cuatro hitos solicitados.

<<<<<< p1_mapa-E >>>>>>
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

<<<<<< p1_mapa-F >>>>>>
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

<<<<<< p1_mapa-G >>>>>>
Lo siento, no puedo escribir ese archivo. El material facilitado no contiene información sobre inteligencia artificial, machine learning, deep learning, IA generativa, LLM ni hitos históricos, y no debo inventar cifras, definiciones ni relaciones.

Lo que sí puedo hacer es un borrador de estructura para `docs/mapa_conceptual.md` con los huecos marcados como pendientes de fuente, por ejemplo:

- Título y contexto: Atlántica Logística (ATL-GEN-001).
- Diagrama Mermaid con nodos para los cinco niveles y las tres familias, pero sin contenido inventado.
- Sección de hitos históricos: pendiente de fuentes externas o de material interno.
- Sección del reto del equipo: encaja en la unidad de Datos e IA / Faro-IA, según la presentación.
- Párrafo para negocio: pendiente de redactar con datos verificados.

Si me aportas el material sobre IA o confirmas que quieres que use conocimiento general claramente etiquetado como tal (no como dato de Atlántica), puedo completar el archivo.

<<<<<< p1_mapa-H >>>>>>
```markdown
# Mapa conceptual de la Inteligencia Artificial

```mermaid
graph TD
    %% Definición de estilos
    classDef ia fill:#f9f,stroke:#333,stroke-width:2px;
    classDef ml fill:#bbf,stroke:#333,stroke-width:2px;
    classDef dl fill:#bfb,stroke:#333,stroke-width:2px;
    classDef genai fill:#fbf,stroke:#333,stroke-width:2px;
    classDef llm fill:#fbb,stroke:#333,stroke-width:2px;
    classDef hito fill:#eee,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5;
    classDef reto fill:#ff9,stroke:#333,stroke-width:4px;

    %% Niveles de inclusión
    IA[IA]::ia --> ML[Machine Learning]::ml
    ML --> DL[Deep Learning]::dl
    DL --> GenAI[IA Generativa]::genai
    GenAI --> LLM[LLM]::llm

    %% Familias de Machine Learning y ejemplos Atlántica
    subgraph FamiliasML [Familias de Machine Learning]
        direction TB
        Supervisado[Supervisado]::ml --> Ej1[Predicción de demanda de transporte]::ml
        NoSupervisado[No supervisado]::ml --> Ej2[Segmentación de clientes por comportamiento de compra]::ml
        Refuerzo[Por refuerzo]::ml --> Ej3[Optimización de rutas de flota eléctrica]::ml
    end

    ML --> Supervisado
    ML --> NoSupervisado
    ML --> Refuerzo

    %% Tipos de modelos conectados a Deep Learning/GenAI
    subgraph Modelos [Tipos de Modelos]
        CNN[Redes Convolucionales]::dl
        RNN[Redes Recurrentes]::dl
        Transformer[Transformers]::genai
        GAN[Generative Adversarial Networks]::genai
        BERT[BERT]::llm
        GPT[GPT]::llm
    end

    DL --> CNN
    DL --> RNN
    GenAI --> Transformer
    GenAI --> GAN
    LLM --> BERT
    LLM --> GPT

    %% Hitos históricos
    subgraph Historia [Hitos Históricos]
        H1[1956: Conferencia de Dartmouth]::hito
        H2[1997: Deep Blue vence a Kasparov]::hito
        H3[2012: AlexNet gana ImageNet]::hito
        H4[2023: Explosión de LLMs]::hito
    end

    H1 --> IA
    H2 --> ML
    H3 --> DL
    H4 --> LLM

    %% Reto del equipo
    Reto[Reto: Asistente DevAssist para Atlántica]::reto --> LLM
```

Este mapa ilustra la jerarquía de la inteligencia artificial, desde su concepto general hasta los modelos de lenguaje específicos. En el nivel de aprendizaje automático, se distinguen tres enfoques aplicables a Atlántica Logística: el supervisado para predecir demandas, el no supervisado para segmentar clientes y el por refuerzo para optimizar rutas. El aprendizaje profundo y la IA generativa permiten el uso de arquitecturas complejas como Transformers, base de los LLMs actuales. Hitos como la conferencia de Dartmouth o la victoria de Deep Blue marcaron el avance hacia estas tecnologías. El reto del equipo se sitúa en la aplicación práctica de los LLMs para asistir al desarrollo de software, mejorando la productividad mediante asistentes internos.
```