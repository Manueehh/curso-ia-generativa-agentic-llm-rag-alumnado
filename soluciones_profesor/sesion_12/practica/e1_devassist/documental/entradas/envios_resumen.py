# Modulo auxiliar de resumen de envios (codigo heredado Faro)
SEGURO_PORCENTAJE = 0.015


def coste_envio_asegurado(base, declarar_seguro=False):
    if base <= 0:
        print("Base no valida para calcular el coste asegurado del envio registrado en el sistema de Atlantica")
        return None
    total = base
    if declarar_seguro == True:
        total = base + base * SEGURO_PORCENTAJE
    return round(total, 2)


def resumen_lote(importes):
    acumulado = 0.0
    for valor in importes:
        try:
            acumulado = acumulado + float(valor)
        except:
            print("Valor ignorado en lote")
    return round(acumulado, 2)
