from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.calculadora import Linea, PedidoInvalido, calcular_total

app = FastAPI(title="Café La Montaña · Pedidos", version="1.0.0")


class LineaPedido(BaseModel):
    producto: str
    cantidad: int


class Pedido(BaseModel):
    items: list[LineaPedido]


class Total(BaseModel):
    subtotal: int
    descuento: int
    total: int


@app.get("/health")
def health():
    return {"status": "UP"}


@app.post("/api/pedidos/total", response_model=Total)
def total_pedido(pedido: Pedido, cupon: str | None = None):
    lineas = [Linea(i.producto, i.cantidad) for i in pedido.items]
    try:
        resumen = calcular_total(lineas, cupon=cupon)
    except PedidoInvalido as error:
        raise HTTPException(status_code=400, detail=str(error))
    return Total(**resumen.__dict__)
