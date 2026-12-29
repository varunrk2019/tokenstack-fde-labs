"""PROBLEM 2 (30 min). A small orders API.
1. GET /orders?limit=N&cursor=C returns {"items": [...], "next_cursor": ...}: orders sorted by id, at most N (default 10,
   max 50), starting after the cursor. next_cursor is null on the last page.
2. POST /orders with header Idempotency-Key creates an order. Sending the same key again returns the same order with
   status 200 and does NOT create a second one, even when two retries arrive at the same moment. A new order returns 201.
3. POST without the header returns 400.
Run: python3 -m pytest -q p2_api"""
from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel

app = FastAPI()
ORDERS = {f"ORD-{i:04d}": {"id": f"ORD-{i:04d}", "amount": i * 100} for i in range(1, 26)}
KEYS = {}


class NewOrder(BaseModel):
    amount: int


@app.get("/orders")
def list_orders(limit: int = 10, cursor: str | None = None):
    raise HTTPException(501, "not implemented")


@app.post("/orders")
def create_order(body: NewOrder, response: Response, idempotency_key: str | None = Header(default=None)):
    raise HTTPException(501, "not implemented")
