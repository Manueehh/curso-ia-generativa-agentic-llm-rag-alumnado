# Mapa conceptual de la inteligencia artificial

Equipo 3 · R3 · PMO Copilot

```mermaid
graph TD
    %% ---------- Niveles (relación de inclusión) ----------
    IA["Inteligencia artificial"] --> SIM["IA simbólica: reglas y búsqueda"]
    IA --> ML["Machine learning"]
    ML --> SUP["Supervisado"]
    ML --> NOSUP["No supervisado"]
    ML --> RL["Por refuerzo"]
    ML --> DL["Deep learning"]
    DL --> GEN["IA generativa"]
    GEN --> LLM["Modelos de lenguaje grandes (LLM)"]

    %% ---------- Ejemplos de Atlántica por familia ----------
    SUP -.-> EJ_SUP["Atlántica: predecir si un envío llegará con retraso"]:::ejemplo
    NOSUP -.-> EJ_NOSUP["Atlántica: segmentar tiendas cliente por patrón de pedidos"]:::ejemplo
    RL -.-> EJ_RL["Atlántica: aprender la mejor asignación de huecos en almacén"]:::ejemplo

    %% ---------- Tipos de modelo ----------
    SUP --> M_REG["Regresión lineal y logística"]:::modelo
    SUP --> M_ARB["Árboles, random forest y gradient boosting"]:::modelo
    NOSUP --> M_KM["Clustering: k-means"]:::modelo
    NOSUP --> M_ANOM["Detección de anomalías: isolation forest"]:::modelo
    RL --> M_QL["Q-learning"]:::modelo
    DL --> M_CNN["Redes convolucionales (CNN)"]:::modelo
    DL --> M_RNN["Redes recurrentes (RNN, LSTM)"]:::modelo
    GEN --> M_TRF["Transformer"]:::modelo
    SIM --> M_OPT["Sistemas expertos y optimización con restricciones"]:::modelo

    %% ---------- Hitos históricos ----------
    H1956["1956 · Conferencia de Dartmouth: nace el término IA"]:::hito -.-> IA
    H1997["1997 · Deep Blue vence a Kasparov"]:::hito -.-> SIM
    H2012["2012 · AlexNet gana ImageNet"]:::hito -.-> DL
    H2017["2017 · Artículo del Transformer"]:::hito -.-> GEN
    H2022["2022 · ChatGPT populariza los LLM"]:::hito -.-> LLM

    %% ---------- Nuestro reto ----------
    LLM --> RETO["R3 · PMO Copilot: actas a historias de usuario, backlog e informe semanal"]:::reto
    RETO -.-> AG["LLM + herramientas = agente"]:::reto

    classDef reto fill:#12A39A,color:#fff,stroke:#0b6b65,stroke-width:2px
    classDef hito fill:#FFF4D6,stroke:#C9A227,color:#333
    classDef modelo fill:#EEF2F7,stroke:#8A9BB0,color:#333
    classDef ejemplo fill:#FFFFFF,stroke:#999,stroke-dasharray:4 3,color:#333
```

La inteligencia artificial es el paraguas general: cualquier sistema que resuelve tareas que normalmente exigen inteligencia humana. Una parte se programa con reglas fijas, y otra, el machine learning, aprende de los datos de la empresa: a predecir (por ejemplo, retrasos de envíos), a agrupar (tipos de cliente) o a decidir por prueba y error. El deep learning es el machine learning con redes neuronales grandes, capaz de trabajar con imágenes y texto. Dentro de él, la IA generativa no solo clasifica, sino que crea contenido nuevo, y los LLM son su versión especializada en lenguaje. Nuestro PMO Copilot está en ese último nivel: usa un LLM para leer actas de reunión y redactar historias de usuario e informes de estado, y al conectarlo con el backlog actúa como un agente.
