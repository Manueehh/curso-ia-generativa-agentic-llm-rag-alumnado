# Plantillas de diseño (reutilizables para cualquier dominio)

Usa estas plantillas para documentar el proyecto en `docs/` antes y durante la implementación. Si una sección no se puede rellenar con datos reales, la fase aún no está lista.

---

## 1. Canvas del caso de uso (`docs/canvas_caso_uso.md`)

| Bloque | Contenido |
| --- | --- |
| **Problema** | Qué duele hoy, a quién y con qué frecuencia. Coste/tiempo actual (*AS-IS* en minutos). |
| **Usuarios** | Perfil, número de personas, contexto de uso. |
| **Propuesta de valor** | Qué cambia con el agente. Tiempo estimado *TO-BE* en minutos. |
| **Datos y fuentes** | Documentos, sistemas y APIs. Propietario, frecuencia de actualización, sensibilidad. |
| **Solución** | Patrón elegido, herramientas, interfaz. Qué hace la persona y qué hace la máquina. |
| **Métricas de éxito** | Exactitud (conjunto dorado), abstención, tiempo ahorrado, errores evitados, adopción. |
| **Riesgos y controles** | Los 3 riesgos principales de la matriz y su control técnico. |
| **Costes** | Hardware/servidor, mantenimiento, horas de desarrollo y revisión humana. |
| **Beneficio** | Ahorro mensual, retorno y meses para recuperar la inversión (indicar sensibilidad si sube el tiempo de revisión). |
| **Clasificación AI Act** | Riesgo mínimo / limitado / alto y justificación. Obligaciones de transparencia. |

**Supuestos más frágiles:** lista 2-3 supuestos que, si fallan, invalidan el caso de negocio.

---

## 2. Matriz de riesgos (`docs/matriz_riesgos.md`)

Probabilidad e impacto de 1 a 5. **Exposición = Probabilidad × Impacto.** Con exposición ≥ 15 se escala y no se despliega sin control verificado.

| ID | Riesgo | Categoría | Prob. | Impacto | Exposición | Control | Responsable | Estado |
| --- | --- | --- | :---: | :---: | :---: | --- | --- | --- |
| R1 | Respuesta inventada presentada como cierta | Alucinación (LLM09) | | | | RAG + citas + abstención + verificación | | |
| R2 | Instrucción oculta en documento recuperado | Inyección indirecta (LLM01) | | | | Separar datos/instrucciones + guardarraíl + sin acciones automáticas | | |
| R3 | Datos personales o secretos en prompts/trazas | Privacidad (RGPD / LLM02) | | | | Saneado en ingesta + ocultación en entrada y salida | | |
| R4 | Acción con efectos sin supervisión | Agencia excesiva (LLM06) | | | | Confirmación humana nominal + lista blanca | | |
| R5 | Sesgo o uso indebido (ej. evaluar personas) | Uso responsable | | | | Rechazo en código + política explícita | | |
| R6 | Dependencia de un modelo o proveedor | Operación | | | | API OpenAI-compatible + respaldo local | | |
| R7 | Latencia inaceptable con varios usuarios | Rendimiento (LLM10) | | | | Prueba de carga + GPU/vLLM + límites | | |

---

## 3. ADR — Registro de decisión de arquitectura (`docs/adr/ADR-NNN.md`)

```markdown
# ADR-NNN: <título corto de la decisión>

- **Estado:** propuesta / aceptada / sustituida por ADR-XXX
- **Fecha:** YYYY-MM-DD
- **Decisores:** <rol o nombre>

## Contexto
Qué problema hay que resolver y qué restricciones aplican (RAM/VRAM, privacidad, latencia, plazo).

## Opciones consideradas
| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| A | | | |
| B | | | |

## Decisión
Elegimos X porque...

## Consecuencias
- Positivas: ...
- Negativas o riesgos aceptados: ...
- Qué haría revisar esta decisión: ...
```

---

## 4. Ficha de patrón (`docs/ficha_patron.md`)

1. **Objetivo en una frase:** El sistema ayuda a `[usuario]` a `[tarea]` para conseguir `[resultado medible]`.
2. **Evaluación de complejidad:**

| Opción | ¿Sirve? | Motivo |
| --- | :---: | --- |
| Prompt único | Sí / No | |
| Workflow fijo (pasos en código) | Sí / No | |
| Enrutador (clasifica y deriva) | Sí / No | |
| Agente con herramientas (ReAct) | Sí / No | |
| Planificar-ejecutar | Sí / No | |
| Multiagente | Sí / No | |

