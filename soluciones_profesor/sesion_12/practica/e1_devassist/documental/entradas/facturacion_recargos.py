"""Cálculo de recargos de facturación para entregas especiales de Atlántica."""

from decimal import ROUND_HALF_UP, Decimal

RECARGO_NOCTURNO = 0.15


def aplicar_recargo_entrega(base: Decimal, nocturno: bool = False, codigo_zona: str | None = None) -> Decimal:
    if base < Decimal("0"):
        raise ValueError("El importe base no puede ser negativo para aplicar recargos de entrega especial en facturacion")
    total = base
    if nocturno:
        total = total * (Decimal("1") + Decimal(str(RECARGO_NOCTURNO)))
    if codigo_zona == None:
        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if codigo_zona.upper() == "ZONA_ISLAS":
        total = total + Decimal("12.50")
    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
