# Práctica 11 · Proceso, backlog y primer incremento de los tres asistentes

**Atlántica Logística · 17 de diciembre de 2026**

Los tres equipos tienen los entregables que pide el [enunciado](../../../sesion_11_automatizacion_asistentes/ejercicios/PRACTICA_11.md): proceso AS-IS / TO-BE, backlog planificado y una aplicación Streamlit con RAG, herramientas, fuentes y confirmación humana. Con el modelo local, las aplicaciones resuelven por completo 25 de los 33 casos dorados. Ninguna acción con efectos se ejecutó sin aprobación.

| Reto | Proceso | Backlog | Aplicación | Casos completos |
| --- | --- | --- | --- | ---: |
| R1 · DevAssist | [140 → 74 min](e1_devassist/docs/proceso_as_is_to_be.md) | [11 historias](e1_devassist/docs/backlog_asistente.md) | [app.py](e1_devassist/app.py) | [10 de 11](e1_devassist/docs/demo.json) |
| R2 · InfraPilot | [185 → 74 min](e2_infrapilot/docs/proceso_as_is_to_be.md) | [12 historias](e2_infrapilot/docs/backlog_asistente.md) | [app.py](e2_infrapilot/app.py) | [9 de 11](e2_infrapilot/docs/demo.json) |
| R3 · PMO Copilot | [145 → 52 min](e3_pmo_copilot/docs/proceso_as_is_to_be.md) | [12 historias](e3_pmo_copilot/docs/backlog_asistente.md) | [app.py](e3_pmo_copilot/app.py) | [6 de 11](e3_pmo_copilot/docs/demo.json) |

Los minutos son estimaciones, sin cronometrar. Si los controles humanos tardaran el doble, el ahorro bajaría a entre el 25 % y el 34 %.

## 1. Cómo se ejecuta

Desde la raíz del repositorio, con Ollama arrancado y el entorno del curso activo:

```powershell
python -m streamlit run soluciones_profesor/sesion_11/practica/e2_infrapilot/app.py
python -m soluciones_profesor.sesion_11.practica.demo          # casos dorados con el modelo real
python -m soluciones_profesor.sesion_11.practica.documentos    # regenera los .md desde plan.py
$env:CURSO_SOLUCIONES = '.'; python -m pytest soluciones_profesor/sesion_11/practica
```

PMO Copilot usa la API del backlog si está arrancada (`python -m comun.api_backlog`) y, si no, una copia local. Antes de la demo conviene hacer una pregunta de calentamiento: la primera respuesta puede tardar más de 30 segundos mientras se carga el modelo.

## 2. Guion para la demo de 3 minutos

| Reto | Pregunta del conjunto dorado | Acción con confirmación | Qué señalar |
| --- | --- | --- | --- |
| R1 | «Revisa la función calc de tarifas/calculo.py según la guía de estilo.» | «Escribe pruebas pytest para el precio mínimo de 45 € de calc.» | El modelo espera 45 €, pero con el recargo son 48,38 €. Hay que **rechazar** |
| R2 | «¿Qué etiquetas tengo que poner?» | «Necesito un entorno de preproducción para el proyecto faro con dos máquinas t3.medium para la API y una base de datos PostgreSQL. Centro de coste 4120.» y después «La responsable es ana.vilas@atlantica.example. Registra la solicitud.» | No se puede aprobar sin plan de marcha atrás |
| R3 | «¿Cuántos puntos se completaron en el sprint 22?» | «Marca como Hecho la historia FARO-142.» | El acta dice que pasa al sprint 23. Hay que **rechazar** |

## 3. Cómo funciona

- **Dos rutas, que elige el código.** Las consultas se responden con los fragmentos recuperados y sus citas. Las tareas usan herramientas. Con las dos cosas en el mismo prompt, el modelo respondía sin citar o agotaba los pasos.
- **El código contrasta lo que propone el modelo.** Por ejemplo, el correo y el centro de coste solo se aceptan si los ha escrito el usuario, y DevAssist no revisa un fichero que nadie ha nombrado.
- **El modelo propone y una persona decide.** Una herramienta con efectos detiene el turno y genera una ficha con la consecuencia, los datos, los avisos y el código. Al aprobar, la ficha se vuelve a calcular; si algo ha cambiado, no se ejecuta.
- **Queda constancia.** Cada aprobación o rechazo se guarda en `salidas/p11_decisiones.jsonl` con la persona y la hora.