3. **Justificación:** Elegimos `<patrón>` porque `<razón>`. No elegimos uno más simple porque `<razón>`.
4. **Herramientas previstas:** nombre, descripción, lectura/efectos, sistema destino.
5. **Bucle:** máximo de pasos, condición de parada, política ante fallo de herramienta.
6. **Intervención humana:** qué decisión toma la persona y cómo se le presenta.
7. **Diagrama Mermaid** (`flowchart LR` / `TD`) mostrando rutas, índices, aprobaciones humanas y salidas.

---

## 5. Especificación de tarea acotada (`docs/especificacion_agente.md`)

Especifica **una sola tarea** antes de programar el agente:

- **Objetivo:** una frase con verbo, objeto y criterio de terminado.
- **Entrada y salida:** formato (texto libre, texto con citas, JSON Pydantic) y ejemplo concreto.
- **Herramientas:** nombre, argumentos, permiso (`lectura` / `escritura` / `acción externa`), confirmación humana (`sí` / `no`).
- **Estado de trabajo:** qué guarda entre pasos (plan, resultados intermedios, ventana de memoria, aclaraciones pendientes).
- **Límites operativos:** pasos máximos, repeticiones máximas de la misma llamada, tiempo máximo por tarea, `num_ctx` / ventana de contexto, temas fuera de alcance.
- **Guardarraíles por capa:** entrada, herramientas y salida (indicando el módulo donde viven en código).
- **Criterios de éxito:** umbral de acierto (ej. ≥ 80 % en casos de esa tarea), orden correcto de herramientas, 0 acciones con efectos sin confirmación.

---

## 6. Contrato de herramientas (`docs/contrato_herramientas.md`)

Una tabla resumen más una ficha por herramienta (copiando exactamente la descripción y el esquema que recibe el modelo):

| Herramienta | Sistema destino | Efectos | Permiso | Idempotente | Timeout y reintentos | Modo degradado |
| --- | --- | --- | --- | :---: | --- | --- |
| `buscar_documentacion` | Índice RAG local | Ninguno | lectura | Sí | ej. 120 s / 2 reintentos | Solo BM25 con aviso |
| `<accion_con_efectos>` | API / fichero | Modifica estado | confirmación humana | Sí / No | ej. 5 s / 3 (si idempotente) | Sin cambios; informar error |

Documenta además el **orden obligatorio de controles**:
1. Política (lista blanca, 1 intento con efectos por tarea, límites de llamadas y tiempo).
2. Registro (herramienta existe, JSON válido, validación Pydantic `extra="forbid"`).
3. Confirmación humana (si tiene efectos).
4. Ejecución y traducción de errores a mensajes accionables para el modelo (404 no encontrado, 401 clave inválida, 400/422 petición rechazada, 429/5xx/timeout transitorios).

---

## 7. Matriz de decisión tecnológica (`docs/matriz_decision.md`)

Para elegir entre **Sin framework**, **LangGraph**, **LlamaIndex** u otro enfoque:

1. Asigna pesos (suman 100 % o escala 1-5) justificados por el *caso real* en: `simplicidad`, `control`, `depuracion`, `rag`, `multiagente`, `ecosistema`, `estabilidad`.
2. Puntúa cada opción de 1 a 5 aportando **evidencia concreta** (prueba ejecutada, documentación o latencia medida).
3. Calcula la suma ponderada `sum(peso * puntuacion)`.
4. Registra la decisión final en un ADR indicando qué cambiaría la elección.

---

## 8. Ficha del sistema (`docs/ficha_agente.md` — *model card* completa)

| Campo | Contenido |
| --- | --- |
| Nombre y versión | Nombre, etiqueta Git y fecha |
| Propósito y usuarios previstos | Qué resuelve y para quién |
| Usos fuera de alcance / prohibidos | Qué rechaza expresamente |
| Modelo(s) | Chat (parámetros, cuantización, licencia), embeddings, propuesta de piloto |
| Motor de inferencia | Desarrollo local y despliegue piloto/producción |
| Fuentes de conocimiento | Nº documentos, nº trozos, método de actualización/huella, APIs en vivo |
| Herramientas y permisos | Lectura vs con efectos, límites y validación |
| Supervisión humana | Qué se aprueba nominalmente, cómo se marcan dudas y borradores |
| Datos personales y privacidad | Base legal, minimización, saneado, retención y si sale de la red interna |
| Clasificación AI Act | Categoría y controles aplicados |

Completa con 3 secciones: **Rendimiento medido** (tabla con fecha, conjunto, hardware y umbral), **Limitaciones conocidas** (errores reales que siguen abiertos) y **Riesgos residuales** (mitigaciones operativas).
