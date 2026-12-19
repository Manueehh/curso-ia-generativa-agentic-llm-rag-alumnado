from datetime import date

import pytest

import pipeline as p


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    def local(ruta):
        return p.Resumen(frase="Seguimiento del proyecto."), "a" * 64
    monkeypatch.setattr(p, "redactar", local)


@pytest.mark.parametrize("ruta,acciones", zip(p.ACTAS, [3, 3, 3, 4, 1]))
def test_integridad(ruta, acciones):
    doc, avisos, _ = p.generar(ruta)
    assert doc.count("Como equipo de proyecto quiero") == acciones
    assert doc.count("- Dado") == 2 * acciones
    assert avisos
    assert all(p.validar(doc, ruta).values())


@pytest.mark.parametrize("antes,despues,control", [
    ("30 de 34", "130 de 34", "Avance"),
    ("88 %", "99 %", "Avance"),
    ("Ámbar | Ámbar | Verde | Ámbar", "Verde", "Semáforo"),
    ("15 | Sí", "15 | No", "Riesgos"),
    ("16 | Sí", "10 | Sí", "Riesgos"),
    ("11/12/2026", "12/12/2026", "Hitos"),
    ("FARO-145", "FARO-999", "Historias"),
    ("Seguimiento", "Cierre", "Resumen"),
    ("backlog.json", "otra.json", "Fuentes"),
    ("## 6.", "## 7.", "Estructura"),
])
def test_alteracion(antes, despues, control):
    ruta = p.ACTAS[3]
    doc = p.generar(ruta)[0]
    assert antes in doc
    assert not p.validar(doc.replace(antes, despues), ruta)[control]


def test_fechas():
    dia = date(2026, 11, 17)
    assert p.fecha_iso("1/12", dia) == "2026-12-01"
    assert p.fecha_iso(None, dia) == "Sin fecha"
    with pytest.raises(ValueError):
        p.fecha_iso("31/02", dia)


def test_umbral():
    assert [p.color(i) for i in [5, 6, 15, 16]] == ["Verde", "Ámbar", "Ámbar", "Rojo"]
    assert p.color(0, True) == "Rojo"
    assert not p.fiel("130 de 34", "30 de 34")
    assert not p.fiel("Entrega 12/12/2026", "Entrega 11/12/2026")


def test_dor_y_riesgos():
    doc, alertas, _ = p.generar(p.ACTAS[3])
    assert any("FARO-145" in a for a in alertas)
    assert "fusiona las historias" in doc
    assert doc.index("16 | Sí") < doc.index("15 | Sí") < doc.index("6 | No")


def test_juez():
    assert p.Juicio(cifras=True, resumen=False, escalado=True, propuestas=True, motivo="Resumen").nota == 4

