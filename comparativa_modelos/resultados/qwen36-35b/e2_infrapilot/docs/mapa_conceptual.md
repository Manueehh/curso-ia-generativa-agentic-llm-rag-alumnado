```markdown
# Mapa Conceptual de la Inteligencia Artificial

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
    ML --> Supervisado[Supervisado]::ml
    ML --> NoSupervisado[No supervisado]::ml
    ML --> Refuerzo[Por refuerzo]::ml

    Supervisado --> ModeloPrediccion[Modelo de predicción de demanda]::ml
    NoSupervisado --> ModeloSegmentacion[Segmentación de clientes]::ml
    Refuerzo --> ModeloOptimizacion[Optimización de rutas de flota]::ml

    %% Tipos de modelos conectados a familias
    ModeloPrediccion --> Regresion[Regresión]::ml
    ModeloPrediccion --> Clasificacion[Clasificación]::ml
    ModeloSegmentacion --> Clustering[Clustering]::ml
    ModeloOptimizacion --> QLearning[Q-Learning]::ml

    %% Hitos históricos
    Hito1[1956: Conferencia de Dartmouth]::hito --> IA
    Hito2[1997: Deep Blue vence a Kasparov]::hito --> ML
    Hito3[2012: AlexNet en ImageNet]::hito --> DL
    Hito4[2023: Explosión de LLMs]::hito --> LLM

    %% Ubicación del reto del equipo
    Reto[Equipo R2 InfraPilot: Asistente de Plataforma]::reto --> LLM
```

La inteligencia artificial abarca desde la automatización básica hasta sistemas cognitivos complejos. En su núcleo, el *Machine Learning* permite a Atlántica Logística predecir demandas, segmentar clientes y optimizar rutas mediante algoritmos supervisados, no supervisados o por refuerzo. El *Deep Learning*, impulsado por hitos como AlexNet, habilita el procesamiento de datos no estructurados. La *IA Generativa* y los *LLMs* representan la vanguardia actual, permitiendo la creación de contenido y asistentes conversacionales. El reto del equipo R2 InfraPilot se sitúa en este nivel superior, utilizando LLMs para automatizar la gestión de infraestructuras mediante lenguaje natural, traduciendo peticiones de negocio en configuraciones técnicas validadas y seguras.
```