"""A stand-in identity provider (like Okta, Entra ID or Google) that issues signed ID tokens, and the checks a service
must make before trusting one. Real providers sign with RS256 and publish keys at a JWKS URL; HS256 here keeps it
dependency-free. The checks are the same."""
import base64, hashlib, hmac, json, time

ISSUER, AUDIENCE, KEY = "https://login.example-bank.in", "shopkart-agent", b"idp-demo-signing-key"


def _b64(d): return base64.urlsafe_b64encode(json.dumps(d, separators=(",", ":")).encode()).rstrip(b"=").decode()
def _unb64(s): return json.loads(base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)))


def issue(sub, groups, aud=AUDIENCE, ttl=900, iss=ISSUER, key=KEY, **extra):
    head, body = _b64({"alg": "HS256", "typ": "JWT"}), _b64({"iss": iss, "aud": aud, "sub": sub, "groups": groups,
                                                              "iat": int(time.time()), "exp": int(time.time()) + ttl, **extra})
    sig = base64.urlsafe_b64encode(hmac.new(key, f"{head}.{body}".encode(), hashlib.sha256).digest()).rstrip(b"=").decode()
    return f"{head}.{body}.{sig}"


def verify(token, now=None):
    """Returns claims, or raises ValueError with the reason. Order: signature, algorithm, issuer, audience, expiry."""
    try:
        head, body, sig = token.split(".")
    except ValueError:
        raise ValueError("not a JWT")
    h = _unb64(head)
    if h.get("alg") != "HS256": raise ValueError(f"unexpected algorithm {h.get('alg')}")       # never accept 'none'
    want = base64.urlsafe_b64encode(hmac.new(KEY, f"{head}.{body}".encode(), hashlib.sha256).digest()).rstrip(b"=").decode()
    if not hmac.compare_digest(sig, want): raise ValueError("bad signature")
    c = _unb64(body)
    if c.get("iss") != ISSUER: raise ValueError("wrong issuer")
    if c.get("aud") != AUDIENCE: raise ValueError("token is for another application")
    if c.get("exp", 0) < (now or time.time()): raise ValueError("expired")
    return c
