"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from nn import load


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_split import split
tr, va = split(load("hinglish_train.jsonl"))
both = {r["customer"] for r in tr} & {r["customer"] for r in va}
check("b1_split", not both and len(va) > 0, f"{len(both)} customers appear in both train and validation")

from b2_kv import kv_bytes_per_token
v = kv_bytes_per_token(32, 8, 128)
check("b2_kv", v == 131_072, f"Llama 3 8B gives {v:,} bytes per token; expected 131,072")

from b3_lora_init import init_lora
A, B = init_lora(512, 64, 4)
check("b3_lora_init", np.allclose(A @ B, 0), f"before training the adapter adds {np.abs(A @ B).max():.4f}; it should add exactly 0")

from b4_quant import quantize_row
w = np.random.default_rng(0).normal(0, 0.05, 64); w[3] = 0.4
q, s = quantize_row(w)
check("b4_quant", np.abs(q - w).max() <= s / 2 + 1e-9, f"largest error {np.abs(q - w).max():.4f}; rounding alone allows {s / 2:.4f}")
