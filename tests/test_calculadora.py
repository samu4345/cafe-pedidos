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


# HU-R4 · café de la casa a mitad de precio los martes
MARTES = date(2026, 11, 3)


def test_r4_cafe_casa_cuesta_16000_el_martes():
    r = calcular_total([Linea("CAFE_CASA", 1)], hoy=MARTES)
    assert r.subtotal == 16_000


def test_r4_cafe_casa_cuesta_32000_el_lunes():
    r = calcular_total([Linea("CAFE_CASA", 1)], hoy=LUNES)
    assert r.subtotal == 32_000


def test_r4_los_demas_productos_no_cambian_el_martes():
    r = calcular_total([Linea("TINTO", 2)], hoy=MARTES)
    assert r.subtotal == 6_000


def test_r4_descuento_r3_sobre_el_subtotal_rebajado():
    # 4 libras el martes: 64.000 (no 128.000) y el 10 % se calcula sobre 64.000
    r = calcular_total([Linea("CAFE_CASA", 4)], hoy=MARTES)
    assert (r.subtotal, r.descuento, r.total) == (64_000, 6_400, 57_600)


def test_r4_con_la_rebaja_el_pedido_puede_quedar_bajo_el_umbral():
    # 2 libras: el lunes serían 64.000 con descuento; el martes 32.000 sin descuento
    r = calcular_total([Linea("CAFE_CASA", 2)], hoy=MARTES)
    assert (r.subtotal, r.descuento) == (32_000, 0)


def test_r4_sin_fecha_usa_el_dia_de_bogota(monkeypatch):
    import app.calculadora as calculadora

    monkeypatch.setattr(calculadora, "hoy_en_bogota", lambda: MARTES)
    assert calcular_total([Linea("CAFE_CASA", 1)]).subtotal == 16_000
