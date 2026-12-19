# Informe de revisión y ejecución real · Sesión 10 (Multiagente, MCP y frameworks)

**Fecha:** 17 de diciembre de 2026  
**Alcance:** comprobación de los cuatro ejercicios de la sesión 10 (`sesion_10_multiagente_frameworks/ejercicios/`), verificación del servidor y cliente MCP sobre `stdio`, ejecución completa contra **Ollama real** (`granite4:micro` y `embeddinggemma`) de los ejercicios y los dos ejemplos de frameworks (`LangChain` y `LlamaIndex`), y contraste documental frente a `ATL-OPS-008` (`08_procedimiento_gestion_cambios.md`).  
**Entorno verificado:** Python 3.12.10 con las versiones del curso: `mcp 2.3.0`, `langgraph 1.2.24`, `langchain-core 1.8.5`, `langchain-openai 1.8.5`, `llama-index-core 0.14.26`, `llama-index-llms-openai-like 0.9.0`, `llama-index-embeddings-openai 0.8.0`.

---

## 1. Resumen de comprobaciones

| Área | Qué se ha verificado | Resultado |
| --- | --- | --- |
| **Batería de pruebas automáticas (`pytest`)** | 14 pruebas de ejercicios (`tests/test_s10_ejercicios.py`) + 7 pruebas de la práctica 10 (`soluciones_profesor/sesion_10/practica/test_practica10.py`) | **21 passed** (100 % en verde con el entorno virtual del curso) |
| **Protocolo MCP real (`stdio` + recurso + errores)** | `list_tools()`, `list_resources()`, `read_resource('atlantica://indice')` y errores de seguridad/404 | 3 herramientas, 1 recurso (12 líneas válidas) y errores `is_error=True` sanitizados por MCP 2.3.0 |
| **Ej. 1 y 2 (`s10_ej2_cliente_mcp.py`) con Ollama** | Arranque de servidor `stdio` + llamada real a `granite4:micro` | **70,94 s:** invocó `buscar_documentacion`, acertó documento y ventanas de cambio y reprodujo la extrapolación **`(horario UTC)`** |
| **Ejemplo 1 (`01_langchain_basico.py`) con Ollama** | Mensajes, cadena LCEL y `@tool coste_instancia` | **90,08 s:** `coste_instancia('m6i.large')` → **85 €** exactos; sin contexto alucinó la definición de TMS |
| **Ej. 3 (`s10_ej3_multiagente.py`) con Ollama** | Grafo `investigador → redactor → revisor` en LangGraph | **65,14 s:** **1 revisión, `aprobado: True`**; acertó los 8 campos y el plazo, pero el revisor aprobó sin cita documental |
| **Ejemplo 2 (`02_llamaindex_rag.py`) con Ollama** | RAG en 15 líneas con `MarkdownNodeParser` y `embeddinggemma` | **84,38 s:** recuperó las 3 secciones exactas (`0.623`, `0.433`, `0.398`) y contestó sin inventar UTC |
| **Ej. 4 (`s10_ej4_matriz_decision.py`)** | Tabla base + análisis de sensibilidad (+1 en cada uno de los 7 criterios) | Base: LangGraph **3,67**; cambiar 1 punto en simplicidad, estabilidad o RAG cambia el ganador |

---

## 2. Protocolo MCP sobre `stdio` (herramientas, recurso y errores)

Además de las pruebas unitarias, se abrió una sesión MCP real por `stdio` contra `s10_ej1_servidor_mcp.py`:

| Comprobación MCP (`stdio`) | Resultado observado |
| --- | --- |
| `list_tools()` | `['listar_documentos', 'leer_documento', 'buscar_documentacion']` |
| `list_resources()` | `['atlantica://indice']` |
| `read_resource('atlantica://indice')` | **12 líneas** válidas. Primera línea: `- ATL-GEN-001 · Presentación de Atlántica Logística (01_presentacion_empresa.md)` |
| `call_tool('leer_documento', {'nombre': '../.env'})` | `is_error=True`, texto recibido: `Error executing tool leer_documento` (`PermissionError` en el servidor) |
| `call_tool('leer_documento', {'nombre': '99_no_existe.md'})` | `is_error=True`, texto recibido: `Error executing tool leer_documento` (`FileNotFoundError` en el servidor) |

**Comportamiento de MCP SDK 2.3.0:** ante excepciones Python estándar, `MCPServer` devuelve `is_error=True` con un mensaje genérico (`Error executing tool <nombre>`) para no exponer rutas ni trazas internas al cliente. Cuando se desea que el modelo reciba un motivo controlado (como en los servidores de la práctica 10), se lanza `ToolError("mensaje controlado")`.

---

## 3. Resultados de ejecución real con Ollama (`granite4:micro` + `embeddinggemma`)

### 3.1 Ejercicios 1 y 2 · Servidor y cliente MCP (`s10_ej2_cliente_mcp.py`)

