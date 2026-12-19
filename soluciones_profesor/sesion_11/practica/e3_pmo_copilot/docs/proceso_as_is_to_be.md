# Proceso AS-IS / TO-BE · PMO Copilot

> Sesión 11. **Los minutos son estimaciones nuestras, sin cronometrar.** Antes de usarlos en un caso de negocio hay que medir el proceso actual con quien lo hace. Documento generado desde `plan.py`.

## 1. Proceso

| Elemento | Valor |
| --- | --- |
| Proceso | Informe de estado semanal de Faro 2.0 |
| Desde / hasta | Desde las actas de la semana hasta el informe enviado a dirección |
| Quién lo hace hoy | La jefa de proyecto, cada viernes antes de las 13:00 |
| Fuentes | `09_metodologia_proyectos.md` (apartados 4 a 6), actas de noviembre e `informe_estado_2026-11-20.md`. El AS-IS es el del ejercicio 1 (145 minutos); los tiempos del TO-BE son estimaciones del equipo |

Solo se cuenta el tiempo de trabajo, no las esperas. Rectángulo: manual. Doble borde: automático. Bordes redondeados: IA. ✋: control humano.

## 2. AS-IS

| N.º | Paso | Responsable | Tipo | Minutos |
| ---: | --- | --- | --- | ---: |
| 1 | Leer actas de la semana | Jefa de proyecto | manual | 40 |
| 2 | Consultar backlog y calcular avance | Jefa de proyecto | manual | 30 |
| 3 | Actualizar matriz de riesgos | Jefa de proyecto | manual | 20 |
| 4 | Redactar informe | Jefa de proyecto | manual | 45 |
| 5 | Revisar y enviar ✋ | Jefa de proyecto | manual | 10 |
| | **Total** | | | **145** |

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

## 3. TO-BE con el asistente

| N.º | Paso | Responsable | Tipo | Minutos |
| ---: | --- | --- | --- | ---: |
| 1 | Extraer acciones y riesgos de las actas | PMO Copilot | ia | 2 |
| 2 | Calcular avance, exposición y semáforo | Reglas de la metodología | automatico | 1 |
| 3 | Comparar actas y backlog y aprobar los cambios ✋ | Jefa de proyecto | manual | 15 |
| 4 | Redactar el borrador de seis apartados con fuentes | PMO Copilot | ia | 3 |
| 5 | Comprobar las fuentes, corregir y aprobar ✋ | Jefa de proyecto | manual | 30 |
| 6 | Enviar a dirección | Correo | automatico | 1 |
| | **Total** | | | **52** |

```mermaid
flowchart LR
    P1(["Extraer acciones y riesgos de las actas · PMO Copilot · 2 min"])
    P2[["Calcular avance, exposición y semáforo · Reglas de la metodología · 1 min"]]
    P3["Comparar actas y backlog y aprobar los cambios · Jefa de proyecto · 15 min ✋"]
    P4(["Redactar el borrador de seis apartados con fuentes · PMO Copilot · 3 min"])
    P5["Comprobar las fuentes, corregir y aprobar · Jefa de proyecto · 30 min ✋"]
    P6[["Enviar a dirección · Correo · 1 min"]]
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
```

Avisos del TO-BE: ninguno (`avisos(to_be) == []`).

**Qué cubre ya `app.py`:** la extracción de las actas, las métricas del sprint y los cambios del backlog con aprobación (pasos 1 a 3, salvo la exposición y el semáforo). El borrador del informe es la historia P-01 del backlog. El envío seguirá siendo manual en esta versión.

## 4. Comparación

| Antes (min) | Después (min) | Ahorro (min) | Ahorro (%) | Pasos de IA | Controles humanos |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 145 | 52 | 93 | 64,1 % | 2 | 2 |

El resultado depende sobre todo de la revisión humana, que ocupa 45 de los 52 minutos del TO-BE:

- Si los controles humanos tardan el doble, el ahorro baja del 64,1 % al 33,1 %.
- Si tardan 3,1 veces lo previsto, no hay ahorro.

## 5. Supuestos

1. **Revisión del borrador: 30 minutos.** El ejercicio 1 supone 20 minutos y ahorra un 82,1 %. Hemos subido el tiempo porque en la práctica 9 el asistente dio 3 de 18 puntos para el sprint 22 y el acta de cierre dice 30 de 34. Un error así obliga a comprobar cada cifra.
2. **Comparar actas y backlog es un paso aparte: 15 minutos.** Si el backlog no está al día, el avance calculado sale mal aunque la cuenta sea correcta. Este paso no aparece en el ejercicio 1.
3. **Las actas están escritas y completas.** La metodología pide tenerlas en 24 horas. Si falta una, la jefa de proyecto tendrá que reconstruirla y ese tiempo no está contado.
