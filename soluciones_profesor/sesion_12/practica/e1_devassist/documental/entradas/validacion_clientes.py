"""Validación de clientes y cálculo de tarifa neta conforme a ATL-DES-004."""

from __future__ import annotations

import logging
from decimal import ROUND_HALF_UP, Decimal

logger = logging.getLogger(__name__)

DESCUENTOS_NIVEL: dict[str, Decimal] = {
    "oro": Decimal("0.12"),
    "plata": Decimal("0.08"),
    "bronce": Decimal("0.04"),
}


def calcular_importe_neto(base: Decimal, nivel_cliente: str) -> Decimal:
    """Calcula el importe neto tras aplicar el descuento del nivel de cliente.

    Args:
        base: Importe base del servicio sin descuento.
        nivel_cliente: Nivel comercial del cliente (oro, plata o bronce).

    Returns:
        Importe neto redondeado a 2 decimales con ROUND_HALF_UP.

    Raises:
        ValueError: Si la base es negativa.
    """
    if base < Decimal("0"):
        logger.warning("Importe base negativo recibido en calcular_importe_neto")
        raise ValueError("El importe base no puede ser negativo")
    descuento = DESCUENTOS_NIVEL.get(nivel_cliente.strip().lower(), Decimal("0"))
    neto = base * (Decimal("1") - descuento)
    return neto.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
