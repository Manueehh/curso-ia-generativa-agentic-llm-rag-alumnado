# Sesión 11. Análisis de los ejercicios resueltos

Informe sobre los cuatro ejercicios de `ejercicios/` (idénticos a los de `soluciones/`): qué hace cada uno, qué ocurre al ejecutarlo, qué errores aparecieron y cómo se corrigieron, y qué conviene saber para dar la clase.

**Entorno de las ejecuciones (17/12/2026).** Python 3.12.10 en Windows 11, Ollama local con `granite4:micro` (chat) y `embeddinggemma` (embeddings), documentos de Atlántica del repositorio. Las 15 pruebas de la sesión pasan, tanto con el código de `ejercicios/` como con `CURSO_SOLUCIONES=.`.

## 1. Resumen

| Ejercicio | Qué construye | Cómo se ejecutó | Resultado |
| --- | --- | --- | --- |
| 1. `s11_ej1_proceso.py` | Modelo AS-IS / TO-BE: tiempos, porcentaje automatizado, avisos de diseño, comparación y diagrama Mermaid | `python …/s11_ej1_proceso.py` | Correcto tras un arreglo (error de codificación en Windows) |
| 2. `s11_ej2_asistente.py` | Núcleo del asistente: bienvenida transparente, escalado a persona, memoria de ventana, RAG con fuentes | Ejemplo de consola `01_chat_consola.py` con el modelo real | Correcto tras un arreglo (el prompt no conseguía que se citaran fuentes) |
| 3. `s11_ej3_app.py` | Interfaz de chat con Streamlit sobre el ejercicio 2 | Servidor Streamlit y arnés `AppTest` con el modelo real | Correcto tras un arreglo (contador de memoria desfasado) |
| 4. `s11_ej4_backlog.py` | Priorización MoSCoW + valor/esfuerzo, planificación de sprints y tabla Markdown | Script con un backlog de 11 historias | Correcto; hay casos límite que conviene comentar |

## 2. Errores encontrados y corregidos

Los tres cambios se han hecho en `ejercicios/` y en `soluciones/` para que sigan idénticos.

### 2.1 Ejercicio 1: `UnicodeEncodeError` al imprimir el diagrama

- **Qué pasó.** Con la salida redirigida (tubería, `> fichero.md`, panel de salida de algunos editores), Python en Windows usa cp1252 y no puede escribir `✋`: `UnicodeEncodeError: 'charmap' codec can't encode character '✋'`. Las dos primeras líneas de resultados sí salían; la traza aparecía al imprimir el Mermaid. En una consola interactiva no falla.
- **Por qué importa.** El README del ejercicio pide «pega el diagrama en un `.md`», y lo natural es redirigir la salida.
- **Corrección.** `sys.stdout.reconfigure(encoding="utf-8")` al inicio del bloque `__main__`, la misma convención que usan las prácticas de las sesiones 7, 8 y 9.

### 2.2 Ejercicio 2: el prompt del sistema no producía citas

- **Qué pasó.** El prompt original decía «citando [n]». En la primera ejecución el modelo escribió `[n]` literal y la respuesta salió sin fuentes. Tras una primera reformulación («por ejemplo [1]») tampoco citó, y en una ejecución respondió «Canberra» desde su conocimiento propio, contra la instrucción.
- **Medición** (30 llamadas con el buscador real, 5 repeticiones por pregunta):

  | Prompt | Respuestas con fuente (vacaciones y teletrabajo) | Respuestas con conocimiento propio (Australia) |
  | --- | --- | --- |
  | Original reformulado | 0 de 10 | 0 de 5 en esta tanda (1 caso visto en una ejecución anterior) |
  | Reglas numeradas con ejemplo de frase completa | 10 de 10 | 0 de 5 |

- **Corrección.** `asistente_atlantica()` usa ahora cuatro reglas: responder en pocas frases, usar solo los fragmentos, terminar cada afirmación con su número entre corchetes (ejemplo «Son 25 días laborables [1].») y responder exactamente «No consta en la documentación» si no está.
- **Lectura docente.** Con un modelo de 3-4 B de parámetros, la redacción del prompt cambia el cumplimiento de la instrucción entre 0 % y 100 %. Es un buen ejemplo real para enseñar a **medir** un prompt en lugar de fiarse de una prueba suelta (conecta con las sesiones 4 y 12).

### 2.3 Ejercicio 3: el contador «Mensajes en memoria» iba un turno por detrás

