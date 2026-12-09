# Comparativa de herramientas y modelos · R3 · PMO Copilot

> Sesión 2. Medido por el equipo en un portátil sin GPU (16 hilos de CPU, 14 GB de RAM), con datos sintéticos de Atlántica. Script y resultados en bruto: `anexos_p02/`.

## 1. Herramientas

Ollama y LM Studio los probamos con el **mismo modelo** (Granite 4.0 micro, 3,4 B parámetros) y las mismas cinco preguntas del apartado 2, repitiendo cada una dos veces. Para Colibri y el servicio en la nube usamos los apuntes de la sesión.

| Criterio | Ollama | LM Studio | Colibri | Servicio en la nube |
| --- | --- | --- | --- | --- |
| Privacidad de los datos de Atlántica | Inferencia local: las actas no salen del equipo | Inferencia local: las actas no salen del equipo | Inferencia local | Los datos salen de la empresa hacia el proveedor |
| Facilidad de instalación y uso | Instalador y línea de comandos (`ollama pull`, `ollama ps`); sin interfaz gráfica | Interfaz gráfica para buscar, descargar y comparar modelos; también tiene línea de comandos (`lms`), que usamos para la medición | Laboratorio: pensado para entender la inferencia, no para el uso diario | Nada que instalar ni operar; solo una clave de API |
| Integración desde Python (API) | API compatible con OpenAI en el puerto 11434; herramientas y JSON Schema. Es la que usa `comun/llm.py` | API compatible con OpenAI en el puerto 1234: funcionó **sin cambiar código**, solo `LLM_BASE_URL`. La llamada a herramientas también funcionó | No lo probamos; según los apuntes está orientado a experimentar con modelos MoE, no a servir una aplicación | API del proveedor; casi todos ofrecen una compatible con OpenAI |
| Velocidad medida (tokens/s) en nuestro portátil | **6,9 tokens/s**; 20,0 s de media por respuesta | **6,4 tokens/s**; 21,6 s de media por respuesta | No aplica | No aplica |
| Licencia y coste | Software libre (licencia MIT), gratuito; coste = hardware propio | Gratuito; aplicación propietaria, hay que revisar sus condiciones de uso en empresa | No figura en los apuntes (pendiente de la demostración del docente); muy lento con los modelos grandes porque lee los expertos desde disco | Pago por token, variable con el volumen |
| Encaje con la política de Atlántica | Bueno: equivalente local a Faro-IA (ATL-IA-003 §2). En desarrollo, solo con datos sintéticos (ATL-SEG-002 §4) | Bueno para explorar, pero al ser software propietario debería aprobarlo el Comité de IA antes de usarlo con datos internos | Solo como herramienta de formación | **No apto** con las actas: son información Confidencial y contienen datos de salud (Restringido). Solo con información Pública, o con aprobación del Comité, contrato y alojamiento en el EEE |
| ¿Lo recomendaríais para el reto? ¿Para qué? | **Sí**: motor de desarrollo y por defecto del asistente | Sí, pero solo para explorar y comparar modelos y parámetros; no para servir el asistente | No: solo para aprender cómo funciona la inferencia | No con datos reales; a lo sumo para prototipos con datos sintéticos o públicos |

**Lectura:** con el mismo modelo, Ollama fue un 8 % más rápido que LM Studio (6,9 frente a 6,4 tokens/s), una diferencia pequeña. Lo que decide es la integración: los dos hablan la API de OpenAI, así que el asistente puede cambiar de motor tocando solo `.env` (es el control del riesgo R10 de la matriz).

## 2. Modelos

### Preguntas del reto

