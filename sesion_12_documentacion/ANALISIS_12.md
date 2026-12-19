# Práctica 12 · Revisión de las soluciones

## Alcance y reproducción

Los tres scripts de [ejercicios](ejercicios/) coinciden con los de `soluciones/` al compararlos con Git. Se ejecutó la copia de ejercicios con Python 3.12.10 y Ollama local, modelo `granite4:micro` (89962fcc7523). Para repetir desde la raíz en PowerShell se puede usar este bloque.

```powershell
$env:PYTHONIOENCODING = "utf-8"
python -m pytest sesion_12_documentacion/tests -q
Get-ChildItem sesion_12_documentacion/ejercicios/*.py | ForEach-Object { python $_.FullName }
```

Las 23 pruebas pasan. La [batería](tests/test_s12_ejercicios.py) usa respuestas simuladas para aislar la lógica. Las ejecuciones directas permiten examinar también las respuestas del modelo.

## Qué hace cada pieza

1. **Extracción.** El modelo convierte cada Markdown en un objeto Pydantic con fecha, asistentes, decisiones, acciones y riesgos. Pydantic limita probabilidad e impacto a 1–5 cuando vienen informados. El código normaliza fechas y busca nombres sin distinguir tildes o mayúsculas. Conserva fechas que no reconoce. Si faltan el responsable o la fecha de reunión, el prompt permite devolver null pero el esquema exige texto. Una excepción sin gestionar puede interrumpir todo el lote.
2. **Generación.** El modelo redacta el resumen. Python construye seis apartados, calcula 30/34 = 88 % redondeado y ordena los riesgos por exposición. Escala 16 y 15, deja 6 sin escalar. El 8 % de plazo daría ámbar, pero el piloto «En riesgo» fuerza rojo para plazo y general. El coste del 2 % da verde. El código considera crítico cualquier hito con esa etiqueta.
3. **Validación.** Cuatro reglas revisan títulos, colores, puntos y líneas. El juez puntúa de 1 a 5 y evalúa cifras, afirmaciones, claridad y escalado. El veredicto exige todas las reglas y, si hay juez, su booleano de conformidad. La puntuación carece de umbral propio. El muestreo redondea hacia arriba y conserva el orden con semilla fija. La demostración usa identificadores ficticios.

**Dependencia importante.** El segundo script usa `DATOS_EJEMPLO` escritos a mano. El tercero vuelve a generar el resumen y juzga frente a esos mismos datos. Por tanto, ni los errores del primer paso llegan al segundo ni el juez comprueba las actas originales. Tampoco se garantiza que evalúe exactamente el documento impreso por el segundo script.

## Contraste con las fuentes

El [acta del 24](../datos/atlantica/proyectos/actas/2026-11-24_seguimiento_faro2.md) respalda los puntos del sprint 22 y el riesgo 5 × 3. El [informe anterior](../datos/atlantica/proyectos/informe_estado_2026-11-20.md) respalda los hitos, el 8 % de plazo y los riesgos 4 × 4 y 2 × 3. Solo indica coste verde. El 2 % exacto carece de respaldo en ambas fuentes. Conviene distinguir la petición de apoyo que gestiona Lucía de una decisión formal pendiente de dirección.

La [metodología ATL-PMO-009, apartados 4 y 5](../datos/atlantica/documentos/09_metodologia_proyectos.md) exige también el semáforo de alcance y un responsable y plan de respuesta por riesgo. La plantilla del ejercicio omite esos campos. Antes de cambiarla hay que ampliar también el validador, que busca literalmente la cabecera de tres columnas.

## Pruebas adicionales ejecutadas

| Caso | Resultado observado | Corrección recomendada |
| --- | --- | --- |
| Fecha 31/02/2026 | Devuelve 2026-02-31 | Validar con datetime.date y usar el año de la reunión para fechas parciales. |
| Buscar Ana Pérez en «Ana López» | Devuelve verdadero | Comprobar la identidad completa cuando conste y señalar coincidencias ambiguas. |
| Informe alterado con el siguiente código | Pasan las cuatro reglas | Analizar cada sección por separado y recalcular porcentaje, colores, exposición y escalado desde las entradas. |