- **Tiempo:** **70,94 s** · **Herramienta invocada:** `buscar_documentacion({"consulta":"cambios en producción","k":5})`
- **Pregunta:** *«¿Qué documento regula los cambios en producción y cuál es su ventana de cambios?»*
- **Respuesta obtenida:** cita `08_procedimiento_gestion_cambios.md`, indica la ventana (**martes y jueves de 22:00 a 02:00**) y las dos congelaciones (**15 de diciembre al 7 de enero** y **Black Friday** solo emergencias).
- **Extrapolación detectada frente a `ATL-OPS-008`:** añade **`(horario UTC)`**, un dato que **no aparece** en el documento original.

### 3.2 Ejemplo 1 · LangChain (`ejemplos/01_langchain_basico.py`)

- **Tiempo:** **90,08 s**
- **Sin contexto («¿Qué es un TMS?»):** el modelo alucinó *«Un TMS (Transtaxidermia) es un procedimiento quirúrgico…»* en lugar de *Transportation Management System*, confirmando lo visto en la sesión 4.
- **Con herramienta (`@tool coste_instancia`):** invocó `coste_instancia({'tipo': 'm6i.large'})` y respondió con exactitud: **85 €**.

### 3.3 Ejercicio 3 · Flujo multiagente con LangGraph (`s10_ej3_multiagente.py`)

- **Tiempo:** **65,14 s** · **Resultado:** `Revisiones: 1 · aprobado: True`
- **Pregunta:** *«¿Qué tiene que incluir una solicitud de cambio normal y cuándo se presenta?»*
- **Contraste con `ATL-OPS-008 §2`:**
  - **Aciertos:** recogió los **8 campos obligatorios** (descripción, motivo, sistemas afectados, plan de despliegue, plan de marcha atrás/rollback, pruebas en preproducción, ventana propuesta y responsable) y el plazo correcto (**antes del martes a las 14:00 de la misma semana**).
  - **Fallo silencioso del revisor LLM:** ni las notas ni el borrador citaron `ATL-OPS-008` (y omitieron que sin plan de marcha atrás la solicitud se rechaza sin evaluación). Aun así, `granite4:micro` respondió `APROBADO` en la primera vuelta. Conviene combinar el revisor con comprobaciones deterministas (por ejemplo, verificar la presencia de cita en código y exigir igualdad exacta `== "APROBADO"`).

### 3.4 Ejemplo 2 · RAG en diez líneas con LlamaIndex (`ejemplos/02_llamaindex_rag.py`)

- **Tiempo:** **84,38 s** · **Pregunta:** *«¿Cuáles son las ventanas de cambio en producción?»*
- **Fragmentos recuperados (`similarity_top_k=3`):**
  - `0.623` · `08_procedimiento_gestion_cambios.md` · `## 3. Ventanas de cambio`
  - `0.433` · `08_procedimiento_gestion_cambios.md` · `## 1. Tipos de cambio`
  - `0.398` · `08_procedimiento_gestion_cambios.md` · `## 2. Comité de Cambios (CAB)`
- **Comparación con el RAG propio (sesiones 5–7):** en muy pocas líneas recupera las tres secciones exactas y contesta bien sin inventar «UTC», pero oculta el prompt interno (no incluye cita documental ni las fechas exactas `15/12–07/01`) y no aporta por defecto prefijo de código (`ADR-004`), filtros ACL previos (`ADR-003`) ni ingesta incremental por huella.

### 3.5 Ejercicio 4 · Matriz de decisión y sensibilidad (`s10_ej4_matriz_decision.py`)

| Escenario | 1.º puesto | 2.º puesto | 3.º puesto | ¿Cambia el ganador? |
| --- | --- | --- | --- | --- |
| Base (`simplicidad 2, control 2, depuración 2, rag 3, multiagente 1, ecosistema 1, estabilidad 1`) | **LangGraph (3,67)** | LlamaIndex (3,58) | Sin framework (3,58) | — |
| `+1 simplicidad` | **Sin framework (3,69)** | LangGraph (3,61) | LlamaIndex (3,54) | **Sí** |
| `+1 control` | **LangGraph (3,69)** | **Sin framework (3,69)** | LlamaIndex (3,54) | Empate en cabeza |
| `+1 depuracion` | **LangGraph (3,69)** | Sin framework (3,61) | LlamaIndex (3,54) | No |
| `+1 rag` | **LlamaIndex (3,69)** | LangGraph (3,61) | Sin framework (3,46) | **Sí** |
| `+1 multiagente` | **LangGraph (3,77)** | LlamaIndex (3,54) | Sin framework (3,46) | No |
| `+1 ecosistema` | **LangGraph (3,77)** | LlamaIndex (3,61) | Sin framework (3,46) | No |
| `+1 estabilidad` | **Sin framework (3,69)** | LangGraph (3,61) | LlamaIndex (3,54) | **Sí** |

El margen inicial de 0,09 puntos se invierte modificando un único criterio: la ponderación debe justificarse desde las necesidades del cliente y quedar documentada en un ADR (como en [`soluciones_profesor/sesion_10/practica/INFORME_PRACTICA_10.md`](../soluciones_profesor/sesion_10/practica/INFORME_PRACTICA_10.md)).
