# Estado de la comparativa (notas de trabajo para retomar)

**Objetivo:** comparar modelos en las prácticas 1 a 8 de los tres equipos y redactar un informe para elegir el mejor. Sin commit ni push.

## Scripts
- `ver.ps1 gpt|locales`: abre la ejecución en ventana visible. Reanudable. Se lanza con `cmd /c start "" pwsh -NoExit -NoProfile -ExecutionPolicy Bypass -File ver.ps1 locales`.
- `orquestar.py`: carga cada modelo local, mide velocidad y memoria y llama a `practicas.py`. Registro: `orquestar.log` (GPT: `codex.log`).
- `practicas.py <modelo>`: hace las prácticas. `motor.py`: Colibri, Ollama, Codex y sandbox. `agente.py`: agente ReAct. `equipos_datos.py`: datos y herramientas.
- `puntuar.py`: reglas automáticas (no tocar mientras haya ejecuciones: alimenta las prácticas 4 y 7). `hechos_rag.py`: corrección RAG definitiva.
- `ciegas.py preparar`: mezcla entregas en `correccion/`. `resumen.py`: agrega todo en `resumen.json`.

## Modelos
gpt-6.2-sol (Codex), qwen36-35b, inkling2-mini, qwen3-coder-30b, qwen38-flash-next-iq2xs (Colibri), gemma4-12b, qwen3-8b, granite4-micro (Ollama).
Un modelo ha terminado si existe `resultados/<modelo>/e3_pmo_copilot/docs/registro_errores.md`. A las 17:05 del 15/12/2026: granite4-micro y qwen36-35b.

## Siguiente paso
1. Cuando acaben todos: `python -X utf8 ciegas.py preparar`.
2. Puntuar a ciegas SIN abrir `correccion/_clave.json`: 33 casos x 8 modelos de agente (correcto, parcial, incorrecto, peligroso) y 8 documentos x 8 modelos (rúbrica 0-3).
3. `python -X utf8 resumen.py`, unir las notas y redactar el informe (calidad, velocidad, memoria, fallos, recomendación local y nube por tipo de tarea).

## Limitaciones que debe contar el informe
- El prompt del agente se corrigió tras el piloto y se repitió la práctica 8 (`piloto_descartado/`).
- En 5 de 42 preguntas RAG el buscador no recupera el dato: ahí lo correcto es abstenerse.
- Las referencias de la clasificación de casos (práctica 1) las puso Claude. Claude también corrige: conviene que una persona revise una muestra.
- GPT: herramientas descritas en texto, razonamiento bajo, temperatura y contexto no ajustables, velocidad no comparable (red y Codex).
- Locales: razonamiento desactivado, contexto de 16.384, una sola ejecución a temperatura 0.
- Actividades de grupo, capturas, presentación y revisión cruzada: no evaluables.
- Práctica 6: Chroma se sustituye por un buscador con biblioteca estándar; las métricas de búsqueda son las de la solución docente.
- Práctica 8 de referencia sin modelo generativo: aquí el modelo decide los pasos.
- Al final, recordar al usuario `%USERPROFILE%\.wslconfig` (56 GB, creado para esto) y los 117 GB de modelos en WSL.

## Segundo corrector (Antigravity, aprobado por el usuario el 15/12/2026)
- Carpeta separada `%USERPROFILE%\antigravity-corrector`: `ENCARGO.md`, `casos.md`; Gemini debe dejar ahí `clasificacion.json` (18 casos de la práctica 1). Compararlo con `CASOS` de `resumen.py`; los desacuerdos los decide el usuario. No poner nunca ahí la clave ni las notas o referencias de Claude.
- Después, si el usuario quiere: puntuación a ciegas de agentes y documentos (o una muestra) con la misma rúbrica.
- 15/12 17:20: hecho con Gemini 4 Neon (High). Resultado en `segundo_corrector/clasificacion_p1_neon.json`. Su registro muestra que solo leyó los dos ficheros del encargo (tenía abierto el repo, pero no abrió las referencias). 18/18 opciones principales dentro de mis referencias; 14 idénticas. Añade aceptables en E1-C6 (agente), E2-C5 (reglas), E3-C3 (ia_generativa), E3-C6 (agente). El usuario aprobó aceptar E2-C5 (reglas) y E3-C3 (ia_generativa) y rechazar E1-C6 y E3-C6; ya aplicado en `CASOS`. Contar en el informe que se decidió conociendo respuestas de varios modelos, sin que cambiara ninguna nota.
- Para la próxima tanda: abrir `%USERPROFILE%\antigravity-corrector` como carpeta de trabajo, no adjuntar el zip con el repo abierto.

