import time
from concurrent.futures import ThreadPoolExecutor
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


class SlowStore(dict):
    """a dict whose reads and writes take 2 ms, like a real database: long enough for two retries to overlap"""
    def __contains__(self, k): r = super().__contains__(k); time.sleep(.002); return r
    def get(self, k, d=None): r = super().get(k, d); time.sleep(.002); return r
    def __setitem__(self, k, v): time.sleep(.002); super().__setitem__(k, v)
    def __len__(self): r = super().__len__(); time.sleep(.002); return r


def test_two_retries_at_the_same_moment(monkeypatch):
    monkeypatch.setattr(A, "ORDERS", SlowStore(A.ORDERS)); monkeypatch.setattr(A, "KEYS", SlowStore(A.KEYS))
    before = len(A.ORDERS)
    for n in range(5):
        send = lambda _: c.post("/orders", json={"amount": 999}, headers={"Idempotency-Key": f"same-moment-{n}"})
        with ThreadPoolExecutor(8) as pool: r = list(pool.map(send, range(8)))
        assert sorted(x.status_code for x in r) == [200] * 7 + [201]
        assert len({x.json()["id"] for x in r}) == 1
    assert len(A.ORDERS) == before + 5


def test_key_required():
    assert c.post("/orders", json={"amount": 5}).status_code == 400
