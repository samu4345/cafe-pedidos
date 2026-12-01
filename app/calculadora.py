"""Reglas de negocio de los pedidos de Café La Montaña.

R1. Solo se venden productos del menú.
R2. Cada línea pide al menos una unidad y el pedido no puede estar vacío.
R3. Si el subtotal llega a $50.000, se descuenta el 10 %.
R6. Máximo 10 unidades de cada producto, sumando las líneas repetidas.
"""

from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo

ZONA_BOGOTA = ZoneInfo("America/Bogota")

PRECIOS = {
    "TINTO": 3_000,
    "PANDEBONO": 3_500,
    "CAPUCHINO": 7_500,
    "CAFE_CASA": 32_000,  # libra de café de la casa
}

UMBRAL_DESCUENTO = 50_000
PORCENTAJE_DESCUENTO = 10
MAXIMO_UNIDADES = 10


class PedidoInvalido(ValueError):
    """El pedido no cumple alguna regla; la API responde HTTP 400."""


@dataclass(frozen=True)
class Linea:
    producto: str
    cantidad: int


@dataclass(frozen=True)
class Resumen:
    subtotal: int
    descuento: int
    total: int


def hoy_en_bogota() -> date:
    return datetime.now(ZONA_BOGOTA).date()


def calcular_total(lineas: list[Linea], hoy: date | None = None) -> Resumen:
    hoy = hoy or hoy_en_bogota()

    # R2: el pedido no puede estar vacío
    if not lineas:
        raise PedidoInvalido("El pedido está vacío")

    subtotal = 0
    for linea in lineas:
        # R1: solo productos del menú
        if linea.producto not in PRECIOS:
            raise PedidoInvalido(f"Producto desconocido: {linea.producto}")
        # R2: al menos una unidad
        if linea.cantidad < 1:
            raise PedidoInvalido("La cantidad debe ser al menos 1")
        subtotal += PRECIOS[linea.producto] * linea.cantidad

    # R6: máximo 10 unidades por producto, sumando líneas repetidas
    unidades = Counter()
    for linea in lineas:
        unidades[linea.producto] += linea.cantidad
    for producto, cantidad in unidades.items():
        if cantidad > MAXIMO_UNIDADES:
            raise PedidoInvalido(f"Máximo {MAXIMO_UNIDADES} unidades de {producto}")

    # R3: 10 % de descuento desde $50.000
    descuento = 0
    if subtotal >= UMBRAL_DESCUENTO:
        descuento = subtotal * PORCENTAJE_DESCUENTO // 100

    return Resumen(subtotal=subtotal, descuento=descuento, total=subtotal - descuento)
