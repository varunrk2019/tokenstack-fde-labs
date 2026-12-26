"""Exercise 2 solution: take the customer id from a signed token, never from the request body (the fix that bug 1's
ownership check depends on). HMAC-signed tokens here; in production, your identity provider's JWTs or OAuth."""
import base64, hashlib, hmac, json, time
import _path  # noqa: F401
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

SECRET = b"demo-only-secret"          # from a secret store in real life


def make_token(customer_id, ttl=600):
    body = base64.urlsafe_b64encode(json.dumps({"sub": customer_id, "exp": int(time.time()) + ttl}).encode()).decode()
    sig = hmac.new(SECRET, body.encode(), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


def customer(authorization: str = Header(...)):
    try:
        body, sig = authorization.removeprefix("Bearer ").split(".")
    except ValueError:
        raise HTTPException(401, "bad token")
    if not hmac.compare_digest(sig, hmac.new(SECRET, body.encode(), hashlib.sha256).hexdigest()):
        raise HTTPException(401, "bad signature")
    claims = json.loads(base64.urlsafe_b64decode(body))
    if claims["exp"] < time.time(): raise HTTPException(401, "expired")
    return claims["sub"]


app = FastAPI()


@app.get("/whoami")
def whoami(cid: str = Depends(customer)):
    return {"customer_id": cid}


c = TestClient(app)
good = make_token("C-04")
print("valid token:    ", c.get("/whoami", headers={"authorization": "Bearer " + good}).json())
body, sig = good.split(".")
forged = base64.urlsafe_b64encode(json.dumps({"sub": "C-01", "exp": 9999999999}).encode()).decode() + "." + sig   # changed the body, kept the old signature
print("forged C-01:    ", c.get("/whoami", headers={"authorization": "Bearer " + forged}).status_code, c.get("/whoami", headers={"authorization": "Bearer " + forged}).json())
print("no token:       ", c.get("/whoami").status_code)
