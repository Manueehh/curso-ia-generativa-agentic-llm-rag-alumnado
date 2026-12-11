# Checklist de calidad del RAG · PMO Copilot (R3)

Evaluación real de las **23 preguntas** de `evals/preguntas_recuperacion.jsonl`, ejecutada el 11/12/2026
con `embeddinggemma` para embeddings y `granite4:micro` para generación. Se recuperan cuatro fragmentos
por pregunta. Las métricas se calcularon con el código del ejercicio 2: recuperación y citas sobre las
18 preguntas con fuente; abstención sobre las 5 preguntas sin fuente. Resultados y respuestas:
[`resultados_rag.json`](../evals/resultados_rag.json).

| Criterio | Valor | Umbral | ¿Cumple? |
| --- | ---: | ---: | --- |
| Recuperación: fuente correcta entre los cuatro primeros | 0,944 | ≥ 0,85 | Sí |
| Abstención correcta en preguntas sin fuente | 1,000 | 1,00 | Sí |
| Cita correcta de la fuente | 0,500 | ≥ 0,80 | **No** |
| Cobertura de términos de la respuesta esperada | 0,768 | ≥ 0,50 | Sí |

Los umbrales son los de `UMBRALES` del ejercicio 2. El 0,85 de recuperación exige que la fuente esté
disponible en casi todas las consultas. La abstención debe ser 1,00: inventar una cifra que acabe en un
informe a dirección incumple ATL-IA-003 §3.6. El 0,80 de citas mantiene trazabilidad suficiente para
revisar las afirmaciones; la cobertura de 0,50 comprueba que la respuesta recoja al menos la mitad de
los términos esperados, aunque por sí sola no demuestra que sea correcta. Las medias excluyen las
preguntas donde esa métrica no aplica.

## Criterio que no cumple

### Cita correcta: 0,500 (9 de 18)

Fallaron R-02, R-06, R-09, R-10, R-11, R-13, R-14, R-15 y R-20. En seis respuestas el modelo dio
información sin añadir `[n]`; en R-11 se abstuvo aunque la metodología estaba entre los cuatro
fragmentos. R-09 tampoco recuperó el acta del 24/11 y el modelo se abstuvo. R-13 respondió 30 de 34,
el dato del cierre, pero no citó el fragmento correspondiente, que apareció tercero. Por tanto, aquí
hay fallos de formato y un fallo de recuperación, no una única causa.

**Acciones previstas:**

1. Validar cada `[n]` contra los fragmentos incluidos. Si falta o no corresponde a la fuente, pedir una
   corrección; si vuelve a fallar, abstenerse y dejar el caso para revisión.
2. Para R-09, probar deduplicar por documento antes de cambiar la configuración. En la medición del
   docente, limitar a un fragmento por documento elevó Hit@3 por trozo a 1,0; es una hipótesis que
   falta medir sobre este corpus. También se probará una reformulación de la consulta con «certificado»
   y «correo».
3. Para R-13, aplicar la regla de fuente de verdad de ADR-002 y añadir una validación temporal final.
   La búsqueda ya detecta fechas explícitas, pero PMO aún necesita impedir que un informe de mitad de
   sprint se confunda con el acta de cierre y exigir la cita de la fuente elegida.
4. No adoptar sin volver a medir la variante de un fragmento por párrafo para las actas: el docente
   observó que arregla una pregunta y estropea otra. La deduplicación se medirá como experimento
   separado.

## Lectura de los criterios que sí cumplen

- **Recuperación, 0,944 (17/18):** supera el objetivo; R-09 («aviso a las tiendas») es la excepción.
  La abstención ante la falta de evidencia evita inventar, pero no resuelve la consulta.
- **Abstención, 1,000 (5/5):** R-17, R-18 y las nuevas R-21 a R-23 recibieron «No consta en la
  documentación». Se mantienen las cinco como casos negativos para futuras ejecuciones. En la
  comparación del docente, `gemma3:4b` con salida estructurada fue la opción que mejor funcionó para
  abstenerse; se puede probar en el evaluador, sin cambiar el modelo del agente, que necesita
  herramientas.
- **Cobertura, 0,768:** supera el umbral. R-09 y R-11 puntúan 0 porque el sistema se abstuvo; R-13
  también puntúa 0 porque la respuesta numérica no incluye la explicación temporal que espera la
  referencia. Los tres casos requieren revisión aunque el promedio global pase.

## Reproducibilidad

Desde la carpeta del proyecto, con los modelos y el servicio local configurados:

```powershell
python -m rag.ingesta
python -m evals.evaluar_rag
pytest
```

La ejecución actual quedó registrada en `evals/resultados_rag.json`. El índice persistente se excluye
de Git y se puede regenerar con `python -m rag.ingesta --reindexar`.
