"""BUG 1: a simplified token check (signature already verified elsewhere). claims is the decoded token body."""
import time


def accept(claims, issuer="https://login.example-bank.in", audience="shopkart-agent"):
    return claims.get("iss") == issuer and claims.get("exp", 0) > time.time()
