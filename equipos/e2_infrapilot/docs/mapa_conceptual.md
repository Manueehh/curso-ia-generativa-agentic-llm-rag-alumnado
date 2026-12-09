# Práctica 1 · Mapa conceptual de InfraPilot

> Solución de muestra para R2. Los roles del equipo y las comprobaciones individuales del entorno quedan pendientes de las personas participantes.

```mermaid
graph TD
    IA[Inteligencia artificial] --> SIM[IA simbólica: reglas y búsqueda]
    IA --> ML[Machine learning]
    SIM --> OPT[Optimización y búsqueda]
    ML --> SUP[Supervisado: predecir retrasos de envíos]
    ML --> NOSUP[No supervisado: agrupar clientes por envíos]
    ML --> RL[Por refuerzo: asignar muelles]
    SUP --> REG[Regresión]
    SUP --> CLAS[Clasificación]
    SUP --> VIS[Visión por computador]
    NOSUP --> AGR[Agrupamiento]
    NOSUP --> ANOM[Detección de anomalías]
    RL --> POL[Política de acciones]
    ML --> DL[Deep learning]
    DL --> GEN[IA generativa profunda]
    GEN --> LLM[Modelos de lenguaje grandes generativos]
    LLM --> RETO[R2 InfraPilot: propuestas de infraestructura]:::reto
    IA -.-> H1956[1956: Dartmouth]
    ML -.-> H1958[1958: perceptrón]
    DL -.-> H2012[2012: AlexNet]
    LLM -.-> H2017[2017: Transformer, base de LLM]
    classDef reto fill:#12A39A,color:#fff
```

La inteligencia artificial incluye sistemas de reglas y técnicas que aprenden de datos.  
El aprendizaje supervisado aprende con ejemplos etiquetados; el no supervisado busca patrones sin etiquetas.  
El aprendizaje por refuerzo selecciona acciones a partir de recompensas en un entorno.  
El aprendizaje profundo utiliza redes neuronales y permite modelos generativos capaces de producir contenido.  
InfraPilot usa un LLM para preparar propuestas; las políticas se validan con herramientas deterministas y una persona aprueba.  
La inclusión generativa → aprendizaje profundo representa los modelos del curso: también existen modelos generativos no profundos.