- **Qué pasó.** La barra lateral se dibujaba antes de procesar la pregunta. Tras la 1.ª respuesta marcaba 0 (real: 2), tras la 2.ª marcaba 2 (real: 4), tras la 3.ª marcaba 2 (real: 6).
- **Corrección.** Un contenedor `st.empty()` en la barra lateral que se rellena al final del script. Verificado: 0 → 2 → 4 → 6 → 0 tras «Nueva conversación».
- **Lectura docente.** Streamlit ejecuta el script de arriba abajo en cada interacción. Es la causa de la mayoría de errores del alumnado con la interfaz (y de la confirmación humana de la práctica: ver sección 4).

## 3. Qué hace cada ejercicio y qué ocurre al ejecutarlo

### Ejercicio 1. Proceso AS-IS / TO-BE

**Diseño.** Dos `dataclass` (`Paso`, `Proceso`) y cuatro funciones puras. Ejemplo: informe de estado semanal de PMO Copilot.

- `tiempo_total`: suma de minutos.
- `porcentaje_automatizado`: porcentaje del tiempo en pasos `automatico` o `ia` (devuelve 0.0 si el total es 0).
- `avisos`: dos reglas de diseño: un paso de IA debe tener un control humano en él o después, y un control humano debe ser de tipo `manual`.
- `comparar`: ahorro en minutos y en porcentaje, número de pasos de IA y de controles humanos del TO-BE.
- `a_mermaid`: un nodo por paso con forma según el tipo (manual rectángulo, automático doble borde, IA redondeado) y ✋ si hay control humano.

**Salida real:**

```
{'antes': 145, 'despues': 26, 'ahorro_minutos': 119, 'ahorro_porcentaje': 82.1, 'pasos_ia': 2, 'controles_humanos': 1}
Avisos TO-BE: ninguno
flowchart LR
    P1(["Extraer acciones y riesgos de las actas · PMO Copilot · 2 min"])
    P2[["Calcular avance del sprint · Backlog · 1 min"]]
    P3(["Redactar borrador con fuentes · PMO Copilot · 2 min"])
    P4["Revisar, corregir y aprobar · Jefa de proyecto · 20 min ✋"]
    P5[["Enviar a dirección · Correo · 1 min"]]
    P1 --> P2 ... P4 --> P5
```

**Casos límite probados.**

| Entrada | Resultado | Comentario |
| --- | --- | --- |
| Procesos vacíos en `comparar` | Ceros, sin error | Bien |
| Control humano **antes** del paso de IA | Aviso «paso de IA sin control humano posterior» | Intencionado: la revisión debe ir después |
| Tipo de paso inválido en `a_mermaid` | `KeyError: 'raro'` | `Tipo` es un `Literal` y no se valida en ejecución |
| Comillas en el nombre del paso | Mermaid roto: `P1["Leer "actas" · …"]` | Hay que escapar o sustituir `"` |

### Ejercicio 2. Núcleo del asistente

**Diseño.** `necesita_humano` normaliza el texto (minúsculas y sin tildes con NFD) y busca frases de `FRASES_ESCALADO`. La clase `Asistente` guarda `historial`, y `responder` sigue este orden:

1. Si hay que escalar, devuelve `MENSAJE_ESCALADO` **sin llamar al modelo** (el alumnado lo comprueba en un test).
2. Si no, recupera `k` fragmentos con el buscador, arma `sistema + últimos max_mensajes del historial + fragmentos + pregunta` y llama a `llm.chat` con temperatura 0,2.
3. Guarda en el historial el mensaje **original** del usuario, no el que lleva los fragmentos, para que la memoria no se llene de documentos.
4. Extrae con una expresión regular los `[n]` citados y devuelve solo las referencias de esos fragmentos.

**Conversación real (consola, tras la corrección):**

```
Tú: ¿Cuántos días de vacaciones tengo al año?
Faro-IA: 25 días laborables [1].
   Fuentes: 11_politica_vacaciones_teletrabajo.md › 1. Vacaciones
Tú: ¿Y cuántos días de teletrabajo a la semana?
Faro-IA: 3 días por semana [1].
   Fuentes: 11_politica_vacaciones_teletrabajo.md › 3. Teletrabajo
Tú: ¿Cuál es la capital de Australia?
Faro-IA: No consta en la documentación.
Tú: Quiero hablar con una persona, es una RECLAMACIÓN
Faro-IA: Entiendo. Esta consulta la debe atender una persona. […] extensión 4000.
Tú: reiniciar            → (conversación reiniciada)
```

Cada turno tarda unos 2 s en este equipo (embedding de la consulta más generación con `granite4:micro`).

**Observaciones.**

