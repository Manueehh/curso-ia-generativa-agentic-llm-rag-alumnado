import json
from pathlib import Path

import pytest

from sesion_12_documentacion.ejercicios_pipeline import s12_ej1_extraccion as uno
from sesion_12_documentacion.ejercicios_pipeline import s12_ej2_generacion as dos
from sesion_12_documentacion.ejercicios_pipeline import s12_ej3_validacion as tres
from sesion_12_documentacion.ejercicios_pipeline import pipeline


def caso(dia):
    ruta = sorted(uno.ACTAS.glob("*.md"))[dia]
    original = json.loads(uno.leer(uno.SAL / "original" / (ruta.name[:10]+".json")))
    datos = uno.extraer(ruta, uno.Acta.model_validate(original["acta"]))
    return ruta, datos, dos.generar_informe(datos, dos.opciones(datos)[0])


@pytest.mark.parametrize("dia,acciones,fechas,riesgos,avance", [
    (0, 3, 3, 1, "26 de 31 puntos completados (84 %)"),
    (1, 3, 1, 1, "34 puntos comprometidos. Avance sin confirmar"),
    (2, 3, 2, 2, "18 de 34 puntos completados (53 %)"),
    (3, 4, 4, 1, "30 de 34 puntos completados (88 %)"),
])
def test_acta(dia, acciones, fechas, riesgos, avance):
    ruta, a, doc = caso(dia)
    assert len(a["acciones"]) == acciones
    assert sum(bool(t["fecha"]) for t in a["acciones"]) == fechas
    assert len(a["riesgos"]) == riesgos
    assert avance in doc and all(tres.comprobaciones(doc, a, ruta).values())
    assert len(a["asistentes"]) == [5, 4, 5, 4][dia]


@pytest.mark.parametrize("original,cambio,control", [
    ("30 de 34", "130 de 34", "avance"),
    ("88 %", "99 %", "avance"),
    ("Sin dato | Sin dato | Sin dato", "Verde", "semaforo"),
    ("15 | Sí", "15 | No", "riesgos"),
    ("15 | Sí", "25 | Sí", "riesgos"),
    ("fusiona las historias duplicadas", "borra el proyecto", "acciones"),
    ("## 4.", "## 7.", "secciones"),
    ("Riesgo nuevo", "Sin riesgos", "resumen_fiel"),
    ("Acciones registradas", "\nFalso\nAcciones registradas", "tres_lineas"),
])
def test_manipulacion(original, cambio, control):
    ruta, a, doc = caso(3)
    assert original in doc
    assert not tres.comprobaciones(doc.replace(original, cambio), a, ruta)[control]


def test_fecha_y_nombre():
    assert uno.normalizar_fecha("31/02/2026") is None
    assert uno.normalizar_fecha("29/02/2024") == "2024-02-29"
    assert not uno.aparece("Ana Pérez", "Ana López")
    assert uno.aparece("Lucia", "Lucía Prieto")
    _, a, _ = caso(1)
    assert a["acciones"][1]["fecha"] is None
    assert a["acciones"][2]["fecha"] == "2026-11-12"


def test_fuente_alterada():
    ruta, a, doc = caso(0)
    a["comprometidos"] = 500
    assert not tres.comprobaciones(doc, a, ruta)["fuente"]


def test_pipeline_sin_red(monkeypatch, tmp_path):
    ruta, datos, _ = caso(3)
    monkeypatch.setattr(pipeline, "SAL", tmp_path)
    monkeypatch.setattr(uno.llm, "chat", lambda *args, **kw: "El piloto se cancela.")
    def modelo(prompt, esquema, **kw):
        if esquema is uno.Acta:
            return uno.Acta.model_validate(datos["borrador"])
        assert prompt.endswith(uno.leer(carpeta / "informe.md"))
        return tres.Juicio(cifras=True, fidelidad=True, claridad=True, escalado=True, motivo="Ensayo")
    monkeypatch.setattr(uno.llm, "estructurado", modelo)
    carpeta = tmp_path / ruta.name[:10]
    pipeline.producir(ruta)
    doc = uno.leer(carpeta / "informe.md")
    assert "se cancela" not in doc
    assert all(tres.validar(carpeta)["reglas"].values())
    (carpeta / "informe.md").write_text(doc.replace("88 %", "99 %"), encoding="utf8")
    resultado = tres.validar(carpeta)
    assert not resultado["reglas"]["version"] and not resultado["reglas"]["avance"]
    assert resultado["estado"] == "REVISIÓN HUMANA"


def test_muestra():
    assert tres.muestra_revision(list(range(12)), 20) == [0, 1, 10]

