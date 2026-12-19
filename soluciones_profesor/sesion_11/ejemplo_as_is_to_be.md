# Ejemplo AS-IS / TO-BE · Informe de estado semanal

Salida del ejercicio 1 (`s11_ej1_proceso.py`) para la teoría de M5, unidades 11.1 y 11.2.

Formas: rectángulo = manual · rectángulo con doble borde lateral = automático · bordes redondeados = IA · ✋ = control humano.

## AS-IS: 145 minutos

```mermaid
flowchart LR
    P1["Leer actas de la semana · Jefa de proyecto · 40 min"]
    P2["Consultar backlog y calcular avance · Jefa de proyecto · 30 min"]
    P3["Actualizar matriz de riesgos · Jefa de proyecto · 20 min"]
    P4["Redactar informe · Jefa de proyecto · 45 min"]
    P5["Revisar y enviar · Jefa de proyecto · 10 min ✋"]
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
```

| Paso | Responsable | Tipo | Minutos |
| --- | --- | --- | --- |
| Leer actas de la semana | Jefa de proyecto | manual | 40 |
| Consultar backlog y calcular avance | Jefa de proyecto | manual | 30 |
| Actualizar matriz de riesgos | Jefa de proyecto | manual | 20 |
| Redactar informe | Jefa de proyecto | manual | 45 |
| Revisar y enviar ✋ | Jefa de proyecto | manual | 10 |
| **Total** | | | **145** |

## TO-BE: 26 minutos

```mermaid
flowchart LR
    P1(["Extraer acciones y riesgos de las actas · PMO Copilot · 2 min"])
    P2[["Calcular avance del sprint · Backlog · 1 min"]]
    P3(["Redactar borrador con fuentes · PMO Copilot · 2 min"])
    P4["Revisar, corregir y aprobar · Jefa de proyecto · 20 min ✋"]
    P5[["Enviar a dirección · Correo · 1 min"]]
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
```

| Paso | Responsable | Tipo | Minutos |
| --- | --- | --- | --- |
| Extraer acciones y riesgos de las actas | PMO Copilot | ia | 2 |
| Calcular avance del sprint | Backlog | automatico | 1 |
| Redactar borrador con fuentes | PMO Copilot | ia | 2 |
| Revisar, corregir y aprobar ✋ | Jefa de proyecto | manual | 20 |
| Enviar a dirección | Correo | automatico | 1 |
| **Total** | | | **26** |

## Comparación

| | AS-IS | TO-BE |
| --- | --- | --- |
| Tiempo total (min) | 145 | 26 |
| Tiempo en pasos automáticos o de IA | 0,0 % | 23,1 % |
| Pasos de IA | 0 | 2 |
| Controles humanos | 1 | 1 |

**Ahorro: 119 minutos por informe (82,1 %).** Avisos de diseño del TO-BE: ninguno.
