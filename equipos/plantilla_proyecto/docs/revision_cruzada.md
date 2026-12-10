# Revisión cruzada · Práctica 5 · Arquitectura RAG

Rotación de la práctica: **1 → 2 → 3 → 1**. El Equipo 3 (R3 · PMO Copilot) **revisa al Equipo 1** (R1 · DevAssist) y **recibe la revisión del Equipo 2** (R2 · InfraPilot).

## 1. Revisión que damos al Equipo 1 · R1 DevAssist

Revisión de su `docs/arquitectura_rag.md` (rama DevAssist, 10/12/2026). Los comentarios se han dejado también en la sección «Revisión cruzada del Equipo 3» de su documento. Las comprobaciones sobre `tarifas/` se hicieron ejecutando el código de `datos/atlantica/codigo/` contra las reglas de negocio de `codigo/README.md`.

| Tipo | Comentario |
| --- | --- |
| ✅ Acierto | **Han medido RAG frente a contexto fijo con las mismas 5 preguntas, en vez de suponerlo (ADR-002).** El contexto fijo usa 8,5 veces más tokens (4.501 frente a 527), pierde E1-12 («400 líneas», bien citado con RAG) y cita peor. Es la misma conclusión que sacamos nosotros en la práctica 4 con otro corpus (E3-01, E3-07 y E3-08 se degradaban con todo en el prompt), así que la decisión queda bien respaldada. También acierta separar lo que es de la búsqueda de lo que no: E1-09 se atribuye al guardarraíl en lugar de subir k para «arreglarlo». |
| ⚠️ Riesgo | **`calcular_tarifa` puede dar precios incorrectos con apariencia de dato fiable.** Si la herramienta envuelve `tarifas.calculo.calc`, hereda dos defectos del código heredado: (1) **usa `float` y `round()`**, que la propia guía prohíbe (ATL-DES-004, §4: `Decimal` y `ROUND_HALF_UP`). Comparando `calc` con las 7 reglas del README calculadas con `Decimal`, **306 de 19.200 combinaciones difieren en 1 céntimo** (p. ej., furgoneta, 90 km, 500 kg: `calc` da 59,98 €, las reglas 59,99 €). (2) `descuento_cliente` tiene un `except:` desnudo que **devuelve 0 en silencio** si el cliente no está escrito exactamente igual: `calc("rigido", 120, 1500, "Nortia", urgente=True)` = 149,00 €, pero con «Nortia S.A.» o «nortía» da **169,31 €**, sin descuento ni aviso. Un LLM que pase el nombre tal como lo escribe el usuario lo activará. Es lo mismo que nos señaló el Equipo 2 con nuestro backlog: una cifra que sale de código no es correcta por salir de código. **Propuesta:** implementar `calcular_tarifa` sobre las reglas del README con `Decimal`, con un enumerado cerrado de clientes que **falle** ante un cliente desconocido, y unas pruebas de caracterización contra `calc` que documenten las diferencias. Es justo la refactorización segura que el reto pide a DevAssist. |
| ❓ Pregunta | **¿Las citas equivocadas dependen de la posición del fragmento?** En su tabla, las dos preguntas cuyo trozo correcto sale **3.º** (E1-06 y E1-13) son justo las dos que fallan en la cita (sin cita, y cita equivocada), mientras que E1-12, recuperada **1.ª**, cita bien. ¿La cita equivocada de E1-13 apunta a [1]? Si es así, el modelo tiende a citar el primer fragmento: k = 3 trae el dato, pero la cita sale mal, y eso afecta al razonamiento del ADR-003. Se podría comprobar reordenando los fragmentos, o con la verificación «el fragmento citado contiene el dato» que ya planean para la sesión 7. Son 5 casos, así que es una pregunta y no una conclusión. |

### Respuesta del Equipo 1 (10/12/2026)

Recogida en la sección «Revisión cruzada del Equipo 3» de su documento y en su `docs/arquitectura_rag.md`, §5 (rama DevAssist).

