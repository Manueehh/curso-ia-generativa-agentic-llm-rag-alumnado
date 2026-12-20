```markdown
# Mapa conceptual de la inteligencia artificial

```mermaid
graph TD
    A[IA] --> B[Machine Learning]
    A --> C[Deep Learning]
    A --> D[IA Generativa]
    A --> E[LLM]
    B --> B1[Supervisado]
    B --> B2[No Supervisado]
    B --> B3[Por Refuerzo]
    B1 --> B11[Regresión]
    B1 --> B12[Clasificación]
    B2 --> B21[Clustering]
    B2 --> B22[Análisis de sentimiento]
    B3 --> B31[Reconocimiento de voz]
    B3 --> B32[Recomendación de productos]
    B11 --> F1[Previsión de demanda]
    B21 --> F2[Segmentación de clientes]
    B31 --> F3[Asistente virtual]
    D --> E
    E --> E1[Transformers]
    E --> E2[Finetuning]
    E --> E3[Embeddings]
    E --> E4[Retrieval]
    E1 --> H1[2017 - Transformer]
    E2 --> H2[2020 - BERT]
    E3 --> H3[2018 - Word2Vec]
    E4 --> H4[2020 - Vector DB]
    classDef level fill:#e0f7fa,stroke:#000,stroke-width:1px;
    classDef family fill:#f1f8e9,stroke:#000,stroke-width:1px;
    classDef model fill:#fff3e0,stroke:#000,stroke-width:1px;
    classDef milestone fill:#fce4ec,stroke:#000,stroke-width:1px;
    classDef challenge fill:#f3e5f5,stroke:#000,stroke-width:1px;
    class A,B,C,D,E level
    class B1,B2,B3 family
    class B11,B12,B21,B22,B31,B32 model
    class H1,H2,H3,H4 milestone
    class F1,F2,F3 challenge
```

La inteligencia artificial (IA) abarca múltiples técnicas, siendo el machine learning su base. Dentro de este, se distinguen familias como el aprendizaje supervisado, no supervisado y por refuerzo, cada una con aplicaciones concretas en Atlántica Logística. Por ejemplo, se puede usar regresión para prever la demanda de productos, clustering para segmentar clientes o reconocimiento de voz para asistentes virtuales. La deep learning, una subcategoría del machine learning, permite modelos más complejos como los Transformers, fundamentales en la IA generativa. Esta última, impulsada por modelos grandes de lenguaje (LLM), permite crear asistentes inteligentes y automatizar procesos. En Atlántica, el reto del equipo R2 · InfraPilot se enmarca en la IA generativa, específicamente en el desarrollo de asistentes internos para la plataforma, siguiendo las directrices de políticas y catálogos aprobados.
```