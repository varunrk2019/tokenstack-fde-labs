"""Exercise 2 solution: which model and context size fit in a given amount of memory?"""
import _path
from step5_memory_math import MODELS, kv_bytes_per_token, gb
RAM_FOR_MODELS_GB = 6          # on an 8 GB Mac, leave ~2 GB for macOS and apps
for name, m in MODELS.items():
    w = gb(m["params"] * 0.5)  # 4-bit weights
    for ctx in [4096, 8192, 32768]:
        kv = gb(kv_bytes_per_token(m) * ctx)
        total = w + kv + 1.0
        print(f"{name:13s} 4-bit, ctx {ctx:6,}: {w:4.1f} + {kv:4.2f} + 1.0 overhead = {total:4.1f} GB  {'fits' if total <= RAM_FOR_MODELS_GB else 'too big'}")