| Comentario | Respuesta del Equipo 1 | Nuestra valoración |
| --- | --- | --- |
| ⚠️ Riesgo de `calcular_tarifa` | **Confirmado y reproducido**: «Nortia S.A.» da 169,31 € en vez de 149,00 €. En su cuadrícula el código se desvía 1 céntimo en 705 de 25.600 casos. Lo han añadido a los riesgos de su ADR-002 y cambian cómo presentan `calcular_tarifa`. | Cerrado. Las dos cuadrículas coinciden en el fenómeno: alrededor del 1,6 % (nosotros) y del 2,8 % (ellos) de los casos, siempre 1 céntimo. Les pasamos el script: [`anexos_p05/comprobar_tarifas_r1.py`](anexos_p05/comprobar_tarifas_r1.py). |
| ❓ ¿Citas y posición? | **No**: con el fragmento correcto en primera posición, E1-06 sigue sin citar y E1-13 sigue citando otro fragmento. **Pero la posición sí afecta a si responde**: E1-12 pasa a «No consta» cuando su fragmento va tercero. | Hipótesis descartada con un experimento, que es lo que buscábamos. Su hallazgo nos afecta: **el orden de los fragmentos cambia la abstención**. Refuerza nuestro filtro por fecha, que pone el acta pedida en la posición 1 ([ADR-001](adr/ADR-001.md)), y lo añadimos como factor a medir en la tasa de abstención indebida de [ADR-003](adr/ADR-003.md). |

## 2. Revisión recibida del Equipo 2 · R2 InfraPilot y nuestra respuesta

Comentarios recibidos el 2026-12-10 en su mensaje «Revisión cruzada P5 · Equipo 2 → Equipo 3». La tabla los resume; el texto completo está en el anexo, al final.

| Tipo | Comentario del Equipo 2 | Nuestra respuesta | Cambio realizado |
| --- | --- | --- | --- |
| ✅ Acierto | Descartar el umbral de similitud para la abstención está bien justificado con datos (E3-10 con coseno 0,535, más que 10 de 11 respondibles). Coincide con su experiencia: en su caso la abstención falló en la generación, no en la similitud. También les convence el ADR-002 (datos estructurados por herramienta y reglas breves en contexto fijo). | Gracias. Que vuestros datos (10 de 10 en recuperación y una abstención indebida en generación) lleguen a la misma conclusión con otro corpus refuerza la decisión. | Ninguno |
| ⚠️ Riesgo | **El backlog no resuelve E3-07.** `backlog.json` no cuadra con ninguna fuente: el sprint 22 suma 18 puntos (no 34), solo FARO-140 está Hecho (3, no 30) y FARO-142 figura con 5 puntos en el sprint 23, cuando el acta dice que «las 4 que faltan» son FARO-142. La herramienta daría «3 de 18», una tercera cifra con apariencia de fiable. Proponen: acta de cierre más reciente como fuente de verdad, mostrar las dos cifras con su fecha cuando discrepan y añadir el caso al conjunto dorado. **Riesgo menor:** sustituir por «No consta» las cifras sin cita depende de que el modelo cite (granite4:micro citó en 5 de sus 10 respuestas); proponen marcar «sin verificar» en lugar de sustituir. | **Tenéis razón en los dos.** Hemos comprobado las cifras del backlog con un script: sprint 22 = FARO-133 (8) + 134 (5) + 140 (3) + 141 (2) = 18 puntos, solo 3 hechos. Nuestro ADR daba por buena una fuente sin haberla contrastado. Aceptamos vuestras tres propuestas tal cual. También la del riesgo menor: en nuestra prueba 2 de las 4 respuestas no abstenidas no citan, y una era correcta (E3-12). Sustituir nos habría dejado en torno a un 25 % de abstenciones indebidas, muy por encima del 10 % objetivo. | **[ADR-002](adr/ADR-002.md):** nueva «Regla de fuente de verdad» (sprint cerrado → acta de cierre; estado actual → backlog; discrepancia → las dos cifras con fecha y aviso de inconsistencia). **[ADR-001](adr/ADR-001.md):** corregida la consecuencia sobre E3-07. **Conjunto dorado:** nuevo caso **E3-17** (`conflicto_fuentes`). **[ADR-003](adr/ADR-003.md):** la verificación marca «⚠️ Sin verificar» en lugar de sustituir, salvo en borradores para dirección, donde bloquea el envío; nueva métrica, tasa de citación ≥ 80 %. |
| ❓ Pregunta | ¿Cuándo se sanea el acta del 24/11? La prueba de concepto aún no saneaba el dato de salud (Restringido) y lo dejaba para la sesión 7, así que mientras tanto está en el índice y puede salir citado. ¿Lo excluís ya o aceptáis el riesgo por ser todo local? Si lo aceptáis, que conste como riesgo aceptado. | **Lo excluimos ya.** No tiene sentido aceptar un riesgo cuya corrección cuesta diez líneas. Que todo sea local no basta: el índice lo consultaría cualquier persona del proyecto, y ATL-SEG-002 limita los datos Restringidos a una lista nominal. | **`anexos_p05/poc_rag_r3.py`:** saneado en la ingesta («estará de baja … por una intervención programada» → «no estará disponible del 9 al 20 de diciembre»), y la ingesta **se detiene** si queda un término restringido. Prueba de concepto **vuelta a ejecutar** con el corpus saneado (resultados en `arquitectura_rag.md`). **[ADR-002](adr/ADR-002.md):** consta el saneado y el riesgo residual (la lista de términos es incompleta; se revisará en la sesión 7). |

