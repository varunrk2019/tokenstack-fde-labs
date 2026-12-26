"""Run: uv run python bugs/check_bugs.py   (no model needed). Fix each file until it says PASS."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b1_softmax, b2_top_p, b3_kv_math, b4_budget


def t1():
    p = b1_softmax.softmax([1000.0, 999.0, 0.0])
    return bool(np.all(np.isfinite(p))) and abs(p.sum() - 1) < 1e-9 and p[0] > p[1] > p[2]


def t2():
    q = b2_top_p.top_p_filter([0.7, 0.2, 0.07, 0.03], 0.85)
    return q[0] > 0 and q[1] > 0 and q[2] == 0 and q[3] == 0


def t3():   # Llama 3.1 8B: 32 layers, 8 KV heads, head_dim 128, 16-bit -> 131,072 bytes per token
    return b3_kv_math.kv_bytes_per_token(32, 8, 128) == 131072


def t4():
    docs = ["x" * 4000] * 10              # 1,000 tokens each
    got = b4_budget.fit_documents(docs, window=8000, fixed_tokens=2000, reserve_for_answer=1500)
    return len(got) == 4                  # 8,000 - 2,000 - 1,500 = 4,500 -> 4 whole docs


for name, t in [("bug 1 softmax", t1), ("bug 2 top-p", t2), ("bug 3 KV cache memory", t3), ("bug 4 context budget", t4)]:
    try: ok = t()
    except Exception: ok = False
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
