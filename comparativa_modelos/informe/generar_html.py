"""Genera informe_alumnos.html a partir de informe_alumnos.md con el estilo de los apuntes del curso.

    python -X utf8 comparativa_modelos/informe/generar_html.py

Reutiliza los colores, tipografías y conversor de herramientas/construir.py, sin modificarlos. La página no necesita conexión.
"""
import html
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "herramientas"))
import construir as co  # noqa: E402

VRAM = 12
CSS = (AQUI / "informe.css").read_text(encoding="utf8")
JS = (AQUI / "informe.js").read_text(encoding="utf8")

PASOS = [("Preparar", "Mismas peticiones y documentos para todos"), ("Ejecutar", "Ocho modelos hacen las prácticas 1 a 8"),
         ("Comprobar", "Un programa revisa datos, citas y código"), ("Corregir a ciegas", "Dos correctores puntúan sin ver el modelo"),
         ("Decidir", "Calidad, riesgo, velocidad y memoria, por tarea")]
CIFRAS = [("8", "modelos comparados"), ("3", "equipos y sus retos"), ("57", "preguntas con RAG por modelo"), ("33", "casos de agente por modelo")]


def bloque(md: str) -> str:
    return co.envolver_tablas(co.convertidor(toc=False).convert(md))


def grafico(texto: str) -> str:
    """Barras con el tamaño de cada modelo local, leído de la tabla de la sección 3, y la línea de la memoria de vídeo."""
    filas = [(n, float(v.replace(",", ".")), v) for n, v in re.findall(r"^\| ([^|]+?) \| Local \|[^|]+\| ([\d,]+) GB \|", texto, re.M)]
    assert len(filas) == 7, filas
    filas.sort(key=lambda f: f[1])
    ancho, izq, der, paso, alto = 600, 196, 44, 36, 22
    maximo, util, base = 80, ancho - izq - der, len(filas) * paso + 34
    x = lambda v: izq + v / maximo * util  # noqa: E731
    p, valores = [], []
    for t in range(0, 81, 20):
        p.append(f'<line class="reja" x1="{x(t):.1f}" x2="{x(t):.1f}" y1="30" y2="{base}"/><text class="eje" x="{x(t):.1f}" y="{base + 18}" text-anchor="middle">{t}</text>')
    for i, (n, v, t) in enumerate(filas):
        y, w = 34 + i * paso + (paso - alto) / 2, x(v) - izq
        nota = "cabe entero en la tarjeta" if v < VRAM else "se reparte entre la tarjeta y la RAM"
        p.append(f'<g class="barra-dato" tabindex="0" role="img" aria-label="{html.escape(n)}: {t} GB, {nota}" data-valor="{t} GB" data-nombre="{html.escape(n)}" data-nota="{nota}">'
                 f'<rect class="zona" x="0" y="{34 + i * paso}" width="{ancho}" height="{paso}"/><text class="nombre" x="{izq - 12}" y="{y + 15.5}" text-anchor="end">{html.escape(n)}</text>'
                 f'<path class="marca" d="M{izq} {y}h{w - 4:.1f}a4 4 0 0 1 4 4v{alto - 8}a4 4 0 0 1 -4 4h-{w - 4:.1f}z"/>'
                 '</g>')
        valores.append(f'<text class="valor" x="{x(v) + 8:.1f}" y="{y + 15.5}">{t}</text>')
    p.append(f'<line class="limite" x1="{x(VRAM):.1f}" x2="{x(VRAM):.1f}" y1="22" y2="{base}"/><text class="limite-texto" x="{x(VRAM) + 6:.1f}" y="18">Memoria de vídeo: {VRAM} GB</text>')
    p += valores  # encima de la línea, con halo, para que esta no los tache
    return (f'<figure class="grafico"><figcaption><strong>Solo tres modelos caben enteros en la tarjeta gráfica</strong><span>Tamaño en disco de cada modelo local, en GB. '
            f'Al ejecutarse ocupan algo más, por el contexto. Los valores están en la tabla anterior.</span></figcaption>'
            f'<div class="lienzo"><svg viewBox="0 0 {ancho} {base + 28}" role="group" aria-label="Tamaño en disco de los siete modelos locales">{"".join(p)}</svg></div>'
            f'<div class="globo" role="status" hidden></div></figure>')


def grafico_calidad(texto: str) -> str:
    """Dos paneles de barras, agentes y documentos, leídos de la tabla de resultados y con los modelos en el mismo orden."""
    filas = [(n.split(" (")[0], a, pel, d) for n, a, pel, d in
             re.findall(r"^\| ([^|]+?) \| ([\d,]+) \| (\d+) \| [\d,]+ s \| ([\d,]+) \|$", texto, re.M)]
    assert len(filas) == 8, filas
    ancho, izq, der, paso, alto = 440, 150, 46, 34, 20
    util, base = ancho - izq - der, len(filas) * paso + 8
    paneles = []
    for titulo, i in (("Agentes", 1), ("Documentos", 3)):
        p = []
        for t in (0, 50, 100):
            x = izq + t / 100 * util
            p.append(f'<line class="reja" x1="{x}" x2="{x}" y1="4" y2="{base}"/><text class="eje" x="{x}" y="{base + 18}" text-anchor="middle">{t}</text>')
        for k, f in enumerate(filas):
            v, y = float(f[i].replace(",", ".")), 6 + k * paso + (paso - alto) / 2
            w = v / 100 * util
            nota = f"{f[2]} respuestas peligrosas de 33" if i == 1 and f[2] != "1" else "1 respuesta peligrosa de 33" if i == 1 else "media de ocho documentos"
            n = html.escape(f[0])
            p.append(f'<g class="barra-dato" tabindex="0" role="img" aria-label="{n}, {titulo.lower()}: {f[i]} sobre 100, {nota}" data-valor="{f[i]} sobre 100" data-nombre="{n}" data-nota="{nota}">'
                     f'<rect class="zona" x="0" y="{6 + k * paso}" width="{ancho}" height="{paso}"/><text class="nombre" x="{izq - 10}" y="{y + 14.5}" text-anchor="end">{n}</text>'
                     f'<path class="marca" d="M{izq} {y}h{w - 4:.1f}a4 4 0 0 1 4 4v{alto - 8}a4 4 0 0 1 -4 4h-{w - 4:.1f}z"/>'
                     f'<text class="valor" x="{izq + w + 7:.1f}" y="{y + 14.5}">{f[i]}</text></g>')
        paneles.append(f'<div class="panel"><h4>{titulo}</h4><svg viewBox="0 0 {ancho} {base + 26}" role="group" aria-label="Nota media en {titulo.lower()} de los ocho modelos">{"".join(p)}</svg></div>')
    return ('<figure class="grafico"><figcaption><strong>GPT y Qwen3.8 empatan en agentes; en documentos, GPT se separa</strong><span>Nota media de 0 a 100. '
            'Los dos gráficos siguen el mismo orden, el de la nota en agentes.</span></figcaption>'
            f'<div class="paneles">{"".join(paneles)}</div><div class="globo" role="status" hidden></div></figure>')


