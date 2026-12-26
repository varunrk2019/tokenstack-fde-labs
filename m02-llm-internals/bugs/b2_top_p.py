"""BUG 2. After adding top-p, the assistant started writing nonsense words."""
import numpy as np


def top_p_filter(p, top_p):
    p = np.asarray(p, dtype=float)
    order = np.argsort(p)
    keep, total = [], 0.0
    for i in order:
        keep.append(i); total += p[i]
        if total >= top_p: break
    q = np.zeros_like(p); q[keep] = p[keep]
    return q / q.sum()
