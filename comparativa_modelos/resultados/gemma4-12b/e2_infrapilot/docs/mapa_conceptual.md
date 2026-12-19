```mermaid
graph TD
    subgraph IA [Inteligencia Artificial]
        ML[Machine Learning]
        
        subgraph ML_Families [Familias de Machine Learning]
            Sup[Supervisado]
            NoSup[No Supervisado]
            Ref[Por Refuerzo]
            
            Sup --- Ex1[Predicción de demanda en Vigo]
            NoSup --- Ex2[Segmentación de clientes en Valencia]
            Ref --- Ex3[Optimización de rutas de camiones]
        end

        subgraph DL [Deep Learning]
            GenAI[IA Generativa]
            
            subgraph GenAI_Models [Modelos]
                M1[CNN] --- Sup
                M2[RNN] --- Sup
                M3[GAN] --- GenAI
                M4[Transformer] --- GenAI
                M5[Autoencoder] --- NoSup
                M6[Random Forest] --- Sup
            end
        end

        subgraph LLM [LLM]
            Reto[Reto R2: Asistente Plataforma]
        end
    end

    %% Hitos Históricos
    H1[1950s: Test de Turing] --- IA
    H2[1980s: Redes Neuronales] --- DL
    H3[2010s: Deep Learning Boom] --- DL
    H4[2017: Transformers] --- LLM

    %% Estilos
    classDef RetoStyle fill:#f96,stroke:#333,stroke-width:4px;
    class Reto RetoStyle;
```

La Inteligencia Artificial es el marco general que permite a las máquinas simular capacidades humanas, dividiéndose en Machine Learning para identificar patrones en datos de Atlántica Logística, como la demanda en Vigo o la optimización de rutas. Dentro de esto, el Deep Learning utiliza redes neuronales complejas para procesar información a gran escala. La IA Generativa, una rama avanzada, permite crear contenido nuevo, y los LLM son los modelos específicos que facilitan la interacción en lenguaje natural. Nuestro reto se sitúa en la aplicación de estos LLM para automatizar la gestión de infraestructura y soporte técnico.