| Id | Pregunta | Respuesta correcta |
| --- | --- | --- |
| P1 | Extraer las acciones del acta del 24/11 como JSON con las claves `accion`, `responsable` y `fecha` | 4 acciones (Lucía ×2, Andrés, Iván) con sus fechas |
| P2 | Redactar la historia del aviso por correo 30 minutos antes de la llegada del camión, con el formato de Atlántica, dos criterios Gherkin y puntos de la serie 1, 2, 3, 5, 8, 13 | Cumple la definición de preparado (ATL-PMO-009) |
| P3 | Sprint con 34 puntos comprometidos y 30 completados: porcentaje de desviación y color del semáforo | (34 − 30) / 34 = **11,8 %**, **ámbar** |
| P4 | Riesgo con probabilidad 5 e impacto 3: exposición y si se escala | **15**, **sí** se escala |
| P5 | Resumen del acta en tres líneas para el informe a dirección | Tres líneas, sin datos personales innecesarios |

### Criterio de calidad (fijado antes de mirar las respuestas)

5 correcta, completa, en el formato pedido y sin datos inventados · 4 correcta con un fallo menor · 3 se aparta claramente del formato pedido · 2 error importante (dato o cálculo) · 1 inútil.

### Resultados (Ollama, temperatura 0, media de dos repeticiones)

| Modelo | Tiempo medio por respuesta | Tokens/s | Tokens de salida medios | Calidad P1 · P2 · P3 · P4 · P5 | Calidad media | ¿Admite herramientas? |
| --- | --- | --- | --- | --- | --- | --- |
| granite4:micro | **20,0 s** | **6,9** | 136 | 3 · 4 · 2 · 5 · 2 | 3,2 | **Sí** (llamó bien a `crear_historia`) |
| gemma3:4b | 27,1 s | 5,5 | 152 | 5 · 4 · 2 · 5 · 4 | 4,0 | **No** (Ollama devuelve «does not support tools») |
| qwen3:4b | 481,4 s (8 min) | 5,6 | 2.101 | 5 · 4 · 5 · 5 · 4 | **4,6** | **Sí** (llamó bien a `crear_historia`) |

Qué pasó en cada caso:

- **granite4:micro.** P1: datos correctos, pero cambió las claves pedidas a `responsible` y `date`. P3: calculó un 6,5 % (el correcto es 11,8 %). P5: ocho viñetas en lugar de tres líneas, y la respuesta se cortó.
- **gemma3:4b.** P3: calculó un 17,78 % y dijo «ámbar», que además es incoherente con su propio cálculo. P2 y P5 bien, con alguna frase de relleno.
- **qwen3:4b.** El único que acertó P3 (11,76 %, ámbar). Es lento porque razona antes de contestar: genera unos 2.000 tokens ocultos por respuesta, y la historia de P2 tardó 20 minutos.
- **Datos personales.** En P5, granite y qwen mencionaron la baja de una persona por su nombre. Lo esperábamos: es el riesgo R02 de la matriz y justifica filtrar las actas antes de enviarlas al modelo.

### Recomendación: `granite4:micro` como modelo por defecto

1. **Admite herramientas.** Es imprescindible para el agente que crea historias en el backlog. Esto descarta a gemma3:4b como modelo por defecto aunque redacte mejor.
2. **Es el único con tiempos de uso interactivo** en nuestro portátil: unos 20 s por respuesta, frente a 8 minutos de qwen3:4b.
3. **Sus fallos los cubren los controles de la matriz de riesgos**, que no dependen del modelo:
   - Los cálculos (P3) los hace el código, no el LLM (control de R01).
   - El formato (P1, P2) se fuerza con salida estructurada y validación Pydantic (control de R06).
   - La longitud del resumen se fija en la plantilla del informe.
4. Es el más pequeño que cumple, en línea con el principio de impacto ambiental y coste.

**qwen3:4b** es la alternativa cuando importa la calidad y no el tiempo: el borrador del informe semanal se genera el jueves por la tarde sin nadie esperando (control de R07), o en el servidor compartido con GPU (sesión 13). Queda pendiente medirlo con el razonamiento desactivado.

**gemma3:4b** queda descartado mientras el asistente necesite herramientas.

La recomendación es coherente con ATL-IA-003: los tres son modelos de pesos abiertos que se ejecutan en local o en Faro-IA, y ninguna acta sale de la empresa.
