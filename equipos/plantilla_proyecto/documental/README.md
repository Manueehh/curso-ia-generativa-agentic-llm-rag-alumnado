# Pipeline documental · PMO Copilot (sesión 12)

El pipeline implementa el reto R3: transforma actas y el backlog del proyecto Faro 2.0 en borradores de informe de estado y propuestas de historias. La estructura, las cifras, la exposición y el escalado se construyen en código; el LLM extrae/redacta texto estructurado. Toda afirmación extraída lleva una cita literal con archivo y línea. Las citas se reintentan y verifican; si el resumen sigue sin referencias válidas, se sustituye por tres citas literales con una advertencia. Las acciones de tablas, secciones y párrafos explícitamente marcados y las decisiones que figuran en el apartado para dirección se extraen determinísticamente; se descartan con aviso las acciones sin responsable explícito. Los riesgos con probabilidad e impacto explícitos se completan desde la fuente y no se convierten en hitos.

## Ejecución

Desde `equipos/plantilla_proyecto/` y con el servicio LLM configurado:

```powershell
python -m documental.pipeline
```

Genera cinco casos distintos en `salidas/documental/`: cuatro actas reales y un cierre de sprint con actas del 17 y 24 de noviembre y el informe del 20 de noviembre. Cada caso contiene un informe y una validación con diez comprobaciones deterministas y juez LLM. Si no queda ninguna historia válida, las comprobaciones de DoR, Gherkin y alcance aparecen como fallidas; no se aprueban vacuamente listas vacías. Las propuestas administrativas, fuera de alcance o duplicadas se descartan con una advertencia visible. No se modifican las fuentes ni el backlog.

```powershell
python -m pytest tests/test_documental.py -v
```

Las pruebas usan el LLM falso (33 pruebas). El esquema rechaza historias sin título «Como… quiero… para…», dos criterios Gherkin completos o estimación de la serie permitida. Los borradores no se aprueban automáticamente: las historias se contrastan con `equipos.e3_pmo_copilot.herramientas.problemas_preparacion`, y la salida conserva la etiqueta de borrador pendiente de revisión humana.

## Trazabilidad y límites

- Los resúmenes tienen tres líneas; las extracciones incluyen referencia verificable a una línea literal.
- El texto de cada cita se comprueba contra la fuente y la línea indicada.
- Fechas se normalizan en código; los hitos ya pasados se excluyen. Exposición y umbral de escalado se calculan con `exposicion_riesgo`.
- Las acciones y tablas de riesgos se acumulan; los riesgos duplicados se consolidan y el informe incluye el plan de respuesta («No consta» si la fuente no lo da).
- El semáforo queda como «No consta» cuando las fuentes no permiten calcularlo; no se infieren desviaciones.
- Las líneas con información de salud se omiten antes de enviar el contexto al modelo.
- Huella SHA-256 del prompt y modelo configurado quedan en cada documento; la rúbrica y el hash de su ejecución quedan en la validación.
- El quinto caso es un conjunto de fuentes agregado y se identifica como tal; no se presenta como una quinta acta independiente.
- En las cinco entradas actuales no se propone una historia nueva: las peticiones de MFA y ocultación de datos ya están en FARO-120 y FARO-141, y las demás acciones no definen una funcionalidad distinta. Las tres comprobaciones de historias quedan en ❌ hasta que el equipo aporte una acción y backlog que justifiquen una propuesta no duplicada.

Enunciado y criterios: `sesion_12_documentacion/ejercicios/PRACTICA_12.md`.