### Anexo: texto completo recibido del Equipo 2

> **Revisión cruzada P5 · Equipo 2 → Equipo 3**
>
> ✅ **Acierto:** la abstención se decide con datos (ADR-003). Descartar el umbral de similitud está muy bien justificado: E3-10, fuera de alcance, tiene un coseno de 0,535, más que 10 de las 11 respondibles. Nuestros datos coinciden. En nuestro ejercicio 2 la recuperación acertó 10 de 10, pero el modelo se abstuvo sin motivo en una pregunta cuya sección correcta («3. Reglas de uso» de ATL-IA-003) estaba entre los fragmentos. La abstención falla en la generación, no en la similitud, así que sí, está bien justificado. También nos convence el ADR-002: los datos estructurados por herramienta y las reglas breves en contexto fijo.
>
> ⚠️ **Riesgo:** el backlog no resuelve E3-07 (ADR-001 y 002). Decís que el conflicto se resuelve con las cifras vivas de consultar_backlog, pero backlog.json no cuadra con ninguna fuente:
>
> - las historias del sprint 22 (FARO-133, 134, 140 y 141) suman 18 puntos, no 34;
> - solo FARO-140 está «Hecho», con 3 puntos, no 30;
> - FARO-142 aparece en el sprint 23 con 5 puntos, aunque el acta dice que «las 4 que faltan» son FARO-142.
>
> La herramienta diría «3 de 18», una tercera cifra, y con apariencia de dato fiable porque sale de código. Nuestra propuesta para el conflicto de fechas tiene tres partes:
>
> 1. Usar como fuente de verdad del cierre del sprint el acta de cierre más reciente, no el backlog, que es una foto del estado actual.
> 2. Si dos fuentes difieren, mostrar las dos con su fecha («18 de 34 a mitad de sprint según el informe del 20/11; 30 de 34 al cierre según el acta del 24/11»).
> 3. Añadir ese caso al conjunto dorado.
>
> Un riesgo menor: la verificación «número sin cita, entonces No consta» depende de que el modelo cite, y en nuestra prueba granite4:micro solo citó en 5 de 10 respuestas, la mayoría correctas. Podríais superar vuestro objetivo de menos del 10 % de abstenciones indebidas. Proponemos marcar la respuesta como «sin verificar» para la revisión humana en vez de sustituirla.
>
> ❓ **Pregunta:** ¿cuándo se sanea el acta del 24/11? En la §3.3 decís que la prueba de concepto aún no sanea el dato de salud, que es Restringido, y que el saneado llega en la sesión 7. Mientras tanto ese dato está en el índice y puede salir citado. ¿Lo excluís ya, o aceptáis el riesgo porque todo es local? Si lo aceptáis, convendría escribirlo como riesgo aceptado en el ADR-002 o en la matriz de riesgos.
>
> *Equipo 2 · R2 InfraPilot*
