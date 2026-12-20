# PMO Copilot · Faro 2.0

Solución independiente para la práctica 12, reto R3. [Abrir la validación y los cinco informes](docs/informe_validacion.md).

## Ejecución desde la raíz del curso

Usa el entorno Python del curso con Pydantic 2, el cliente de OpenAI y pytest. La configuración de modelo se toma de `comun.llm`. La ejecución incluida se hizo con Ollama local y `granite4:micro`.

```powershell
python -X utf8 sesion_12_documentacion/pipeline_pmo/documental/pipeline.py
python -m pytest sesion_12_documentacion/pipeline_pmo/documental -q
```

El primer comando regenera los Markdown y el registro de validación. Reutiliza una respuesta guardada cuando coinciden el modelo, la temperatura, el esquema y el prompt. Añade `--renovar` para volver a consultar el modelo. Guarda antes cualquier edición manual de las salidas que quieras conservar.

## Cómo leer el informe

- **A** identifica la línea del acta de esa semana. El quinto caso procede de [una simulación](simulacion.md). Las cuatro actas del curso están en [proyectos/actas](../../datos/atlantica/proyectos/actas/).
- **B** apunta al [backlog](../../datos/atlantica/proyectos/backlog.json). Es una instantánea sin fecha. Los puntos semanales se toman del acta. La suma de los elementos del sprint y los marcados como Hecho sirve de contraste. Las diferencias quedan abiertas.
- **P** indica una sección del [informe del 20 de noviembre](../../datos/atlantica/proyectos/informe_estado_2026-11-20.md). El informe del 24 recupera de ahí el último semáforo conocido, hitos y riesgos. El resto de semanas sin datos suficientes se marca como tal.
- Las historias son borradores. La acción procede del acta. El objetivo, el beneficio y los criterios se proponen mediante reglas específicas de Faro en `REGLAS`. Los puntos del elemento relacionado se muestran como estimación provisional. Se ejecuta `problemas_preparacion` del equipo R3. Producto debe confirmar dependencias, estimación y posibles duplicados. El backlog queda intacto.

## Trazabilidad y límites

El modelo redacta una frase a partir del párrafo de avance. Una heurística contrasta cantidades, nombres y algunas expresiones de riesgo. Si detecta una incidencia, usa un extracto y registra la alerta. La redacción puede contener errores semánticos aunque pase ese filtro. El código completa las otras dos líneas y las tablas. La extracción está adaptada a los formatos del lote, con una reunión por semana. Para otras actas hay que ampliar los patrones de acciones, las relaciones con el backlog y las pruebas.

Los ocho controles comparan cada parte guardada con la reconstrucción desde las fuentes y la respuesta registrada. Además cuentan las líneas, verifican las cuatro columnas del semáforo y recalculan exposición y escalado. Esta comparación detecta alteraciones posteriores. Un error compartido por la plantilla y su reconstrucción puede pasar inadvertido. Por eso se incluyen pruebas de casos concretos, un juez y revisión humana.

El juez recibe el acta y el documento guardado. Cada solicitud se archiva en `salidas/llm/` con las doce primeras posiciones de su SHA-256 como nombre. Las huellas completas están en [validacion.json](salidas/validacion.json). Los registros incluyen texto de las fuentes y deben tratarse con la misma confidencialidad.

## Calibración

Una persona debe evaluar los mismos cinco documentos con la rúbrica del informe. Para registrar la comparación, sustituye los valores nulos de [revision.json](docs/revision.json) por notas enteras de 1 a 5 y ejecuta lo siguiente.

```powershell
python -X utf8 sesion_12_documentacion/pipeline_pmo/documental/pipeline.py --calibrar
```

La calibración verifica las huellas de los documentos y actualiza la tabla sin llamar al modelo. Si cambian las entradas o se renuevan los informes, las notas deben corresponder a las nuevas versiones.

Para verificar sin conexión las fuentes, los informes y la versión exacta enviada al juez, ejecuta desde la raíz `python -X utf8 sesion_12_documentacion/pipeline_pmo/documental/verificar.py`.
