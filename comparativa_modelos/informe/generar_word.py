"""Genera informe_cliente.docx a partir de informe_cliente.md.

    python -X utf8 informe/generar_word.py
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AQUI = Path(__file__).resolve().parent
AZUL, GRIS = RGBColor(0x1C, 0x3A, 0x5C), RGBColor(0x55, 0x5F, 0x6B)
UTIL = 16.0  # cm: A4 con márgenes de 2,5


def texto(p, s, negrita=False):
    for i, t in enumerate(re.split(r"\*\*(.+?)\*\*", s)):
        if t:
            p.add_run(t).bold = negrita or i % 2 == 1
    return p


def xml(padre, etiqueta, **atributos):
    e = OxmlElement(etiqueta)
    for k, v in atributos.items():
        e.set(qn("w:" + k), str(v))
    padre.append(e)
    return e


def campo(p, orden):
    for tipo, t in (("begin", None), (None, orden), ("end", None)):
        r = p.add_run()
        if tipo:
            xml(r._r, "w:fldChar", fldCharType=tipo)
        else:
            xml(r._r, "w:instrText").text = t


def tabla(doc, filas):
    n = len(filas[0])
    anchos = {3: [2.9, 3.6, 9.5], 4: [5.2, 3.6, 3.6, 3.6]}[n]
    if filas[0][0] == "" and n == 3:
        anchos = [3.6, 6.2, 6.2]
    assert abs(sum(anchos) - UTIL) < .01
    t = doc.add_table(len(filas), n)
    t.alignment, t.autofit = WD_TABLE_ALIGNMENT.LEFT, False
    pr = t._tbl.tblPr
    b = xml(pr, "w:tblBorders")
    for lado in ("top", "bottom", "insideH"):
        xml(b, "w:" + lado, val="single", sz=4, space=0, color="C9CFD6")
    m = xml(pr, "w:tblCellMar")
    for lado, v in (("top", 70), ("left", 100), ("bottom", 70), ("right", 100)):
        xml(m, "w:" + lado, w=v, type="dxa")
    for c, a in zip(t.columns, anchos):
        c.width = Cm(a)
    for i, fila in enumerate(filas):
        tr = t.rows[i]._tr.get_or_add_trPr()
        xml(tr, "w:cantSplit")
        if i == 0:
            xml(tr, "w:tblHeader")
        for j, s in enumerate(fila):
            c = t.cell(i, j)
            c.width = Cm(anchos[j])
            p = texto(c.paragraphs[0], s, negrita=i == 0 or j == 0)
            p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(0), 1.05
            p.paragraph_format.keep_with_next = i < len(filas) - 1
            for r in p.runs:
                r.font.size = Pt(10)
                if i == 0:
                    r.font.color.rgb = RGBColor(255, 255, 255)
            if i == 0:
                xml(c._tc.get_or_add_tcPr(), "w:shd", val="clear", color="auto", fill="1C3A5C")
    sep = doc.add_paragraph()
    sep.paragraph_format.space_after, sep.paragraph_format.line_spacing = Pt(0), Pt(9)


def main():
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.5)
    est = doc.styles
    def fuente(e, tam, color=None, negrita=None):
        e.font.name, e.font.size = "Calibri", Pt(tam)
        f = e.element.get_or_add_rPr().get_or_add_rFonts()
        for k in list(f.attrib):
            if "Theme" in k:
                del f.attrib[k]
        for k in ("ascii", "hAnsi", "cs", "eastAsia"):
            f.set(qn("w:" + k), "Calibri")
        if color is not None:
            e.font.color.rgb = color
        if negrita is not None:
            e.font.bold = negrita
    fuente(est["Normal"], 11)
    est["Normal"].paragraph_format.space_after, est["Normal"].paragraph_format.line_spacing = Pt(7), 1.12
    idioma = xml(est["Normal"].element.get_or_add_rPr(), "w:lang", val="es-ES")  # noqa: F841
    for nombre, tam, antes, despues in (("Title", 25, 0, 4), ("Heading 1", 16, 18, 6), ("Heading 2", 13, 12, 5)):
        e = est[nombre]
        fuente(e, tam, AZUL, True)
        e.paragraph_format.space_before, e.paragraph_format.space_after, e.paragraph_format.keep_with_next = Pt(antes), Pt(despues), True
    borde = est["Title"].element.pPr.find(qn("w:pBdr"))
    if borde is not None:
        est["Title"].element.pPr.remove(borde)
    for nombre in ("List Bullet", "List Number"):
        est[nombre].paragraph_format.space_after = Pt(4)

    lineas = (AQUI / "informe_cliente.md").read_text(encoding="utf8").splitlines()
    titulo = lineas[0][2:]
    doc.core_properties.title, doc.core_properties.author, doc.core_properties.language = titulo, "", "es-ES"
    doc.add_paragraph(titulo, style="Title")
    p = doc.add_paragraph()
    r = p.add_run("Informe para la dirección · 16 de diciembre de 2026")
    r.font.color.rgb = GRIS
    i = 1
    while i < len(lineas):
        l = lineas[i]
        if l.startswith("|"):
            filas = []
            while i < len(lineas) and lineas[i].startswith("|"):
                filas.append([c.strip() for c in lineas[i].strip("|").split("|")] if not lineas[i].startswith("| |") else [""] + [c.strip() for c in lineas[i][3:].strip("|").split("|")])
                i += 1
            del filas[1]
            assert len({len(f) for f in filas}) == 1, filas
            tabla(doc, filas)
            continue
        if l.startswith("### "):
            doc.add_heading(l[4:], 2)
        elif l.startswith("## "):
            doc.add_heading(l[3:], 1)
        elif l.startswith("- "):
            texto(doc.add_paragraph(style="List Bullet"), l[2:])
        elif re.match(r"\d+\. ", l):
            texto(doc.add_paragraph(style="List Number"), l.split(". ", 1)[1])
        elif l:
            q = texto(doc.add_paragraph(), l)
            q.paragraph_format.keep_with_next = next((x for x in lineas[i + 1:] if x), "").startswith(("|", "- "))
        i += 1
    pie = s.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pie.add_run("Página ")
    campo(pie, "PAGE")
    for r in pie.runs:
        r.font.size, r.font.color.rgb = Pt(9), GRIS
    doc.save(AQUI / "informe_cliente.docx")


if __name__ == "__main__":
    main()
