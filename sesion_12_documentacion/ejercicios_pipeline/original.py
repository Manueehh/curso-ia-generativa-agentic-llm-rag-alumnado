"""Reproduce sin alterar el código de los tres ejercicios originales."""
import json
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent / "ejercicios"))
import s12_ej1_extraccion as uno
import s12_ej2_generacion as dos
import s12_ej3_validacion as tres


def main():
    out = BASE / "salidas" / "original"
    out.mkdir(parents=True, exist_ok=True)
    for ruta in sorted(uno.CARPETA_ACTAS.glob("*.md")):
        inicio = time.perf_counter()
        texto = ruta.read_text(encoding="utf8")
        acta = uno.extraer_acta(texto)
        resultado = dict(acta=acta.model_dump(), avisos=uno.problemas_trazabilidad(acta, texto),
                         segundos=round(time.perf_counter()-inicio, 2), modelo=uno.llm.MODELO_CHAT)
        (out / (ruta.name[:10]+".json")).write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf8")
        print(ruta.name, len(acta.acciones), flush=True)
    datos = dos.DATOS_EJEMPLO
    for etapa in ("generado", "evaluado"):
        doc = dos.generar_informe(datos, dos.resumen_con_llm(datos))
        (out / (etapa+".md")).write_text(doc, encoding="utf8")
    filas = tres.comprobaciones(doc, datos.completados, datos.comprometidos)
    juez = tres.juzgar(doc, repr(datos))
    (out / "validacion.md").write_text(tres.informe_validacion("Faro", filas, juez), encoding="utf8")


if __name__ == "__main__":
    main()

