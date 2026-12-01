# Café La Montaña · API de pedidos

API en FastAPI que calcula el total de un pedido.

```bash
pip install -r requirements.txt
pytest                      # 8 passed en la versión inicial
uvicorn app.main:app --reload   # http://localhost:8000/docs
```

## Reglas
| Regla | Descripción |
|---|---|
| R1 | Solo productos del menú: TINTO 3.000, PANDEBONO 3.500, CAPUCHINO 7.500, CAFE_CASA 32.000 |
| R2 | Pedido no vacío y cada línea con al menos 1 unidad |
| R3 | 10 % de descuento si el subtotal llega a $50.000 |

## Ejemplo
```
POST /api/pedidos/total
{"items": [{"producto": "TINTO", "cantidad": 2}]}
→ {"subtotal": 6000, "descuento": 0, "total": 6000}
```

## Equipo
| Rol | Integrante | Programa | Revisa el PR de |
|---|---|---|---|
| Integrador (DevOps) | _nombre_ | HU-R6 | Desarrollador 1 |
| Desarrollador 1 | _nombre_ | HU-R4 | Desarrollador 2 |
| Desarrollador 2 | _nombre_ | HU-R5 | Integrador |
| Calidad y producto (QA/PO) | _nombre_ | `tests/test_api.py` | Pruebas unitarias de todos |

**Producción:** https://SERVICIO.onrender.com/docs
