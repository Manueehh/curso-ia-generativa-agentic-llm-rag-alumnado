# Proceso AS-IS / TO-BE · DevAssist

> Sesión 11. **Los minutos son estimaciones nuestras, sin cronometrar.** Antes de usarlos en un caso de negocio hay que medir el proceso actual con quien lo hace. Documento generado desde `plan.py`.

## 1. Proceso

| Elemento | Valor |
| --- | --- |
| Proceso | Revisión de una merge request y escritura de sus pruebas |
| Desde / hasta | Desde que se abre la merge request hasta que tiene la aprobación y el pipeline en verde |
| Quién lo hace hoy | La autora del cambio y otra persona del equipo de Desarrollo |
| Fuentes | `04_guia_estilo_python.md` (apartados 6 y 7) y `03_politica_uso_ia.md` (apartado 3). Los tiempos son estimados para un cambio mediano, por debajo del límite de 400 líneas |

Solo se cuenta el tiempo de trabajo, no las esperas. Rectángulo: manual. Doble borde: automático. Bordes redondeados: IA. ✋: control humano.

## 2. AS-IS

| N.º | Paso | Responsable | Tipo | Minutos |
| ---: | --- | --- | --- | ---: |
| 1 | Leer el cambio y su contexto | Revisora | manual | 20 |
| 2 | Comprobar la guía de estilo | Revisora | manual | 25 |
| 3 | Escribir los comentarios | Revisora | manual | 15 |
| 4 | Escribir las pruebas que faltan | Autora | manual | 60 |
| 5 | Ejecutar el pipeline | GitLab CI | automatico | 10 |
| 6 | Comprobar las correcciones y aprobar ✋ | Revisora | manual | 10 |
| | **Total** | | | **140** |

```mermaid
flowchart LR
    P1["Leer el cambio y su contexto · Revisora · 20 min"]
    P2["Comprobar la guía de estilo · Revisora · 25 min"]
    P3["Escribir los comentarios · Revisora · 15 min"]
    P4["Escribir las pruebas que faltan · Autora · 60 min"]
    P5[["Ejecutar el pipeline · GitLab CI · 10 min"]]
    P6["Comprobar las correcciones y aprobar · Revisora · 10 min ✋"]
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
```

## 3. TO-BE con el asistente

| N.º | Paso | Responsable | Tipo | Minutos |
| ---: | --- | --- | --- | ---: |
| 1 | Comprobar la guía de estilo | Validador de DevAssist | automatico | 1 |
| 2 | Proponer las pruebas | DevAssist | ia | 3 |
| 3 | Leer, corregir y autorizar las pruebas ✋ | Autora | manual | 20 |
| 4 | Ejecutar las pruebas y el pipeline | GitLab CI | automatico | 10 |
| 5 | Leer el cambio y su contexto | Revisora | manual | 20 |
| 6 | Escribir los comentarios de diseño | Revisora | manual | 10 |
| 7 | Comprobar las correcciones y aprobar ✋ | Revisora | manual | 10 |
| | **Total** | | | **74** |

```mermaid
flowchart LR
    P1[["Comprobar la guía de estilo · Validador de DevAssist · 1 min"]]
    P2(["Proponer las pruebas · DevAssist · 3 min"])
    P3["Leer, corregir y autorizar las pruebas · Autora · 20 min ✋"]
    P4[["Ejecutar las pruebas y el pipeline · GitLab CI · 10 min"]]
    P5["Leer el cambio y su contexto · Revisora · 20 min"]
    P6["Escribir los comentarios de diseño · Revisora · 10 min"]
    P7["Comprobar las correcciones y aprobar · Revisora · 10 min ✋"]
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 --> P7
```

Avisos del TO-BE: ninguno (`avisos(to_be) == []`).

**Qué cubre ya `app.py`:** los pasos 1 a 3 y la ejecución de las pruebas en una copia temporal. Trabaja sobre los ficheros del repositorio, no sobre la merge request: no está conectado a GitLab.

## 4. Comparación

| Antes (min) | Después (min) | Ahorro (min) | Ahorro (%) | Pasos de IA | Controles humanos |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 140 | 74 | 66 | 47,1 % | 1 | 2 |

El resultado depende sobre todo de la revisión humana, que ocupa 30 de los 74 minutos del TO-BE:

- Si los controles humanos tardan el doble, el ahorro baja del 47,1 % al 25,7 %.
- Si tardan 3,2 veces lo previsto, no hay ahorro.

## 5. Supuestos

1. **Revisión de las pruebas: 20 minutos.** Es el supuesto más frágil. Leer una prueba ajena exige saber qué valor es correcto. En la práctica 9 y en esta el modelo dio por bueno 45 € como precio mínimo, cuando con el recargo de combustible son 48,38 €.
2. **La lectura del cambio no se reduce.** La guía pide la aprobación de otra persona y la política de IA exige la misma revisión para el código generado. Por eso seguimos contando 20 minutos.
3. **El validador solo ve reglas mecánicas.** Detecta tipos, `print` o `float`, pero no un mal nombre ni un error de diseño. Esos comentarios siguen siendo de la revisora.
