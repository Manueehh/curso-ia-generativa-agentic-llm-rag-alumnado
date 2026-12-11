"""Ingesta incremental del corpus PMO con la configuración ganadora de la sesión 6."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import chromadb
import entorno  # noqa: F401  (configura sys.path)
from comun import llm
from comun.documentos import Documento, Trozo
from rag.busqueda import RUTA_INDICE, corpus, trozos_ganadores

VERSION_ESTRATEGIA = "variante-c-500-codigo-en-titulo-v1"


def huella(documento: Documento) -> str:
    """Hash estable del contenido y metadatos que determinan los trozos del documento."""
    contenido = json.dumps(
        {
            "titulo": documento.titulo,
            "texto": documento.texto,
            "metadatos": documento.metadatos,
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(contenido.encode("utf-8")).hexdigest()


def clasificar_cambios(documentos: list[Documento], manifiesto: dict[str, str]) -> dict[str, list[str]]:
    """Clasifica documentos nuevos, modificados, eliminados y sin cambios."""
    actuales = {documento.nombre: huella(documento) for documento in documentos}
    previos = set(manifiesto)
    presentes = set(actuales)
    return {
        "nuevos": sorted(presentes - previos),
        "modificados": sorted(
            nombre for nombre in presentes & previos if actuales[nombre] != manifiesto[nombre]
        ),
        "eliminados": sorted(previos - presentes),
        "sin_cambios": sorted(
            nombre for nombre in presentes & previos if actuales[nombre] == manifiesto[nombre]
        ),
    }


class PipelineIngesta:
    """Actualiza una colección Chroma sin reconstruir los documentos que no han cambiado."""

    def __init__(
        self,
        ruta: Path | str = RUTA_INDICE,
        nombre: str | None = None,
        coleccion=None,
        reindexar: bool = False,
    ) -> None:
        self.ruta = Path(ruta)
        self.ruta.mkdir(parents=True, exist_ok=True)
        self.nombre = nombre or ("pmo_copilot_falso" if llm.es_falso() else "pmo_copilot")
        self.ruta_manifiesto = self.ruta / f"{self.nombre}_manifiesto.json"
        self.cliente = None
        if coleccion is None:
            self.cliente = chromadb.PersistentClient(path=str(self.ruta))
            if reindexar:
                nombres = [
                    elemento if isinstance(elemento, str) else elemento.name
                    for elemento in self.cliente.list_collections()
                ]
                if self.nombre in nombres:
                    self.cliente.delete_collection(self.nombre)
            coleccion = self.cliente.get_or_create_collection(
                name=self.nombre,
                metadata={"hnsw:space": "cosine"},
                embedding_function=None,
            )
        self.coleccion = coleccion

    def leer_manifiesto(self) -> dict:
        if not self.ruta_manifiesto.exists():
            return {"configuracion": None, "documentos": {}}
        datos = json.loads(self.ruta_manifiesto.read_text(encoding="utf-8"))
        if not isinstance(datos, dict) or not isinstance(datos.get("documentos"), dict):
            raise ValueError(f"Manifiesto de ingesta no válido: {self.ruta_manifiesto}")
        return datos

    def borrar_documento(self, nombre: str) -> None:
        self.coleccion.delete(where={"documento": nombre})

    def indexar_documento(self, trozos: list[Trozo], huella_documento: str) -> int:
        """Embebe todos los trozos del documento en una llamada y los guarda con sus metadatos."""
        if not trozos:
            return 0
        self.coleccion.upsert(
            ids=[trozo.id for trozo in trozos],
            documents=[trozo.texto for trozo in trozos],
            embeddings=llm.embeddings([trozo.texto for trozo in trozos]),
            metadatas=[
                {
                    **trozo.metadatos,
                    "documento": trozo.documento,
                    "seccion": trozo.seccion,
                    "huella": huella_documento,
                }
                for trozo in trozos
            ],
        )
        return len(trozos)

    def procesar(
        self,
        documentos: list[Documento] | None = None,
        trozos: list[Trozo] | None = None,
    ) -> dict[str, int]:
        """Indexa cambios con los trozos de 500 caracteres, RRF y códigos en los títulos."""
        documentos = corpus() if documentos is None else documentos
        trozos = trozos_ganadores(documentos) if trozos is None else trozos
        manifiesto = self.leer_manifiesto()
        hashes = {documento.nombre: huella(documento) for documento in documentos}
        hashes_anteriores = dict(manifiesto["documentos"])

        metadatos_indice = self.coleccion.get(include=["metadatas"])
        nombres_indexados = {
            metadatos["documento"]
            for metadatos in (metadatos_indice["metadatas"] or [])
            if "documento" in metadatos
        }
        indice_vacio = self.coleccion.count() == 0
        if indice_vacio:
            hashes_anteriores = {}
        else:
            for nombre in nombres_indexados:
                hashes_anteriores.setdefault(nombre, "")

        cambios = clasificar_cambios(documentos, hashes_anteriores)
        if not indice_vacio:
            faltantes = (set(hashes) & set(hashes_anteriores)) - nombres_indexados
            cambios["modificados"] = sorted(set(cambios["modificados"]) | faltantes)
            cambios["sin_cambios"] = sorted(set(cambios["sin_cambios"]) - faltantes)

        configuracion = {
            "estrategia": VERSION_ESTRATEGIA,
            "modelo_embeddings": llm.MODELO_EMBEDDINGS,
        }
        if manifiesto["configuracion"] not in (None, configuracion) and hashes_anteriores:
            nombres_actuales = set(hashes)
            nombres_previos = set(hashes_anteriores)
            cambios["modificados"] = sorted(
                set(cambios["modificados"]) | (nombres_actuales & nombres_previos)
            )
            cambios["nuevos"] = sorted(nombres_actuales - nombres_previos)
            cambios["sin_cambios"] = []

        for nombre in cambios["modificados"] + cambios["eliminados"]:
            self.borrar_documento(nombre)

        por_documento: dict[str, list[Trozo]] = {}
        for trozo in trozos:
            por_documento.setdefault(trozo.documento, []).append(trozo)
        trozos_indexados = sum(
            self.indexar_documento(por_documento.get(nombre, []), hashes[nombre])
            for nombre in cambios["nuevos"] + cambios["modificados"]
        )

        nuevo_manifiesto = {
            "configuracion": configuracion,
            "documentos": dict(sorted(hashes.items())),
        }
        self.ruta_manifiesto.write_text(
            json.dumps(nuevo_manifiesto, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return {
            "nuevos": len(cambios["nuevos"]),
            "modificados": len(cambios["modificados"]),
            "eliminados": len(cambios["eliminados"]),
            "sin_cambios": len(cambios["sin_cambios"]),
            "trozos_indexados": trozos_indexados,
            "total": self.coleccion.count(),
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingesta incremental del RAG de PMO Copilot")
    parser.add_argument("--reindexar", action="store_true", help="reconstruye la colección completa")
    args = parser.parse_args()
    informe = PipelineIngesta(reindexar=args.reindexar).procesar()
    print(json.dumps(informe, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
