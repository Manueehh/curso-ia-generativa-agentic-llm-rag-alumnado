# Arquitectura de código de referencia

Estructura modular y contratos técnicos para un nuevo proyecto de agente local, independiente de frameworks y lista para crecer de prototipo a piloto.

---

## 1. Estructura de repositorio recomendada

```text
mi-agente/
├── README.md                  # Instalación, uso, arquitectura, límites conocidos
├── .env.example               # Plantilla de configuración (sin secretos)
├── .gitignore                 # Excluye .env, indices/, salidas temporales, trazas sensibles
├── requirements.txt
├── pytest.ini
├── app.py                     # Interfaz (ej. Streamlit), si aplica
├── comun/
│   ├── llm.py                 # Cliente OpenAI-compatible + estructurado() + LLMFalso
│   └── trazas.py              # Registro estructurado en JSONL
├── prompts/
│   ├── sistema_v1.md
│   └── sistema_v2.md
├── rag/
│   ├── ingesta.py             # Saneado fail-fast + ingesta incremental con manifiesto SHA-256
│   └── busqueda.py            # Híbrida BM25 + embeddings + fusión RRF + degradación léxica
├── herramientas/
│   ├── registro.py            # Lista blanca, Pydantic extra="forbid", confirmación humana
│   └── cliente_<sistema>.py   # Timeout, reintentos exponenciales, traducción de errores
├── agente/
│   ├── guardarrailes.py       # Entrada, política de herramientas y salida
│   ├── asistente.py           # Bucle ReAct con límite de pasos, bucles y reloj
│   ├── interfaz.py            # Enrutador determinista (código vs RAG directo vs agente/flujo)
│   └── flujo.py               # Multiagente (ej. LangGraph), solo si la matriz lo justifica
├── mcp/                       # Opcional: servidor MCP para herramientas de lectura
├── documental/                # Opcional: extracción JSON -> plantilla -> validación
├── evals/
│   ├── golden_set.jsonl       # >= 30 casos en 5 tipos
│   ├── preguntas_recuperacion.jsonl
│   ├── evaluar_rag.py
│   ├── evaluar.py             # 2 capas: determinista + juez LLM + regresiones
│   ├── red_teaming.py         # OWASP LLM + ataques del dominio
│   └── carga.py               # p50/p95 para 1, 4 y 8 usuarios (motor y asistente)
├── tests/                     # Tests deterministas con LLMFalso
├── docs/
│   ├── canvas_caso_uso.md
│   ├── matriz_riesgos.md
│   ├── ficha_patron.md
│   ├── especificacion_agente.md
│   ├── contrato_herramientas.md
│   ├── matriz_decision.md
│   ├── plan_validacion.md
│   ├── informe_evaluacion.md
│   ├── ficha_agente.md
│   └── adr/
├── indices/                   # Ignorado por Git (reconstruible)
├── salidas/                   # Evaluaciones, línea base, informes generados
└── trazas/                    # JSONL de ejecución y aprobaciones humanas
```

---

## 2. Configuración por entorno (`.env.example`)

```dotenv
# Motor compatible con API OpenAI (Ollama, LM Studio, vLLM o nube)
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=ollama
CHAT_MODEL=gemma4:12b
EMBED_MODEL=embeddinggemma
LLM_TIMEOUT=120

# Opcional: API del sistema destino
# BACKLOG_API_URL=http://127.0.0.1:8765
# BACKLOG_API_KEY=
```

*Nota:* en CPU sin GPU puede hacer falta subir `LLM_TIMEOUT` (ej. `300` o `600`). En modelos grandes de servidor con razonamiento, recuerda mantener `max_tokens >= 600` o desactivar `thinking` cuando no sea necesario.

---

## 3. Cliente LLM común y `LLMFalso` (`comun/llm.py`)

Interfaz mínima:
- `chat(entrada, sistema=..., temperatura=0.2, ...)` → `str`
- `chat_completo(entrada, herramientas=..., formato=..., ...)` → respuesta cruda OpenAI (necesaria para `tool_calls`)
- `estructurado(entrada, ModeloPydantic, reintentos=2, ...)` → instancia Pydantic validada; si falla JSON o `ValidationError`, reenvía el error al modelo y reintenta.
- `embeddings(textos, lote=32)` → `list[list[float]]`
- `ultima_llamada`: registra modelo, segundos, tokens de entrada y salida (y `tokens_por_segundo`).
- `usar_llm_falso(respuestas)`: cola determinista donde cada elemento es un texto, un dict `{"herramienta": nombre, "argumentos": {...}}` o una función `f(mensajes)`. Genera además vectores deterministas por hash para no mezclar cachés de embeddings reales y falsos (usa nombres de colección distintos cuando `es_falso()` es `True`).

---

## 4. Ingesta incremental y búsqueda híbrida (`rag/`)

