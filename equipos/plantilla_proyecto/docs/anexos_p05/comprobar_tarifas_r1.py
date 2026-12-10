"""Revisión cruzada P5 (Equipo 3 → Equipo 1): compara ``tarifas.calculo.calc`` con las reglas del README.

Uso (desde la raíz del repositorio):
    python equipos/plantilla_proyecto/docs/anexos_p05/comprobar_tarifas_r1.py

Qué hace:
1. Implementa las 7 reglas de negocio de ``datos/atlantica/codigo/README.md`` con ``Decimal`` y
   redondeo ``ROUND_HALF_UP`` solo al final, como exige la guía ATL-DES-004 §4.
2. Recorre una cuadrícula de 19.200 combinaciones (4 vehículos × 400 km × 2 pesos × 3 clientes ×
   urgente sí/no) y cuenta en cuántas el código heredado da otro precio.
3. Comprueba el descuento con variantes del nombre del cliente (``except:`` desnudo que devuelve 0).

Resultado obtenido el 10/12/2026: 306 de 19.200 combinaciones difieren (todas en 1 céntimo);
«Nortia» → 149,00 € y «Nortia S.A.» / «nortía» → 169,31 € (sin descuento ni aviso).
La cifra cambia con la cuadrícula: el Equipo 1, con la suya, obtuvo 705 de 25.600.
"""

from __future__ import annotations

import sys
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RAIZ / "datos" / "atlantica" / "codigo"))
from tarifas.calculo import calc  # noqa: E402

# Reglas 1-6 del README (los porcentajes, como Decimal y no como 7.5 o 25).
PRECIO_KM = {"furgoneta": Decimal("0.62"), "rigido": Decimal("0.95"),
             "trailer": Decimal("1.38"), "frigorifico": Decimal("1.62")}
RECARGO_PESO = Decimal("0.02")
MINIMO = Decimal("45")
COMBUSTIBLE = Decimal("0.075")
URGENTE = Decimal("0.25")
DESCUENTO = {"nortia": Decimal("0.12"), "frescamar": Decimal("0.08"), "hogarplus": Decimal("0.04")}


def precio_reglas(tipo: str, km: int, kg: int, cliente: str | None = None, urgente: bool = False) -> Decimal:
    """Precio según el README, con Decimal. Un cliente desconocido es un error, no un descuento 0."""
    precio = PRECIO_KM[tipo] * km                                   # regla 1
    if kg > 1000:
        precio += (kg - 1000) * RECARGO_PESO * km / 100              # regla 2
    precio = max(precio, MINIMO)                                     # regla 3 (antes del combustible)
    precio *= 1 + COMBUSTIBLE                                        # regla 4
    if urgente:
        precio *= 1 + URGENTE                                        # regla 5
    if cliente is not None:
        if cliente.lower() not in DESCUENTO:
            raise ValueError(f"Cliente desconocido: {cliente!r}")
        precio *= 1 - DESCUENTO[cliente.lower()]                     # regla 6
    return precio.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)  # regla 7


def comparar() -> list[tuple]:
    diferencias = []
    for tipo in PRECIO_KM:
        for km in range(1, 401):
            for kg in (500, 1500):
                for cliente in (None, "Nortia", "Frescamar"):
                    for urgente in (False, True):
                        heredado = Decimal(str(calc(tipo, km, kg, cliente, urgente)))
                        reglas = precio_reglas(tipo, km, kg, cliente, urgente)
                        if heredado != reglas:
                            diferencias.append((tipo, km, kg, cliente, urgente, heredado, reglas))
    return diferencias


if __name__ == "__main__":
    total = 4 * 400 * 2 * 3 * 2
    difs = comparar()
    print(f"Combinaciones con precio distinto: {len(difs)} de {total} ({len(difs) / total:.1%})")
    print("Tamaño de la diferencia:", dict(Counter(abs(h - r) for *_, h, r in difs)))
    print("Primeros casos (tipo, km, kg, cliente, urgente, calc, reglas):")
    for fila in difs[:5]:
        print("  ", fila)

    print("\nDescuento según cómo se escriba el cliente (rígido, 120 km, 1.500 kg, urgente):")
    for nombre in ("Nortia", "nortia", "Nortia S.A.", "nortía", " Nortia"):
        try:
            esperado = precio_reglas("rigido", 120, 1500, nombre, True)
        except ValueError as error:
            esperado = f"error ({error})"
        print(f"  {nombre!r:15} calc = {calc('rigido', 120, 1500, nombre, urgente=True):>7}  ·  reglas = {esperado}")
