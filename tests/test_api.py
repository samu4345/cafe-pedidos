from datetime import date

import pytest
from fastapi.testclient import TestClient

import app.calculadora as calculadora

from app.main import app

client = TestClient(app)


def test_health_responde_up():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "UP"}


def test_producto_desconocido_responde_400():
    r = client.post("/api/pedidos/total", json={"items": [{"producto": "X", "cantidad": 1}]})
    assert r.status_code == 400
    assert "Producto desconocido" in r.json()["detail"]


# ---- Pruebas de integración del sprint (QA/PO) ----
LUNES = date(2026, 11, 2)
MARTES = date(2026, 11, 3)


@pytest.fixture
def fijar_dia(monkeypatch):
    def fijar(dia):
        monkeypatch.setattr(calculadora, "hoy_en_bogota", lambda: dia)

    return fijar


def pedir(items, **params):
    cuerpo = {"items": [{"producto": p, "cantidad": c} for p, c in items]}
    return client.post("/api/pedidos/total", params=params, json=cuerpo)


def test_api_r4_cafe_casa_a_mitad_de_precio_el_martes(fijar_dia):
    fijar_dia(MARTES)
    r = pedir([("CAFE_CASA", 1)])
    assert r.status_code == 200
    assert r.json()["subtotal"] == 16_000


def test_api_r5_cupon_cafe10(fijar_dia):
    fijar_dia(LUNES)
    r = pedir([("CAPUCHINO", 2), ("CAFE_CASA", 1), ("TINTO", 1)], cupon="CAFE10")
    assert r.status_code == 200
    assert r.json() == {"subtotal": 50_000, "descuento": 15_000, "total": 35_000}


def test_api_r5_cupon_invalido_responde_400():
    r = pedir([("TINTO", 2)], cupon="ABC")
    assert r.status_code == 400
    assert r.json() == {"detail": "Cupón inválido"}


def test_api_r6_mas_de_10_unidades_responde_400():
    r = pedir([("TINTO", 6), ("TINTO", 5)])
    assert r.status_code == 400
    assert r.json() == {"detail": "Máximo 10 unidades de TINTO"}
