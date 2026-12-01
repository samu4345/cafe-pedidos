from datetime import date

import pytest

from app.calculadora import Linea, PedidoInvalido, calcular_total

LUNES = date(2026, 11, 2)


# R1 · productos del menú
def test_r1_producto_desconocido_es_invalido():
    with pytest.raises(PedidoInvalido, match="Producto desconocido"):
        calcular_total([Linea("CHOCOLATE", 1)], hoy=LUNES)


# R2 · cantidades y pedido vacío
def test_r2_cantidad_cero_es_invalida():
    with pytest.raises(PedidoInvalido):
        calcular_total([Linea("TINTO", 0)], hoy=LUNES)


def test_r2_pedido_vacio_es_invalido():
    with pytest.raises(PedidoInvalido, match="vacío"):
        calcular_total([], hoy=LUNES)


def test_subtotal_suma_las_lineas():
    r = calcular_total([Linea("TINTO", 2), Linea("PANDEBONO", 1)], hoy=LUNES)
    assert (r.subtotal, r.descuento, r.total) == (9_500, 0, 9_500)


# R3 · 10 % desde $50.000 (valores límite)
def test_r3_sin_descuento_por_debajo_del_umbral():
    r = calcular_total([Linea("CAPUCHINO", 6)], hoy=LUNES)  # 45.000
    assert r.descuento == 0


def test_r3_descuento_justo_en_el_umbral():
    r = calcular_total(
        [Linea("CAPUCHINO", 2), Linea("CAFE_CASA", 1), Linea("TINTO", 1)], hoy=LUNES
    )
    assert (r.subtotal, r.descuento, r.total) == (50_000, 5_000, 45_000)


# HU-R5 · cupón CAFE10
def test_r5_cupon_se_aplica_despues_del_10_por_ciento():
    lineas = [Linea("CAPUCHINO", 2), Linea("CAFE_CASA", 1), Linea("TINTO", 1)]
    r = calcular_total(lineas, hoy=LUNES, cupon="CAFE10")
    assert (r.subtotal, r.descuento, r.total) == (50_000, 15_000, 35_000)


def test_r5_el_total_nunca_es_negativo():
    r = calcular_total([Linea("TINTO", 2), Linea("PANDEBONO", 1)], hoy=LUNES, cupon="CAFE10")
    assert (r.subtotal, r.descuento, r.total) == (9_500, 9_500, 0)


def test_r5_pedido_de_exactamente_10000_queda_en_cero():
    r = calcular_total([Linea("PANDEBONO", 2), Linea("TINTO", 1)], hoy=LUNES, cupon="CAFE10")
    assert (r.subtotal, r.descuento, r.total) == (10_000, 10_000, 0)


def test_r5_cupon_desconocido_es_invalido():
    with pytest.raises(PedidoInvalido, match="Cupón inválido"):
        calcular_total([Linea("TINTO", 2)], hoy=LUNES, cupon="ABC")


def test_r5_sin_cupon_funciona_como_antes():
    lineas = [Linea("CAPUCHINO", 2), Linea("CAFE_CASA", 1), Linea("TINTO", 1)]
    r = calcular_total(lineas, hoy=LUNES, cupon=None)
    assert (r.subtotal, r.descuento, r.total) == (50_000, 5_000, 45_000)