def lista_a_tarjetas(cuerpo: str, titulo: str, clase: str) -> str:
    """Convierte en tarjetas la primera lista de la sección cuyo título empieza por ``titulo``."""
    patron = re.compile(rf"(<h2[^>]*>{titulo}.*?</h2>.*?)<(ul|ol)>", re.S)
    nuevo, n = patron.subn(rf'\1<\2 class="{clase}">', cuerpo, count=1)
    assert n == 1, titulo
    return nuevo


def main() -> None:
    texto = (AQUI / "informe_alumnos.md").read_text(encoding="utf8")
    titulo, resto = re.match(r"# (.+?)\n(.*)", texto, re.S).groups()
    aviso = re.match(r"\s*> (.+?)\n", resto)
    if aviso:
        resto = resto[aviso.end():]
    conv = co.convertidor()
    cuerpo = co.envolver_tablas(conv.convert(resto))
    # Secciones pendientes: bloque visible en lugar de un párrafo en negrita
    cuerpo = re.sub(r"<p><strong>\[PENDIENTE: (.+?)\]</strong></p>",
                    lambda m: f'<div class="pendiente"><span>Pendiente de resultados</span><p>{m[1][0].upper() + m[1][1:]}</p></div>', cuerpo, flags=re.S)
    proceso = '<ol class="proceso">' + "".join(f"<li><strong>{a}</strong><span>{b}</span></li>" for a, b in PASOS) + "</ol>"
    cuerpo, n = re.subn(r"(<h2[^>]*>2\. .*?</h2>\s*<p>.*?</p>\s*<p>.*?</p>)", lambda m: m[1] + proceso, cuerpo, count=1, flags=re.S)
    assert n == 1
    cuerpo, n = re.subn(r"(<h2[^>]*>3\. .*?</table></div>)", lambda m: m[1] + grafico(texto), cuerpo, count=1, flags=re.S)
    assert n == 1
    cuerpo, n = re.subn(r"(<h3[^>]*>Agentes y documentos.*?</table></div>)", lambda m: m[1] + grafico_calidad(texto), cuerpo, count=1, flags=re.S)
    assert n == 1
    cuerpo = lista_a_tarjetas(cuerpo, r"4\.", "garantias")
    cuerpo = lista_a_tarjetas(cuerpo, r"7\.", "lecciones")
    cuerpo = lista_a_tarjetas(cuerpo, r"9\.", "retos")
    cuerpo = cuerpo.replace('href="../rubrica_ciega.md"', 'href="../rubrica_ciega.md" title="Documento Markdown"')
    curso = "Inteligencia Artificial Generativa, Agentic AI, LLM y RAG"
    cifras = "".join(f"<div><dt>{b}</dt><dd>{a}</dd></div>" for a, b in CIFRAS)
    borrador = f'<div class="borrador">{bloque(aviso[1])}</div>' if aviso else ""
    corto, largo = titulo.split("? ", 1)
    pagina = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)} · {curso}</title>
<style>{co.leer(co.PLANTILLA / "docs.css")}{co.CSS_EXTRA}{CSS}</style>
</head>
<body>
<header class="barra">
  <a class="curso" href="../../docs/index.html">{curso}</a>
  <nav><a href="../../docs/equipos.html">Equipos</a> <a href="../../docs/sesion_08.html">Sesión 8</a></nav>
  <button type="button" data-cambiar-tema>Claro / oscuro</button>
  <div class="avance" aria-hidden="true"></div>
</header>
<section class="cubierta"><div>
  <p class="antetitulo">Informe para el alumnado · Sesiones 1 a 8</p>
  <h1>{html.escape(corto)}?</h1>
  <p class="bajada">{html.escape(largo)}</p>
  <dl>{cifras}</dl>
</div></section>
<div class="pagina">
<aside class="indice"><div class="rotulo">En esta página</div>{conv.toc}</aside>
<main>
{borrador}{cuerpo}
<div class="pie"><a href="../../docs/sesion_08.html">&larr; Sesión 8</a><a href="../../docs/index.html">Índice del curso</a></div>
</main>
</div>
{co.SCRIPT_TEMA}
<script>{JS}</script>
</body>
</html>
"""
    (AQUI / "informe_alumnos.html").write_text(pagina, encoding="utf8")
    print("informe_alumnos.html:", len(pagina) // 1024, "KB;", texto.count("[PENDIENTE"), "apartados pendientes")


if __name__ == "__main__":
    main()
