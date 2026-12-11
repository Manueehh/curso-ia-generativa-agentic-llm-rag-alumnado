# Revisión intermedia · PMO Copilot (R3)

## Guion de 8 minutos

| Minutos | Contenido | Evidencia |
| --- | --- | --- |
| 0–1 | Reto y usuarios | Convertir conocimiento de proyectos en respuestas y borradores trazables, sin cambios no autorizados |
| 1–3 | Demo en directo | «¿Cuántas semanas dura cada sprint?» y R-17, la pregunta sin fuente sobre el presupuesto; enseñar respuesta, referencia y abstención |
| 3–5 | Calidad | `docs/checklist_rag.md`: métricas, umbrales, criterio de citas que no cumple y acciones previstas |
| 5–7 | Patrón | `docs/ficha_patron_agente.md`: enrutador/workflows, límite de pasos y aprobación humana |
| 7–8 | Cierre | Un acierto, una limitación medida y la siguiente mejora prioritaria |

## Preparación y plan B

Antes de la revisión, actualizar el índice con `python -m rag.ingesta` y comprobar el servicio local del
modelo. Si falla la demo en directo, mostrar capturas de las dos respuestas guardadas por el equipo junto
con sus documentos fuente; no sustituir una respuesta sin evidencia por una afirmación no verificada.

## Valoración de la revisión

Completar durante la sesión; no inventar comentarios antes de recibirlos.

| Quién | Un acierto | Una mejora |
| --- | --- | --- |
| Docente | Por recoger | Por recoger |
| Equipo 1 | Por recoger | Por recoger |
| Equipo 2 | Por recoger | Por recoger |

## Reproducir la demo

Desde la carpeta del proyecto:

```powershell
python -m rag.ingesta
python -m agente.asistente "¿Cuántas semanas dura cada sprint?"
python -m agente.asistente "¿Cuál es el presupuesto total de Faro 2.0?"
```

En la medición actual, el modelo respondió «2 semanas» para la primera pregunta y «No consta en la
documentación» para R-17. La evaluación completa y el caso de citas pendientes están en
`docs/checklist_rag.md`.
