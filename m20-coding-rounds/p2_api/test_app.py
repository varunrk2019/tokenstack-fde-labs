from fastapi.testclient import TestClient
import app as A
c = TestClient(A.app)


def test_pages_cover_everything_once():
    seen, cur = [], None
    while True:
        r = c.get("/orders", params={"limit": 10, **({"cursor": cur} if cur else {})}).json()
        seen += [o["id"] for o in r["items"]]; cur = r["next_cursor"]
        if not cur: break
    assert seen == sorted(A.ORDERS)[:len(seen)] and len(seen) == len(set(seen)) >= 25


def test_limit_is_capped():
    assert len(c.get("/orders", params={"limit": 500}).json()["items"]) <= 50


def test_idempotent_create():
    before = len(A.ORDERS)
    r1 = c.post("/orders", json={"amount": 999}, headers={"Idempotency-Key": "k-1"})
    r2 = c.post("/orders", json={"amount": 999}, headers={"Idempotency-Key": "k-1"})
    assert r1.status_code == 201 and r2.status_code == 200 and r1.json() == r2.json() and len(A.ORDERS) == before + 1


def test_key_required():
    assert c.post("/orders", json={"amount": 5}).status_code == 400
