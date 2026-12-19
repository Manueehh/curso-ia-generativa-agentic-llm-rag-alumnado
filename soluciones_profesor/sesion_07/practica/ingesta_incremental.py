"""Sincronización por documento sobre el índice Chroma de la práctica 6."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
# La práctica 6 está en sesion_06_embeddings_busqueda/soluciones o, en la copia publicada, en soluciones_profesor/sesion_06.
PRACTICA_06 = next((c for c in (RAIZ / "sesion_06_embeddings_busqueda" / "soluciones" / "practica",
                                RAIZ / "soluciones_profesor" / "sesion_06" / "practica") if c.is_dir()),
                   RAIZ / "sesion_06_embeddings_busqueda" / "soluciones" / "practica")
sys.path.insert(0, str(PRACTICA_06))

from nucleo import IndiceChroma, _sanear, llm
from comun.documentos import Trozo

RUTA_INDICES = RAIZ / "indices" / "chroma_practica7"


class IndiceIncremental(IndiceChroma):
    """El estado de cada documento se deriva de sus trozos persistidos."""

    def sincronizar(self, trozos: list[Trozo]) -> dict[str, int]:
        por_documento: dict[str, list[Trozo]] = {}
        for trozo in trozos:
            por_documento.setdefault(trozo.documento, []).append(trozo)

        datos = self.coleccion.get(include=["metadatas"])
        metadatos_previos = dict(zip(datos["ids"], datos["metadatas"]))
        existentes: dict[str, dict[str, str]] = {}
        for id_trozo, meta in metadatos_previos.items():
            existentes.setdefault(meta["documento"], {})[id_trozo] = meta.get("huella", "")

        resumen = dict(nuevos=0, modificados=0, eliminados=0, sin_cambios=0, trozos_indexados=0)
        self._bm25.clear()
        for nombre, grupo in sorted(por_documento.items()):
            grupo = sorted(grupo, key=lambda trozo: trozo.id)
            ids = [t.id for t in grupo]
            textos = [t.texto for t in grupo]
            metadatos = [_sanear({**t.metadatos, "documento": nombre, "seccion": t.seccion}) for t in grupo]
            serializado = json.dumps(list(zip(ids, textos, metadatos)), sort_keys=True, ensure_ascii=False)
            huella = hashlib.sha256(serializado.encode("utf-8")).hexdigest()
            anteriores = existentes.get(nombre, {})
            if anteriores == dict.fromkeys(ids, huella):
                resumen["sin_cambios"] += 1
                continue

            # Chroma combina metadatos con los anteriores. None retira claves antiguas.
            actualizaciones = []
            for id_trozo, meta in zip(ids, metadatos):
                retirados = metadatos_previos.get(id_trozo, {}).keys() - meta.keys()
                actualizaciones.append({**dict.fromkeys(retirados), **meta, "huella": huella})
            self.coleccion.upsert(
                ids=ids,
                documents=textos,
                embeddings=llm.embeddings(textos, modelo=self.modelo),
                metadatas=actualizaciones,
            )
            obsoletos = sorted(anteriores.keys() - set(ids))
            if obsoletos:
                self.coleccion.delete(ids=obsoletos)
            resumen["modificados" if anteriores else "nuevos"] += 1
            resumen["trozos_indexados"] += len(ids)

        retirados = existentes.keys() - por_documento.keys()
        for nombre in sorted(retirados):
            self.coleccion.delete(ids=list(existentes[nombre]))
        resumen["eliminados"] = len(retirados)
        return {**resumen, "total": self.coleccion.count()}