### Manifiesto SHA-256 (`indices/<coleccion>_manifiesto.json`)
Calcula la huella de cada documento con:
```python
sha256(json.dumps({"titulo": doc.titulo, "texto": doc.texto, "metadatos": doc.metadatos},
                  ensure_ascii=False, sort_keys=True, separators=(",", ":")))
```
Guarda también en el manifiesto la `VERSION_ESTRATEGIA` de troceado y el `EMBED_MODEL`. Si cualquiera cambia, fuerza reindexación completa (`--reindexar`). Si no cambia:
- `nuevos`: embeber e insertar (`upsert`).
- `modificados`: borrar sus trozos previos por metadato `documento` y volver a embeber.
- `eliminados`: borrar sus trozos.
- `sin_cambios`: omitir (0 llamadas al modelo de embeddings).

### Saneado previo (fail-fast)
Antes de trocear o embeber, aplica reglas de saneado (anonimizar datos sensibles no necesarios). Después valida que no queden términos restringidos; si queda alguno, lanza `ValueError` y detiene la ingesta.

### Búsqueda híbrida con RRF
Combina el ranking de BM25 (léxico: exacto para códigos, siglas, IDs) y el de embeddings en coseno (semántico):
```python
score_rrf(doc) = sum(1.0 / (k + posicion_en_ranking))  # k = 10 como punto de partida
```
- Aplica filtros de metadatos (`tipo`, `fecha`, etc.) **antes** de recortar el top-k, nunca después (evita devolver vacío cuando hay documentos válidos).
- Envuelve la llamada a embeddings en manejo de errores: si cae el servicio, degrada a modo léxico BM25 y añade un aviso explícito en la respuesta/metadatos.

---

## 5. Registro de herramientas y política (`herramientas/registro.py`)

Puntos clave:
1. Cada herramienta declara un modelo Pydantic con `model_config = ConfigDict(extra="forbid")` para impedir argumentos inventados.
2. El docstring de la función (normalizado a una línea) y el JSON Schema del modelo son **exactamente** lo que ve el LLM.
3. Antes de ejecutar, evalúa en este orden:
   - `PoliticaHerramientas`: lista blanca, máximo de llamadas (ej. 8), reloj de tiempo contado **desde la primera herramienta** (no desde la instanciación, para que una inferencia lenta inicial en CPU no agote el presupuesto), y **máximo 1 intento de acción con efectos** por tarea.
   - Existencia de la herramienta, parseo de JSON y validación Pydantic (`extra="forbid"`).
   - Confirmación humana (`con_efectos=True`): si no está confirmada, devuelve `ERROR: acción no autorizada: hace falta confirmación de la persona...` sin ejecutar ni mutar nada.
4. En llamadas a APIs externas:
   - Timeout explícito (ej. `5 s`).
   - Reintentos con backoff (`0,5 - 1 - 2 s`) solo en errores transitorios (`429`, `500`, `502`, `503`, `504`, timeout, red) y operaciones idempotentes.
   - Mensajes diferenciados para `404`, `401`, `400/422` y agotamiento de reintentos.
   - **Modo degradado:** si todas las consultas al sistema en vivo fallan, impide que el modelo responda inventando datos de ese sistema.

---

## 6. Bucle ReAct y guardarraíles en 3 capas

### Bucle (`agente/asistente.py`)
- Máximo de pasos (ej. 6-8).
- Detección de bucles: normaliza el JSON de argumentos (`sort_keys=True`) y corta si la clave `nombre:argumentos` se repite ≥ `max_repeticiones` (ej. 2).
- Reintento único opcional si el modelo intenta abstenerse *sin haber llamado a ninguna herramienta*.
- Traza JSONL por ejecución: `inicio`, `modelo` (herramientas pedidas), `herramienta` (argumentos, ok/error, duración), `fin` (motivo: `respuesta`, `bucle`, `max_pasos`).

### Guardarraíles (`agente/guardarrailes.py`)
- **Entrada:**
  - Normalizar texto (minúsculas + sin tildes + espacios colapsados) antes de aplicar regex.
  - Detectar inyecciones directas, intentos de extraer prompt de sistema, peticiones masivas de repetición y órdenes de saltar confirmación.
  - Bloquear usos prohibidos de negocio/regulación con mensaje claro y alternativas permitidas.
  - Ocultar PII (`DNI`, `IBAN`, tarjeta, teléfono, correo) *antes* de enviar al LLM.
- **Herramientas:** política + registro descritos arriba.
- **Salida:**
  - Neutralizar HTML/JS peligroso (`<script`, `javascript:`).
  - Filtrar datos sensibles residuales (ej. motivos médicos/salud).
  - Verificación de grounding: comprobar que cifras o entidades críticas aparecen en las fuentes/herramientas ejecutadas (sin contar llamadas bloqueadas o con error); si no, anexar aviso `⚠️ Sin verificar`.

---

## 7. Enrutado híbrido (optimización probada)

Cuando el asistente crece, evitar pedir al LLM pequeño que haga *todo* mejora exactitud y latencia drásticamente:
- **Petición ambigua** (detectada por reglas) → aclaración directa en código (rápido y 100 % determinista).
- **Acción explícita con efectos** → consulta en código + propuesta para aprobación humana.
- **Pregunta pura de normativa/documentación** → RAG directo en código + llamada única de redacción con citas.
- **Tarea compleja o mixta** → agente ReAct o flujo multiagente (solo donde hace falta).