- **Escalado por frases fijas.** «¿Cómo se denuncia un acoso?» se deriva a una persona (es una pregunta informativa) mientras que «Me han acosado» **no** se deriva (la forma «acosado» no contiene «acoso»). Es un buen punto de debate: recall frente a precisión, y por qué en un caso real se combinaría con un clasificador y una revisión humana.
- **Citas obsoletas en el historial.** El historial guarda el texto de la respuesta con su `[1]`, pero en el turno siguiente el `[1]` apunta a otro fragmento. Con ventanas largas puede confundir al modelo.
- **Solo se muestran las fuentes citadas.** Si el modelo no cita, no hay fuentes aunque se hayan recuperado fragmentos. Es la razón de que la redacción del prompt (2.2) sea crítica para el criterio «fuentes visibles en cada respuesta».

### Ejercicio 3. Interfaz Streamlit

**Diseño.** `obtener_asistente` crea un asistente por sesión del navegador en `st.session_state` y siembra el primer mensaje con la bienvenida. `dibujar_mensaje` usa `st.chat_message`, `st.markdown` y `st.caption` («Fuentes: a · b»). Barra lateral con «Nueva conversación» y el contador de memoria; `st.warning` si se deriva a una persona.

**Ejecución.** `python -m streamlit run …/s11_ej3_app.py` arranca en el puerto elegido y responde HTTP 200. La interfaz se recorrió con el arnés `AppTest` y el modelo real, sin excepciones, con tres preguntas y el reinicio:

| Paso | Resultado |
| --- | --- |
| Carga | Bienvenida con «asistente de inteligencia artificial»; memoria 0 |
| «¿Cuántos días de vacaciones…?» | «25 días laborables [1].» con caption «Fuentes: 11_politica_vacaciones_teletrabajo.md › 1. Vacaciones»; memoria 2 |
| «¿Cuál es la capital de Australia?» | «No consta en la documentación.» sin fuentes; memoria 4 |
| «Quiero hablar con una persona, es una reclamación» | Mensaje de derivación y aviso «Conversación derivada a una persona.»; memoria 6 |
| «Nueva conversación» | Solo la bienvenida; memoria 0 |

> **No se pudo comprobar en un navegador real.** El permiso para manejar el navegador integrado se canceló o se rechazó en cada intento, así que no se ha visto la interfaz renderizada ni se han podido leer las preguntas que el docente hizo a mano. Lo verificado es el comportamiento de la app (elementos y textos), no su aspecto.

**Aviso de entorno.** En este equipo el Control de aplicaciones de Windows bloquea `streamlit.exe`: hay que lanzar con `python -m streamlit run …`. El `README.md` de los ejercicios ya usa esta forma.

### Ejercicio 4. Backlog priorizado

**Diseño.** `puntuacion` es valor/esfuerzo con 2 decimales. `priorizar` ordena por MoSCoW, después por puntuación descendente y después por id. `planificar_sprints` descarta las «W» y coloca cada historia en el **primer sprint con hueco** (hasta `max_sprints`); una historia mayor que la capacidad se queda fuera. `a_markdown` genera la tabla.

**Backlog de prueba (11 historias; evaluación y seguridad como Must):**

| Prioridad | Id | Historia | MoSCoW | Valor | Esfuerzo | V/E |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | H01 | Bienvenida transparente | M | 8 | 2 | 4,00 |
| 2 | H05 | Confirmación humana antes de registrar | M | 10 | 3 | 3,33 |
| 3 | H03 | Evaluación con conjunto dorado | M | 9 | 3 | 3,00 |
| 4 | H02 | RAG con fuentes visibles | M | 10 | 5 | 2,00 |
| 5 | H04 | Filtro de prompt injection | M | 9 | 5 | 1,80 |
| 6 | H07 | Historial de conversaciones | S | 6 | 3 | 2,00 |
| 7 | H06 | Panel de trazas | S | 5 | 5 | 1,00 |
| 8 | H11 | Integración con Teams | S | 7 | 13 | 0,54 |
| 9 | H10 | Modo oscuro | C | 2 | 1 | 2,00 |
| 10 | H08 | Exportar informe a PDF | C | 4 | 5 | 0,80 |
| 11 | H09 | Voz | W | 3 | 13 | 0,23 |

**Planificación.**

- Capacidad 8: `[H01, H05, H03] · [H02, H07] · [H04, H10]`.
- Capacidad 13: `[H01, H05, H03, H02] · [H04, H07, H06] · [H11]`.

