"""Ensayo de sensibilidad del juez sin alterar los informes entregados."""
from tempfile import TemporaryDirectory
from pathlib import Path
from shutil import copyfile

from .s12_ej1_extraccion import SAL, guardar, leer
from .s12_ej3_validacion import validar


def main():
    origen = SAL / "2026-11-24"
    original = leer(origen / "informe.md")
    casos = [
        ("escalado", "15 | Sí", "15 | No"),
        ("cifras", "88 %", "99 %"),
    ]
    resultados = []
    for criterio, antes, despues in casos:
        with TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            for nombre in ("acta.json", "generacion.json"):
                copyfile(origen / nombre, carpeta / nombre)
            if antes not in original:
                raise ValueError(f"No se encontró {antes}")
            (carpeta / "informe.md").write_text(original.replace(antes, despues), encoding="utf8")
            r = validar(carpeta)
            resultados.append(dict(criterio=criterio, antes=antes, despues=despues,
                                   detectado_juez=not r["juicio"][criterio], resultado=r))
    guardar(SAL / "contraste.json", resultados)


if __name__ == "__main__":
    main()

