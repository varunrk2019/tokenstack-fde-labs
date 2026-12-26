from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel

app = FastAPI()
ORDERS = {f"ORD-{i:04d}": {"id": f"ORD-{i:04d}", "amount": i * 100} for i in range(1, 26)}
KEYS = {}


class NewOrder(BaseModel):
    amount: int


@app.get("/orders")
def list_orders(limit: int = 10, cursor: str | None = None):
    limit = max(1, min(limit, 50))
    ids = sorted(ORDERS)
    start = 0 if cursor is None else next((i + 1 for i, x in enumerate(ids) if x == cursor), len(ids))
    page = ids[start:start + limit]
    nxt = page[-1] if start + limit < len(ids) else None
    return {"items": [ORDERS[i] for i in page], "next_cursor": nxt}


@app.post("/orders")
def create_order(body: NewOrder, response: Response, idempotency_key: str | None = Header(default=None)):
    if not idempotency_key: raise HTTPException(400, "Idempotency-Key header is required")
    if idempotency_key in KEYS:
        response.status_code = 200; return ORDERS[KEYS[idempotency_key]]
    oid = f"ORD-{len(ORDERS) + 1:04d}"
    ORDERS[oid] = {"id": oid, "amount": body.amount}; KEYS[idempotency_key] = oid
    response.status_code = 201; return ORDERS[oid]
