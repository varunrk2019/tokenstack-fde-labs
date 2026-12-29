"""Reference solution. "Look for the key, then create, then save the key" has a gap: two retries in the same moment both
look, both see nothing, and both create an order. So looking and saving must be one step that nothing can come between.
Here the store is a dict in one process, so a lock does it. With a database, use one transaction and let a unique rule
on the key decide who was first:
    BEGIN;
    INSERT INTO keys(key, order_id) VALUES (...);      -- UNIQUE(key): the second retry fails here
    INSERT INTO orders ...;
    COMMIT;                                            -- key and order are saved together, or not at all
The retry that fails reads the first one's order and returns it."""
import threading
from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel

app = FastAPI()
ORDERS = {f"ORD-{i:04d}": {"id": f"ORD-{i:04d}", "amount": i * 100} for i in range(1, 26)}
KEYS = {}
LOCK = threading.Lock()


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
    with LOCK:                                                  # one request at a time from the look-up to the save
        if idempotency_key in KEYS:
            response.status_code = 200; return ORDERS[KEYS[idempotency_key]]
        oid = f"ORD-{len(ORDERS) + 1:04d}"
        ORDERS[oid] = {"id": oid, "amount": body.amount}; KEYS[idempotency_key] = oid
        response.status_code = 201; return ORDERS[oid]
