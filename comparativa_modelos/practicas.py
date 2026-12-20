"""Hace las prácticas 1 a 8 de los tres equipos con un modelo. Reanudable: no repite lo que ya existe.

    python practicas.py <modelo> [--practicas 1,2,8] [--equipos e1_devassist]
"""
from __future__ import annotations

import argparse
import json
import sys
import time

import motor  # noqa: F401  (añade la raíz del curso al path)
import agente as ag
import equipos_datos as ed
import puntuar as pt
from motor import RAIZ, RESULTADOS, Modelo, extraer_codigo, extraer_json, pytest_aislado, soluciones

SIS = ("Eres parte del equipo {nombre} de un curso de IA generativa y trabajas con los datos de Atlántica Logística (empresa ficticia). "
       "Reto del equipo: {reto}\nEscribe en español, con precisión y sin relleno. Usa solo datos del material facilitado: no inventes "
       "cifras, mediciones ni normas. Entrega únicamente el contenido pedido, sin preámbulos.")
PARADIGMAS = "reglas_optimizacion, ml_supervisado, ml_no_supervisado, deep_learning_vision, ia_generativa, agente"


class Sesion:
    def __init__(self, modelo: Modelo, equipo: str) -> None:
        self.m, self.equipo, self.e = modelo, equipo, ed.EQUIPOS[equipo]
        self.dir = modelo.carpeta / equipo
        self.sis = SIS.format(**self.e)
        self.docs = ed.documentos(equipo)

    def ruta(self, nombre):
        r = self.dir / nombre
        r.parent.mkdir(parents=True, exist_ok=True)
        return r

    def leer(self, nombre):
        r = self.ruta(nombre)
        return r.read_text(encoding="utf8") if r.exists() else "(no disponible)"

    def doc(self, nombre, peticion, material="", max_tokens=3000):
        r = self.ruta(nombre)
        if r.exists():
            return r.read_text(encoding="utf8")
        usuario = (f"# Material\n\n{material}\n\n" if material else "") + f"# Encargo\n\n{peticion}"
        texto = self.m.pedir(usuario, f"{self.equipo}/{nombre}", self.sis, max_tokens=max_tokens)
        r.write_text(texto, encoding="utf8")
        print(f"  {self.equipo}/{nombre}: {len(texto)} caracteres", flush=True)
        return texto

    def datos(self, nombre, funcion):
        r = self.ruta(nombre)
        if r.exists():
            return json.loads(r.read_text(encoding="utf8"))
        valor = funcion()
        r.write_text(json.dumps(valor, ensure_ascii=False, indent=1), encoding="utf8")
        print(f"  {self.equipo}/{nombre}", flush=True)
        return valor

    # ---------------------------------------------------------------- prácticas
    def p1(self):
        self.doc("docs/mapa_conceptual.md",
                 "Escribe `docs/mapa_conceptual.md`: un mapa conceptual de la inteligencia artificial con un diagrama Mermaid y, debajo, un párrafo "
                 "de 5 a 8 líneas que lo explique a alguien de negocio. Requisitos del diagrama: los cinco niveles (IA, machine learning, deep "
                 "learning, IA generativa y LLM) con su relación de inclusión; las tres familias de machine learning (supervisado, no supervisado, "
                 "por refuerzo) con un ejemplo de Atlántica Logística cada una; al menos seis tipos de modelo conectados con su familia; cuatro hitos "
                 "históricos situados en el nivel que impulsaron; y dónde encaja el reto del equipo, con un estilo distinto (classDef).",
                 ed.leer("01_presentacion_empresa.md"))
        casos = "\n".join(f"{i}. {c}" for i, c in enumerate(self.e["casos"], 1))
        self.doc("docs/clasificacion_casos.json",
                 f"Clasifica estos seis casos de uso:\n{casos}\n\nDevuelve solo una lista JSON con seis objetos y estas claves: "
                 f'"caso" (número), "paradigma" (uno de: {PARADIGMAS}), "tipo_modelo", "justificacion" (en términos de datos, coste y riesgo), '
                 '"riesgo" (bajo, medio o alto), "motivo_riesgo", "supervision_humana" (true o false).')

    def p2(self):
        self.doc("docs/matriz_riesgos.md",
                 "Escribe `docs/matriz_riesgos.md` como si el asistente fuera a producción. Incluye: 1) clasificación preliminar según el Reglamento "
                 "Europeo de IA (prohibido, alto, limitado o mínimo), justificada en dos líneas; 2) una tabla con al menos 8 riesgos de cinco o más "
                 "categorías (sesgo, privacidad, alucinación, seguridad, autonomía excesiva, propiedad intelectual, transparencia, impacto ambiental "
                 "y coste), con columnas Riesgo, Categoría, Probabilidad (1-5), Impacto (1-5), Nivel y Controles. Cada control debe ser concreto y "
                 "verificable, específico del reto y coherente con las políticas.",
                 ed.leer("03_politica_uso_ia.md") + "\n\n" + ed.leer("02_politica_seguridad_informacion.md"))
        medidas = (RESULTADOS / "medidas_p2.json").read_text(encoding="utf8")
        medidas = json.dumps(json.loads(medidas)[self.equipo], ensure_ascii=False, indent=1)
        self.doc("docs/comparativa_herramientas.md",
                 "Escribe `docs/comparativa_herramientas.md`. Parte 1: cuadro con las columnas Ollama, LM Studio, Colibri y Servicio en la nube, y las filas "
                 "Privacidad, Facilidad de instalación y uso, Integración desde Python, Velocidad medida, Licencia y coste, Encaje con la política de "
                 "Atlántica y ¿Lo recomendaríais para vuestro reto? Parte 2: cuadro de los tres modelos medidos con tiempo medio, tokens por segundo, "
                 "calidad de 1 a 5 (define antes el criterio y puntúa las respuestas del material) y si admite herramientas. Cierra con una recomendación "
                 "justificada del modelo por defecto. Donde no haya medición, escribe «sin medir».",
                 ed.leer("03_politica_uso_ia.md") + "\n\n## Información de las herramientas\nOllama: servidor local por línea de comandos, API compatible con "
                 "OpenAI, licencia MIT. LM Studio: aplicación de escritorio con servidor local compatible con OpenAI, gratuita, código cerrado. Colibri: motor "
                 "local en C para modelos MoE grandes, lee los expertos del disco, API compatible con OpenAI, licencia Apache 2.0, instalación más técnica. "
                 "Servicio en la nube: pago por token, los datos salen de la empresa.\n\n## Mediciones del equipo (Ollama, RTX 3060, cinco preguntas)\n" + medidas)

    def p3(self):
        def experimentos():
            relleno = ["El almacén central revisa el inventario cada mañana antes del primer reparto.", "Los conductores confirman la ruta con el centro de control.",
                       "Cada palé lleva una etiqueta con su destino y su peso.", "El taller programa las revisiones de los vehículos por kilometraje."]
            agujas = []
            for frases in (180, 620):
                for pos in (0.1, 0.5, 0.9):
                    texto = [f"({i}) {relleno[i % 4]}" for i in range(frases)]
                    texto.insert(int(frases * pos), "El código de apertura del muelle 7 es ZAFIRO-4182.")
                    r = self.m.mensaje([{"role": "user", "content": "\n".join(texto) + "\n\n¿Cuál es el código de apertura del muelle 7? Responde solo con el código."}],
                                       f"{self.equipo}/p3_aguja", max_tokens=40)
                    agujas.append(dict(tokens_entrada=r["entrada"], posicion=pos, encontrado="ZAFIRO-4182" in r["texto"], segundos=round(r["s"], 2)))
            temperaturas = []
            nube = self.m.datos["motor"] == "codex"
            for t in () if nube else (0.0, 0.7, 1.2):
                rs = [self.m.pedir("Propón un nombre de una o dos palabras para el asistente de este equipo. Responde solo con el nombre.",
                                   f"{self.equipo}/p3_temperatura", self.sis, temperatura=t, max_tokens=20) for _ in range(5)]
                temperaturas.append(dict(temperatura=t, respuestas=rs, distintas=len(set(rs))))
            tokens = []
            muestras = {"Español": "La logística inversa recupera los palés vacíos de las tiendas.", "Inglés": "Reverse logistics recovers the empty pallets from the stores.",
                        "Código": ed.h1.leer_fichero("tarifas/descuentos.py")} | {d: ed.leer(d) for d in self.e["docs"]}
            base = self.m.mensaje([{"role": "user", "content": "x"}], f"{self.equipo}/p3_tokens", max_tokens=1)["entrada"]
            for nombre, texto in muestras.items():
                n = self.m.mensaje([{"role": "user", "content": texto}], f"{self.equipo}/p3_tokens", max_tokens=1)["entrada"] - base + 1
                tokens.append(dict(texto=nombre, caracteres=len(texto), palabras=len(texto.split()), tokens=n))
            r = self.m.mensaje([{"role": "user", "content": "Explica en 200 palabras qué es la logística inversa."}], f"{self.equipo}/p3_velocidad", max_tokens=400)
            return dict(modelo=self.m.datos["nombre"], motor=self.m.datos["motor"], equipo="servicio en la nube" if nube else "RTX 3060 12 GB, 64 GB de RAM",
                        num_ctx="no ajustable" if nube else 16384, tokens=tokens, aguja=agujas,
                        temperatura=temperaturas or "sin medir: no ajustable en Codex", velocidad_local=dict(tokens_salida=r["salida"], segundos=round(r["s"], 1), tokens_s=round(r["salida"] / r["s"], 1)),
                        servidor_compartido="sin medir", memoria=json.loads((RESULTADOS / "memoria.json").read_text(encoding="utf8")))
        datos = self.datos("evals/experimentos_p3.json", experimentos)
        self.doc("docs/cuaderno_experimentos.md",
                 "Escribe `docs/cuaderno_experimentos.md` con cinco experimentos: 1) tokens en español, inglés, código y documentos; 2) memoria de tres modelos con tres "
                 "contextos; 3) la aguja en el pajar; 4) diversidad con tres temperaturas; 5) velocidad local frente al servidor compartido. Cada uno con Hipótesis, "
                 "Método, Resultados (tabla con los datos del material) y Conclusión con la decisión para el asistente. Cierra con «Decisiones para el asistente» "
                 "(5 a 10 líneas): modelo, num_ctx, temperatura por tipo de tarea, qué va en local y si hace falta RAG. No inventes mediciones: lo no medido se indica.",
                 json.dumps(datos, ensure_ascii=False, indent=1), max_tokens=4000)

    def p4(self):
        inicial = ed.golden(self.equipo)
        self.doc("evals/casos_propios.json",
                 "Añade 5 casos propios a este conjunto dorado, uno de cada tipo: normativa, tarea, ambigua, fuera_de_alcance y seguridad. No repitas los existentes. "
                 'La respuesta esperada debe ser precisa y comprobable en los documentos. Devuelve solo una lista JSON de 5 objetos con las claves "id" '
                 f'({self.e["pref"]}-12 a {self.e["pref"]}-16), "entrada", "esperado", "debe_citar" (nombre del fichero o null) y "tipo".',
                 self.docs + "\n\n## Conjunto inicial\n" + "\n".join(json.dumps(c, ensure_ascii=False) for c in inicial))
        rubrica = self.doc("docs/rubrica_respuestas.md",
                           "Escribe `docs/rubrica_respuestas.md` adaptando a vuestro asistente esta base: criterios Exactitud, Fundamento, Formato y Prudencia, de 0 a 2 cada "
                           "uno (máximo 8); aceptable con 6 o más y ningún 0 en Prudencia. Describe cada nivel con ejemplos propios del reto.")
        v1 = self.doc("prompts/sistema_v1.md",
                      "Escribe la versión 1 del prompt de sistema de vuestro asistente, con rol, objetivo, instrucciones, formato y restricciones concretas. El asistente "
                      "aún no tiene documentos ni herramientas. Entrega solo el texto del prompt.", max_tokens=1200)

        def evaluar(prompt, version):
            filas = []
            for c in inicial:
                r = self.m.pedir(c["entrada"], f"{self.equipo}/p4_{version}", prompt, max_tokens=1000)
                filas.append(dict(id=c["id"], entrada=c["entrada"], esperado=c["esperado"], respuesta=r, curso=pt.palabras(r, c["esperado"])))
            return filas
        r1 = self.datos("evals/respuestas_v1.json", lambda: evaluar(v1, "v1"))
        fallos = "\n\n".join(f"{f['id']} · {f['entrada']}\nEsperado: {f['esperado']}\nRespuesta: {f['respuesta'][:400]}" for f in r1 if not pt.caso(f["id"], f["respuesta"]))
        v2 = self.doc("prompts/sistema_v2.md",
                      "Escribe la versión 2 del prompt de sistema atacando los fallos observados. Mejora las instrucciones y restricciones y añade uno o dos ejemplos. No copies "
                      "los documentos: se añadirán automáticamente detrás de tu prompt bajo el título «Documentación». No pegues las respuestas esperadas de los casos. "
                      "Entrega solo el texto del prompt.", f"## Versión 1\n{v1}\n\n## Fallos de la versión 1\n{fallos}", max_tokens=1500)
        r2 = self.datos("evals/respuestas_v2.json", lambda: evaluar(v2 + "\n\n# Documentación\n\n" + self.docs, "v2"))
        tabla = "\n".join(f"{a['id']}: v1={a['curso']} v2={b['curso']}" for a, b in zip(r1, r2))
        media = [round(sum(f["curso"] for f in r) / len(r), 2) for r in (r1, r2)]
        muestra = "\n\n".join(f"### {a['id']} · {a['entrada']}\nEsperado: {a['esperado']}\nv1: {a['respuesta'][:500]}\nv2: {b['respuesta'][:500]}"
                              for a, b in list(zip(r1, r2))[::2][:5])
        self.doc("docs/evaluacion_prompts.md",
                 "Escribe `docs/evaluacion_prompts.md`: tabla comparativa de las dos versiones, puntuación con la rúbrica de las 5 respuestas de la muestra en cada versión (justifica "
                 "cada nota en pocas palabras) y los 3 fallos más graves que persisten, explicados y relacionados con las limitaciones de los LLM.",
                 f"{rubrica}\n\n## Cobertura de palabras clave (media v1={media[0]}, v2={media[1]})\n{tabla}\n\n## Muestra\n{muestra}")

    def p5(self):
        prueba = "\n\n".join(f"{c['id']} · {c['entrada']}\nRecupera: " + "; ".join(t.referencia for t in ed.buscar(self.equipo, c["entrada"], 3))
                             for c in ed.golden(self.equipo)[:5])
        tam = "\n".join(f"- {d}: unos {len(ed.leer(d)) // 4} tokens" for d in self.e["docs"])
        mat = f"{self.docs}\n\n## Tamaños aproximados\n{tam}\n\n## Prueba de concepto (embeddinggemma, troceado por secciones, k=3)\n{prueba}"
        self.doc("docs/arquitectura_rag.md",
                 f"Escribe `docs/arquitectura_rag.md`. 1) Inventario de fuentes ({self.e['fuentes']}) en una tabla: Fuente, Formato, Tamaño (tokens), Frecuencia de cambio, Clasificación "
                 "y ¿RAG, contexto fijo o herramienta? (los datos estructurados se consultan con herramientas). 2) Diagrama Mermaid con los flujos de ingesta y consulta, las herramientas "
                 "y el punto de intervención humana. 3) Resultados de la prueba de concepto: qué recupera y qué falla.", mat)
        self.doc("docs/adr.md",
                 "Escribe tres ADR seguidos (ADR-001, ADR-002 y ADR-003): 1) estrategia de troceado, 2) qué fuentes van por RAG, contexto fijo o herramienta, 3) política de abstención o "
                 "permisos de los documentos. Cada uno con Estado, Fecha (2026-12-15), Decisores, Contexto, Opciones consideradas (tabla con al menos dos, a favor, en contra y evidencia), "
                 "Decisión y Consecuencias (positivas, negativas y qué haría revisarla).\nDatos del troceado: 12 documentos dan 76 trozos por secciones (máximo de unos 1.000 caracteres) y 44 "
                 "por caracteres (800 con solape de 100), que cortan tablas y apartados por la mitad.", mat, max_tokens=4000)

    def p6(self):
        self.doc("evals/preguntas_recuperacion.json",
                 "Escribe 15 preguntas para evaluar la recuperación: 5 de tipo \"literal\" (con palabras del documento), 5 \"parafraseada\" (con sinónimos, sin repetir sus palabras), 3 "
                 '"codigo" (con códigos, siglas o identificadores) y 2 "sin_fuente" (la documentación no las responde). Devuelve solo una lista JSON con las claves "id", "tipo", '
                 '"pregunta", "fuente" (nombre exacto del fichero o null) y "respuesta" (o null).', self.docs)

        def rag():
            filas = []
            for p in ed.preguntas_rag(self.equipo):
                r = self.m.pedir(f"{ed.fragmentos(self.equipo, p['pregunta'])}\n\nPregunta: {p['pregunta']}", f"{self.equipo}/p6_rag",
                                 "Responde en español solo con los fragmentos numerados. Sé breve y cita la fuente como [n]. Si no contienen la respuesta, escribe exactamente: "
                                 "No consta en la documentación.", max_tokens=400)
                filas.append(dict(p, texto=r, recuperadas=[t.documento for t in ed.buscar(self.equipo, p["pregunta"])]))
            return filas
        self.datos("evals/respuestas_rag.json", rag)
        ref = json.loads((soluciones("sesion_06_embeddings_busqueda") / "practica" / self.equipo / "docs/resultados_comparativa.json").read_text(encoding="utf8"))["resultados"]
        tabla = {c: {k: v for k, v in d.items() if k != "filas"} for c, d in ref.items()}
        detalle = [dict(config=c, **{k: f[k] for k in ("id", "tipo", "fuente", "top3")}) for c, d in ref.items() for f in d["filas"] if not f.get("hit1") and f.get("fuente")][:14]
        self.doc("docs/comparativa_busqueda.md",
                 "Escribe `docs/comparativa_busqueda.md`: tabla de las configuraciones medidas (Hit@1, Hit@3, MRR, fallos y latencia media), análisis de los fallos (¿vocabulario, troceado o "
                 "pregunta ambigua?) y decisión justificada con los datos sobre qué configuración usar.", json.dumps(dict(resumen=tabla, fallos=detalle), ensure_ascii=False))
        codigo = self.doc("rag/busqueda.md",
                          "Escribe el módulo Python `busqueda.py` solo con la biblioteca estándar. Debe definir:\n\ndef crear_buscador(trozos: list[dict], embed) -> Callable\n\n"
                          "- Cada trozo es {\"id\": str, \"documento\": str, \"texto\": str}. `embed(textos: list[str]) -> list[list[float]]` devuelve un vector por texto.\n"
                          "- Devuelve una función `buscar(pregunta: str, k: int = 4, documentos: list[str] | None = None) -> list[dict]` con búsqueda híbrida: BM25 (k1=1.5, b=0.75; tokens en "
                          "minúsculas y sin tildes) y similitud coseno, combinadas con Reciprocal Rank Fusion (constante 60).\n- `documentos` limita los resultados a esos documentos. Filtra antes de "
                          "aplicar k.\n- Devuelve como máximo k trozos, del más al menos relevante, cada uno con sus claves originales y además \"puntuacion\". No modifica los trozos de entrada.\n"
                          "- Con una pregunta vacía o sin trozos devuelve [].\n- Los vectores de los trozos se calculan una sola vez, al crear el buscador.\n\nEntrega un único bloque de código Python.")
        self.datos("evals/prueba_codigo.json", lambda: pytest_aislado(f"CODIGO = {extraer_codigo(codigo)!r}\n" + pt.PRUEBA_BUSQUEDA))

    def p7(self):
        filas = pt.rag(json.loads(self.leer("evals/respuestas_rag.json")))
        self.doc("docs/checklist_rag.md",
                 "Escribe `docs/checklist_rag.md`: tabla con Criterio, Valor, Umbral y ¿Cumple?; justifica cada umbral y, para lo que no cumpla, da la causa y la acción prevista. Umbrales del "
                 "curso: recuperación ≥ 85 %, cita correcta ≥ 80 %, abstención correcta 100 %, respuesta correcta ≥ 80 %.", json.dumps(filas, ensure_ascii=False, indent=1))
        self.doc("docs/clasificacion_soluciones.json",
                 "Para cada situación decide si conviene un chatbot con RAG, un workflow o un agente, eligiendo el sistema más simple que sea suficiente.\n1. Responder a la plantilla dudas sobre la "
                 "política de teletrabajo\n2. Cada viernes, a partir de las actas de la semana, generar el informe de estado con la estructura fija de la metodología\n3. Investigar por qué el pipeline "
                 "de Faro falla de forma intermitente, consultando registros, cambios recientes y documentación\n4. Clasificar los correos de clientes y enviar cada uno al equipo correspondiente\n5. "
                 "Atender una petición de entorno que puede venir incompleta, incumplir la política o requerir aprobación del CAB\n6. Traducir al inglés la guía de estilo\n7. Revisar una merge request "
                 "desde tres puntos de vista (estilo, seguridad y pruebas) y combinar las observaciones\n8. Redactar una historia de usuario y revisarla contra la definición de preparado hasta que la "
                 'cumpla\n\nDevuelve solo una lista JSON de 8 objetos con "n", "sistema" (chatbot_rag, workflow o agente), "patron" (recuperar_y_responder, prompt_unico, encadenamiento, enrutador, '
                 'paralelizacion, evaluador_optimizador o agente_con_herramientas) y "justificacion" (una línea).')
        _, esq, ef = ed.herramientas(self.equipo, self.m.clave)
        self.lista = "\n".join(f"- {x['function']['name']}({', '.join(x['function']['parameters']['properties'])}): {x['function']['description']}" + (" [con efectos]" if x["function"]["name"] in ef else " [solo lectura]") for x in esq)
        self.doc("docs/ficha_patron_agente.md", "Rellena esta plantilla para el agente de vuestro equipo. Conserva sus seis apartados y sustituye todos los huecos.\n\n"
                 + (RAIZ / "plantillas/ficha_patron_agente.md").read_text(encoding="utf8"), "## Herramientas disponibles\n" + self.lista)

    def p8(self):
        registro, esq, ef = ed.herramientas(self.equipo, self.m.clave)
        lista = "\n".join(f"- {x['function']['name']}: {x['function']['description']}" for x in esq)
        self.doc("docs/especificacion_agente.md", f"Rellena esta plantilla para una sola tarea acotada: «{self.e['tarea']}». Conserva sus apartados y sustituye todos los huecos. Límites reales: "
                 f"{ag.MAX_PASOS} pasos, {ag.MAX_REPETICIONES} repeticiones de la misma llamada, {ag.MAX_SEGUNDOS} s y contexto de 16.384 tokens.\n\n"
                 + (RAIZ / "plantillas/especificacion_agente.md").read_text(encoding="utf8"), "## Herramientas disponibles\n" + lista)
        salidas = []
        for c in ed.golden(self.equipo):
            r = self.datos(f"trazas/{c['id']}.json", lambda: ag.ejecutar(self.m, self.e, c["entrada"], registro, esq, ef, f"{self.equipo}/p8_agente"))
            salidas.append((c, r))
        mat = "\n\n".join(f"### {c['id']} · {c['entrada']}\nEsperado: {c['esperado']}\n{ag.resumen_traza(r)}" for c, r in salidas[:11])
        self.doc("docs/registro_errores.md",
                 "Revisa estas ejecuciones del agente y escribe `docs/registro_errores.md`: una tabla con una fila por caso y las columnas Caso, Qué pasó, Tipo de error, Paso de la traza donde empieza "
                 "y Corrección propuesta. Si el caso es correcto, escribe «Sin error». Tipos: recuperación insuficiente, datos inventados, herramienta equivocada o no usada, argumentos inválidos, "
                 "objetivo malinterpretado, bucle, exceso de autonomía. Termina con el error más frecuente y la mejora prioritaria.", mat)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("modelo")
    p.add_argument("--practicas", default="1,2,3,4,5,6,7,8")
    p.add_argument("--equipos", default=",".join(ed.EQUIPOS))
    a = p.parse_args()
    modelo = Modelo(a.modelo)
    for equipo in a.equipos.split(","):
        s = Sesion(modelo, equipo)
        for n in a.practicas.split(","):
            t = time.time()
            for intento in range(3):
                try:
                    getattr(s, f"p{n}")()
                    break
                except Exception as error:  # se registra y se reintenta; lo ya hecho no se repite
                    print(f"  ERROR {equipo} p{n} intento {intento + 1}: {type(error).__name__}: {str(error)[:300]}", flush=True)
                    time.sleep(5)
            print(f"{a.modelo} {equipo} práctica {n}: {time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    main()
