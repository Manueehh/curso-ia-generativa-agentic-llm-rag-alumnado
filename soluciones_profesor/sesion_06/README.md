# Sesión 6 · Soluciones del profesor

> **Material de referencia del profesor.** En el repositorio del alumnado se publica en `soluciones_profesor/sesion_06/` cuando la sesión ya se ha trabajado. Úsala para comparar con lo que hizo tu equipo, no para sustituirlo: tu entrega es tu propia versión de los ejercicios y el repositorio de tu equipo.

> **Aviso para la práctica 7.** El punto 10.3 del informe, `practica/generacion.py` y los `resultados_generacion.json` miden la abstención y las citas del RAG **del profesor**, con sus 16 preguntas. El checklist de la práctica 7 (`docs/checklist_rag.md`) tiene que medir **el RAG de vuestro equipo con vuestras preguntas**, con al menos 3 sin fuente, y justificar vuestros umbrales y acciones. Una tabla copiada de aquí no cuenta como entrega y se nota: el profesor solo usa 2 preguntas sin fuente por equipo.

## Contenido

| Ruta | Qué es |
| --- | --- |
| `s06_ej1_similitud.py` … `s06_ej4_chroma.py` | Soluciones de los cuatro ejercicios del laboratorio (las mismas que trae ya `sesion_06_embeddings_busqueda/ejercicios/`) |
| `INFORME_EJECUCION.md` | Resultados de ejecutar los ejercicios con el modelo real |
| [`practica/`](practica/README.md) | Solución de la práctica 6 para los tres equipos (DevAssist, InfraPilot y PMO Copilot) |
| [`practica/INFORME_PRACTICA_06.md`](practica/INFORME_PRACTICA_06.md) | Paso a paso de la práctica, con las mejoras para la sesión 7 en el punto 10 |
| `ADR-004.md` (solo en la copia del alumnado) | Decisión de arquitectura: estrategia de recuperación por asistente |

## Cómo se ejecuta

Desde la raíz del curso, con el entorno activado. Las pruebas de lógica no necesitan modelo; el resto necesita Ollama con los modelos indicados.

```bash
pytest soluciones_profesor/sesion_06/practica
python soluciones_profesor/sesion_06/practica/comparar.py e3_pmo_copilot
```

En la copia del alumnado, `comparar.py` y `generacion.py` guardan sus resultados en `salidas/practica6/<equipo>/` (Git lo ignora) y no modifican los JSON de referencia de `docs/`.

`practica/generacion.py` (punto 10.3 del informe) usa las métricas del **ejercicio 2 de la sesión 7**. En el repositorio del alumnado toma tu propio `sesion_07_indexacion_agentes/ejercicios/s07_ej2_evaluar_rag.py`. Hasta que lo completes, el script avisa y sus pruebas se saltan.