Para reproducir el último caso desde un intérprete en la raíz del repositorio se puede ejecutar lo siguiente.

```python
import sys
sys.path.insert(0, "sesion_12_documentacion/ejercicios")
import s12_ej2_generacion as g
import s12_ej3_validacion as v

doc = g.generar_informe(g.DATOS_EJEMPLO, "A\nB\nC")
doc = doc.replace("Rojo | Rojo | Verde", "Verde").replace("88 %", "99 %")
doc = doc.replace("30 de", "130 de").replace("Sí", "No")
print(v.comprobaciones(doc, 30, 34))
```

La cadena «30 de 34 puntos» aparece dentro de «130 de 34 puntos». Una sola celda verde satisface la prueba de colores. El porcentaje y el escalado quedan sin verificar. Esta prueba evalúa exclusivamente las reglas.

## Resultados con el modelo real

Los tres procesos terminaron con código 0. El veredicto documental fue **REVISIÓN HUMANA**.

| Acta de noviembre | Acciones | Riesgos | Contraste manual con el original |
| --- | ---: | ---: | --- |
| 03 | 3 | 1 | Las tres tareas, responsables y fechas coinciden con la tabla. |
| 10 | 3 | 1 | Presenta como tarea el escalado que Lucía ya realizó. Conserva «12» como fecha de Andrés y no recoge explícitamente la incorporación de los requisitos de seguridad. |
| 17 | 3 | 2 | Las tres fechas quedan vacías. Los plazos 19/11 y 1/12 están en las descripciones. El viernes de Lucía requiere interpretación. |
| 24 | 3 | 1 | Omite la fusión de historias duplicadas que Andrés debe realizar el 26/11. |

Las cuatro fechas de reunión se normalizaron correctamente. Ninguna de las cuatro actas produjo avisos. Buscar nombres y comprobar que los riesgos tengan dos valores no permite detectar omisiones, comprobar si una tarea sigue abierta ni verificar a quién se asignó.

**Informe del ejercicio 2.** El resumen ocupa una línea y sitúa la congelación el 12/12/2026. La tabla y la fuente indican 11/12/2026. La parte calculada da los resultados esperados. El caso muestra por qué también hay que verificar los datos repetidos en la prosa.

**Validación del ejercicio 3.** Pasan secciones, semáforo y cifras. Falla el resumen con una línea de las tres exigidas. El juez da 4/5 y considera que cumple por la coherencia de los datos, la claridad y el escalado. Su rúbrica no exige contar líneas. La regla bloquea la aprobación. Como el tercer script no imprime su resumen, no se puede afirmar que el juez haya visto la fecha errónea del segundo. La muestra del 20 % sobre 12 identificadores fue acta_0, acta_1 y acta_10.

## Cobertura de la práctica y prioridades

La [práctica](ejercicios/PRACTICA_12.md) distingue los ejercicios individuales de la entrega por equipos. Por el ejemplo Faro 2.0 se toma R3 como referencia para valorar estos archivos.

1. **Pipeline.** Conectar las actas y el backlog con la generación, proponer historias a partir de acciones y aplicar problemas_preparacion. Completar la plantilla normativa y guardar en salidas/ el mismo documento que se someterá a validación.
2. **Trazabilidad.** Registrar fichero y fragmento por campo, conservar el texto original y la fecha normalizada, identificar cálculos y guardar modelo y huella del prompt. Contrastar las fechas y cifras del resumen con la entrada antes de aprobar.
3. **Validación.** Hay cuatro reglas y un juez. Faltan cinco entradas distintas con resultados persistidos y pruebas de regresión para los fallos anteriores. Cuatro actas procesadas no equivalen a cuatro informes validados.
4. **Calibración y política.** Falta que personas puntúen los cinco documentos con la misma rúbrica y documenten discrepancias en docs/informe_validacion.md. Como propuesta inicial, revisar el 100 % durante la calibración. Después, revisar siempre discrepancias, datos sin fuente y riesgos escalados, más un 20 % del resto como muestra provisional. Ajustar el porcentaje según los errores que se escapen. La muestra de demostración no justifica por sí sola esa tasa.
