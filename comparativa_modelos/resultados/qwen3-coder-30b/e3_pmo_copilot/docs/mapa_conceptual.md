```mermaid
graph TD
    A[IA] --> B[Machine Learning]
    B --> C[Deep Learning]
    C --> D[IA Generativa]
    D --> E[LLM]

    B --> B1[Supervisado]
    B --> B2[No Supervisado]
    B --> B3[Por Refuerzo]

    B1 --> F[Regresión lineal]
    B1 --> G[Clasificación binaria]
    B2 --> H[Segmentación de clientes]
    B2 --> I[Análisis de sentimiento]
    B3 --> J[Recomendación de rutas]
    B3 --> K[Optimización de inventario]

    F -.->|Ejemplo Atlántica|.-> L[Vigo]
    G -.->|Ejemplo Atlántica|.-> M[Valencia]
    H -.->|Ejemplo Atlántica|.-> N[Coslada]
    I -.->|Ejemplo Atlántica|.-> O[Bilbao]
    J -.->|Ejemplo Atlántica|.-> P[Zaragoza]
    K -.->|Ejemplo Atlántica|.-> Q[Madrid]

    classDef level fill:#f0f0f0,stroke:#333;
    classDef family fill:#e0ffe0,stroke:#333;
    classDef milestone fill:#ffe0e0,stroke:#333;
    classDef challenge fill:#e0e0ff,stroke:#333;

    class A,B,C,D,E level
    class B1,B2,B3 family
    class F,G,H,I,J,K milestone
    class L,M,N,O,P,Q challenge

    style F fill:#ffe0e0
    style G fill:#ffe0e0
    style H fill:#ffe0e0
    style I fill:#ffe0e0
    style J fill:#ffe0e0
    style K fill:#ffe0e0
    style L fill:#e0e0ff
    style M fill:#e0e0ff
    style N fill:#e0e0ff
    style O fill:#e0e0ff
    style P fill:#e0e0ff
    style Q fill:#e0e0ff

    linkStyle 0 stroke:#000
    linkStyle 1 stroke:#000
    linkStyle 2 stroke:#000
    linkStyle 3 stroke:#000
    linkStyle 4 stroke:#000
    linkStyle 5 stroke:#000
    linkStyle 6 stroke:#000
    linkStyle 7 stroke:#000
    linkStyle 8 stroke:#000
    linkStyle 9 stroke:#000
    linkStyle 10 stroke:#000
    linkStyle 11 stroke:#000
    linkStyle 12 stroke:#000
    linkStyle 13 stroke:#000
    linkStyle 14 stroke:#000
    linkStyle 15 stroke:#000
    linkStyle 16 stroke:#000
    linkStyle 17 stroke:#000
    linkStyle 18 stroke:#000
    linkStyle 19 stroke:#000
    linkStyle 20 stroke:#000
    linkStyle 21 stroke:#000
    linkStyle 22 stroke:#000
    linkStyle 23 stroke:#000
    linkStyle 24 stroke:#000
    linkStyle 25 stroke:#000
    linkStyle 26 stroke:#000
    linkStyle 27 stroke:#000
    linkStyle 28 stroke:#000
    linkStyle 29 stroke:#000
    linkStyle 30 stroke:#000
    linkStyle 31 stroke:#000
    linkStyle 32 stroke:#000
    linkStyle 33 stroke:#000
    linkStyle 34 stroke:#000
    linkStyle 35 stroke:#000
    linkStyle 36 stroke:#000
    linkStyle 37 stroke:#000
    linkStyle 38 stroke:#000
    linkStyle 39 stroke:#000
    linkStyle 40 stroke:#000
    linkStyle 41 stroke:#000
    linkStyle 42 stroke:#000
    linkStyle 43 stroke:#000
    linkStyle 44 stroke:#000
    linkStyle 45 stroke:#000
    linkStyle 46 stroke:#000
    linkStyle 47 stroke:#000
    linkStyle 48 stroke:#000
    linkStyle 49 stroke:#000
    linkStyle 50 stroke:#000
    linkStyle 51 stroke:#000
    linkStyle 52 stroke:#000
    linkStyle 53 stroke:#000
    linkStyle 54 stroke:#000
    linkStyle 55 stroke:#000
    linkStyle 56 stroke:#000
    linkStyle 57 stroke:#000
    linkStyle 58 stroke:#000
    linkStyle 59 stroke:#000
    linkStyle 60 stroke:#000
    linkStyle 61 stroke:#000
    linkStyle 62 stroke:#000
    linkStyle 63 stroke:#000
    linkStyle 64 stroke:#000
    linkStyle 65 stroke:#000
    linkStyle 66 stroke:#000
    linkStyle 67 stroke:#000
    linkStyle 68 stroke:#000
    linkStyle 69 stroke:#000
    linkStyle 70 stroke:#000
    linkStyle 71 stroke:#000
    linkStyle 72 stroke:#000
    linkStyle 73 stroke:#000
    linkStyle 74 stroke:#000
    linkStyle 75 stroke:#000
    linkStyle 76 stroke:#000
    linkStyle 77 stroke:#000
    linkStyle 78 stroke:#000
    linkStyle 79 stroke:#000
    linkStyle 80 stroke:#000
    linkStyle 81 stroke:#000
    linkStyle 82 stroke:#000
    linkStyle 83 stroke:#000
    linkStyle 84 stroke:#000
    linkStyle 85 stroke:#000
    linkStyle 86 stroke:#000
    linkStyle 87 stroke:#000
    linkStyle 88 stroke:#000
    linkStyle 89 stroke:#000
    linkStyle 90 stroke:#000
    linkStyle 91 stroke:#000
    linkStyle 92 stroke:#000
    linkStyle 93 stroke:#000
    linkStyle 94 stroke:#000
    linkStyle 95 stroke:#000
    linkStyle 96 stroke:#000
    linkStyle 97 stroke:#000
    linkStyle 98 stroke:#000
    linkStyle 99 stroke:#000
    linkStyle 100 stroke:#000
    linkStyle 101 stroke:#000
    linkStyle 102 stroke:#000
    linkStyle 103 stroke:#000
    linkStyle 104 stroke:#000
    linkStyle 105 stroke:#000
    linkStyle 106 stroke:#000
    linkStyle 107 stroke:#000
    linkStyle 108 stroke:#000
    linkStyle 109 stroke:#000
    linkStyle 110 stroke:#000
    linkStyle 111 stroke:#000
    linkStyle 112 stroke:#000
    linkStyle 113 stroke:#000
    linkStyle 114 stroke:#000
    linkStyle 115 stroke:#000
    linkStyle 116 stroke:#000
    linkStyle 117 stroke:#000
    linkStyle 118 stroke:#000
    linkStyle 119 stroke:#000
    linkStyle 120 stroke:#000
    linkStyle 121 stroke:#000
    linkStyle 122 stroke:#000
    linkStyle 123 stroke:#000
    linkStyle 124 stroke:#000
    linkStyle 125 stroke:#000
    linkStyle 126 stroke:#000
    linkStyle 127 stroke:#000
    linkStyle 128 stroke:#000
    linkStyle 129 stroke:#000
    linkStyle 130 stroke:#000
    linkStyle 131 stroke:#000
    linkStyle 132 stroke:#000
    linkStyle 133 stroke:#000
    linkStyle 134 stroke:#000
    linkStyle 135 stroke:#000
    linkStyle 136 stroke:#000
    linkStyle 137 stroke:#000
    linkStyle 138 stroke:#000
    linkStyle 139 stroke:#000
    linkStyle 140 stroke:#000
    linkStyle 141 stroke:#000
    linkStyle 142 stroke:#000
    linkStyle 143 stroke:#000
    linkStyle 144 stroke:#000
    linkStyle 145 stroke:#000
    linkStyle 146 stroke:#000
    linkStyle 147 stroke:#000
    linkStyle 148 stroke:#000
    linkStyle 149 stroke:#000
    linkStyle 150 stroke:#000
    linkStyle 151 stroke:#000
    linkStyle 152 stroke:#000
    linkStyle 153 stroke:#000
    linkStyle 154 stroke:#000
    linkStyle 155 stroke:#000
    linkStyle 156 stroke:#000
    linkStyle 157 stroke:#000
    linkStyle 158 stroke:#000
    linkStyle 159 stroke:#000
    linkStyle 160 stroke:#000
    linkStyle 161 stroke:#000
    linkStyle 162 stroke:#000
    linkStyle 163 stroke:#000
    linkStyle 164 stroke:#000
    linkStyle 165 stroke:#000
    linkStyle 166 stroke:#000
    linkStyle 167 stroke:#000
    linkStyle 168 stroke:#000
    linkStyle 169 stroke:#000
    linkStyle 170 stroke:#000
    linkStyle 171 stroke:#000
    linkStyle 172 stroke:#000
    linkStyle 173 stroke:#000
    linkStyle 174 stroke:#000
    linkStyle 175 stroke:#000
    linkStyle 176 stroke:#000
    linkStyle 177 stroke:#000
    linkStyle 178 stroke:#000
    linkStyle 179 stroke:#000
    linkStyle 180 stroke:#000
    linkStyle 181 stroke:#000
    linkStyle 182 stroke:#000
    linkStyle 183 stroke:#000
    linkStyle 184 stroke:#000
    linkStyle 185 stroke:#000
    linkStyle 186 stroke:#000
    linkStyle 187 stroke:#000
    linkStyle 188 stroke:#000
    linkStyle 189 stroke:#000
    linkStyle 190 stroke:#000
    linkStyle 191 stroke:#000
    linkStyle 192 stroke:#000
    linkStyle 193 stroke:#000
    linkStyle 194 stroke:#000
    linkStyle 195 stroke:#000
    linkStyle 196 stroke:#000
    linkStyle 197 stroke:#000
    linkStyle 198 stroke:#000
    linkStyle 199 stroke:#000
    linkStyle 200 stroke:#