**Hallazgo docente importante.** Con capacidad 8, el *Must* de seguridad **H04** llega al sprint 3, **después** de la *Should* H07, que se cuela en el hueco del sprint 2. Es consecuencia de «primer sprint con hueco»: no respeta el orden estricto de prioridad. Es un punto excelente de discusión: ¿un *Should* debe adelantar a un *Must*? Si el equipo quiere orden estricto, hay que parar al primer *Must* que no cabe.

**Casos límite probados.**

| Entrada | Resultado |
| --- | --- |
| Esfuerzo 0 | `ZeroDivisionError` |
| MoSCoW inválido (`"Z"`) | `KeyError: 'Z'` |
| Lista vacía / capacidad 0 | `[]` y tabla solo con cabecera |
| Título con `\|` | La fila tiene una columna de más y rompe la tabla |

No se han cambiado: validar entradas modificaría el contrato publicado y las plantillas ya repartidas. Se pueden plantear como ampliación.

## 4. Información útil para dar la clase

**Dónde encaja cada ejercicio con el reto.**

| Ejercicio | Sirve para la práctica 11 como… | Aviso |
| --- | --- | --- |
| 1 | Parte 1: modelar AS-IS / TO-BE, `avisos(to_be) == []`, tabla y diagramas | El tiempo del TO-BE (2 + 1 + 2 + 20 + 1 min) es un **supuesto**: el 82,1 % de ahorro depende casi por completo de los 20 min de revisión. Pedir que lo discutan |
| 2 | Base de `app.py`: bienvenida, RAG, fuentes y escalado | Los equipos deben adaptar el prompt a su reto y **medir** si cita |
| 3 | Base de la interfaz | La confirmación humana (Aprobar / Rechazar) exige guardar la acción pendiente en `st.session_state` y entender el orden de ejecución de Streamlit, que es la causa del error 2.3 |
| 4 | Parte 2.1: priorizar y planificar con la capacidad de las sesiones 12, 13 y 14 | El primer sprint con hueco puede dejar un *Must* detrás de un *Should* |

**Errores previsibles del alumnado.**

1. Lanzar `streamlit run` y encontrar el ejecutable bloqueado (usar `python -m streamlit run`).
2. Redirigir la salida del ejercicio 1 en Windows (resuelto en el código).
3. Meter en el historial el mensaje con los fragmentos en lugar del original (el test lo detecta).
4. Prompt que no consigue citas: la respuesta sale sin fuentes.
5. Escribir un contador o cualquier elemento de la interfaz antes de procesar el turno.
6. Escapar mal los nombres de pasos en Mermaid (comillas).

**Preguntas de discusión sugeridas.**

- ¿Qué supuestos esconde el tiempo de revisión del TO-BE, y qué pasaría con el ahorro si la revisión llevase 45 minutos?
- ¿Es correcto que un *Should* se planifique antes que un *Must* si el *Must* no cabe?
- ¿Se debe escalar por frases fijas? ¿Qué falsos positivos y negativos tiene (`acoso` / `acosado`)?
- Si el modelo no cita, ¿se muestran los fragmentos recuperados como «consultados» o se avisa de que la respuesta no está respaldada?
- ¿Por qué la bienvenida y el aviso «puedo equivocarme» son una obligación de transparencia y no solo cortesía?

**Rúbrica orientativa (0–3), alineada con `PRACTICA_11.md`.**

| Criterio | 1 | 2 | 3 |
| --- | --- | --- | --- |
| Análisis del proceso | AS-IS genérico | TO-BE con avisos o sin supuestos | AS-IS realista, TO-BE sin avisos, supuestos explicitados |
| Backlog | Lista sin criterios | Priorizada, sin evaluación o seguridad | Con criterios, priorizada y con evaluación y seguridad como *Must* |
| Prototipo | Chat sin fuentes | Con RAG y fuentes, sin herramienta | RAG, herramienta, fuentes y transparencia |
| Supervisión humana | Sin confirmación | Confirmación sin datos para decidir | Confirmación con información suficiente |

## 5. Resumen de cambios incorporados

- `s11_ej1_proceso.py`, `s11_ej2_asistente.py` y `s11_ej3_app.py`: incorporan los tres arreglos de codificación, prompt de citas y orden de dibujo del contador de memoria.
- `ejercicios/README.md`: avisa de que los ejercicios incluyen la solución del profesor, documenta `python -m streamlit run` para Windows y enlaza este análisis.
- `ejemplo_as_is_to_be.md`: coincide con la salida real del ejercicio 1 (145 → 26 min, 82,1 % de ahorro y 23,1 % automatizado).
- Los casos límite de la sección 3 (esfuerzo 0, MoSCoW inválido, `|` y comillas) se dejan como ampliación para no cambiar el contrato publicado.
