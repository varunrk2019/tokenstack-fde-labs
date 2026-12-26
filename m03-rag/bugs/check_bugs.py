"""Run: uv run python bugs/check_bugs.py  (no model needed). Fix each file until it says PASS."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b1_chunk, b2_search, b3_precision, b4_citations


def t1():
    text = "abcdefghij" * 7            # 70 characters
    chunks = b1_chunk.chunk_fixed(text, size=30, overlap=5)
    return "".join(chunks).endswith(text[-10:]) and chunks[-1].endswith("j")


def t2():
    q = [1.0, 0.0]
    vecs = [("short_perfect", [0.5, 0.0]), ("long_rambling", [3.0, 4.0])]
    return b2_search.search(q, vecs, k=1) == ["short_perfect"]


def t3():
    return abs(b3_precision.precision_at_k(["vpn", "wifi", "email", "printing", "access"], {"vpn"}, 5) - 0.2) < 1e-9


def t4():
    return b4_citations.invalid_citations("Use TCP 443 [vpn#2]. Renew [wifi#1].", ["vpn#2", "vpn#3"], ["vpn#2", "vpn#3", "wifi#1"]) == ["wifi#1"]


for name, t in [("bug 1 chunking", t1), ("bug 2 search scoring", t2), ("bug 3 precision@k", t3), ("bug 4 citation check", t4)]:
    try: ok = t()
    except Exception: ok = False
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
