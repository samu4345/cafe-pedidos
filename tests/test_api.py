from fastapi.testclient import TestClient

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