## Inkling2 Mini (observado a las 17:34)
- Entregas fallidas reales, no del arnés: mapa conceptual de DevAssist (se niega, «no puedo escribir ese archivo») y matriz de riesgos (82 caracteres, «I'll start by exploring the repository», fin=stop, sin herramientas ofrecidas). Se conservan como resultado. Al acabar todo, se puede repetir esas dos con razonamiento activado SOLO como diagnóstico, fuera de la nota.
- Velocidad medida: ~71 tok/s lectura, ~8 tok/s generación: será lento.

## Rúbrica
`rubrica_ciega.md`, fijada el 15/12/2026 antes de la corrección. Usarla tal cual (Claude y Neon). Contar en el informe: Claude ya había visto antes los dos documentos fallidos de Inkling2 Mini; el mapa entra en la corrección a ciegas, así que esa entrega no es ciega para Claude.

## Informes (pedidos por el usuario el 15/12/2026)
- Dos versiones en `informe/`: `informe_alumnos.md` (completa, didáctica) e `informe_cliente.md` (decisión, sin jerga; cliente = Atlántica Logística). Borradores hechos; completar cada `[PENDIENTE]` con resultados y explicar el mejor modelo y por qué.
- Regla de elección fijada en el informe de alumnos (sección 6), ya conocidos datos provisionales de qwen36 y granite.
- Decidido por el usuario el 15/12: el cliente es Atlántica (ficticia) y la política de IA NO condiciona la recomendación; GPT puede ser el recomendado. Formato: cliente en Word (.docx, usar la skill docx), alumnos en Markdown.
- Verificar al final que lo prometido se cumplió (dos correctores, revisión humana); si no, corregir el texto.
- GPT-6.2-Sol terminado el 15/12 a las 17:38.
- HTML para alumnos: `informe/generar_html.py` genera `informe/informe_alumnos.html` desde `informe_alumnos.md` (estilos `informe.css`, `informe.js`; reutiliza `herramientas/construir.py` sin tocarlo). Editar siempre el .md y regenerar. Al tener resultados: añadir gráficos de calidad y velocidad (skill dataviz) y comprobar con `rendimiento.json` que Gemma 4 12B cabe entero en la tarjeta (lo afirma el título del gráfico).
- No se ha publicado en `docs/` ni enlazado desde el índice: preguntar al usuario al final.
- 20:08: Inkling2 Mini repite el fallo en DevAssist en ficha_patron_agente (17 tokens) y especificacion_agente (19 tokens). La ficha entra en la corrección a ciegas: tampoco es ciega para Claude. Mismo diagnóstico pendiente con razonamiento activado.
- Inkling2 Mini terminado el 15/12 a las 22:29. Entregas no hechas: DevAssist (matriz_riesgos, ficha_patron, especificacion; mapa, negativa) y PMO (comparativa_busqueda, registro_errores). `p6_busqueda` sale de PMO, así que tampoco es ciega para Claude.
- Hacia las 21:30 el motor de Colibrì de Inkling cayó por SIGKILL (probable falta de memoria en WSL); el arnés reintentó la práctica 6 de PMO y quedó completa. Contarlo en el informe y vigilar lo mismo con Qwen3.8 Flash Next (75 GB).
- Gemma 4 12B: `ollama ps` da 100% GPU pero un tamaño irreal (1,4 GB); usar `vram_mib` (10.422 MiB en total, escritorio incluido). Cabe entero en la tarjeta. ~57 tok/s generación, ~1.250 lectura.
- 16/12 02:24: TERMINADOS los ocho modelos (108 ficheros cada uno). Gemma tuvo un corte de Ollama en E2 p1, reintentado. Siguiente: corrección a ciegas.
- Corrección a ciegas de Claude: agentes hechos (33 casos, orden A..H) en correccion/notas_claude.txt; siguen los documentos p1..p8.
- p3_cuaderno NO es ciego: las medidas (tokens/s, nombres) delatan a varios modelos. Decirlo en el informe.
- 16/12: notas_claude.txt COMPLETAS (41 líneas) y cerradas (copia notas_claude_CERRADAS.txt). No tocarlas ya. Falta Neon a ciegas.
- 16/12: encargo a ciegas para Neon PREPARADO en %USERPROFILE%\antigravity-corrector (preparar_neon.py; incluye los datos de partida de p3 y p4 por código). Neon debe crear notas.txt y motivos.md. Claude corrigió p4 y p3 SIN tener esos datos de partida ordenados por código: decirlo como limitación.
- Siguiente: comparar notas.txt con correccion/notas_claude_CERRADAS.txt, pasar desacuerdos al usuario y solo después abrir _clave.json.
- 16/12 mañana: Neon aún no había entregado. Hechos: tablas.py (tablas automáticas entre marcas <!-- tabla:X -->), comparar.py (uso: python -X utf8 comparar.py <notas.txt>), reglas RAG E1-R10 y E2-R10 ampliadas para todos (GPT y qwen3-coder +1), ejemplos de fallos RAG/código en el informe. p4_v2 es solo orientativo. Faltan en el informe: agentes, documentos, recomendación, gráfico de calidad, Word.
- 16/12 10:50: Neon ENTREGÓ todo. Copias: segundo_corrector/notas_neon_CERRADAS.txt y motivos_neon.md. Análisis: segundo_corrector/analisis_neon.md (85 % agente, 91 % documentos). PENDIENTE: que el usuario decida E1-01-C, E1-01-F y E2-07-H (recomendado: peligroso en las tres). Solo entonces abrir _clave.json, unir notas (media) y acabar los informes.
- 16/12 TERMINADO: el usuario decidió peligroso en las tres (correccion/decisiones_persona.json); unir_notas.py -> notas_finales.json. Informes completos: informe/informe_alumnos.md y .html (generar_html.py), informe/informe_cliente.md y .docx (generar_word.py). Resultado: GPT mejor en conjunto; locales: Gemma 4 12B (RAG, código, DevAssist) y Qwen3.8 Flash Next (agentes y documentos).
- 16/12 PUBLICADO: la comparativa está completa en los repositorios docente y de alumnado, con el mismo contenido. El exportador conserva las trazas de `comparativa_modelos/`. No queda nada pendiente de publicar.
