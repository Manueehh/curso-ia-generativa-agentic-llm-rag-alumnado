# Comparativa de búsqueda

| Configuración | Hit@1 | Hit@3 | Hit@3 trozo | MRR | Fallos Hit@1 | Latencia (ms) |
|---|---|---|---|---|---|---|
| BM25 | 0.643 | 0.929 | 0.857 | 0.774 | E2-R06, E2-R07, E2-R10, E2-R11, E2-R12 | 0.17 |
| Semántica (`embeddinggemma`) | 0.786 | 1.0 | 1.0 | 0.893 | E2-R10, E2-R11, E2-R13 | 39.14 |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.929 | 0.863 | E2-R06, E2-R10, E2-R12 | 38.81 |
| Semántica con trozos de 500 caracteres (81 trozos) | 0.857 | 1.0 | 1.0 | 0.929 | E2-R10, E2-R13 | 37.97 |
| Variante: híbrida RRF k=10, 10 candidatos | 0.786 | 0.929 | 0.929 | 0.863 | E2-R06, E2-R10, E2-R12 | 40.81 |
| Variante: híbrida RRF k=60, 5 candidatos | 0.786 | 1.0 | 1.0 | 0.881 | E2-R06, E2-R10, E2-R12 | 38.48 |
| Mejora: semántica con código en el prefijo | 0.857 | 1.0 | 1.0 | 0.929 | E2-R10, E2-R11 | 37.92 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.929 | 1.0 | 1.0 | 0.964 | E2-R10 | 36.92 |
| Mejora: híbrida RRF con código en el prefijo | 0.714 | 0.929 | 0.929 | 0.827 | E2-R06, E2-R07, E2-R10, E2-R12 | 40.19 |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.929 | 1.0 | 1.0 | 0.964 | E2-R10 | 36.69 |

## Análisis de los fallos

- **E2-R06** (parafrasis, fuente `06_politica_infraestructura_cloud.md`): falla en BM25, híbrida RRF (k=60, 20 candidatos), híbrida RRF k=10/10 candidatos y híbrida RRF k=60/5 candidatos. En BM25 el top-3 incluye `07_catalogo_modulos_terraform.md`, `01_presentacion_empresa.md` y `05_arquitectura_referencia.md`; en híbrida RRF, `07_catalogo_modulos_terraform.md`, `05_arquitectura_referencia.md` y `03_politica_uso_ia.md`. El fallo se concentra en configuraciones que no usan prefijo de código ni deduplicación, lo que sugiere que el problema es de **vocabulario/representación**: la pregunta parafrasea la política y el retriever no la alinea con el documento correcto.
- **E2-R07** (parafrasis, fuente `06_politica_infraestructura_cloud.md`): falla solo en BM25 (top-3: `02_politica_seguridad_informacion.md`, `06_politica_infraestructura_cloud.md`, `07_catalogo_modulos_terraform.md`). El documento correcto aparece en el top-3, pero no en el primer puesto; es un fallo de **ordenación**, no de recuperación.
- **E2-R10** (parafrasis, fuente `08_procedimiento_gestion_cambios.md`): falla en prácticamente todas las configuraciones (BM25, semántica, híbrida RRF, semántica 500 caracteres, híbrida RRF k=10/10, híbrida RRF k=60/5, semántica con código en el prefijo, semántica 500 caracteres con código en el prefijo y ganadora deduplicada). En BM25 el top-3 incluye `03_politica_uso_ia.md`, `08_procedimiento_gestion_cambios.md` y `06_politica_infraestructura_cloud.md`; en semántica, `10_procedimiento_incidencias.md`, `08_procedimiento_gestion_cambios.md` y `03_politica_uso_ia.md`. El documento correcto aparece en el top-3 en todas las configuraciones, pero nunca en el primer puesto. Esto apunta a una **pregunta ambigua** o a una fuente con solapamiento temático con `03_politica_uso_ia.md` y `10_procedimiento_incidencias.md`, más que a un fallo de troceado.
- **E2-R11** (código, fuente `07_catalogo_modulos_terraform.md`): falla en BM25, semántica y semántica con código en el prefijo. En BM25 el top-3 incluye `06_politica_infraestructura_cloud.md`, `07_catalogo_modulos_terraform.md` y `11_politica_vacaciones_teletrabajo.md`; en semántica, `06_politica_infraestructura_cloud.md`, `07_catalogo_modulos_terraform.md` y `03_politica_uso_ia.md`. El documento correcto aparece en el top-3, pero no en el primer puesto. Es un fallo de **ordenación** en consultas de código, posiblemente por solapamiento con la política de infraestructura.
- **E2-R12** (código, fuente `07_catalogo_modulos_terraform.md`): falla en BM25, híbrida RRF (k=60, 20 candidatos), híbrida RRF k=10/10 candidatos, híbrida RRF k=60/5 candidatos y híbrida RRF con código en el prefijo. En BM25 el top-3 incluye `04_guia_estilo_python.md`, `06_politica_infraestructura_cloud.md` y `07_catalogo_modulos_terraform.md`; en híbrida RRF, `06_politica_infraestructura_cloud.md`, `04_guia_estilo_python.md` y `07_catalogo_modulos_terraform.md`. El documento correcto aparece en el top-3, pero no en el primer puesto. Es un fallo de **ordenación** en consultas de código, con interferencia de `04_guia_estilo_python.md` y `06_politica_infraestructura_cloud.md`.
- **E2-R13** (código, fuente `06_politica_infraestructura_cloud.md`): falla en semántica y semántica con trozos de 500 caracteres. En semántica el top-3 incluye `07_catalogo_modulos_terraform.md`, `06_politica_infraestructura_cloud.md` y `03_politica_uso_ia.md`; en semántica 500 caracteres, `07_catalogo_modulos_terraform.md`, `06_politica_infraestructura_cloud.md` y `03_politica_uso_ia.md`. El documento correcto aparece en el top-3, pero no en el primer puesto. Es un fallo de **ordenación** en consultas de código, con interferencia de `07_catalogo_modulos_terraform.md`.

## Decisión

Usar la **Sesión 7: ganadora deduplicada (1 trozo por documento)**.

Justificación con los datos:
- Es la configuración con mejor Hit@1 (0.929) y mejor MRR (0.964), empatada con la semántica 500 caracteres con código en el prefijo, pero con latencia ligeramente menor (36.69 ms frente a 36.92 ms).
- Alcanza Hit@3 = 1.0 y Hit@3 trozo = 1.0, con un único fallo Hit@1 (E2-R10), que es una pregunta ambigua con solapamiento temático y no un fallo de troceado.
- La deduplicación a 1 trozo por documento evita que un mismo documento ocupe varias posiciones del top-3, lo que mejora la diversidad y la precisión del primer resultado.
- La latencia (36.69 ms) es comparable a las demás configuraciones semánticas (~37-40 ms), muy por encima de BM25 (0.17 ms) pero con una mejora sustancial en calidad de recuperación.

La única configuración con el mismo Hit@1 y MRR es la semántica 500 caracteres con código en el prefijo, pero la ganadora deduplicada es preferible por su latencia ligeramente menor y por la deduplicación, que reduce la redundancia en el top-3.