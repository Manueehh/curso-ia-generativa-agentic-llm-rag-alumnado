# Informe de ejecución: sesión 6

**Fecha:** 10 de diciembre de 2026  
**Entorno:** Python 3.12.10, Ollama local con `embeddinggemma`, 76 fragmentos de Atlántica y 28 preguntas con fuente. Chroma 1.5.9 y `rank-bm25` 0.2.2.

Se ejecutaron los ejercicios en orden: similitud, búsqueda, evaluación y almacenamiento vectorial. El recorrido muestra cómo se pasa de representar significado con vectores a recuperar documentos, medir la calidad de la recuperación y conservar el índice.

## 1. Similitud entre frases

El fichero de funciones del ejercicio 1 no tiene un bloque ejecutable. Siguiendo su README, se ejecutó `ejemplos/01_similitudes.py`, que compara seis frases mediante embeddings y coseno.

| Comparación | Similitud coseno | Lectura |
| --- | ---: | --- |
| Pregunta sobre vacaciones (F0) / política de vacaciones (F1) | 0.708 | La pregunta y la respuesta quedan próximas pese a estar redactadas de forma distinta. |
| Comité de Cambios (F2) / reunión del CAB (F3) | 0.581 | El modelo relaciona la sigla con su nombre desarrollado. |
| Pregunta del CAB en español (F3) / pregunta en inglés (F4) | 0.629 | El embedding multilingüe reconoce que preguntan por lo mismo. |

Las diagonales de la matriz representan cada frase comparada consigo misma y valen 1.0. En la salida de consola F3 apareció como `.00`: es un error de presentación, no de similitud. El ejemplo quita el primer carácter de cualquier número menor que 1; si el valor real es apenas inferior a 1 y se redondea a `1.00`, termina mostrando `.00`. La diagonal completa se verificó con precisión y todas sus entradas redondean a 1.000000000000.

## 2. Búsqueda léxica, semántica e híbrida

Se ejecutaron las tres estrategias para cada consulta. Las referencias siguientes son sus primeros resultados.

| Consulta | BM25 | Semántica | Híbrida (RRF) |
| --- | --- | --- | --- |
| ¿Cuándo se reúne el CAB? | Procedimiento de cambios, sección «Comité de Cambios» | La misma sección | La misma sección |
| `ATL-INF-006 etiquetas` | Catálogo Terraform, sección «Etiquetas» | La misma sección | La misma sección |
| ¿Con cuánto tiempo pido los días libres? | Presentación de la empresa (**no es la fuente correcta**) | Política de vacaciones, «Días de libre disposición» | Política de vacaciones, «Días de libre disposición» |

Las tres estrategias resuelven la consulta con el identificador de etiqueta. En cambio, BM25 se desvía en la pregunta sobre días libres: las palabras de la consulta no coinciden bien con la redacción de la política. La búsqueda semántica reconoce la paráfrasis y la híbrida conserva ese resultado. En la pregunta del CAB, ambas búsquedas llegan al procedimiento aunque la consulta use una sigla.

## 3. Evaluación sobre 28 preguntas

`Hit@k` indica la proporción de preguntas cuya fuente correcta está entre los primeros `k` resultados. MRR resume la posición de esa fuente mediante el rango recíproco.

### k = 1

| Estrategia | Hit@1 | MRR | Preguntas fallidas |
| --- | ---: | ---: | --- |
| BM25 | 0.893 | 0.893 | Q06, Q07, Q17 |
| Semántica | 0.964 | 0.964 | Q19 |
| Híbrida (RRF) | 0.893 | 0.893 | Q06, Q17, Q19 |

### k = 3

| Estrategia | Hit@3 | MRR | Preguntas fallidas |
| --- | ---: | ---: | --- |
| BM25 | 0.964 | 0.923 | Q07 |
| Semántica | 1.000 | 0.982 | — |
| Híbrida (RRF) | 1.000 | 0.946 | — |

Los fallos ilustran por qué conviene inspeccionar las fuentes, no solo el porcentaje:

- **Q06 (longitud mínima de contraseñas):** BM25 pone primero una guía de Python; la política correcta aparece tercera. La semántica la coloca primera.
- **Q07 (pegar un contrato en un chatbot externo):** BM25 no recupera la política de uso de IA entre sus tres primeros. La búsqueda semántica sí la coloca primera.
- **Q17 (etiquetas obligatorias en la nube):** BM25 pone primero el catálogo Terraform y deja la política correcta en segundo lugar. La semántica invierte ese orden.
- **Q19 (versión de `postgres_gestionado`):** BM25 encuentra primero el catálogo correcto. En la búsqueda semántica, la sección de bases de datos de la política de infraestructura queda ligeramente por delante del catálogo: 0.467 frente a 0.459. RRF también pone primero la política y el catálogo segundo.

Al ampliar a tres resultados, semántica e híbrida recuperan la fuente correcta en las 28 preguntas. Sin embargo, la semántica obtiene un MRR mayor (0.982 frente a 0.946): ambas aciertan, pero la semántica tiende a colocar antes la fuente correcta. Por tanto, combinar rankings no garantiza superar a una estrategia individual; el corpus y las preguntas de evaluación importan.

## 4. Indexación y consulta con Chroma

La primera ejecución indexó **76 elementos** y devolvió estos resultados para «¿Qué tipos de instancia están permitidos?»:

1. `06_politica_infraestructura_cloud.md` · «Cómputo» — similitud 0.5326
2. `08_procedimiento_gestion_cambios.md` · «Tipos de cambio» — 0.3801
3. `11_politica_vacaciones_teletrabajo.md` · «Permisos retribuidos» — 0.3521

Con el filtro por `07_catalogo_modulos_terraform.md`, la consulta sobre el coste de una máquina quedó restringida al catálogo y devolvió `vm_linux` (0.4636) y `cluster_k8s` (0.3363). Chroma recupera fragmentos y metadatos; no genera por sí mismo una respuesta ni calcula el precio.

Se ejecutó el script una segunda vez: el recuento siguió siendo **76**, y las consultas devolvieron los mismos resultados. `upsert` reemplaza registros con los mismos IDs y evita duplicarlos. No obstante, `indexar` vuelve a llamar a `llm.embeddings` en cada ejecución; la segunda ejecución no omite el cálculo de embeddings. El índice persistente quedó en `indices/chroma/`, ruta ignorada por Git.

## Conclusión

La sesión progresa de la geometría de los embeddings a su uso en recuperación: primero se observa que textos equivalentes pueden estar próximos aunque cambien las palabras o el idioma; luego se comparan BM25, semántica y RRF; las métricas muestran qué estrategia funciona en este conjunto; finalmente, Chroma guarda los vectores y permite filtrar por metadatos. En estos datos la semántica obtiene el mejor MRR a `k=3`, pero la decisión debe basarse en pruebas propias.

**Nota de ejecución:** la captura de PowerShell mostró algunos acentos como caracteres de sustitución. Los ficheros y preguntas se leyeron en UTF-8; la incidencia afecta a la visualización de consola, no al contenido del corpus.
