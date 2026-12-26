"""Step 1. Single sign-on: the customer's identity provider signs a token; your service checks it before trusting
anything in it. Five tokens, five outcomes."""
import time
import idp

cases = {
    "valid": idp.issue("meena@bank.example", ["support"]),
    "expired": idp.issue("meena@bank.example", ["support"], ttl=-60),
    "for another app": idp.issue("meena@bank.example", ["support"], aud="payroll-app"),
    "forged groups": None,
    "from another issuer": idp.issue("meena@bank.example", ["support"], iss="https://evil.example"),
}
h, b, s = cases["valid"].split(".")
cases["forged groups"] = f"{h}.{idp._b64({**idp._unb64(b), 'groups': ['admin']})}.{s}"
for name, tok in cases.items():
    try:
        c = idp.verify(tok); print(f"{name:20} ACCEPTED  sub={c['sub']} groups={c['groups']}")
    except ValueError as e:
        print(f"{name:20} REJECTED  {e}")
print("""
Check all five every time: signature (with the provider's published keys), algorithm (never 'none'), issuer,
audience (this app, not another one), expiry. Then take the user and groups from the token, never from the
request body. With real providers use a maintained library (PyJWT, python-jose, Authlib) and the JWKS URL.""")
