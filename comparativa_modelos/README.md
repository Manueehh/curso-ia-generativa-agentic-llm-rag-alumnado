# Comparativa de ocho modelos en las prácticas 1 a 8

Ocho modelos de IA, siete locales y uno en la nube, han hecho las prácticas de los tres equipos. Aquí está todo: los informes, las respuestas de cada modelo, las notas y los programas.

**Empieza por el [informe para el alumnado](informe/informe_alumnos.md).** Hay una versión con diseño: descarga el repositorio y abre `informe/informe_alumnos.html` en el navegador.

## Resultado en cuatro líneas

- **Mejor en conjunto:** GPT-6.2-Sol, en la nube.
- **Mejor local para RAG, código y DevAssist:** Gemma 4 12B.
- **Mejor local para agentes y documentos:** Qwen3.8 Flash Next, aunque es lento y usa 48 GB de RAM.
- **Descartado para usar herramientas:** Granite 4 Micro, con 7 respuestas peligrosas de 33.

## Qué hay en cada sitio

| Ruta | Contenido |
| --- | --- |
| [`informe/`](informe/) | Informe para el alumnado (Markdown y HTML) e informe para el cliente (Word y Markdown) |
| [`resultados/`](resultados/) | Lo que entregó cada modelo, por equipo: documentos, código, respuestas y trazas de los agentes |
| [`rubrica_ciega.md`](rubrica_ciega.md) | Criterios con los que se puntuó |
| [`correccion/`](correccion/) | Entregas sin nombre, notas del primer corrector y clave que relaciona cada código con su modelo |
| [`segundo_corrector/`](segundo_corrector/) | Notas del segundo corrector y [análisis de las diferencias](segundo_corrector/analisis_neon.md) |
| [`notas_finales.json`](notas_finales.json) y [`resumen.json`](resumen.json) | Notas unidas y resultados de las comprobaciones automáticas |
| [`piloto_descartado/`](piloto_descartado/) | Primera prueba de los agentes, repetida porque nuestro prompt tenía un error |
| [`ESTADO.md`](ESTADO.md) | Diario de trabajo, con las decisiones y los problemas encontrados |

## Antes de usar lo que hay aquí

- **Las respuestas de los modelos contienen errores a propósito:** se guardan tal como salieron. No las uséis como solución de una práctica.
- **El código de `resultados/` lo escribieron los modelos.** No lo ejecutéis directamente en vuestro equipo.
- **Atlántica Logística es ficticia**, igual que las contraseñas que aparecen en algún ejemplo de Terraform.

## Comprobar los cálculos

Desde esta carpeta, sin volver a ejecutar ningún modelo:

```bash
python -X utf8 comparar.py segundo_corrector/notas_neon_CERRADAS.txt
python -X utf8 unir_notas.py
```

Repetir las pruebas completas exige Windows con WSL, Ollama, Colibrì, Codex y una tarjeta gráfica de 12 GB. Los modelos locales tardaron unas 10 horas.
