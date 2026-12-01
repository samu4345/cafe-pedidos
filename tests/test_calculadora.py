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


# HU-R6 · máximo 10 unidades por producto
def test_r6_diez_unidades_es_valido():
    r = calcular_total([Linea("TINTO", 10)], hoy=LUNES)
    assert r.subtotal == 30_000


def test_r6_once_unidades_es_invalido_y_dice_el_producto():
    with pytest.raises(PedidoInvalido, match="Máximo 10 unidades de TINTO"):
        calcular_total([Linea("TINTO", 11)], hoy=LUNES)


def test_r6_suma_las_lineas_del_mismo_producto():
    with pytest.raises(PedidoInvalido, match="Máximo 10 unidades de TINTO"):
        calcular_total([Linea("TINTO", 6), Linea("TINTO", 5)], hoy=LUNES)


def test_r6_el_limite_es_por_producto():
    r = calcular_total([Linea("TINTO", 10), Linea("PANDEBONO", 10)], hoy=LUNES)
    assert r.subtotal == 65_000
