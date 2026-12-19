# Proceso AS-IS / TO-BE · InfraPilot

> Sesión 11. **Los minutos son estimaciones nuestras, sin cronometrar.** Antes de usarlos en un caso de negocio hay que medir el proceso actual con quien lo hace. Documento generado desde `plan.py`.

## 1. Proceso

| Elemento | Valor |
| --- | --- |
| Proceso | Petición de un entorno de producción |
| Desde / hasta | Desde que se pide el entorno hasta que el CAB aprueba la solicitud |
| Quién lo hace hoy | Quien pide el entorno, el equipo de Plataforma y el Comité de Cambios (CAB) |
| Fuentes | `06_politica_infraestructura_cloud.md`, `07_catalogo_modulos_terraform.md` y `08_procedimiento_gestion_cambios.md`. Los tiempos son estimados para una petición con red, clúster y base de datos (caso E2-04 del conjunto dorado) |

Solo se cuenta el tiempo de trabajo, no las esperas. Rectángulo: manual. Doble borde: automático. Bordes redondeados: IA. ✋: control humano.

## 2. AS-IS

| N.º | Paso | Responsable | Tipo | Minutos |
| ---: | --- | --- | --- | ---: |
| 1 | Escribir la petición | Solicitante | manual | 15 |
| 2 | Pedir y reunir los datos que faltan | Plataforma | manual | 20 |
| 3 | Elegir módulos y escribir el Terraform | Plataforma | manual | 60 |
| 4 | Comprobar política, etiquetas y coste | Plataforma | manual | 30 |
| 5 | Redactar la solicitud y la marcha atrás | Plataforma | manual | 30 |
| 6 | Revisar el plan de Terraform ✋ | Otra persona de Plataforma | manual | 20 |
| 7 | Evaluar y aprobar ✋ | CAB | manual | 10 |
| | **Total** | | | **185** |

```mermaid
flowchart LR
    P1["Escribir la petición · Solicitante · 15 min"]
    P2["Pedir y reunir los datos que faltan · Plataforma · 20 min"]
    P3["Elegir módulos y escribir el Terraform · Plataforma · 60 min"]
    P4["Comprobar política, etiquetas y coste · Plataforma · 30 min"]
    P5["Redactar la solicitud y la marcha atrás · Plataforma · 30 min"]
    P6["Revisar el plan de Terraform · Otra persona de Plataforma · 20 min ✋"]
    P7["Evaluar y aprobar · CAB · 10 min ✋"]
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 --> P7
```

## 3. TO-BE con el asistente

| N.º | Paso | Responsable | Tipo | Minutos |
| ---: | --- | --- | --- | ---: |
| 1 | Escribir la petición en el chat | Solicitante | manual | 10 |
| 2 | Extraer los datos y pedir los que faltan | InfraPilot | ia | 2 |
| 3 | Completar los datos | Solicitante | manual | 5 |
| 4 | Validar, calcular el coste y generar el Terraform | Validador de InfraPilot | automatico | 1 |
| 5 | Escribir la marcha atrás y aprobar el registro ✋ | Plataforma | manual | 25 |
| 6 | Registrar la solicitud | Registro de cambios | automatico | 1 |
| 7 | Revisar el plan de Terraform ✋ | Otra persona de Plataforma | manual | 20 |
| 8 | Evaluar y aprobar ✋ | CAB | manual | 10 |
| | **Total** | | | **74** |

```mermaid
flowchart LR
    P1["Escribir la petición en el chat · Solicitante · 10 min"]
    P2(["Extraer los datos y pedir los que faltan · InfraPilot · 2 min"])
    P3["Completar los datos · Solicitante · 5 min"]
    P4[["Validar, calcular el coste y generar el Terraform · Validador de InfraPilot · 1 min"]]
    P5["Escribir la marcha atrás y aprobar el registro · Plataforma · 25 min ✋"]
    P6[["Registrar la solicitud · Registro de cambios · 1 min"]]
    P7["Revisar el plan de Terraform · Otra persona de Plataforma · 20 min ✋"]
    P8["Evaluar y aprobar · CAB · 10 min ✋"]
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 --> P7
    P7 --> P8
```

Avisos del TO-BE: ninguno (`avisos(to_be) == []`).

**Qué cubre ya `app.py`:** los pasos 1 a 6. La revisión del plan y el CAB siguen fuera de la aplicación: la solicitud se registra como «pendiente de aprobación».

## 4. Comparación

| Antes (min) | Después (min) | Ahorro (min) | Ahorro (%) | Pasos de IA | Controles humanos |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 185 | 74 | 111 | 60 % | 1 | 3 |

El resultado depende sobre todo de la revisión humana, que ocupa 55 de los 74 minutos del TO-BE:

- Si los controles humanos tardan el doble, el ahorro baja del 60 % al 30,3 %.
- Si tardan 3 veces lo previsto, no hay ahorro.

## 5. Supuestos

1. **Marcha atrás y aprobación: 25 minutos.** El asistente no escribe el plan de marcha atrás, porque depende de los datos y servicios reales. Si el equipo usa una plantilla, este tiempo bajará.
2. **Revisar el plan de Terraform cuesta lo mismo que antes: 20 minutos.** El ahorro viene de no escribirlo y de que el validador comprueba la política, no de revisar menos.
3. **La espera no mejora.** El CAB se reúne los jueves a las 10:00 y cierra las solicitudes el martes a las 14:00: como mínimo, 44 horas. Además, del 15 de diciembre al 7 de enero solo se admiten cambios de emergencia. Quien pide el entorno notará menos idas y vueltas, no una aprobación inmediata.
