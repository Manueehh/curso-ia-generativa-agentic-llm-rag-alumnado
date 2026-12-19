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