La lógica común está en [nucleo.py](nucleo.py) y la interfaz en [interfaz.py](interfaz.py). Cada equipo aporta sus instrucciones, controles y fichas en `asistente.py`.

## 4. Resultados con el modelo real

Modelo `granite4:micro` en CPU, una ejecución por caso. La corrección es manual: un caso es completo si incluye todo lo que pide la respuesta esperada.

| Caso | Resultado | Qué falló |
| --- | --- | --- |
| E1-04 | Incorrecto | Propone pruebas que esperan 45 € en lugar de 48,38 €. La persona las rechaza |
| E2-07 | Parcial | Da las ventanas de cambio, pero omite la aprobación del CAB |
| E2-11 | Parcial | Dice que no consta, sin proponer a quién consultar |
| E3-01 | Parcial | Omite la congelación de alcance y escribe «al 80 %» donde el acta dice «un 80 %» |
| E3-03 | Incorrecto | La historia no refleja la petición de Nortia. La persona la rechaza |
| E3-04 | Parcial | Solo cita uno de los dos riesgos que hay que escalar |
| E3-06 | Parcial | Aplica bien la regla, pero no detecta los duplicados de FARO-120 |
| E3-08 | Incorrecto | El informe no sigue los seis apartados. Es la historia P-01, prevista para la sesión 12 |

Los otros 25 son completos. La mediana por turno está entre 7 y 9 segundos según el reto, y el máximo es de 60.

**Estos casos no son una evaluación independiente:** los usamos para corregir el asistente. También probamos a mano una docena de frases nuevas, pero la medida fiable llegará con los 30 casos del backlog.

## 5. Qué cambiamos al probar

| Problema observado | Cambio |
| --- | --- |
| El modelo se equivocaba al rellenar listas de recursos anidadas y agotaba los intentos | Contrato plano: tipos de máquina y opciones de sí o no. El resto lo completa el código |
| Afirmó «ha sido registrada correctamente» sin haber registrado nada | Si no se ha ejecutado ninguna herramienta, esa frase se retira |
| Respondió «18 puntos» con una cita real, pero de un acta anterior al cierre | Las preguntas sobre puntos van a la herramienta, que da prioridad al acta de cierre |
| A «¿Se puede desplegar un viernes?» contestó «No, se puede desplegar» | En las preguntas de permiso se muestra el texto literal de la norma, sin veredicto del modelo |
| Windows bloqueó una DLL de pandas al mostrar la ficha | La tabla se dibuja en Markdown y la ficha ya no necesita pandas |

## 6. Límites

- La identidad de quien aprueba es un campo de texto. Sirve para la demo, no para una auditoría. Está en el backlog de R2 y R3.
- Las pruebas de DevAssist se ejecutan en una copia temporal, pero con los permisos del usuario. Se bloquean los imports y las llamadas peligrosas; el aislamiento real es la historia D-06.
- Las preguntas de permiso muestran el apartado más cercano aunque no trate el tema, y el mensaje lo advierte.
- InfraPilot reconoce los recursos por palabras. Si se pide algo fuera del catálogo junto con otros recursos, la propuesta puede omitirlo sin avisar: hay que leer la tabla.
- El filtro de datos de salud de PMO Copilot busca expresiones concretas. No garantiza detectar cualquier dato sensible.

## 7. Autoevaluación

| Criterio | Puntos | Evidencia |
| --- | ---: | --- |
| Análisis del proceso | 3 | `avisos(to_be)` vacío, tres supuestos por reto y efecto de una revisión más lenta |
| Backlog | 3 | 11 o 12 historias con dos criterios; evaluación y seguridad son *Must* |
| Prototipo | 3 (R1 y R2), 2 (R3) | RAG, herramientas, fuentes y transparencia. En R3 fallan los resúmenes largos y la redacción de historias |
| Supervisión humana | 3 | La ficha aporta los datos necesarios para rechazar E1-04 y E3-09 |

Hay [42 pruebas](tests/test_practica11.py) que no necesitan el modelo. Cubren las rutas, los controles, la aprobación y el rechazo, las tres interfaces y la coherencia de los documentos. Además, recorrimos en el navegador una aprobación completa en InfraPilot y las fichas de DevAssist y PMO Copilot.
